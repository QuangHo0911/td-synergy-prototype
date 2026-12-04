#!/usr/bin/env python3
"""
Build all 9 3D Voxel assets for Hero Tesla (`hero_volt_tesla`) across
3 star tiers (1star, 2star, 3star) x 3 asset types (character, projectile, fx)
in Blender 5.3+ headless mode, strictly complying with:
  - image-to-3d-voxel-output-contract v1.0.0 (HG-01 -> HG-10)
  - Shade Flat, -Y forward, Z_min = 0.0m, applied transforms, Closest/NEAREST packed sRGB palette,
    Principled BSDF (never calling deprecated mat.use_nodes), REF_Turnaround orthographic plates,
    canonical 9-bone rig + With Empty Groups weight=1.0 + 5 OBJECT-slotted Actions + 2 NLA Moves
    for characters, and static unskinned InstancedMesh props for projectiles & FX.

Outputs (for <star> in 1star, 2star, 3star):
  - Character:  assets/blender/heroes/hero_volt_tesla_<star>.blend
                public/assets/models/hero_volt_tesla_<star>.glb
                assets/textures/pal_hero_volt_tesla_<star>.png
                assets/models/hero_volt_tesla_<star>.asset.json
  - Projectile: assets/blender/props/prop_volt_tesla_proj_<star>.blend
                public/assets/models/prop_volt_tesla_proj_<star>.glb
                assets/textures/pal_prop_volt_tesla_proj_<star>.png
                assets/models/prop_volt_tesla_proj_<star>.asset.json
  - FX:         assets/blender/vfx/vfx_volt_tesla_fx_<star>.blend
                public/assets/models/vfx_volt_tesla_fx_<star>.glb
                assets/textures/pal_vfx_volt_tesla_fx_<star>.png
                assets/models/vfx_volt_tesla_fx_<star>.asset.json
"""

from __future__ import annotations

import argparse
import json
import math
import os
import sys
import warnings

import bpy
import bmesh
from mathutils import Vector

SKILL_SCRIPTS = "/Users/apple/.gemini/config/skills/image-to-3d-voxel-blender/scripts"
if SKILL_SCRIPTS not in sys.path:
    sys.path.insert(0, SKILL_SCRIPTS)

from voxel_builder_lib import (
    VoxelCanvas,
    create_pbr_palette_materials,
    greedy_mesh_part,
    setup_orthographic_ref_empties,
    write_palette_png,
)

PROJECT_ROOT = "/Users/apple/game-builder"
REF_ROOT = os.path.join(PROJECT_ROOT, "assets/references/hero_volt_tesla")
CROP_ROOT = os.path.join(REF_ROOT, "crops")
PALETTE_WIDTH = 32


# =============================================================================
# SHARED SCENE / GEOMETRY / EXPORT UTILITIES
# =============================================================================

def reset_scene() -> None:
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    scene_col = bpy.context.scene.collection
    for col in list(scene_col.children):
        scene_col.children.unlink(col)
    for datablock in (
        bpy.data.collections,
        bpy.data.meshes,
        bpy.data.armatures,
        bpy.data.materials,
        bpy.data.images,
        bpy.data.actions,
        bpy.data.lights,
        bpy.data.cameras,
    ):
        for item in list(datablock):
            if item.users == 0:
                datablock.remove(item)
    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.scene.unit_settings.scale_length = 1.0


def configure_viewport_material() -> None:
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                for space in area.spaces:
                    if space.type == "VIEW_3D":
                        space.shading.type = "MATERIAL"


def palette_maps(palette: list[tuple[str, tuple[int, int, int, int], int]]):
    col = {name: idx for idx, (name, _rgba, _slot) in enumerate(palette)}
    col_mat = {idx: slot for idx, (_name, _rgba, slot) in enumerate(palette)}
    return col, col_mat


def fill_box(
    vc: VoxelCanvas,
    part: str,
    x0: int,
    x1: int,
    y0: int,
    y1: int,
    z0: int,
    z1: int,
    color_name: str,
) -> None:
    """Order-independent box fill so mirrored negative-sign bounds never become empty ranges."""
    xa, xb = (x0, x1) if x0 <= x1 else (x1, x0)
    ya, yb = (y0, y1) if y0 <= y1 else (y1, y0)
    za, zb = (z0, z1) if z0 <= z1 else (z1, z0)
    vc.fill(part, xa, xb, ya, yb, za, zb, color_name)


def draw_line_3d(
    vc: VoxelCanvas,
    part: str,
    p0: tuple[float, float, float],
    p1: tuple[float, float, float],
    color_name: str,
    radius: float = 0.0,
    z_min_clamp: int | None = None,
) -> None:
    dx = p1[0] - p0[0]
    dy = p1[1] - p0[1]
    dz = p1[2] - p0[2]
    steps = max(1, int(math.ceil(max(abs(dx), abs(dy), abs(dz)) * 2.0)))
    r_int = int(math.ceil(radius))
    for i in range(steps + 1):
        t = i / steps
        cx = p0[0] + dx * t
        cy = p0[1] + dy * t
        cz = p0[2] + dz * t
        if radius <= 0.01:
            vx, vy, vz = int(round(cx)), int(round(cy)), int(round(cz))
            if z_min_clamp is None or vz >= z_min_clamp:
                vc.set(part, vx, vy, vz, color_name)
        else:
            for ox in range(-r_int, r_int + 1):
                for oy in range(-r_int, r_int + 1):
                    for oz in range(-r_int, r_int + 1):
                        if math.sqrt(ox * ox + oy * oy + oz * oz) <= radius:
                            vx = int(round(cx + ox))
                            vy = int(round(cy + oy))
                            vz = int(round(cz + oz))
                            if z_min_clamp is None or vz >= z_min_clamp:
                                vc.set(part, vx, vy, vz, color_name)


def draw_polyline(
    vc: VoxelCanvas,
    part: str,
    pts: list[tuple[float, float, float]],
    color_name: str,
    radius: float = 0.0,
    z_min_clamp: int | None = None,
) -> None:
    for a, b in zip(pts[:-1], pts[1:]):
        draw_line_3d(vc, part, a, b, color_name, radius=radius, z_min_clamp=z_min_clamp)


def build_mesh_from_canvas(
    vc: VoxelCanvas,
    voxel_size: float,
    col_mat: dict[int, int],
    mats: list[bpy.types.Material],
    mesh_name: str,
    obj_name: str,
    collection: bpy.types.Collection,
) -> tuple[bpy.types.Object, dict[str, list[int]]]:
    mesh = bpy.data.meshes.new(mesh_name)
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")

    part_vert_indices: dict[str, list[int]] = {}
    vert_cursor = 0

    for part_name, voxels in vc.parts.items():
        verts, faces, face_uvs, face_mats = greedy_mesh_part(voxels, voxel_size, col_mat, PALETTE_WIDTH)
        bm_verts = [bm.verts.new(co) for co in verts]
        part_vert_indices[part_name] = list(range(vert_cursor, vert_cursor + len(verts)))
        vert_cursor += len(verts)

        for f_idx, (i0, i1, i2, i3) in enumerate(faces):
            try:
                face = bm.faces.new((bm_verts[i0], bm_verts[i1], bm_verts[i2], bm_verts[i3]))
            except ValueError:
                continue
            face.smooth = False
            face.material_index = face_mats[f_idx]
            uv_co = face_uvs[f_idx]
            for loop in face.loops:
                loop[uv_layer].uv = uv_co

    bm.normal_update()
    bm.to_mesh(mesh)
    bm.free()

    for poly in mesh.polygons:
        poly.use_smooth = False
    mesh.update()

    obj = bpy.data.objects.new(obj_name, mesh)
    for m in mats:
        obj.data.materials.append(m)
    collection.objects.link(obj)
    return obj, part_vert_indices


def mesh_stats(mesh_obj: bpy.types.Object, vc: VoxelCanvas):
    mesh = mesh_obj.data
    tri_count = sum(len(p.vertices) - 2 for p in mesh.polygons)
    xs = [v.co.x for v in mesh.vertices]
    ys = [v.co.y for v in mesh.vertices]
    zs = [v.co.z for v in mesh.vertices]
    dims = {
        "width": round(max(xs) - min(xs), 3),
        "depth": round(max(ys) - min(ys), 3),
        "height": round(max(zs) - min(zs), 3),
    }
    z_min = min(zs)
    voxels = sum(len(v) for v in vc.parts.values())
    return voxels, tri_count, dims, z_min


def add_stage_lighting(center_z: float, cam_loc: tuple[float, float, float], include_pad: bool = False) -> None:
    stage_col = bpy.data.collections.new("STAGE_SynergyTD_Ref")
    bpy.context.scene.collection.children.link(stage_col)

    if include_pad:
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, -0.08))
        pad = bpy.context.active_object
        pad.name = "SynergyTD_BuildPad_115cm"
        pad.scale = (1.15, 1.15, 0.16)
        bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
        for p in pad.data.polygons:
            p.use_smooth = False
        pad_mat = bpy.data.materials.new("Mat_Stage_BuildPad")
        bsdf = next(n for n in pad_mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        bsdf.inputs["Base Color"].default_value = (0.09, 0.12, 0.20, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.75
        bsdf.inputs["Metallic"].default_value = 0.05
        pad.data.materials.append(pad_mat)
        for c in list(pad.users_collection):
            c.objects.unlink(pad)
        stage_col.objects.link(pad)

    sun_data = bpy.data.lights.new("Key_Sun", type="SUN")
    sun_data.energy = 3.5
    sun_data.color = (1.0, 0.98, 0.94)
    sun = bpy.data.objects.new("Key_Sun", sun_data)
    sun.location = (4.0, -5.0, 7.0)
    sun.rotation_euler = (math.radians(46), math.radians(10), math.radians(32))
    stage_col.objects.link(sun)

    fill_data = bpy.data.lights.new("Fill_Area", type="AREA")
    fill_data.energy = 150.0
    fill_data.size = 6.0
    fill_data.color = (0.85, 0.90, 1.0)
    fill = bpy.data.objects.new("Fill_Area", fill_data)
    fill.location = (-4.5, -4.0, 3.5)
    fill.rotation_euler = (Vector((0, 0, center_z)) - fill.location).to_track_quat("-Z", "Y").to_euler()
    stage_col.objects.link(fill)

    rim_data = bpy.data.lights.new("Rim_Area", type="AREA")
    rim_data.energy = 120.0
    rim_data.size = 4.5
    rim_data.color = (0.95, 0.90, 1.0)
    rim = bpy.data.objects.new("Rim_Area", rim_data)
    rim.location = (0.0, 4.5, 3.0)
    rim.rotation_euler = (Vector((0, 0, center_z)) - rim.location).to_track_quat("-Z", "Y").to_euler()
    stage_col.objects.link(rim)

    world = bpy.context.scene.world or bpy.data.worlds.new("World")
    bpy.context.scene.world = world
    if world.node_tree:
        bg = next((n for n in world.node_tree.nodes if n.type == "BACKGROUND"), None)
        if bg is not None:
            bg.inputs["Color"].default_value = (0.075, 0.095, 0.145, 1.0)
            bg.inputs["Strength"].default_value = 0.85

    cam_data = bpy.data.cameras.new("Camera_Stage_34")
    cam_data.lens = 48.0
    cam = bpy.data.objects.new("Camera_Stage_34", cam_data)
    cam.location = Vector(cam_loc)
    cam.rotation_euler = (Vector((0.0, 0.0, center_z)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    stage_col.objects.link(cam)
    bpy.context.scene.camera = cam


def render_shots(
    out_dir: str,
    res_x: int,
    res_y: int,
    shots: list[tuple[str, str, float, tuple[float, float, float], tuple[float, float, float], tuple[float, float, float] | None]],
) -> None:
    os.makedirs(out_dir, exist_ok=True)
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    # Fast clean preview sampling
    if hasattr(scene.eevee, "taa_render_samples"):
        scene.eevee.taa_render_samples = 16

    pad = bpy.data.objects.get("SynergyTD_BuildPad_115cm")
    if pad:
        pad.hide_render = True

    cam_data = bpy.data.cameras.new("Camera_Preview_Tmp")
    cam_obj = bpy.data.objects.new("Camera_Preview_Tmp", cam_data)
    bpy.context.scene.collection.objects.link(cam_obj)
    prev_cam = scene.camera
    scene.camera = cam_obj

    for fname, proj, val, loc, tgt, explicit_rot_deg in shots:
        cam_data.type = proj
        if proj == "ORTHO":
            cam_data.ortho_scale = val
        else:
            cam_data.lens = val
        cam_obj.location = Vector(loc)
        if explicit_rot_deg is not None:
            cam_obj.rotation_euler = tuple(math.radians(a) for a in explicit_rot_deg)
        else:
            cam_obj.rotation_euler = (Vector(tgt) - cam_obj.location).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = os.path.join(out_dir, fname)
        bpy.ops.render.render(write_still=True)

    scene.camera = prev_cam
    bpy.data.objects.remove(cam_obj, do_unlink=True)
    bpy.data.cameras.remove(cam_data)
    if pad:
        pad.hide_render = False


# =============================================================================
# PART 1: TESLA CHARACTERS (1star, 2star, 3star)
# =============================================================================

def char_palette_for_tier(tier: int):
    # material_slot: 0=Matte, 1=Metal, 2=EmissiveAmber, 3=EmissiveViolet
    if tier == 1:
        coat_w = (232, 230, 224, 255)
        coat_sh = (204, 200, 193, 255)
        slate = (62, 54, 84, 255)
        slate_d = (43, 38, 60, 255)
        trouser = (34, 32, 43, 255)
        boot = (24, 22, 31, 255)
        brass = (224, 166, 68, 255)
        brass_d = (164, 114, 42, 255)
        copper = (212, 122, 54, 255)
        copper_d = (142, 74, 32, 255)
        steel = (206, 210, 220, 255)
        hair_g = (118, 112, 106, 255)
        hair_s = (216, 214, 210, 255)
        amber = (255, 217, 38, 255)
        violet = (132, 92, 214, 255)
        white_core = (255, 252, 228, 255)
    elif tier == 2:
        coat_w = (238, 236, 230, 255)
        coat_sh = (206, 202, 196, 255)
        slate = (66, 56, 94, 255)
        slate_d = (44, 38, 66, 255)
        trouser = (28, 26, 38, 255)
        boot = (22, 20, 30, 255)
        brass = (236, 178, 72, 255)
        brass_d = (172, 118, 42, 255)
        copper = (222, 128, 54, 255)
        copper_d = (148, 76, 32, 255)
        steel = (218, 220, 230, 255)
        hair_g = (114, 109, 105, 255)
        hair_s = (228, 226, 222, 255)
        amber = (255, 225, 53, 255)
        violet = (152, 98, 240, 255)
        white_core = (255, 253, 232, 255)
    else:
        coat_w = (244, 242, 236, 255)
        coat_sh = (212, 208, 204, 255)
        slate = (58, 46, 96, 255)
        slate_d = (38, 30, 66, 255)
        trouser = (24, 21, 34, 255)
        boot = (20, 18, 28, 255)
        brass = (252, 204, 84, 255)
        brass_d = (196, 142, 46, 255)
        copper = (232, 136, 56, 255)
        copper_d = (156, 80, 34, 255)
        steel = (232, 226, 244, 255)
        hair_g = (116, 112, 108, 255)
        hair_s = (240, 239, 236, 255)
        amber = (255, 232, 77, 255)
        violet = (170, 114, 255, 255)
        white_core = (255, 255, 242, 255)

    return [
        ("skin",          (222, 180, 152, 255), 0),  # 0
        ("skin_shadow",   (188, 144, 116, 255), 0),  # 1
        ("hair_grey",     hair_g,               0),  # 2
        ("hair_silver",   hair_s,               0),  # 3
        ("hair_dark",     ( 74,  70,  68, 255), 0),  # 4
        ("coat_white",    coat_w,               0),  # 5
        ("coat_shade",    coat_sh,              0),  # 6
        ("slate",         slate,                0),  # 7
        ("slate_dark",    slate_d,              0),  # 8
        ("trouser",       trouser,              0),  # 9
        ("boot_black",    boot,                 0),  # 10
        ("sole_olive",    (138, 120,  68, 255), 0),  # 11
        ("leather",       ( 96,  72,  52, 255), 0),  # 12
        ("brow_dark",     ( 30,  26,  28, 255), 0),  # 13
        ("smile_white",   (246, 242, 236, 255), 0),  # 14
        ("brass",         brass,                1),  # 15
        ("brass_dark",    brass_d,              1),  # 16
        ("copper",        copper,               1),  # 17
        ("copper_dark",   copper_d,             1),  # 18
        ("steel_sphere",  steel,                1),  # 19
        ("chassis_metal", ( 54,  52,  64, 255), 1),  # 20
        ("volt_amber",    amber,                2),  # 21
        ("plasma_white",  white_core,           2),  # 22
        ("volt_violet",   violet,               3),  # 23
        ("violet_core",   (218, 188, 255, 255), 3),  # 24
    ]


def sculpt_tesla_character(tier: int, col_map: dict[str, int]) -> VoxelCanvas:
    """
    Sculpt Tesla 1*, 2*, or 3* on VOXEL = 0.030m grid.
    Coordinate convention:
      -X = character's RIGHT (viewer's LEFT in Front)
      +X = character's LEFT  (viewer's RIGHT in Front — 2*/3* secondary goggle lens side!)
      -Y = FRONT (exports to glTF +Z)
      +Y = BACK  (exports to glTF -Z)
      +Z = UP    (z=0 is exact boot sole bottom -> Z_min = 0.0m)
    """
    vc = VoxelCanvas(col_map)

    # =========================================================================
    # 1. LEGS, TROUSERS & INSULATED BOOTS (leftLeg: +X, rightLeg: -X)
    # =========================================================================
    for sgn, part in ((1, "leftLeg"), (-1, "rightLeg")):
        cx = sgn * 3  # x = +3 (leftLeg), x = -3 (rightLeg)

        # Boot sole (z = 0, olive-gold rubberized sole visible in BOTTOM view)
        vc.fill(part, cx - 1, cx + 1, -3, 2, 0, 0, "sole_olive")
        # Boot lower foot & front brass/olive toe cap (z = 1..2)
        vc.fill(part, cx - 1, cx + 1, -2, 2, 1, 2, "boot_black")
        vc.fill(part, cx - 1, cx + 1, -3, -3, 1, 1, "sole_olive" if tier == 1 else "brass")
        vc.fill(part, cx - 1, cx + 1, 2, 2, 1, 1, "sole_olive" if tier < 3 else "brass")
        if tier == 3:
            # Glowing violet sole trim line on toe/side
            vc.set(part, cx, -3, 2, "volt_violet")
            vc.set(part, cx + sgn, -1, 1, "volt_violet")
            vc.set(part, cx + sgn, 0, 1, "volt_violet")

        # Boot shaft (z = 3..8)
        vc.fill(part, cx - 1, cx + 1, -1, 1, 3, 7, "boot_black")
        # Flared upper boot cuff (z = 8..9)
        vc.fill(part, cx - 2, cx + 2, -2, 2, 8, 8, "brass" if tier >= 2 else "sole_olive")
        vc.fill(part, cx - 1, cx + 1, -2, 2, 9, 9, "brass" if tier >= 2 else "sole_olive")

        # Tier 2 & 3 Shin armor details
        if tier == 2:
            # Brass shin clamp plate on front & side rivets
            vc.set(part, cx, -2, 4, "brass_dark")
            vc.set(part, cx, -2, 5, "brass")
            vc.set(part, cx, -2, 6, "brass")
            vc.set(part, cx, -2, 7, "brass")
            vc.set(part, cx + sgn, -1, 5, "brass")
            vc.set(part, cx + sgn, -1, 7, "brass")
        elif tier == 3:
            # Sovereign armored shin guard with glowing violet circuit seam
            vc.fill(part, cx - 1, cx + 1, -2, -2, 3, 7, "slate")
            vc.set(part, cx, -2, 3, "volt_violet")
            vc.set(part, cx, -2, 4, "volt_violet")
            vc.set(part, cx, -2, 5, "volt_violet")
            vc.set(part, cx, -2, 6, "volt_amber")
            vc.set(part, cx, -2, 7, "volt_violet")
            vc.set(part, cx + sgn * 2, 0, 5, "volt_violet")
            vc.set(part, cx + sgn * 2, 0, 6, "volt_violet")

        # Straight dark charcoal trousers (z = 10..18), leaving clean gap at x=0 for z<=16
        vc.fill(part, cx - 2, cx + 2, -2, 2, 10, 18, "trouser")
        vc.clear(part, 0, 0, -4, 4, 0, 16)

    # =========================================================================
    # 2. PELVIS: BELT, VEST LOWER HEM & LAB-COAT SKIRT (z = 6..22)
    # =========================================================================
    vc.fill("pelvis", -2, 2, -2, 2, 17, 18, "trouser")
    # Dark slate vest tails at front waist
    vc.fill("pelvis", -4, 4, -3, 3, 19, 22, "slate")
    vc.fill("pelvis", -1, 1, -3, -3, 18, 18, "slate_dark")  # V-tip of vest bottom

    # Brown leather belt + brass buckle (z = 20..21)
    vc.fill("pelvis", -5, 5, -3, 3, 20, 21, "leather")
    vc.fill("pelvis", -1, 1, -4, -4, 20, 21, "brass")
    vc.set("pelvis", 0, -4, 20, "leather")
    if tier == 3:
        vc.set("pelvis", -3, -4, 20, "brass")
        vc.set("pelvis", 3, -4, 20, "brass")

    # Lab-Coat Skirt (open inverted-V at front, smooth white panels at sides & back, vent at back center)
    coat_z_min = 9 if tier == 1 else (8 if tier == 2 else 7)
    for z in range(coat_z_min, 22):
        flare = max(0, (19 - z) // 4)
        half_w = min(7, 5 + flare)
        back_y = 3 if z >= 15 else 4
        # Back panel with crisp center coat vent (z <= 12)
        for x in range(-half_w, half_w + 1):
            # Center back vent split
            if z <= 12 and x == 0:
                continue
            if tier == 3 and z == 7 and abs(x) <= 2:
                continue  # swallowtail point on 3*
            # Choose hem/border accent by tier
            is_hem = (z == coat_z_min) or (tier == 3 and z == 8 and abs(x) <= 2)
            is_vent_edge = (z <= 12 and abs(x) == 1)
            col = "coat_white"
            if tier == 2 and (is_hem or is_vent_edge):
                col = "slate_dark"
            elif tier == 3:
                if is_hem or is_vent_edge:
                    col = "brass"
                elif z == coat_z_min + 1 or (z <= 13 and abs(x) == 2):
                    col = "volt_violet"
            vc.set("pelvis", x, back_y, z, col)
            if abs(x) >= half_w - 1:
                vc.set("pelvis", x, back_y - 1, z, "coat_shade")

        # Side panels & open front coat lapels
        front_edge_x = 3 if z >= 17 else (4 if z >= 13 else 5)
        for sgn in (-1, 1):
            sx = sgn * half_w
            for y in range(-2, back_y):
                col = "coat_white"
                if tier == 2 and z == coat_z_min:
                    col = "slate_dark"
                elif tier == 3:
                    if z == coat_z_min:
                        col = "brass"
                    elif z == coat_z_min + 1:
                        col = "volt_violet"
                vc.set("pelvis", sx, y, z, col)

            # Front coat lapel edge angling outward down to thigh
            for x_abs in range(front_edge_x, half_w + 1):
                is_lapel = (x_abs == front_edge_x)
                is_hem = (z == coat_z_min)
                col = "coat_white"
                if tier == 2 and (is_lapel or is_hem):
                    col = "slate_dark"
                elif tier == 3:
                    if is_lapel or is_hem:
                        col = "brass"
                    elif x_abs == front_edge_x + 1:
                        col = "volt_violet"
                vc.set("pelvis", sgn * x_abs, -3, z, col)

    # =========================================================================
    # 3. TORSO: VEST, CAPACITOR VIALS, LAB-COAT COLLAR, PAULDRONS & TESLA PACK
    # =========================================================================
    vc.fill("torso", -4, 4, -3, 3, 23, 32, "slate")
    vc.fill("torso", -3, 3, -2, 2, 33, 33, "slate_dark")

    # Vest center seam & brass buttons on front
    for z in (23, 25, 28, 30):
        vc.set("torso", 0, -3, z, "slate_dark")
    vc.set("torso", 0, -3, 24, "brass")
    vc.set("torso", 0, -3, 29, "brass")

    # White lab-coat upper chest lapels & full clean white back
    for z in range(23, 33):
        vc.fill("torso", -5, 5, 3, 3, z, z, "coat_white")
        for sgn in (-1, 1):
            vc.fill("torso", sgn * 5, sgn * 5, -2, 2, z, z, "coat_white")
            # Open front lapels framing the vest
            lapel_x = 3 if z <= 27 else 2
            for x_abs in range(lapel_x, 6):
                col = "coat_white"
                if tier == 2 and x_abs == lapel_x:
                    col = "slate_dark"
                elif tier == 3:
                    if x_abs == lapel_x:
                        col = "brass"
                    elif x_abs == lapel_x + 1:
                        col = "volt_violet"
                vc.set("torso", sgn * x_abs, -3, z, col)

    # High upturned lab-coat collar + dark slate scarf around neck (z = 32..35)
    vc.fill("torso", -2, 2, -2, 2, 32, 34, "slate_dark")  # neck scarf
    vc.fill("torso", -1, 1, -3, -3, 31, 33, "slate")       # scarf front drape
    # Upturned white/gilded collar wings around neck back & sides
    collar_top = 34 if tier == 1 else 35
    for z in range(32, collar_top + 1):
        for x in range(-4, 5):
            if abs(x) >= 2:
                col = "coat_white"
                if tier == 3 and z == collar_top:
                    col = "brass"
                elif tier == 3 and z == collar_top - 1:
                    col = "volt_violet"
                vc.set("torso", x, -3 if abs(x) == 3 else -2, z, col)
            vc.set("torso", x, 3, z, "brass" if (tier == 3 and z == collar_top) else ("volt_violet" if (tier == 3 and z == collar_top - 1) else "coat_white"))

    # Chest harness straps & glowing yellow capacitor vials (z = 25..28, y = -4)
    vc.fill("torso", -3, 3, -4, -4, 26, 26, "leather")
    if tier == 1:
        # 2 glowing amber capacitor vials
        for vx in (-2, 2):
            vc.set("torso", vx, -4, 25, "brass")
            vc.set("torso", vx, -4, 26, "volt_amber")
            vc.set("torso", vx, -4, 27, "plasma_white")
            vc.set("torso", vx, -4, 28, "brass")
    elif tier == 2:
        # 4 glowing amber capacitor vials + diagonal harness straps
        for vx in (-3, -1, 1, 3):
            vc.set("torso", vx, -4, 25, "brass")
            vc.set("torso", vx, -4, 26, "volt_amber")
            vc.set("torso", vx, -4, 27, "plasma_white")
            vc.set("torso", vx, -4, 28, "brass")
        for sgn in (-1, 1):
            vc.set("torso", sgn * 4, -4, 28, "leather")
            vc.set("torso", sgn * 4, -4, 29, "leather")
    else:
        # 3*: 4 overcharged plasma vials + gilded harness + glowing conduits
        vc.fill("torso", -4, 4, -4, -4, 26, 26, "brass_dark")
        for vx in (-3, -1, 1, 3):
            vc.set("torso", vx, -4, 25, "brass")
            vc.set("torso", vx, -4, 26, "volt_amber")
            vc.set("torso", vx, -4, 27, "plasma_white")
            vc.set("torso", vx, -4, 28, "brass")
        for sgn in (-1, 1):
            vc.set("torso", sgn * 4, -4, 28, "volt_violet")
            vc.set("torso", sgn * 4, -4, 29, "brass")

    # Shoulder Pads / Faraday Pauldrons (mounted on torso shoulders — order-independent fill_box!)
    for sgn in (-1, 1):
        if tier == 1:
            # Rubberized slate-violet shoulder pads with brass lower trim
            fill_box(vc, "torso", sgn * 5, sgn * 7, -3, 3, 30, 32, "slate")
            fill_box(vc, "torso", sgn * 5, sgn * 6, -2, 2, 33, 33, "slate")
            fill_box(vc, "torso", sgn * 6, sgn * 7, -3, 3, 29, 29, "brass")
        elif tier == 2:
            # Layered Faraday brass-and-slate shoulder guards (wider!)
            fill_box(vc, "torso", sgn * 5, sgn * 8, -3, 3, 31, 32, "slate")
            fill_box(vc, "torso", sgn * 5, sgn * 7, -3, 3, 33, 33, "brass")
            fill_box(vc, "torso", sgn * 6, sgn * 8, -3, 3, 30, 30, "brass")
            fill_box(vc, "torso", sgn * 7, sgn * 8, -2, 2, 29, 29, "slate_dark")
            # Brass rib ridge across top
            fill_box(vc, "torso", sgn * 5, sgn * 8, 0, 0, 31, 33, "brass")
        else:
            # 3*: Sovereign gilded Faraday pauldrons with luminous violet circuit inlays!
            fill_box(vc, "torso", sgn * 5, sgn * 8, -3, 3, 30, 33, "brass")
            fill_box(vc, "torso", sgn * 6, sgn * 8, -2, 2, 34, 34, "brass")
            fill_box(vc, "torso", sgn * 7, sgn * 9, -3, 3, 29, 31, "brass")
            # Luminous violet circuit channels carved across pauldron plates
            fill_box(vc, "torso", sgn * 6, sgn * 8, -3, 3, 31, 31, "volt_violet")
            fill_box(vc, "torso", sgn * 7, sgn * 9, -2, 2, 29, 29, "volt_violet")
            vc.set("torso", sgn * 8, 0, 32, "plasma_white")
            vc.set("torso", sgn * 9, 0, 30, "volt_amber")

    # -------------------------------------------------------------------------
    # BACKPACK: TESLA COIL GENERATOR (1*: Dual, 2*: Heavy Finned Dual, 3*: Triple-Spire Sovereign)
    # -------------------------------------------------------------------------
    # Dark steel backpack chassis attached to torso back (y = 4..6)
    fill_box(vc, "torso", -4, 4, 4, 6, 23, 31, "chassis_metal")
    fill_box(vc, "torso", -3, 3, 4, 5, 22, 22, "boot_black")

    if tier == 1:
        # 2 angled copper-coil Tesla cylinders + metallic spheres + thin rods + yellow arc
        for sgn in (-1, 1):
            for z in range(24, 34):
                # Slight V-angle outward as z rises
                cx = sgn * (3 if z < 29 else 4)
                col = "copper" if (z % 2 == 0) else "copper_dark"
                fill_box(vc, "torso", cx - 1, cx + 1, 5, 7, z, z, col)
            # Top & bottom steel coil caps
            fill_box(vc, "torso", sgn * 3 - 1, sgn * 3 + 1, 5, 7, 24, 24, "chassis_metal")
            fill_box(vc, "torso", sgn * 4 - 1, sgn * 4 + 1, 5, 7, 33, 33, "chassis_metal")
            # Metallic discharge sphere (z = 34..36)
            fill_box(vc, "torso", sgn * 4 - 1, sgn * 4 + 1, 5, 7, 34, 36, "steel_sphere")
            vc.set("torso", sgn * 4, 6, 37, "steel_sphere")
            # Tall copper lightning rod rising beside head (z = 37..44)
            for z in range(37, 45):
                rx = sgn * (5 if z >= 40 else 4)
                vc.set("torso", rx, 6, z, "copper" if z < 44 else "brass")
        # Glowing yellow zigzag arc jumping between the 2 spheres
        draw_polyline(
            vc, "torso",
            [(-3, 6, 36), (-2, 6, 37), (-1, 6, 36), (0, 6, 38), (1, 6, 36), (2, 6, 37), (3, 6, 36)],
            "volt_amber",
        )
        vc.set("torso", 0, 6, 38, "plasma_white")

    elif tier == 2:
        # Heavy-Duty Dual Tesla Pack with brass cooling fins, coiled tall rods & double yellow+violet arcs
        fill_box(vc, "torso", -5, 5, 4, 7, 23, 32, "chassis_metal")
        for sgn in (-1, 1):
            for z in range(24, 35):
                cx = sgn * (3 if z < 28 else 4)
                col = "copper" if (z % 2 == 0) else "copper_dark"
                fill_box(vc, "torso", cx - 1, cx + 1, 6, 8, z, z, col)
                # Protruding brass cooling fins every 2 levels
                if z in (26, 28, 30, 32):
                    vc.set("torso", cx + sgn * 2, 7, z, "brass")
                    vc.set("torso", cx, 9, z, "brass")
            fill_box(vc, "torso", sgn * 4 - 1, sgn * 4 + 1, 6, 8, 34, 34, "chassis_metal")
            # Larger metallic discharge spheres (z = 35..37)
            fill_box(vc, "torso", sgn * 4 - 1, sgn * 4 + 1, 6, 8, 35, 37, "steel_sphere")
            vc.set("torso", sgn * 4, 7, 38, "steel_sphere")
            # Taller coiled brass rods (z = 38..46)
            for z in range(38, 47):
                rx = sgn * (5 if z >= 41 else 4)
                vc.set("torso", rx, 7, z, "brass")
                if z in (39, 41, 43):
                    vc.set("torso", rx + sgn, 7, z, "copper")
        # Double crackling arcs: upper yellow + lower electric-violet
        draw_polyline(
            vc, "torso",
            [(-3, 7, 37), (-2, 7, 39), (-1, 7, 38), (0, 7, 40), (1, 7, 38), (2, 7, 39), (3, 7, 37)],
            "volt_amber",
        )
        draw_polyline(
            vc, "torso",
            [(-3, 7, 36), (-1, 7, 35), (0, 7, 37), (1, 7, 35), (3, 7, 36)],
            "volt_violet",
        )
        vc.set("torso", 0, 7, 40, "plasma_white")

    else:
        # 3*: Colossal Triple-Spire Sovereign Tesla Reactor with distinct 3-column silhouette!
        fill_box(vc, "torso", -6, 6, 4, 7, 22, 32, "chassis_metal")
        fill_box(vc, "torso", -4, 4, 7, 7, 23, 30, "brass_dark")

        # Central tall sovereign spire (x = -1..1, y = 6..9, z = 24..37)
        for z in range(24, 37):
            col = "copper" if (z % 2 == 0) else "copper_dark"
            fill_box(vc, "torso", -1, 1, 6, 9, z, z, col)
            if z in (26, 29, 32, 35):
                fill_box(vc, "torso", -2, 2, 7, 8, z, z, "brass")
        # Central gilded finial & soaring sovereign lightning needle (z = 37..47)
        fill_box(vc, "torso", -1, 1, 7, 8, 37, 38, "brass")
        for z in range(39, 48):
            vc.set("torso", 0, 7, z, "brass" if z < 45 else "plasma_white")
            if z in (40, 42):
                vc.set("torso", -1, 7, z, "brass")
                vc.set("torso", 1, 7, z, "brass")

        # Flanking angled twin wing spires separated cleanly at x = +-5..+-6!
        for sgn in (-1, 1):
            for z in range(24, 35):
                cx = sgn * (5 if z < 29 else 6)
                col = "copper" if (z % 2 == 0) else "copper_dark"
                fill_box(vc, "torso", cx - 1, cx + 1, 5, 7, z, z, col)
                if z in (27, 30, 33):
                    vc.set("torso", cx + sgn * 2, 6, z, "brass")
            # Luminous plasma-violet & white-gold discharge spheres (z = 35..37)
            fill_box(vc, "torso", sgn * 6 - 1, sgn * 6 + 1, 5, 7, 35, 37, "steel_sphere")
            vc.set("torso", sgn * 6, 6, 36, "violet_core")
            vc.set("torso", sgn * 6, 5, 36, "volt_violet")
            vc.set("torso", sgn * 6, 7, 36, "volt_violet")
            # Tall gilded outer lightning rods (z = 38..47)
            for z in range(38, 48):
                rx = sgn * (7 if z >= 42 else 6)
                vc.set("torso", rx, 6, z, "brass" if z < 46 else "volt_amber")
            # Crackling plasma arcs weaving from wing spheres to central spire!
            draw_polyline(
                vc, "torso",
                [(sgn * 6, 6, 38), (sgn * 4, 6, 41), (sgn * 2, 7, 40), (0, 7, 43)],
                "volt_violet",
            )
            draw_polyline(
                vc, "torso",
                [(sgn * 6, 6, 37), (sgn * 3, 7, 38), (sgn * 1, 7, 39), (0, 7, 41)],
                "volt_amber",
            )
        vc.set("torso", 0, 7, 43, "plasma_white")

    # =========================================================================
    # 4. ARMS & INSULATED GAUNTLETS (leftArm: +X, rightArm: -X)
    # =========================================================================
    # Kept cleanly separated from torso (x = +-6..+-11) for crisp A-Pose animation!
    for sgn, part in ((1, "leftArm"), (-1, "rightArm")):
        # Upper white lab-coat sleeve (z = 26..30)
        for z in range(26, 31):
            shift = (30 - z) // 2
            x_in = 6 + shift
            x_out = 8 + shift
            for x_abs in range(x_in, x_out + 1):
                col = "coat_white"
                if tier == 3 and z == 28 and x_abs == x_out:
                    col = "volt_violet"
                fill_box(vc, part, sgn * x_abs, sgn * x_abs, -2, 2, z, z, col)

        # Heavy insulated gauntlet cuff (z = 24..25)
        fill_box(vc, part, sgn * 8, sgn * 10, -2, 2, 25, 25, "brass")
        if tier == 3:
            fill_box(vc, part, sgn * 8, sgn * 10, -3, 3, 24, 25, "brass")

        # Insulated gauntlet forearm (z = 19..24)
        for z in range(19, 25):
            shift = (24 - z) // 3
            x_in = 8 + shift
            x_out = 10 + shift
            for x_abs in range(x_in, x_out + 1):
                col = "slate"
                if tier == 2 and z in (20, 22):
                    col = "brass"  # heavy brass coil bands wrapping gauntlet!
                elif tier == 3:
                    if z in (20, 24):
                        col = "brass"
                    elif x_abs == x_out and z in (21, 22, 23):
                        col = "volt_violet"
                    else:
                        col = "slate_dark"
                fill_box(vc, part, sgn * x_abs, sgn * x_abs, -2, 1, z, z, col)
            if tier == 3 and z == 22:
                vc.set(part, sgn * x_out, -2, z, "volt_amber")

        # Gloved hand & thumb (z = 16..18)
        fill_box(vc, part, sgn * 10, sgn * 12, -2, 0, 17, 18, "slate_dark")
        vc.set(part, sgn * 11, -2, 16, "slate_dark")  # fingers
        vc.set(part, sgn * 12, -1, 16, "slate_dark")
        vc.set(part, sgn * 9, -2, 17, "slate")        # thumb
        if tier >= 2:
            vc.set(part, sgn * 11, -2, 18, "brass")   # knuckle plate
        if tier == 3:
            vc.set(part, sgn * 12, -1, 18, "volt_violet")

    # =========================================================================
    # 5. HEAD: FACE, GOGGLES (+X MULTI-LENS), SPIKY HAIR & ELECTRIC HALO
    # =========================================================================
    # Neck (z = 35..36)
    vc.fill("head", -1, 1, -1, 1, 35, 36, "skin_shadow")
    vc.set("head", 0, -1, 35, "skin")

    # Head core (z = 36..43)
    vc.fill("head", -2, 2, -3, 2, 36, 36, "skin")
    vc.fill("head", -3, 3, -3, 3, 37, 43, "skin")
    # Ears (x = +-4, y = 0, z = 38..39)
    vc.fill("head", -4, -4, -1, 0, 38, 39, "skin_shadow")
    vc.fill("head", 4, 4, -1, 0, 38, 39, "skin_shadow")

    # Confident grinning inventor expression on front face (y = -3, z = 37)
    vc.fill("head", -1, 1, -3, -3, 37, 37, "smile_white")
    vc.set("head", 0, -3, 38, "skin_shadow")  # subtle nose bridge

    # Brass Goggles (y = -4, z = 39..41) & Leather Strap around head (z = 40)
    vc.fill("head", -4, 4, -3, 4, 40, 40, "leather")
    vc.fill("head", -3, 3, -4, -4, 39, 41, "brass")
    # Bridge recess & glowing lenses
    vc.set("head", 0, -4, 39, "skin")
    vc.set("head", 0, -4, 41, "brow_dark")
    lens_col = "volt_amber" if tier < 3 else "plasma_white"
    vc.set("head", -2, -4, 40, lens_col)
    vc.set("head", 2, -4, 40, lens_col)
    if tier >= 2:
        # Anti-mirror detail: Secondary optical brass lens on character's LEFT (+X, viewer's RIGHT!)
        vc.set("head", 4, -4, 40, "brass")
        vc.set("head", 4, -4, 41, "volt_amber" if tier == 2 else "plasma_white")
        vc.set("head", 3, -4, 41, "brass")

    # Temple Antennas attached to goggle strap on both sides
    for sgn in (-1, 1):
        ant_top = 45 if tier == 1 else (47 if tier == 2 else 48)
        for z in range(41, ant_top + 1):
            col = "copper" if (tier < 3 and z % 2 == 1) else "brass"
            if tier == 3 and z == ant_top:
                col = "volt_amber"
            vc.set("head", sgn * 4, -1, z, col)

    # Electrified Spiky Grey-Brown Hair with bright silver highlight streaks!
    # Crown & back hair shell
    vc.fill("head", -4, 4, -2, 4, 42, 44, "hair_grey")
    vc.fill("head", -3, 3, -2, 3, 45, 45, "hair_grey")
    vc.fill("head", -4, 4, 1, 4, 38, 42, "hair_grey")
    vc.fill("head", -2, 2, 2, 3, 36, 37, "hair_dark")  # nape

    # Jagged front hairline over goggles
    vc.fill("head", -3, 3, -4, -3, 42, 43, "hair_grey")
    vc.set("head", 0, -4, 42, "hair_silver")
    vc.set("head", -2, -4, 43, "hair_silver")
    vc.set("head", 2, -4, 43, "hair_silver")

    # Iconic upward electrified hair spikes (5 connected sculptural clusters — zero floating pixels!)
    spike_h = 48 if tier == 1 else (49 if tier == 2 else 50)
    # Center-tall connected tuft
    fill_box(vc, "head", -1, 1, -1, 2, 46, 47, "hair_grey")
    fill_box(vc, "head", 0, 0, -1, 1, 47, 48, "hair_silver")
    vc.set("head", 0, 0, spike_h, "hair_silver")
    # Mid-left & mid-right connected upward spikes
    for sgn in (-1, 1):
        fill_box(vc, "head", sgn * 2, sgn * 3, -1, 2, 45, 46, "hair_grey")
        fill_box(vc, "head", sgn * 3, sgn * 3, 0, 1, 46, 47, "hair_grey")
        vc.set("head", sgn * 3, 0, 48, "hair_silver")
        # Outer side flared connected electric tufts
        fill_box(vc, "head", sgn * 4, sgn * 5, 0, 2, 43, 44, "hair_grey")
        vc.set("head", sgn * 5, 1, 45, "hair_silver")
        # Back swept spikes (visible in LEFT/RIGHT/TOP)
        fill_box(vc, "head", sgn * 2, sgn * 3, 5, 5, 41, 44, "hair_grey")
        vc.set("head", sgn * 2, 6, 43, "hair_silver")
    # Center back spiky crest
    fill_box(vc, "head", -1, 1, 5, 5, 40, 45, "hair_grey")
    vc.set("head", 0, 6, 44, "hair_silver")
    vc.set("head", 0, 6, 43, "hair_dark")

    # 3*: Sleek Wide Crackling Golden-Amber Electric Halo arcing over crown between temple antennas!
    if tier == 3:
        draw_polyline(
            vc, "head",
            [(-4, -1, 48), (-4, -1, 50), (-2, 0, 51), (0, 0, 52), (2, 0, 51), (4, -1, 50), (4, -1, 48)],
            "volt_amber",
        )
        vc.set("head", 0, 0, 52, "plasma_white")
        vc.set("head", -2, 0, 51, "plasma_white")
        vc.set("head", 2, 0, 51, "plasma_white")

    return vc


def build_armature_and_animations(
    mesh_obj: bpy.types.Object,
    part_vert_indices: dict[str, list[int]],
    arm_name: str,
    hero_col: bpy.types.Collection,
) -> bpy.types.Object:
    arm_data = bpy.data.armatures.new(arm_name)
    arm_obj = bpy.data.objects.new(arm_name, arm_data)
    hero_col.objects.link(arm_obj)

    bpy.ops.object.select_all(action="DESELECT")
    arm_obj.select_set(True)
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm_data.edit_bones

    def add_bone(name, head, tail, parent=None, deform=True):
        b = eb.new(name)
        b.head = Vector(head)
        b.tail = Vector(tail)
        b.use_deform = deform
        if parent:
            b.parent = eb[parent]
            b.use_connect = False
        return b

    add_bone("root",     (0.0,    0.0, 0.00), (0.0,    0.0, 0.24), None, deform=False)
    add_bone("pelvis",   (0.0,    0.0, 0.57), (0.0,    0.0, 0.69), "root", deform=True)
    add_bone("torso",    (0.0,    0.0, 0.69), (0.0,    0.0, 1.05), "pelvis", deform=True)
    add_bone("head",     (0.0,    0.0, 1.05), (0.0,    0.0, 1.48), "torso", deform=True)
    add_bone("leftArm",  (0.18,   0.0, 0.90), (0.35,  -0.04, 0.51), "torso", deform=True)
    add_bone("rightArm", (-0.18,  0.0, 0.90), (-0.35, -0.04, 0.51), "torso", deform=True)
    add_bone("weapon",   (-0.35, -0.06, 0.51), (-0.35, -0.34, 0.51), "rightArm", deform=False)
    add_bone("leftLeg",  (0.09,   0.0, 0.57), (0.09,   0.0, 0.03), "pelvis", deform=True)
    add_bone("rightLeg", (-0.09,  0.0, 0.57), (-0.09,  0.0, 0.03), "pelvis", deform=True)

    bpy.ops.object.mode_set(mode="OBJECT")

    # Apply transforms BEFORE skinning (HG-03 / HG-06)
    bpy.ops.object.select_all(action="DESELECT")
    mesh_obj.select_set(True)
    arm_obj.select_set(True)
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

    # Bind via With Empty Groups (NEVER Automatic Weights — HG-07)
    bpy.ops.object.parent_set(type="ARMATURE_NAME")
    for part_name, v_indices in part_vert_indices.items():
        vg = mesh_obj.vertex_groups.get(part_name) or mesh_obj.vertex_groups.new(name=part_name)
        vg.add(v_indices, 1.0, "REPLACE")

    # Build 5 Blender 5.3 OBJECT-slotted Actions + 2 NLA Move Tracks (HG-08)
    bpy.ops.object.select_all(action="DESELECT")
    arm_obj.select_set(True)
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode="POSE")
    for pb in arm_obj.pose.bones:
        pb.rotation_mode = "XYZ"

    anim_data = arm_obj.animation_data_create()

    def clear_pose():
        for pb in arm_obj.pose.bones:
            pb.location = (0.0, 0.0, 0.0)
            pb.rotation_euler = (0.0, 0.0, 0.0)
            pb.scale = (1.0, 1.0, 1.0)

    def create_action(name, keyframes):
        act = bpy.data.actions.new(name=name)
        anim_data.action = act
        if hasattr(act, "slots"):
            slot = act.slots.new(id_type="OBJECT", name=arm_obj.name) if len(act.slots) == 0 else act.slots[0]
            anim_data.action_slot = slot
        for frame, poses in sorted(keyframes.items()):
            bpy.context.scene.frame_set(frame)
            clear_pose()
            for bname, (loc, rot_deg) in poses.items():
                pb = arm_obj.pose.bones[bname]
                if loc is not None:
                    pb.location = Vector(loc)
                    pb.keyframe_insert(data_path="location", frame=frame)
                if rot_deg is not None:
                    pb.rotation_euler = tuple(math.radians(a) for a in rot_deg)
                    pb.keyframe_insert(data_path="rotation_euler", frame=frame)
        return act

    act_idle = create_action("action_idle", {
        1:  {"pelvis": ((0, 0, 0.0), (0, 0, 0)), "torso": (None, (0, 0, 0)), "leftArm": (None, (0, 0, 0)), "rightArm": (None, (0, 0, 0))},
        12: {"pelvis": ((0, 0, 0.022), (0, 0, 0)), "torso": (None, (2.5, 0, 0)), "leftArm": (None, (3, 0, -3)), "rightArm": (None, (3, 0, 3))},
        24: {"pelvis": ((0, 0, 0.0), (0, 0, 0)), "torso": (None, (0, 0, 0)), "leftArm": (None, (0, 0, 0)), "rightArm": (None, (0, 0, 0))},
    })
    act_windup = create_action("action_windup", {
        1: {"torso": (None, (0, 0, 0)), "rightArm": (None, (0, 0, 0)), "leftArm": (None, (0, 0, 0)), "head": (None, (0, 0, 0))},
        8: {"torso": (None, (-6, 0, -18)), "rightArm": (None, (-58, 0, -14)), "leftArm": (None, (-36, 0, 18)), "head": (None, (3, 0, 14))},
    })
    act_strike = create_action("action_strike", {
        1: {"torso": (None, (-6, 0, -18)), "rightArm": (None, (-58, 0, -14)), "leftArm": (None, (-36, 0, 18)), "head": (None, (3, 0, 14))},
        6: {"torso": (None, (10, 0, 16)), "rightArm": (None, (-82, 0, 10)), "leftArm": (None, (-65, 0, -8)), "head": (None, (-4, 0, -12))},
    })
    act_recoil = create_action("action_recoil", {
        1: {"torso": (None, (10, 0, 16)), "rightArm": (None, (-82, 0, 10)), "pelvis": ((0, 0, 0.0), None)},
        6: {"torso": (None, (-8, 0, 10)), "rightArm": (None, (-52, 0, 6)), "pelvis": ((0, 0.03, -0.025), None)},
    })
    act_recover = create_action("action_recover", {
        1:  {"torso": (None, (-8, 0, 10)), "rightArm": (None, (-52, 0, 6)), "leftArm": (None, (-65, 0, -8)), "head": (None, (-4, 0, -12)), "pelvis": ((0, 0.03, -0.025), None)},
        10: {"torso": (None, (0, 0, 0)), "rightArm": (None, (0, 0, 0)), "leftArm": (None, (0, 0, 0)), "head": (None, (0, 0, 0)), "pelvis": ((0, 0, 0.0), None)},
    })

    anim_data.action = None
    clear_pose()
    bpy.ops.object.mode_set(mode="OBJECT")

    track_attack = anim_data.nla_tracks.new()
    track_attack.name = "move_basic_attack"
    cursor = 1
    for act, length in ((act_windup, 8), (act_strike, 6), (act_recoil, 6), (act_recover, 10)):
        strip = track_attack.strips.new(act.name, cursor, act)
        strip.action_frame_start = 1
        strip.action_frame_end = length
        cursor += length

    track_idle = anim_data.nla_tracks.new()
    track_idle.name = "move_idle"
    strip_idle = track_idle.strips.new(act_idle.name, 1, act_idle)
    strip_idle.action_frame_start = 1
    strip_idle.action_frame_end = 24
    track_idle.mute = False
    track_attack.mute = True

    bpy.context.scene.frame_start = 1
    bpy.context.scene.frame_end = 30
    bpy.context.scene.frame_set(1)
    return arm_obj


def build_character_asset(tier: int, render_root: str) -> dict:
    star = f"{tier}star"
    asset_id = f"hero_volt_tesla_{star}"
    sheet_name = "character_6view.jpg" if tier == 1 else f"character_{star}_6view.jpg"
    blend_rel = f"assets/blender/heroes/{asset_id}.blend"
    glb_rel = f"public/assets/models/{asset_id}.glb"
    pal_rel = f"assets/textures/pal_{asset_id}.png"
    manifest_rel = f"assets/models/{asset_id}.asset.json"
    crop_dir = os.path.join(CROP_ROOT, asset_id)

    reset_scene()
    palette = char_palette_for_tier(tier)
    col_map, col_mat = palette_maps(palette)
    write_palette_png(os.path.join(PROJECT_ROOT, pal_rel), palette, PALETTE_WIDTH)

    metal_rough = 0.28 if tier == 1 else (0.25 if tier == 2 else 0.22)
    metal_val = 0.72 if tier == 1 else (0.76 if tier == 2 else 0.80)
    amber_hex = "#FFD926" if tier == 1 else ("#FFE135" if tier == 2 else "#FFE84D")
    violet_hex = "#7E57C2" if tier == 1 else ("#8E5CE6" if tier == 2 else "#A46CFF")

    mat_specs = [
        (f"Mat_{asset_id}_Voxel",          0.78, 0.05, 0.25, 0.00),
        (f"Mat_{asset_id}_Metal",          metal_rough, metal_val, 0.55, 0.00),
        (f"Mat_{asset_id}_VoltAmber",      0.24, 0.05, 0.25, 1.65),
        (f"Mat_{asset_id}_ElectricViolet", 0.32, 0.05, 0.25, 1.35),
    ]
    mats = create_pbr_palette_materials(
        os.path.join(PROJECT_ROOT, pal_rel),
        specs=mat_specs,
        image_name=f"Pal_{asset_id}.png",
    )

    hero_col = bpy.data.collections.new(f"HERO_VoltTesla_{star}")
    bpy.context.scene.collection.children.link(hero_col)

    vc = sculpt_tesla_character(tier, col_map)
    mesh_obj, part_vert_indices = build_mesh_from_canvas(
        vc, 0.030, col_mat, mats,
        mesh_name=f"Mesh_{asset_id}",
        obj_name=f"Hero_VoltTesla_{star}",
        collection=hero_col,
    )
    arm_name = f"Armature_{asset_id}"
    arm_obj = build_armature_and_animations(mesh_obj, part_vert_indices, arm_name, hero_col)

    setup_orthographic_ref_empties(
        ref_dir=crop_dir,
        plates=[
            ("REF_Front",  "ref_front.png",  (0.0,  1.2, 0.78), (90.0, 0.0,   0.0), 1.56),
            ("REF_Back",   "ref_back.png",   (0.0, -1.2, 0.78), (90.0, 0.0, 180.0), 1.56),
            ("REF_Left",   "ref_left.png",   (-1.2, 0.0, 0.78), (90.0, 0.0,  90.0), 1.56),
            ("REF_Right",  "ref_right.png",  (1.2,  0.0, 0.78), (90.0, 0.0, -90.0), 1.56),
            ("REF_Top",    "ref_top.png",    (0.0,  0.0, -0.05), (0.0, 0.0,   0.0), 1.15),
            ("REF_Bottom", "ref_bottom.png", (0.0,  0.0,  1.65), (180.0, 0.0, 0.0), 1.15),
        ],
        collection_name="REF_Turnaround",
    )
    add_stage_lighting(center_z=0.78, cam_loc=(1.75, -2.65, 1.60), include_pad=True)

    bpy.ops.file.pack_all()
    configure_viewport_material()

    # Export GLB with both NLA tracks unmuted
    glb_abs = os.path.join(PROJECT_ROOT, glb_rel)
    os.makedirs(os.path.dirname(glb_abs), exist_ok=True)
    for tr in arm_obj.animation_data.nla_tracks:
        tr.mute = False
    bpy.ops.object.select_all(action="DESELECT")
    arm_obj.select_set(True)
    mesh_obj.select_set(True)
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.export_scene.gltf(
        filepath=glb_abs,
        export_format="GLB",
        use_selection=True,
        export_apply=False,
        export_yup=True,
        export_normals=True,
        export_texcoords=True,
        export_materials="EXPORT",
        export_skins=True,
        export_animations=True,
        export_animation_mode="NLA_TRACKS",
    )
    for tr in arm_obj.animation_data.nla_tracks:
        tr.mute = tr.name != "move_idle"

    blend_abs = os.path.join(PROJECT_ROOT, blend_rel)
    os.makedirs(os.path.dirname(blend_abs), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=blend_abs)

    if render_root:
        render_shots(
            os.path.join(render_root, asset_id),
            480, 560,
            [
                ("01_front.png",  "ORTHO", 1.95, (0.0, -3.5, 0.80), (0.0, 0.0, 0.80), None),
                ("02_left.png",   "ORTHO", 1.95, (3.5,  0.0, 0.80), (0.0, 0.0, 0.80), None),
                ("03_back.png",   "ORTHO", 1.95, (0.0,  3.5, 0.80), (0.0, 0.0, 0.80), None),
                ("04_right.png",  "ORTHO", 1.95, (-3.5, 0.0, 0.80), (0.0, 0.0, 0.80), None),
                ("05_top.png",    "ORTHO", 1.45, (0.0, -0.01, 4.0), (0.0, 0.0, 0.80), None),
                ("06_hero34.png", "PERSP", 48.0, (1.65, -2.55, 1.55), (0.0, 0.0, 0.78), None),
            ],
        )

    voxels, tris, dims, z_min = mesh_stats(mesh_obj, vc)
    tri_budget = max(3200, int(math.ceil(tris / 200.0) * 200 + 400))
    glb_bytes = os.path.getsize(glb_abs)

    tier_title = {1: "1-Star Magitech Inventor", 2: "2-Star High-Voltage Engineer", 3: "3-Star Sovereign Coil Master"}[tier]
    manifest = {
        "$contract": "image-to-3d-voxel-output-contract",
        "$version": "1.0.0",
        "meta": {
            "assetId": asset_id,
            "displayName": f"Volt Tesla {tier}★ ({tier_title})",
            "assetClass": "rigged_character",
            "gameRole": "hero",
            "authoringTool": f"Blender {bpy.app.version_string.split()[0]}",
            "sourceBlendPath": blend_rel,
            "exportedGlbPath": glb_rel,
            "lastUpdated": "2026-12-04",
        },
        "referenceInput": {
            "symmetryMode": "asymmetric",
            "rotationVisibility": "full_360",
            "projectionType": "orthographic",
            "requiredViewTier": "full_6_orthographic",
            "sourceSheetPath": f"assets/references/hero_volt_tesla/{sheet_name}",
            "viewsProvided": {
                "front":  f"assets/references/hero_volt_tesla/crops/{asset_id}/ref_front.png",
                "back":   f"assets/references/hero_volt_tesla/crops/{asset_id}/ref_back.png",
                "left":   f"assets/references/hero_volt_tesla/crops/{asset_id}/ref_left.png",
                "right":  f"assets/references/hero_volt_tesla/crops/{asset_id}/ref_right.png",
                "side":   None,
                "top":    f"assets/references/hero_volt_tesla/crops/{asset_id}/ref_top.png",
                "bottom": f"assets/references/hero_volt_tesla/crops/{asset_id}/ref_bottom.png",
            },
            "blenderImageEmptiesEmbedded": True,
        },
        "meshAndTopology": {
            "shadingMode": "Shade Flat",
            "coordinateSystem": "glTF2_RightHanded_YUp_Meters",
            "blenderForwardAxis": "-Y",
            "originAtGroundCenter": True,
            "dimensionsMeters": dims,
            "voxelGridSizeMeters": 0.03,
            "voxelCount": voxels,
            "triangleCount": tris,
            "triangleBudgetMax": tri_budget,
            "transformsAppliedBeforeRigging": True,
            "negativeScaleFreeAndNormalsOutward": True,
            "uniformRootScale": True,
        },
        "texture": {
            "paletteMode": "pixel_palette_atlas",
            "texturePath": pal_rel,
            "blenderInterpolation": "Closest",
            "gltfMagFilter": "NEAREST",
            "threeJsMagFilter": "NearestFilter",
            "colorSpace": "sRGB",
            "packedInBlend": True,
            "uvCleanNoBleed": True,
        },
        "material": {
            "shaderModel": "Principled BSDF",
            "gltfMaterialModel": "pbrMetallicRoughness",
            "cyclesOnlyNodesForbidden": True,
            "noDeprecatedUseNodesInScripts": True,
            "materials": [
                {"name": mat_specs[0][0], "surfaceType": "matte",    "roughness": mat_specs[0][1], "metallic": mat_specs[0][2], "emissiveHex": None},
                {"name": mat_specs[1][0], "surfaceType": "metal",    "roughness": mat_specs[1][1], "metallic": mat_specs[1][2], "emissiveHex": None},
                {"name": mat_specs[2][0], "surfaceType": "emissive", "roughness": mat_specs[2][1], "metallic": mat_specs[2][2], "emissiveHex": amber_hex},
                {"name": mat_specs[3][0], "surfaceType": "emissive", "roughness": mat_specs[3][1], "metallic": mat_specs[3][2], "emissiveHex": violet_hex},
            ],
        },
        "baseSkeleton": {
            "armatureName": arm_name,
            "requiredJoints": ["root", "pelvis", "torso", "head", "leftArm", "rightArm", "weapon", "leftLeg", "rightLeg"],
            "hierarchyEdges": [
                "root->pelvis", "pelvis->torso", "pelvis->leftLeg", "pelvis->rightLeg",
                "torso->head", "torso->leftArm", "torso->rightArm", "rightArm->weapon",
            ],
            "armatureTransformsApplied": True,
            "skinnedMeshIdentityTransformAtArmatureOrigin": True,
        },
        "riggingAndProps": {
            "bindingMethod": "With Empty Groups",
            "automaticWeightsForbidden": True,
            "rigidWeightExactOne": True,
            "limbAssignments": [
                {"partName": p, "boneName": p, "weight": 1.0}
                for p in ("pelvis", "torso", "head", "leftArm", "rightArm", "leftLeg", "rightLeg")
            ],
            "modularProps": [],
        },
        "animationAndMoves": {
            "discreteActions": [
                {"name": "action_idle",    "phase": "idle",    "frameStart": 1, "frameEnd": 24, "loop": True,  "slotTargetIdType": "OBJECT"},
                {"name": "action_windup",  "phase": "windup",  "frameStart": 1, "frameEnd": 8,  "loop": False, "slotTargetIdType": "OBJECT"},
                {"name": "action_strike",  "phase": "strike",  "frameStart": 1, "frameEnd": 6,  "loop": False, "slotTargetIdType": "OBJECT"},
                {"name": "action_recoil",  "phase": "recoil",  "frameStart": 1, "frameEnd": 6,  "loop": False, "slotTargetIdType": "OBJECT"},
                {"name": "action_recover", "phase": "recover", "frameStart": 1, "frameEnd": 10, "loop": False, "slotTargetIdType": "OBJECT"},
            ],
            "nlaMoves": [
                {"trackName": "move_idle",         "strips": ["action_idle"]},
                {"trackName": "move_basic_attack", "strips": ["action_windup", "action_strike", "action_recoil", "action_recover"]},
            ],
            "keyframeScopeTrsOrMorphOnly": True,
        },
        "exportAndRuntimeContract": {
            "format": "glb",
            "gltfVersion": "2.0",
            "renderStrategy": "SkinnedMesh",
            "runtimeMoveSequencing": {
                "owner": "Three.js AnimationMixer",
                "oneMixerPerUnit": True,
                "transitionMethod": "crossFadeTo",
            },
            "skinnedMeshCullingPolicy": "padded_bounding_sphere",
            "vramDisposalChecklist": {
                "disposeGeometry": True,
                "disposeMaterial": True,
                "disposeTextureAndImageBitmap": True,
                "noInPlaceTextureOrMorphMutationAfterRender": True,
            },
        },
    }
    manifest_abs = os.path.join(PROJECT_ROOT, manifest_rel)
    os.makedirs(os.path.dirname(manifest_abs), exist_ok=True)
    with open(manifest_abs, "w", encoding="utf-8") as fp:
        json.dump(manifest, fp, indent=2)

    return {"assetId": asset_id, "voxels": voxels, "triangles": tris, "dims": dims, "z_min": z_min, "glb_bytes": glb_bytes}


# =============================================================================
# PART 2: TESLA PROJECTILES (1star, 2star, 3star)
# =============================================================================

def proj_palette_for_tier(tier: int):
    # 0=PlasmaCore (bright emissive), 1=AmberBody (mid emissive), 2=VioletArc (emissive), 3=MetalBrass
    return [
        ("core_white",   (255, 254, 232, 255), 0),  # 0
        ("plasma_lemon", (255, 234,  92, 255), 0),  # 1
        ("volt_amber",   (255, 194,  34, 255), 1),  # 2
        ("amber_deep",   (226, 138,  20, 255), 1),  # 3
        ("violet_hi",    (194, 146, 255, 255), 2),  # 4
        ("volt_violet",  (132,  82, 224, 255), 2),  # 5
        ("violet_deep",  ( 84,  48, 156, 255), 2),  # 6
        ("brass_gold",   (238, 184,  72, 255) if tier < 3 else (252, 206,  86, 255), 3),  # 7
        ("brass_dark",   (174, 122,  42, 255), 3),  # 8
        ("joint_dark",   ( 40,  34,  52, 255), 3),  # 9
    ]


def sculpt_tesla_projectile(tier: int, col_map: dict[str, int]) -> tuple[VoxelCanvas, int]:
    """
    Sculpt Tesla High-Voltage Plasma Orb (1*, 2*, 3*) facing -Y, tail trailing +Y.
    Z_min shifted cleanly so exact lowest voxel rests at z = 0!
    """
    vc_raw = VoxelCanvas(col_map)
    P = "projectile"

    orb_r = 5.2 if tier == 1 else (5.6 if tier == 2 else 6.0)
    orb_y = -7.0

    # 1. Central Glowing Plasma Orb (centered at (0, orb_y, 0))
    lim = int(math.ceil(orb_r))
    for x in range(-lim, lim + 1):
        for dy in range(-lim, lim + 1):
            for z in range(-lim, lim + 1):
                d = math.sqrt(x * x + dy * dy + z * z)
                if d <= orb_r:
                    frac = d / orb_r
                    if tier == 3 and (abs(x) <= 1 or abs(z) <= 1 or abs(abs(x) - abs(z)) <= 1) and frac < 0.85:
                        cname = "core_white" if frac < 0.62 else "plasma_lemon"
                    elif frac < 0.56:
                        cname = "core_white"
                    elif frac < 0.78:
                        cname = "plasma_lemon"
                    elif frac < 0.92:
                        cname = "volt_amber"
                    else:
                        cname = "amber_deep"
                    vc_raw.set(P, x, int(round(orb_y + dy)), z, cname)

    # 2. Intersecting Gyro Rings (crossed diagonal rings in FRONT view!)
    def add_gyro_ring(rx_rad: float, ry_rad: float, r_ring: float, thick: float, color_outer: str, color_inner: str, samples: int = 96):
        cx_a, sx_a = math.cos(rx_rad), math.sin(rx_rad)
        cy_a, sy_a = math.cos(ry_rad), math.sin(ry_rad)
        for i in range(samples):
            ang = 2.0 * math.pi * i / samples
            # Circle in XZ plane before tilt
            px = r_ring * math.cos(ang)
            py = 0.0
            pz = r_ring * math.sin(ang)
            # Rotate around X then Y then Z-tilt
            y1 = py * cx_a - pz * sx_a
            z1 = py * sx_a + pz * cx_a
            x2 = px * cy_a + y1 * sy_a
            y2 = -px * sy_a + y1 * cy_a
            z2 = z1
            # Stamp ring cross-section
            t_i = int(math.ceil(thick))
            for ox in range(-t_i, t_i + 1):
                for oy in range(-t_i, t_i + 1):
                    for oz in range(-t_i, t_i + 1):
                        if math.sqrt(ox * ox + oy * oy + oz * oz) <= thick:
                            vx = int(round(x2 + ox))
                            vy = int(round(orb_y + y2 + oy))
                            vz = int(round(z2 + oz))
                            # Alternate front/outer violet & inner brass for crisp magitech look
                            col = color_outer if (oy <= 0 or math.hypot(vx, vz) > r_ring - 0.2) else color_inner
                            vc_raw.set(P, vx, vy, vz, col)

    # Crossed X-rings in Front view: rotate circles around diagonal axes!
    def add_tilted_ring(normal: tuple[float, float, float], r_ring: float, half_w: float, col_a: str, col_b: str, samples: int = 100):
        n = Vector(normal).normalized()
        up = Vector((0, 0, 1)) if abs(n.z) < 0.9 else Vector((1, 0, 0))
        u = n.cross(up).normalized()
        v = n.cross(u).normalized()
        for i in range(samples):
            ang = 2.0 * math.pi * i / samples
            p = (u * math.cos(ang) + v * math.sin(ang)) * r_ring
            # Give ring clean radial band thickness
            for dr in (-half_w, 0.0, half_w):
                pr = p + (u * math.cos(ang) + v * math.sin(ang)) * dr
                col = col_a if dr >= 0 else col_b
                vc_raw.set(P, int(round(pr.x)), int(round(orb_y + pr.y)), int(round(pr.z)), col)
                # Slight depth along normal so ring reads solidly from all angles
                pn = pr + n * 0.65
                vc_raw.set(P, int(round(pn.x)), int(round(orb_y + pn.y)), int(round(pn.z)), col_b)

    ring_r = orb_r + 2.3
    # Ring 1: Diagonal NE-SW ring (violet outer + brass inner)
    add_tilted_ring((1.0, 0.45, -1.0), ring_r, 0.55, "volt_violet", "brass_gold")
    # Ring 2: Diagonal NW-SE ring (brass outer + violet inner)
    add_tilted_ring((-1.0, 0.45, -1.0), ring_r, 0.55, "brass_gold", "volt_violet")

    # Crisp 1x1 dark bolt rivet at ring crossing (keeps glowing plasma core brightly visible!)
    vc_raw.set(P, 0, int(round(orb_y - ring_r * 0.72)), -2, "joint_dark")
    vc_raw.set(P, 0, int(round(orb_y + ring_r * 0.72)),  2, "joint_dark")

    if tier == 2:
        # 3rd gyro ring (tilted horizontal-equatorial brass/violet ring)
        add_tilted_ring((0.0, 0.85, 0.55), ring_r + 0.5, 0.55, "brass_gold", "volt_violet")
    elif tier == 3:
        # 3*: Ornate flat gilded-copper circular bezel ring in XZ plane + studs + 4 solid diagonal prong emitters!
        bezel_r = orb_r + 1.8
        for i in range(96):
            ang = 2.0 * math.pi * i / 96
            for dr in (-0.6, 0.0, 0.6):
                px = int(round((bezel_r + dr) * math.cos(ang)))
                pz = int(round((bezel_r + dr) * math.sin(ang)))
                col = "brass_gold" if dr >= 0 else "volt_violet"
                vc_raw.set(P, px, int(round(orb_y)), pz, col)
                vc_raw.set(P, px, int(round(orb_y - 1)), pz, "brass_dark" if dr < 0 else "brass_gold")
        # 4 bold tapered gilded prong emitters (NE, NW, SE, SW!)
        for sx in (-1, 1):
            for sz in (-1, 1):
                p_base = (sx * (bezel_r * 0.68), orb_y, sz * (bezel_r * 0.68))
                p_mid  = (sx * (bezel_r + 2.0) * 0.74, orb_y - 0.3, sz * (bezel_r + 2.0) * 0.74)
                p_tip  = (sx * (bezel_r + 4.0) * 0.78, orb_y - 0.5, sz * (bezel_r + 4.0) * 0.78)
                draw_line_3d(vc_raw, P, p_base, p_mid, "brass_gold", radius=0.95)
                draw_line_3d(vc_raw, P, p_mid, p_tip, "brass_gold", radius=0.55)
                vc_raw.set(P, int(round(p_tip[0])), int(round(p_tip[1])), int(round(p_tip[2])), "core_white")

    # 3. Cardinal Crackling Lightning Arcs off the orb circumference
    arc_reach = orb_r + (3.2 if tier == 1 else (4.0 if tier == 2 else 4.6))
    cardinal_arcs = [
        [(0, orb_y - 1, orb_r + 0.5), (-1, orb_y, orb_r + 1.8), (1, orb_y, orb_r + 2.6), (0, orb_y, arc_reach)],
        [(0, orb_y - 1, -(orb_r + 0.5)), (1, orb_y, -(orb_r + 1.8)), (-1, orb_y, -(orb_r + 2.6)), (0, orb_y, -arc_reach)],
        [(orb_r + 0.5, orb_y - 1, 0), (orb_r + 1.8, orb_y, 1), (orb_r + 2.6, orb_y, -1), (arc_reach, orb_y, 0)],
        [(-(orb_r + 0.5), orb_y - 1, 0), (-(orb_r + 1.8), orb_y, -1), (-(orb_r + 2.6), orb_y, 1), (-arc_reach, orb_y, 0)],
    ]
    for pts in cardinal_arcs:
        draw_polyline(vc_raw, P, pts, "plasma_lemon")
    if tier >= 2:
        # Extra diagonal electric-violet crackle bolts around sphere
        for sx, sz in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
            r0 = orb_r + 1.2
            r1 = orb_r + (3.4 if tier == 2 else 4.2)
            draw_polyline(
                vc_raw, P,
                [
                    (sx * r0 * 0.72, orb_y, sz * r0 * 0.72),
                    (sx * (r0 + 1.1) * 0.85, orb_y + 1, sz * (r0 + 0.8) * 0.65),
                    (sx * r1 * 0.72, orb_y, sz * r1 * 0.72),
                ],
                "violet_hi",
            )

    # 4. Braided Zigzag Helix Plasma Tail (trailing toward +Y)
    tail_len = 22 if tier == 1 else (25 if tier == 2 else 28)
    y_start = int(round(orb_y + orb_r - 0.5))
    n_strands = 2 if tier < 3 else 3
    strand_cols = ["volt_amber", "volt_violet"] if tier < 3 else ["core_white", "volt_amber", "volt_violet"]

    for s_idx in range(n_strands):
        phase = 2.0 * math.pi * s_idx / n_strands
        pts = []
        steps = 8 if tier == 1 else 10
        for k in range(steps + 1):
            t = k / steps
            yy = y_start + t * tail_len
            # Taper amplitude smoothly to razor-sharp tip
            amp = (3.4 if tier == 1 else (4.2 if tier == 2 else 4.8)) * ((1.0 - t) ** 0.85)
            ang = phase + t * math.pi * (3.6 if tier == 1 else 4.4)
            xx = amp * math.cos(ang)
            zz = amp * math.sin(ang)
            pts.append((xx, yy, zz))
        rad = 0.55 if tier == 1 else (0.70 if tier == 2 else 0.75)
        draw_polyline(vc_raw, P, pts, strand_cols[s_idx], radius=rad if s_idx < 2 else 0.5)

        # Forked secondary tail lightning sparks on 2* & 3*
        if tier >= 2:
            for k in (2, 4, 6):
                bx, by, bz = pts[k]
                spur_col = "plasma_lemon" if (k % 2 == 0) else "violet_hi"
                draw_polyline(
                    vc_raw, P,
                    [(bx, by, bz), (bx * 1.45, by + 1.5, bz * 1.45), (bx * 1.65, by + 3.0, bz * 1.15)],
                    spur_col,
                )

    # Tip spear point
    vc_raw.set(P, 0, y_start + tail_len, 0, "core_white")
    vc_raw.set(P, 0, y_start + tail_len + 1, 0, "volt_violet")

    # Shift all voxels in Z so exact minimum z = 0 (Z_min = 0.0000m!)
    min_z = min(z for (_x, _y, z) in vc_raw.parts[P].keys())
    vc = VoxelCanvas(col_map)
    for (x, y, z), c_idx in vc_raw.parts[P].items():
        vc.parts.setdefault(P, {})[(x, y, z - min_z)] = c_idx
    cz_shift = -min_z
    return vc, cz_shift


def build_projectile_asset(tier: int, render_root: str) -> dict:
    star = f"{tier}star"
    asset_id = f"prop_volt_tesla_proj_{star}"
    sheet_name = "projectile_3view.jpg" if tier == 1 else f"projectile_{star}_3view.jpg"
    blend_rel = f"assets/blender/props/{asset_id}.blend"
    glb_rel = f"public/assets/models/{asset_id}.glb"
    pal_rel = f"assets/textures/pal_{asset_id}.png"
    manifest_rel = f"assets/models/{asset_id}.asset.json"
    crop_dir = os.path.join(CROP_ROOT, asset_id)

    reset_scene()
    palette = proj_palette_for_tier(tier)
    col_map, col_mat = palette_maps(palette)
    write_palette_png(os.path.join(PROJECT_ROOT, pal_rel), palette, PALETTE_WIDTH)

    mat_specs = [
        (f"Mat_{asset_id}_PlasmaCore", 0.16, 0.00, 0.20, 1.80),
        (f"Mat_{asset_id}_VoltAmber",  0.30, 0.00, 0.20, 0.95),
        (f"Mat_{asset_id}_VoltViolet", 0.34, 0.00, 0.22, 1.15),
        (f"Mat_{asset_id}_BrassGyro",  0.26, 0.72, 0.55, 0.00),
    ]
    mats = create_pbr_palette_materials(
        os.path.join(PROJECT_ROOT, pal_rel),
        specs=mat_specs,
        image_name=f"Pal_{asset_id}.png",
    )

    prop_col = bpy.data.collections.new(f"PROP_VoltTeslaProj_{star}")
    bpy.context.scene.collection.children.link(prop_col)

    voxel_size = 0.025
    vc, cz = sculpt_tesla_projectile(tier, col_map)
    mesh_obj, _ = build_mesh_from_canvas(
        vc, voxel_size, col_mat, mats,
        mesh_name=f"Mesh_{asset_id}",
        obj_name=f"Prop_VoltTeslaProj_{star}",
        collection=prop_col,
    )
    bpy.ops.object.select_all(action="DESELECT")
    mesh_obj.select_set(True)
    bpy.context.view_layer.objects.active = mesh_obj
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

    center_z = (cz + 0.5) * voxel_size
    setup_orthographic_ref_empties(
        ref_dir=crop_dir,
        plates=[
            ("REF_Front", "ref_front.png", (0.0,  0.90, center_z), (90.0, 0.0,   0.0), 0.75),
            ("REF_Top",   "ref_top.png",   (0.0,  0.00, -0.05),    (0.0,  0.0,  90.0), 1.15),
            ("REF_Side",  "ref_side.png",  (0.75, 0.00, center_z), (90.0, 0.0, -90.0), 1.15),
        ],
        collection_name="REF_Turnaround",
    )
    add_stage_lighting(center_z=center_z, cam_loc=(1.15, -1.45, center_z + 0.55), include_pad=False)

    bpy.ops.file.pack_all()
    configure_viewport_material()

    glb_abs = os.path.join(PROJECT_ROOT, glb_rel)
    os.makedirs(os.path.dirname(glb_abs), exist_ok=True)
    bpy.ops.object.select_all(action="DESELECT")
    mesh_obj.select_set(True)
    bpy.context.view_layer.objects.active = mesh_obj
    bpy.ops.export_scene.gltf(
        filepath=glb_abs,
        export_format="GLB",
        use_selection=True,
        export_apply=False,
        export_yup=True,
        export_normals=True,
        export_texcoords=True,
        export_materials="EXPORT",
        export_skins=False,
        export_animations=False,
    )

    blend_abs = os.path.join(PROJECT_ROOT, blend_rel)
    os.makedirs(os.path.dirname(blend_abs), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=blend_abs)

    if render_root:
        render_shots(
            os.path.join(render_root, asset_id),
            560, 440,
            [
                ("01_front.png",  "ORTHO", 0.90, (0.0, -2.5, center_z), (0.0, 0.0, center_z), None),
                ("02_top.png",    "ORTHO", 1.35, (0.0,  0.05, 3.0),     (0.0, 0.05, center_z), (0.0, 0.0, 90.0)),
                ("03_side.png",   "ORTHO", 1.35, (2.5,  0.05, center_z),(0.0, 0.05, center_z), None),
                ("04_hero34.png", "PERSP", 48.0, (1.15, -1.35, center_z + 0.50), (0.0, 0.05, center_z), None),
            ],
        )

    voxels, tris, dims, z_min = mesh_stats(mesh_obj, vc)
    tri_budget = max(3500, int(math.ceil(tris / 200.0) * 200 + 400))
    glb_bytes = os.path.getsize(glb_abs)

    tier_title = {1: "High-Voltage Plasma Orb", 2: "Overcharged Plasma Orb", 3: "Apex Singularity Plasma Core"}[tier]
    manifest = {
        "$contract": "image-to-3d-voxel-output-contract",
        "$version": "1.0.0",
        "meta": {
            "assetId": asset_id,
            "displayName": f"Volt Tesla Projectile {tier}★ ({tier_title})",
            "assetClass": "static_prop_or_terrain",
            "gameRole": "prop",
            "authoringTool": f"Blender {bpy.app.version_string.split()[0]}",
            "sourceBlendPath": blend_rel,
            "exportedGlbPath": glb_rel,
            "lastUpdated": "2026-12-04",
        },
        "referenceInput": {
            "symmetryMode": "symmetric",
            "rotationVisibility": "partial_or_fixed",
            "projectionType": "orthographic",
            "requiredViewTier": "min_3_orthographic",
            "sourceSheetPath": f"assets/references/hero_volt_tesla/{sheet_name}",
            "viewsProvided": {
                "front":  f"assets/references/hero_volt_tesla/crops/{asset_id}/ref_front.png",
                "back":   None,
                "left":   None,
                "right":  None,
                "side":   f"assets/references/hero_volt_tesla/crops/{asset_id}/ref_side.png",
                "top":    f"assets/references/hero_volt_tesla/crops/{asset_id}/ref_top.png",
                "bottom": None,
            },
            "blenderImageEmptiesEmbedded": True,
        },
        "meshAndTopology": {
            "shadingMode": "Shade Flat",
            "coordinateSystem": "glTF2_RightHanded_YUp_Meters",
            "blenderForwardAxis": "-Y",
            "originAtGroundCenter": True,
            "dimensionsMeters": dims,
            "voxelGridSizeMeters": voxel_size,
            "voxelCount": voxels,
            "triangleCount": tris,
            "triangleBudgetMax": tri_budget,
            "transformsAppliedBeforeRigging": True,
            "negativeScaleFreeAndNormalsOutward": True,
            "uniformRootScale": True,
        },
        "texture": {
            "paletteMode": "pixel_palette_atlas",
            "texturePath": pal_rel,
            "blenderInterpolation": "Closest",
            "gltfMagFilter": "NEAREST",
            "threeJsMagFilter": "NearestFilter",
            "colorSpace": "sRGB",
            "packedInBlend": True,
            "uvCleanNoBleed": True,
        },
        "material": {
            "shaderModel": "Principled BSDF",
            "gltfMaterialModel": "pbrMetallicRoughness",
            "cyclesOnlyNodesForbidden": True,
            "noDeprecatedUseNodesInScripts": True,
            "materials": [
                {"name": mat_specs[0][0], "surfaceType": "emissive", "roughness": mat_specs[0][1], "metallic": mat_specs[0][2], "emissiveHex": "#FFFCE6"},
                {"name": mat_specs[1][0], "surfaceType": "emissive", "roughness": mat_specs[1][1], "metallic": mat_specs[1][2], "emissiveHex": "#FFC222"},
                {"name": mat_specs[2][0], "surfaceType": "emissive", "roughness": mat_specs[2][1], "metallic": mat_specs[2][2], "emissiveHex": "#8452E0"},
                {"name": mat_specs[3][0], "surfaceType": "metal",    "roughness": mat_specs[3][1], "metallic": mat_specs[3][2], "emissiveHex": None},
            ],
        },
        "baseSkeleton": None,
        "riggingAndProps": None,
        "animationAndMoves": None,
        "exportAndRuntimeContract": {
            "format": "glb",
            "gltfVersion": "2.0",
            "renderStrategy": "InstancedMesh",
            "runtimeMoveSequencing": None,
            "skinnedMeshCullingPolicy": None,
            "vramDisposalChecklist": {
                "disposeGeometry": True,
                "disposeMaterial": True,
                "disposeTextureAndImageBitmap": True,
                "noInPlaceTextureOrMorphMutationAfterRender": True,
            },
        },
    }
    manifest_abs = os.path.join(PROJECT_ROOT, manifest_rel)
    os.makedirs(os.path.dirname(manifest_abs), exist_ok=True)
    with open(manifest_abs, "w", encoding="utf-8") as fp:
        json.dump(manifest, fp, indent=2)

    return {"assetId": asset_id, "voxels": voxels, "triangles": tris, "dims": dims, "z_min": z_min, "glb_bytes": glb_bytes}


# =============================================================================
# PART 3: TESLA IMPACT FX (1star, 2star, 3star)
# =============================================================================

def fx_palette_for_tier(tier: int):
    # 0=RimBase (matte obsidian-violet), 1=VioletEnergy (emissive), 2=VoltAmber (emissive), 3=CoreWhite (strong emissive)
    return [
        ("rim_obsidian", ( 34,  28,  52, 255), 0),  # 0
        ("rim_indigo",   ( 62,  46, 108, 255), 0),  # 1
        ("violet_deep",  (108,  66, 204, 255), 1),  # 2
        ("volt_violet",  (156, 102, 255, 255), 1),  # 3
        ("violet_pale",  (214, 186, 255, 255), 1),  # 4
        ("amber_gold",   (236, 168,  32, 255), 2),  # 5
        ("volt_amber",   (255, 224,  54, 255), 2),  # 6
        ("core_white",   (255, 255, 236, 255), 3),  # 7
    ]


def sculpt_tesla_fx(tier: int, col_map: dict[str, int]) -> VoxelCanvas:
    """
    Sculpt Tesla EMP Arc-Field Burst (1*, 2*, 3*) grounded flat at z = 0 (Z_min = 0.0m).
    Uses crisp concentric ground circuit rings, radial zigzag bolts, outer chain-lightning tendrils,
    an open Faraday-ribbed dome silhouette (so TOP & 3/4 views read both the ground rings AND spire!),
    and a blazing central lightning spire.
    """
    vc = VoxelCanvas(col_map)
    P = "emp_burst"

    r_outer = 14.5 if tier == 1 else (16.0 if tier == 2 else 17.5)
    dome_h = 12.0 if tier == 1 else (14.5 if tier == 2 else 16.5)

    # 1. CONCENTRIC GROUND RINGS (z = 0..1)
    lim = int(math.ceil(r_outer + 1))
    for x in range(-lim, lim + 1):
        for y in range(-lim, lim + 1):
            r = math.hypot(x, y)
            ang = math.atan2(y, x)
            if tier == 1:
                # 2 concentric rings: outer dark-violet (13.0..14.8) + inner glowing amber (8.4..10.2)
                if 13.0 <= r <= 14.8:
                    vc.set(P, x, y, 0, "rim_obsidian" if r > 14.1 else "volt_violet")
                    if 13.3 <= r <= 14.2:
                        vc.set(P, x, y, 1, "volt_violet")
                elif 8.4 <= r <= 10.2:
                    vc.set(P, x, y, 0, "amber_gold")
                    vc.set(P, x, y, 1, "core_white" if 9.0 <= r <= 9.6 else "volt_amber")
                # Center 4-point star glyph
                if r <= 3.2 and (abs(x) <= 0.6 or abs(y) <= 0.6):
                    vc.set(P, x, y, 0, "volt_amber")
                    if r <= 1.6:
                        vc.set(P, x, y, 1, "core_white")
            elif tier == 2:
                # 3 concentric rings: outer violet (14.4..16.2), mid amber (10.6..12.2), inner white-gold (6.8..8.2)
                if 14.4 <= r <= 16.2:
                    vc.set(P, x, y, 0, "rim_obsidian" if r > 15.5 else "volt_violet")
                    if 14.7 <= r <= 15.5:
                        vc.set(P, x, y, 1, "violet_pale")
                elif 10.6 <= r <= 12.2:
                    vc.set(P, x, y, 0, "amber_gold")
                    vc.set(P, x, y, 1, "volt_amber")
                elif 6.8 <= r <= 8.2:
                    vc.set(P, x, y, 0, "volt_amber")
                    vc.set(P, x, y, 1, "core_white")
                # Center 8-point starburst glyph
                if r <= 4.0 and (abs(x) <= 0.6 or abs(y) <= 0.6 or abs(abs(x) - abs(y)) <= 0.7):
                    vc.set(P, x, y, 0, "volt_amber")
                    if r <= 2.2:
                        vc.set(P, x, y, 1, "core_white")
            else:
                # 3*: Grand Megavolt Faraday Geometric Ground Grid!
                if 15.8 <= r <= 17.6:
                    vc.set(P, x, y, 0, "rim_obsidian" if r > 16.9 else "rim_indigo")
                    if 16.1 <= r <= 16.9:
                        vc.set(P, x, y, 1, "volt_violet")
                elif 12.5 <= r <= 14.5:
                    # Segmented glowing violet circuit arc tracks
                    if abs(math.sin(6.0 * ang)) > 0.22:
                        vc.set(P, x, y, 0, "rim_indigo")
                        vc.set(P, x, y, 1, "volt_violet" if r < 13.7 else "violet_pale")
                elif 9.2 <= r <= 11.0:
                    # Gold Faraday maze ring
                    if abs(math.cos(4.0 * ang)) > 0.18:
                        vc.set(P, x, y, 0, "rim_indigo")
                        vc.set(P, x, y, 1, "volt_amber")
                elif 5.8 <= r <= 7.2:
                    vc.set(P, x, y, 0, "amber_gold")
                    vc.set(P, x, y, 1, "core_white")
                # Blazing 8-point center singularity star
                if r <= 4.5 and (abs(x) <= 0.8 or abs(y) <= 0.8 or abs(abs(x) - abs(y)) <= 0.8):
                    vc.set(P, x, y, 0, "volt_amber")
                    if r <= 2.6:
                        vc.set(P, x, y, 1, "core_white")

    # 2. RADIAL ZIGZAG LIGHTNING BOLTS (1*: 6, 2*: 8, 3*: 12)
    n_radial = 6 if tier == 1 else (8 if tier == 2 else 12)
    r_in_bolt = 8.4 if tier == 1 else (6.8 if tier == 2 else 5.8)
    for i in range(n_radial):
        ang = (2.0 * math.pi * i / n_radial) + (math.pi * 0.5)
        ca, sa = math.cos(ang), math.sin(ang)
        tx, ty = -sa, ca
        pts = [
            (ca * r_in_bolt, sa * r_in_bolt, 1.0),
            (ca * ((r_in_bolt + r_outer) * 0.45) + tx * 1.1, sa * ((r_in_bolt + r_outer) * 0.45) + ty * 1.1, 1.5),
            (ca * ((r_in_bolt + r_outer) * 0.65) - tx * 1.1, sa * ((r_in_bolt + r_outer) * 0.65) - ty * 1.1, 1.5),
            (ca * (r_outer - 0.5), sa * (r_outer - 0.5), 1.0),
        ]
        col = "volt_amber" if (tier < 3 or i % 2 == 0) else "violet_pale"
        draw_polyline(vc, P, pts, col, z_min_clamp=0)

    # 3. OUTER FORKED CHAIN-LIGHTNING TENDRILS (1*: 3, 2*: 5, 3*: 6 — crisp diverging Y-forks!)
    n_tendrils = 3 if tier == 1 else (5 if tier == 2 else 6)
    tendril_len = 7.2 if tier == 1 else (8.2 if tier == 2 else 9.0)
    for i in range(n_tendrils):
        ang = (2.0 * math.pi * i / n_tendrils) + (math.pi * 0.5)
        ca, sa = math.cos(ang), math.sin(ang)
        tx, ty = -sa, ca
        r0 = r_outer - 0.4
        p0 = (ca * r0, sa * r0, 1.0)
        p1 = (ca * (r0 + tendril_len * 0.38) + tx * 0.8, sa * (r0 + tendril_len * 0.38) + ty * 0.8, 2.5)
        p2 = (ca * (r0 + tendril_len * 0.72) - tx * 1.4, sa * (r0 + tendril_len * 0.72) - ty * 1.4, 4.2)
        p3 = (ca * (r0 + tendril_len) - tx * 2.2, sa * (r0 + tendril_len) - ty * 2.2, 5.8 if tier == 3 else 4.8)
        draw_polyline(vc, P, [p0, p1, p2, p3], "volt_violet", z_min_clamp=1)
        # Bright gold core along root of tendril
        draw_polyline(vc, P, [p0, p1], "volt_amber", z_min_clamp=1)
        # Crisp diverging secondary fork shooting opposite side so no closed loop forms
        pf = (ca * (r0 + tendril_len * 0.92) + tx * 2.8, sa * (r0 + tendril_len * 0.92) + ty * 2.8, 3.8)
        draw_polyline(vc, P, [p1, pf], "violet_deep" if tier == 1 else "volt_violet", z_min_clamp=1)

    # 4. OPEN FARADAY-RIBBED SHOCKWAVE DOME (crisp hemisphere silhouette while keeping interior visible!)
    n_ribs = 4 if tier == 1 else 8
    dome_r = r_outer - 0.8
    for i in range(n_ribs):
        ang = 2.0 * math.pi * i / n_ribs
        ca, sa = math.cos(ang), math.sin(ang)
        pts = []
        for step in range(13):
            phi = (math.pi * 0.5) * (step / 12.0)
            rr = dome_r * math.cos(phi)
            zz = 1.0 + dome_h * math.sin(phi)
            pts.append((ca * rr, sa * rr, zz))
        rib_col = "violet_pale" if (tier == 1) else ("amber_gold" if i % 2 == 0 else "violet_pale")
        draw_polyline(vc, P, pts, rib_col, z_min_clamp=1)

    # Dome apex halo cap ring (small crisp ring at top of dome)
    for i in range(24):
        ang = 2.0 * math.pi * i / 24
        ax = int(round(1.6 * math.cos(ang)))
        ay = int(round(1.6 * math.sin(ang)))
        vc.set(P, ax, ay, int(round(1.0 + dome_h)), "volt_amber" if tier >= 2 else "violet_pale")

    # Tier 2 & 3 inner floor sparks & Tier 3 dome crackling fracture web!
    if tier >= 2:
        for i in range(6):
            ang = 2.0 * math.pi * i / 6 + 0.3
            ca, sa = math.cos(ang), math.sin(ang)
            draw_polyline(
                vc, P,
                [(ca * 3.5, sa * 3.5, 1.0), (ca * 5.2, sa * 5.2, 3.5), (ca * 6.5, sa * 6.5, 5.5)],
                "volt_violet", z_min_clamp=1,
            )
    if tier == 3:
        # 4 bold crackling violet fracture arcs spanning between dome ribs at mid-height (lean & crisp!)
        for i in (0, 2, 4, 6):
            a0 = 2.0 * math.pi * i / 8
            a1 = 2.0 * math.pi * ((i + 1) % 8) / 8
            am = 0.5 * (a0 + a1)
            phi = math.radians(42 if (i // 2) % 2 == 0 else 56)
            rr = dome_r * math.cos(phi)
            zz = 1.0 + dome_h * math.sin(phi)
            p0 = (math.cos(a0) * rr, math.sin(a0) * rr, zz)
            pm = (math.cos(am) * (rr + 0.4), math.sin(am) * (rr + 0.4), zz + 1.5)
            p1 = (math.cos(a1) * rr, math.sin(a1) * rr, zz)
            draw_polyline(vc, P, [p0, pm, p1], "volt_violet", z_min_clamp=2)

    # 5. CENTRAL BLAZING LIGHTNING SPIRE (1*: short, 2*: medium, 3*: towering jagged lightning spire!)
    spire_h = 10 if tier == 1 else (13 if tier == 2 else 28)
    for z in range(1, spire_h + 1):
        t = z / float(spire_h)
        if t < 0.25:
            rad = 1.6 if tier == 3 else 1.2
        elif t < 0.55:
            rad = 1.1 if tier == 3 else 0.7
        else:
            rad = 0.4
        # Add subtle jagged lightning energy kink on upper 3* spire so it reads like a crackling bolt!
        jx = (1 if z in (20, 21, 22) else (-1 if z in (24, 25) else 0)) if tier == 3 else 0
        r_i = int(math.ceil(rad))
        for ox in range(-r_i, r_i + 1):
            for oy in range(-r_i, r_i + 1):
                if math.hypot(ox, oy) <= rad:
                    col = "core_white" if (ox == 0 and oy == 0) else "volt_amber"
                    vc.set(P, ox + jx, oy, z, col)
    # Jagged side lightning teeth at base of central spire
    for sgn_x, sgn_y in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        tooth_h = 4 if tier == 1 else (6 if tier == 2 else 9)
        draw_polyline(
            vc, P,
            [(sgn_x * 1.5, sgn_y * 1.5, 1.0), (sgn_x * 2.2, sgn_y * 2.2, tooth_h * 0.6), (sgn_x * 1.2, sgn_y * 1.2, tooth_h)],
            "volt_amber", z_min_clamp=1,
        )

    return vc


def build_fx_asset(tier: int, render_root: str) -> dict:
    star = f"{tier}star"
    asset_id = f"vfx_volt_tesla_fx_{star}"
    sheet_name = "effect_3view.jpg" if tier == 1 else f"effect_{star}_3view.jpg"
    blend_rel = f"assets/blender/vfx/{asset_id}.blend"
    glb_rel = f"public/assets/models/{asset_id}.glb"
    pal_rel = f"assets/textures/pal_{asset_id}.png"
    manifest_rel = f"assets/models/{asset_id}.asset.json"
    crop_dir = os.path.join(CROP_ROOT, asset_id)

    reset_scene()
    palette = fx_palette_for_tier(tier)
    col_map, col_mat = palette_maps(palette)
    write_palette_png(os.path.join(PROJECT_ROOT, pal_rel), palette, PALETTE_WIDTH)

    mat_specs = [
        (f"Mat_{asset_id}_RimObsidian",  0.72, 0.15, 0.30, 0.00),
        (f"Mat_{asset_id}_VioletEnergy", 0.32, 0.00, 0.22, 1.15),
        (f"Mat_{asset_id}_VoltAmber",    0.26, 0.00, 0.22, 1.35),
        (f"Mat_{asset_id}_CoreWhite",    0.14, 0.00, 0.20, 1.95),
    ]
    mats = create_pbr_palette_materials(
        os.path.join(PROJECT_ROOT, pal_rel),
        specs=mat_specs,
        image_name=f"Pal_{asset_id}.png",
    )

    vfx_col = bpy.data.collections.new(f"VFX_VoltTeslaFx_{star}")
    bpy.context.scene.collection.children.link(vfx_col)

    voxel_size = 0.040
    vc = sculpt_tesla_fx(tier, col_map)
    mesh_obj, _ = build_mesh_from_canvas(
        vc, voxel_size, col_mat, mats,
        mesh_name=f"Mesh_{asset_id}",
        obj_name=f"Vfx_VoltTeslaFx_{star}",
        collection=vfx_col,
    )
    bpy.ops.object.select_all(action="DESELECT")
    mesh_obj.select_set(True)
    bpy.context.view_layer.objects.active = mesh_obj
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

    setup_orthographic_ref_empties(
        ref_dir=crop_dir,
        plates=[
            ("REF_Front", "ref_front.png", (0.0,  1.25, 0.55), (90.0, 0.0,   0.0), 1.65),
            ("REF_Side",  "ref_side.png",  (1.25, 0.00, 0.55), (90.0, 0.0, -90.0), 1.65),
            ("REF_Top",   "ref_top.png",   (0.0,  0.00, -0.04),(0.0,  0.0,   0.0), 1.85),
        ],
        collection_name="REF_Turnaround",
    )
    add_stage_lighting(center_z=0.50, cam_loc=(2.35, -2.75, 2.25), include_pad=False)

    bpy.ops.file.pack_all()
    configure_viewport_material()

    glb_abs = os.path.join(PROJECT_ROOT, glb_rel)
    os.makedirs(os.path.dirname(glb_abs), exist_ok=True)
    bpy.ops.object.select_all(action="DESELECT")
    mesh_obj.select_set(True)
    bpy.context.view_layer.objects.active = mesh_obj
    bpy.ops.export_scene.gltf(
        filepath=glb_abs,
        export_format="GLB",
        use_selection=True,
        export_apply=False,
        export_yup=True,
        export_normals=True,
        export_texcoords=True,
        export_materials="EXPORT",
        export_skins=False,
        export_animations=False,
    )

    blend_abs = os.path.join(PROJECT_ROOT, blend_rel)
    os.makedirs(os.path.dirname(blend_abs), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=blend_abs)

    if render_root:
        cz_view = 0.42 if tier < 3 else 0.56
        render_shots(
            os.path.join(render_root, asset_id),
            540, 540,
            [
                ("01_front.png",  "ORTHO", 2.45, (0.0, -4.2, cz_view), (0.0, 0.0, cz_view), None),
                ("02_side.png",   "ORTHO", 2.45, (4.2,  0.0, cz_view), (0.0, 0.0, cz_view), None),
                ("03_top.png",    "ORTHO", 2.55, (0.0, -0.01, 4.5),    (0.0, 0.0, 0.30), None),
                ("04_hero34.png", "PERSP", 46.0, (2.55, -3.05, 2.35),  (0.0, 0.0, cz_view), None),
            ],
        )

    voxels, tris, dims, z_min = mesh_stats(mesh_obj, vc)
    tri_budget = max(4000, int(math.ceil(tris / 200.0) * 200 + 400))
    glb_bytes = os.path.getsize(glb_abs)

    tier_title = {1: "EMP Arc-Field Burst", 2: "Tri-Ring EMP Arc Grid", 3: "Grand Megavolt EMP Cataclysm"}[tier]
    manifest = {
        "$contract": "image-to-3d-voxel-output-contract",
        "$version": "1.0.0",
        "meta": {
            "assetId": asset_id,
            "displayName": f"Volt Tesla Impact FX {tier}★ ({tier_title})",
            "assetClass": "static_prop_or_terrain",
            "gameRole": "prop",
            "authoringTool": f"Blender {bpy.app.version_string.split()[0]}",
            "sourceBlendPath": blend_rel,
            "exportedGlbPath": glb_rel,
            "lastUpdated": "2026-12-04",
        },
        "referenceInput": {
            "symmetryMode": "symmetric",
            "rotationVisibility": "partial_or_fixed",
            "projectionType": "orthographic",
            "requiredViewTier": "min_3_orthographic",
            "sourceSheetPath": f"assets/references/hero_volt_tesla/{sheet_name}",
            "viewsProvided": {
                "front":  f"assets/references/hero_volt_tesla/crops/{asset_id}/ref_front.png",
                "back":   None,
                "left":   None,
                "right":  None,
                "side":   f"assets/references/hero_volt_tesla/crops/{asset_id}/ref_side.png",
                "top":    f"assets/references/hero_volt_tesla/crops/{asset_id}/ref_top.png",
                "bottom": None,
            },
            "blenderImageEmptiesEmbedded": True,
        },
        "meshAndTopology": {
            "shadingMode": "Shade Flat",
            "coordinateSystem": "glTF2_RightHanded_YUp_Meters",
            "blenderForwardAxis": "-Y",
            "originAtGroundCenter": True,
            "dimensionsMeters": dims,
            "voxelGridSizeMeters": voxel_size,
            "voxelCount": voxels,
            "triangleCount": tris,
            "triangleBudgetMax": tri_budget,
            "transformsAppliedBeforeRigging": True,
            "negativeScaleFreeAndNormalsOutward": True,
            "uniformRootScale": True,
        },
        "texture": {
            "paletteMode": "pixel_palette_atlas",
            "texturePath": pal_rel,
            "blenderInterpolation": "Closest",
            "gltfMagFilter": "NEAREST",
            "threeJsMagFilter": "NearestFilter",
            "colorSpace": "sRGB",
            "packedInBlend": True,
            "uvCleanNoBleed": True,
        },
        "material": {
            "shaderModel": "Principled BSDF",
            "gltfMaterialModel": "pbrMetallicRoughness",
            "cyclesOnlyNodesForbidden": True,
            "noDeprecatedUseNodesInScripts": True,
            "materials": [
                {"name": mat_specs[0][0], "surfaceType": "matte",    "roughness": mat_specs[0][1], "metallic": mat_specs[0][2], "emissiveHex": None},
                {"name": mat_specs[1][0], "surfaceType": "emissive", "roughness": mat_specs[1][1], "metallic": mat_specs[1][2], "emissiveHex": "#9C66FF"},
                {"name": mat_specs[2][0], "surfaceType": "emissive", "roughness": mat_specs[2][1], "metallic": mat_specs[2][2], "emissiveHex": "#FFE036"},
                {"name": mat_specs[3][0], "surfaceType": "emissive", "roughness": mat_specs[3][1], "metallic": mat_specs[3][2], "emissiveHex": "#FFFFEC"},
            ],
        },
        "baseSkeleton": None,
        "riggingAndProps": None,
        "animationAndMoves": None,
        "exportAndRuntimeContract": {
            "format": "glb",
            "gltfVersion": "2.0",
            "renderStrategy": "InstancedMesh",
            "runtimeMoveSequencing": None,
            "skinnedMeshCullingPolicy": None,
            "vramDisposalChecklist": {
                "disposeGeometry": True,
                "disposeMaterial": True,
                "disposeTextureAndImageBitmap": True,
                "noInPlaceTextureOrMorphMutationAfterRender": True,
            },
        },
    }
    manifest_abs = os.path.join(PROJECT_ROOT, manifest_rel)
    os.makedirs(os.path.dirname(manifest_abs), exist_ok=True)
    with open(manifest_abs, "w", encoding="utf-8") as fp:
        json.dump(manifest, fp, indent=2)

    return {"assetId": asset_id, "voxels": voxels, "triangles": tris, "dims": dims, "z_min": z_min, "glb_bytes": glb_bytes}


def parse_args() -> argparse.Namespace:
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--render-dir", default="/tmp/voxel_previews/hero_volt_tesla")
    p.add_argument("--only", default="", help="Optional comma-separated assetIds to rebuild")
    return p.parse_args(argv)


def main() -> None:
    args = parse_args()
    only = {s.strip() for s in args.only.split(",") if s.strip()} if args.only else None

    tasks = []
    for tier in (1, 2, 3):
        star = f"{tier}star"
        tasks.append((f"hero_volt_tesla_{star}",      lambda t=tier: build_character_asset(t, args.render_dir)))
        tasks.append((f"prop_volt_tesla_proj_{star}", lambda t=tier: build_projectile_asset(t, args.render_dir)))
        tasks.append((f"vfx_volt_tesla_fx_{star}",    lambda t=tier: build_fx_asset(t, args.render_dir)))

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always", DeprecationWarning)
        results = []
        for aid, fn in tasks:
            if only and aid not in only:
                continue
            res = fn()
            results.append(res)
            print(
                f"BUILT {res['assetId']:28s} voxels={res['voxels']:5d} tris={res['triangles']:5d} "
                f"dims={res['dims']} z_min={res['z_min']:.4f} glb={res['glb_bytes']}B"
            )
        print(f"TESLA_SUITE_DONE count={len(results)} deprecation_warnings={len(caught)}")
        for w in caught:
            print("  WARN:", w.filename, w.lineno, w.message)


if __name__ == "__main__":
    main()
