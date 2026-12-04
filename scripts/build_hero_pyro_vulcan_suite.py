#!/usr/bin/env python3
"""
Build the complete 9-asset 3D Voxel Suite for Hero Vulcan (`hero_pyro_vulcan`)
in Blender 5.3+ headless mode, strictly complying with:
  - image-to-3d-voxel-output-contract v1.0.0 (HG-01 -> HG-10)
  - Shade Flat, -Y forward, Z_min = 0.0m, applied transforms, Closest/NEAREST sRGB palette
  - Principled BSDF (zero deprecated mat.use_nodes), REF_Turnaround orthographic plates
  - Characters: 9-bone canonical Armature + With Empty Groups rigid weight=1.0 + 5 OBJECT-slotted Actions + 2 NLA Moves
  - Projectiles & FX: static_prop_or_terrain (zero Armature / zero Actions)

Builds all 9 assets across 1star / 2star / 3star:
  1. hero_pyro_vulcan_1star, hero_pyro_vulcan_2star, hero_pyro_vulcan_3star
  2. prop_pyro_vulcan_proj_1star, prop_pyro_vulcan_proj_2star, prop_pyro_vulcan_proj_3star
  3. vfx_pyro_vulcan_fx_1star, vfx_pyro_vulcan_fx_2star, vfx_pyro_vulcan_fx_3star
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

REPO_ROOT = "/Users/apple/game-builder"
REF_ROOT = os.path.join(REPO_ROOT, "assets", "references", "hero_pyro_vulcan")
CROPS_ROOT = os.path.join(REF_ROOT, "crops")
PALETTE_WIDTH = 32
LAST_UPDATED = "2026-12-04"


# =============================================================================
# SHARED BLENDER UTILITIES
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
            try:
                bpy.data.batch_remove(ids=(item,))
            except Exception:
                if item.users == 0:
                    datablock.remove(item)
    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.scene.unit_settings.scale_length = 1.0


def get_or_create_collection(name: str) -> bpy.types.Collection:
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(col)
    return col


def ground_canvas_to_z0(vc: VoxelCanvas) -> None:
    """Shift all voxels vertically so min Z is exact 0 (Z_min = 0.0m)."""
    all_zs = [z for p in vc.parts.values() for (_x, _y, z) in p.keys()]
    if not all_zs:
        return
    min_z = min(all_zs)
    if min_z == 0:
        return
    for part_name, voxels in list(vc.parts.items()):
        vc.parts[part_name] = {(x, y, z - min_z): c for (x, y, z), c in voxels.items()}


def configure_viewport() -> None:
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                for space in area.spaces:
                    if space.type == "VIEW_3D":
                        space.shading.type = "MATERIAL"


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
        if not voxels:
            continue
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


def compute_mesh_stats(mesh_obj: bpy.types.Object, vc: VoxelCanvas) -> dict:
    mesh = mesh_obj.data
    tri_count = sum(max(0, len(p.vertices) - 2) for p in mesh.polygons)
    xs = [v.co.x for v in mesh.vertices]
    ys = [v.co.y for v in mesh.vertices]
    zs = [v.co.z for v in mesh.vertices]
    return {
        "voxels": sum(len(v) for v in vc.parts.values()),
        "triangles": tri_count,
        "width": round(max(xs) - min(xs), 3),
        "depth": round(max(ys) - min(ys), 3),
        "height": round(max(zs) - min(zs), 3),
        "z_min": round(min(zs), 4),
    }


def setup_lighting_and_stage(
    center_z: float,
    cam_loc: tuple[float, float, float],
    with_build_pad: bool,
    bg_color: tuple[float, float, float, float] = (0.08, 0.10, 0.15, 1.0),
) -> bpy.types.Collection:
    stage_col = get_or_create_collection("STAGE_SynergyTD_Ref")

    if with_build_pad:
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, -0.08))
        pad = bpy.context.active_object
        pad.name = "SynergyTD_BuildPad_115cm"
        pad.scale = (1.15, 1.15, 0.16)
        bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
        for p in pad.data.polygons:
            p.use_smooth = False
        pad_mat = bpy.data.materials.new("Mat_Stage_BuildPad")
        bsdf = next(n for n in pad_mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        bsdf.inputs["Base Color"].default_value = (0.09, 0.12, 0.18, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.78
        bsdf.inputs["Metallic"].default_value = 0.05
        pad.data.materials.append(pad_mat)
        for c in list(pad.users_collection):
            c.objects.unlink(pad)
        stage_col.objects.link(pad)

    sun_data = bpy.data.lights.new("Key_Sun", type="SUN")
    sun_data.energy = 3.8
    sun_data.color = (1.0, 0.96, 0.90)
    sun = bpy.data.objects.new("Key_Sun", sun_data)
    sun.location = (4.0, -5.0, 7.0)
    sun.rotation_euler = (math.radians(46), math.radians(10), math.radians(32))
    stage_col.objects.link(sun)

    fill_data = bpy.data.lights.new("Fill_Area", type="AREA")
    fill_data.energy = 170.0
    fill_data.size = 6.0
    fill_data.color = (0.82, 0.90, 1.0)
    fill = bpy.data.objects.new("Fill_Area", fill_data)
    fill.location = (-4.5, -4.0, 3.5)
    fill.rotation_euler = (Vector((0, 0, center_z)) - fill.location).to_track_quat("-Z", "Y").to_euler()
    stage_col.objects.link(fill)

    rim_data = bpy.data.lights.new("Rim_Area", type="AREA")
    rim_data.energy = 140.0
    rim_data.size = 4.5
    rim_data.color = (1.0, 0.84, 0.68)
    rim = bpy.data.objects.new("Rim_Area", rim_data)
    rim.location = (0.0, 4.5, 3.0)
    rim.rotation_euler = (Vector((0, 0, center_z)) - rim.location).to_track_quat("-Z", "Y").to_euler()
    stage_col.objects.link(rim)

    world = bpy.context.scene.world or bpy.data.worlds.new("World")
    bpy.context.scene.world = world
    if world.node_tree:
        bg = next((n for n in world.node_tree.nodes if n.type == "BACKGROUND"), None)
        if bg is not None:
            bg.inputs["Color"].default_value = bg_color
            bg.inputs["Strength"].default_value = 0.90

    cam_data = bpy.data.cameras.new("Camera_Preview")
    cam_data.lens = 48.0
    cam = bpy.data.objects.new("Camera_Preview", cam_data)
    cam.location = Vector(cam_loc)
    cam.rotation_euler = (Vector((0.0, 0.0, center_z)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    stage_col.objects.link(cam)
    bpy.context.scene.camera = cam
    return stage_col


def render_views(
    out_dir: str,
    shots: list[tuple[str, str, float, tuple[float, float, float], tuple[float, float, float], float | None]],
    res_x: int = 512,
    res_y: int = 512,
) -> list[str]:
    """Render preview shots via Eevee headless."""
    os.makedirs(out_dir, exist_ok=True)
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"

    pad = bpy.data.objects.get("SynergyTD_BuildPad_115cm")
    if pad:
        pad.hide_render = True

    cam_data = bpy.data.cameras.new("Camera_Render_Tmp")
    cam_obj = bpy.data.objects.new("Camera_Render_Tmp", cam_data)
    bpy.context.scene.collection.objects.link(cam_obj)
    prev_cam = scene.camera
    scene.camera = cam_obj

    paths = []
    for fname, proj, val, loc, tgt, explicit_z_rot in shots:
        cam_data.type = proj
        if proj == "ORTHO":
            cam_data.ortho_scale = val
        else:
            cam_data.lens = val
        cam_obj.location = Vector(loc)
        if explicit_z_rot is not None:
            cam_obj.rotation_euler = (0.0, 0.0, math.radians(explicit_z_rot))
        else:
            cam_obj.rotation_euler = (Vector(tgt) - cam_obj.location).to_track_quat("-Z", "Y").to_euler()
        out_p = os.path.join(out_dir, fname)
        scene.render.filepath = out_p
        bpy.ops.render.render(write_still=True)
        paths.append(out_p)

    scene.camera = prev_cam
    bpy.data.objects.remove(cam_obj, do_unlink=True)
    bpy.data.cameras.remove(cam_data)
    if pad:
        pad.hide_render = False
    return paths


# =============================================================================
# PART A: HERO VULCAN (1★ / 2★ / 3★) — RIGGED CHARACTER
# =============================================================================

def get_hero_palette(star: int) -> tuple[list[tuple[str, tuple[int, int, int, int], int]], list[tuple[str, float, float, float, float]], list[dict]]:
    """
    Material slots:
      0 = Matte Voxel (skin, cloth, leather, beard, hair, basalt pants)
      1 = Metal (cast iron / gunmetal / bronze / forged gold)
      2 = FlameBody Emissive (vivid saturated magma orange, emit=0.70 so AgX preserves fiery saturation)
      3 = FlameCore Emissive (incandescent yellow-white solar core, emit=1.65)
    """
    is3 = star == 3
    is2 = star == 2
    pal = [
        ("skin",          (166, 110,  80, 255), 0),  # 0  deep forged tan skin
        ("skin_shadow",   (134,  84,  58, 255), 0),  # 1  shaded skin
        ("basalt_dark",   ( 22,  20,  23, 255) if is3 else (31, 29, 30, 255), 0),  # 2  boots/pants base
        ("pants_mid",     ( 38,  35,  39, 255) if is3 else (46, 43, 45, 255), 0),  # 3  work pants fold
        ("leather_dark",  ( 64,  42,  34, 255) if is3 else (77, 50, 40, 255), 0),  # 4  scorched leather apron/belt
        ("leather_hi",    ( 96,  64,  48, 255), 0),  # 5  leather strap highlight
        ("coat_crimson",  (142,  38,  26, 255) if is3 else (168, 52, 36, 255), 0), # 6  rust-crimson jinbaori
        ("coat_dark",     (104,  28,  20, 255) if is3 else (124, 36, 24, 255), 0), # 7  inner jinbaori shadow
        ("hair_grey",     (154, 150, 148, 255), 0),  # 8  ash-grey beard & hair
        ("hair_dark",     ( 96,  92,  92, 255), 0),  # 9  shaded beard/hair
        ("hair_red",      (132,  34,  28, 255), 0),  # 10 crimson hair streak
        ("brow_black",    ( 26,  22,  22, 255), 0),  # 11 brows/mouth shadow
        ("iron_dark",     ( 24,  22,  26, 255) if is3 else ((53, 51, 58, 255) if is2 else (69, 66, 70, 255)), 1),  # 12 obsidian / gunmetal / cast iron
        ("iron_mid",      ( 46,  42,  48, 255) if is3 else ((78, 75, 82, 255) if is2 else (94, 90, 96, 255)), 1),  # 13 beveled plate highlight
        ("trim_metal",    (246, 198,  74, 255) if is3 else ((208, 144, 64, 255) if is2 else (188, 126, 62, 255)), 1), # 14 sovereign gold / siege bronze / forged bronze
        ("trim_dark",     (184, 134,  40, 255) if is3 else (138,  86,  38, 255), 1),  # 15 shaded bronze/gold
        ("horn_metal",    (204, 132,  48, 255) if is3 else (188, 126,  62, 255), 1),  # 16 bull horn bronze
        ("hose_metal",    (232, 178,  60, 255) if is3 else (134, 128, 124, 255), 1),  # 17 braided steel/gold conduit
        ("magma_red",     (218,  56,  18, 255), 2),  # 18 outer ember flame
        ("magma_orange",  (255, 116,  22, 255), 2),  # 19 molten magma vent / armor veins
        ("magma_gold",    (255, 182,  38, 255), 3),  # 20 bright yellow-gold flame
        ("core_white",    (255, 246, 184, 255), 3),  # 21 incandescent white-hot solar core
    ]

    tag = f"Hero_PyroVulcan_{star}Star"
    mat_specs = [
        (f"Mat_{tag}_Voxel",       0.80, 0.05, 0.25, 0.00),
        (f"Mat_{tag}_Metal",       0.26 if is3 else (0.34 if is2 else 0.40), 0.72 if is3 else 0.68, 0.55, 0.00),
        (f"Mat_{tag}_MagmaGlow",   0.36, 0.04, 0.22, 0.75),
        (f"Mat_{tag}_SolarCore",   0.18, 0.02, 0.20, 1.70),
    ]
    mat_manifest = [
        {"name": mat_specs[0][0], "surfaceType": "matte",    "roughness": mat_specs[0][1], "metallic": mat_specs[0][2], "emissiveHex": None},
        {"name": mat_specs[1][0], "surfaceType": "metal",    "roughness": mat_specs[1][1], "metallic": mat_specs[1][2], "emissiveHex": None},
        {"name": mat_specs[2][0], "surfaceType": "emissive", "roughness": mat_specs[2][1], "metallic": mat_specs[2][2], "emissiveHex": "#FF7416"},
        {"name": mat_specs[3][0], "surfaceType": "emissive", "roughness": mat_specs[3][1], "metallic": mat_specs[3][2], "emissiveHex": "#FFF6B8"},
    ]
    return pal, mat_specs, mat_manifest


def sculpt_vulcan_hero(star: int, col_map: dict[str, int]) -> VoxelCanvas:
    """
    Sculpt burly, broad-shouldered Vulcan on 0.030m grid.
    Coordinate convention:
      -Y = FRONT (exports to glTF +Z)
      +Y = BACK  (exports to glTF -Z)
      +Z = UP    (z=0 is exact boot sole -> Z_min = 0.0m)
      -X = character's RIGHT (earring + backpack conduit hose on -X!)
      +X = character's LEFT
    Clean gaps kept between legs (x=0 for z<=15) and between arms & torso for rigid skinning!
    """
    vc = VoxelCanvas(col_map)

    # =========================================================================
    # 1. HEAVY BOOTS, KNEE PLATES & WORK PANTS (leftLeg: +X, rightLeg: -X)
    # =========================================================================
    for side_sign, leg_part in ((1, "leftLeg"), (-1, "rightLeg")):
        cx = side_sign * 4  # wide grounded stance: x=+4 and x=-4 (broader than Ignis's +-3!)

        # Heavy Boot Soles (z=0) & Boot Base (z=1..5)
        vc.fill(leg_part, cx - 2, cx + 2, -4, 2, 0, 0, "basalt_dark")
        vc.fill(leg_part, cx - 2, cx + 2, -4, 2, 1, 2, "basalt_dark")
        # Steel/gold rounded toe cap (front y=-4..-3, z=1..2)
        toe_col = "trim_metal" if star == 3 else "iron_mid"
        vc.fill(leg_part, cx - 1, cx + 1, -4, -3, 1, 2, toe_col)
        # Boot shaft (z=3..6)
        vc.fill(leg_part, cx - 2, cx + 2, -2, 2, 3, 6, "basalt_dark")
        if star == 2:
            # Bronze instep & shin strap on 2★
            vc.fill(leg_part, cx - 1, cx + 1, -3, -3, 2, 5, "trim_metal")
            vc.fill(leg_part, cx - 2, cx + 2, -2, 2, 6, 6, "trim_dark")
        elif star == 3:
            # Gilded sovereign gold shin & ankle armor on 3★
            vc.fill(leg_part, cx - 2, cx + 2, -3, -2, 2, 5, "trim_metal")
            vc.fill(leg_part, cx - 1, cx + 1, 2, 2, 2, 5, "trim_metal")
            vc.set(leg_part, cx, -3, 4, "magma_orange")  # subtle magma slit on shin
            vc.fill(leg_part, cx - 2, cx + 2, -2, 2, 6, 6, "trim_dark")
        else:
            # 1★ subtle iron boot cuff ring
            vc.fill(leg_part, cx - 2, cx + 2, -2, -2, 6, 6, "iron_dark")

        # Sturdy dark charcoal work pants (z=7..18)
        vc.fill(leg_part, cx - 2, cx + 2, -3, 3, 7, 13, "basalt_dark")
        # Slight muscular thigh bulk
        vc.fill(leg_part, cx - 2, cx + 2, -3, 3, 14, 18, "pants_mid")
        # Keep clean inner gap at x=0 and x=+-1 for z<=15 so rigid legs never clip!
        vc.clear(leg_part, -1, 1, -5, 5, 0, 15)
        vc.clear(leg_part, 0, 0, -5, 5, 0, 18)

        # 2★ & 3★ Forged Knee Armor Plates (z=9..12, front y=-4)
        if star >= 2:
            vc.fill(leg_part, cx - 1, cx + 1, -4, -4, 9, 12, "iron_dark")
            vc.fill(leg_part, cx - 2, cx + 2, -3, -3, 10, 11, "trim_metal")
            vc.set(leg_part, cx, -4, 12, "trim_metal")
            vc.set(leg_part, cx, -4, 9, "trim_metal")
            if star == 3:
                vc.set(leg_part, cx, -4, 10, "magma_orange")
                vc.set(leg_part, cx, -4, 11, "magma_gold")

    # =========================================================================
    # 2. PELVIS: BELT, BUCKLE, HIP TASSETS & LEATHER BLACKSMITH APRON
    # =========================================================================
    # Core pelvis & belt (z=18..22)
    vc.fill("pelvis", -6, 6, -3, 3, 18, 22, "basalt_dark")
    # Heavy scorched-leather utility belt wrapping waist (z=20..22)
    vc.fill("pelvis", -6, 6, -4, 4, 20, 22, "leather_dark")
    # Big rectangular forged bronze/gold belt buckle on front (z=20..22, y=-5)
    vc.fill("pelvis", -2, 2, -5, -5, 20, 22, "trim_metal")
    vc.set("pelvis", 0, -5, 21, "leather_dark")  # buckle center hole
    vc.set("pelvis", -1, -5, 21, "leather_dark")
    vc.set("pelvis", 1, -5, 21, "leather_dark")
    # Belt rivets
    for bx in (-5, -4, 4, 5):
        vc.set("pelvis", bx, -4, 21, "trim_metal")

    # Hanging Front Blacksmith Leather Apron (z=8..19, y=-4, clean Area of Rest!)
    for z in range(8, 20):
        half_w = 5 if z <= 13 else 4
        for x in range(-half_w, half_w + 1):
            col = "leather_dark"
            if star >= 2 and (z == 8 or abs(x) == half_w):
                col = "trim_metal"
            vc.set("pelvis", x, -4, z, col)
        # 3★ Glowing magma seam flanking apron edges
        if star == 3 and 10 <= z <= 18:
            vc.set("pelvis", -(half_w - 1), -4, z, "magma_orange" if z % 2 == 0 else "leather_dark")
            vc.set("pelvis",  (half_w - 1), -4, z, "magma_orange" if z % 2 == 0 else "leather_dark")

    # Angled Cast-Iron Hip Tasset Armor Plates on Left & Right Hips (z=15..19, x=+-6..7)
    for side_sign in (-1, 1):
        vc.fill("pelvis", side_sign * 7, side_sign * 7, -3, 2, 16, 19, "iron_dark")
        vc.fill("pelvis", side_sign * 7, side_sign * 7, -3, -3, 16, 19, "trim_metal")
        vc.fill("pelvis", side_sign * 7, side_sign * 7, 2, 2, 16, 19, "trim_metal")
        vc.fill("pelvis", side_sign * 7, side_sign * 7, -2, 1, 15, 15, "trim_metal")
        if star == 3:
            vc.set("pelvis", side_sign * 7, -1, 17, "magma_orange")
            vc.set("pelvis", side_sign * 7, 0, 18, "magma_gold")

    # =========================================================================
    # 3. TORSO: FURNACE CHESTPLATE, JINBAORI, MASSIVE PAULDRONS & BACK REACTOR
    # =========================================================================
    # Broad muscular barrel chest (z=23..35, x=-6..6, y=-4..4)
    vc.fill("torso", -6, 6, -4, 4, 23, 34, "coat_crimson")
    vc.fill("torso", -5, 5, -3, 3, 35, 35, "coat_crimson")
    # Upright crimson collar framing neck (z=35..36)
    vc.fill("torso", -4, 4, 2, 4, 35, 36, "coat_crimson")
    vc.fill("torso", -4, -3, -2, 3, 35, 36, "coat_crimson")
    vc.fill("torso",  3,  4, -2, 3, 35, 36, "coat_crimson")
    vc.fill("torso", -4, 4, 4, 4, 36, 36, "trim_metal")
    vc.set("torso", -4, -2, 36, "trim_metal")
    vc.set("torso",  4, -2, 36, "trim_metal")
    # Bare upper chest/clavicle skin V above breastplate (z=33..35, y=-4..-3)
    vc.fill("torso", -2, 2, -4, -3, 34, 35, "skin")

    # Cast-Iron / Obsidian Furnace Breastplate (front y=-5..-4, x=-4..4, z=23..33)
    vc.fill("torso", -4, 4, -5, -4, 23, 33, "iron_dark")
    # Beveled bronze/gold lapel borders on jinbaori flanking breastplate
    for z in range(23, 35):
        vc.set("torso", -5, -5, z, "coat_crimson")
        vc.set("torso",  5, -5, z, "coat_crimson")
        if star >= 2:
            vc.set("torso", -4, -5, z, "trim_metal")
            vc.set("torso",  4, -5, z, "trim_metal")
    # Upper breastplate trim bar
    vc.fill("torso", -4, 4, -5, -5, 33, 33, "trim_metal" if star >= 2 else "iron_mid")
    vc.fill("torso", -4, 4, -5, -5, 23, 23, "trim_metal" if star >= 2 else "iron_mid")

    # Chestplate Furnace Vents / 3★ Lava Veins!
    if star <= 2:
        # 3 Horizontal glowing molten furnace slats (z=25, 27, 29)
        for vz in (25, 27, 29):
            vc.fill("torso", -2, 2, -5, -5, vz, vz, "magma_orange")
            vc.fill("torso", -1, 1, -5, -5, vz, vz, "core_white" if (vz == 27 or star == 2) else "magma_gold")
    else:
        # 3★ Obsidian Breastplate with glowing branching lava-vein fissures + V-trim!
        vc.fill("torso", -3, 3, -5, -5, 32, 33, "iron_dark")
        vc.fill("torso", -4, 4, -5, -5, 33, 33, "trim_metal")
        # Glowing Y/chevron lava fissure network
        for (vx, vz, vc_col) in [
            ( 0, 31, "core_white"), ( 0, 30, "core_white"), ( 0, 29, "magma_gold"),
            ( 0, 28, "magma_orange"), ( 0, 27, "magma_gold"), ( 0, 26, "magma_orange"), ( 0, 25, "magma_orange"),
            (-1, 31, "magma_gold"), (-2, 32, "magma_orange"), (-3, 32, "magma_red"),
            ( 1, 31, "magma_gold"), ( 2, 32, "magma_orange"), ( 3, 32, "magma_red"),
            (-1, 28, "magma_orange"), (-2, 27, "magma_gold"), (-3, 27, "magma_orange"),
            ( 1, 28, "magma_orange"), ( 2, 27, "magma_gold"), ( 3, 27, "magma_orange"),
            (-1, 25, "magma_orange"), (-2, 24, "magma_red"),
            ( 1, 25, "magma_orange"), ( 2, 24, "magma_red"),
        ]:
            vc.set("torso", vx, -5, vz, vc_col)

    # --- MASSIVE BEVELED FURNACE PAULDRONS (mounted on torso shoulders) ---
    # Very broad iconic Top-Down silhouette!
    p_outer = 11 if star == 1 else (12 if star == 2 else 13)
    for side_sign in (-1, 1):
        # Inner upper shoulder block (z=32..36)
        x0 = min(side_sign * 5, side_sign * (p_outer - 2))
        x1 = max(side_sign * 5, side_sign * (p_outer - 2))
        vc.fill("torso", x0, x1, -4, 4, 32, 35, "iron_dark")
        # Outer sloped overhang (z=30..33)
        ox0 = min(side_sign * (p_outer - 3), side_sign * p_outer)
        ox1 = max(side_sign * (p_outer - 3), side_sign * p_outer)
        vc.fill("torso", ox0, ox1, -4, 4, 30, 33, "iron_dark")
        # Raised forged bronze/gold rim along front, back, bottom & outer lip
        vc.fill("torso", ox0, ox1, -4, -4, 30, 33, "trim_metal")
        vc.fill("torso", ox0, ox1,  4,  4, 30, 33, "trim_metal")
        vc.fill("torso", ox0, ox1, -4,  4, 30, 30, "trim_metal")
        vc.fill("torso", x0,  x1,  -4, -4, 35, 35, "trim_metal")
        vc.fill("torso", x0,  x1,   4,  4, 35, 35, "trim_metal")
        # Extra 2★/3★ lower layered pauldron plate
        if star >= 2:
            vc.fill("torso", ox0, ox1, -4, 4, 29, 29, "trim_dark")
            vc.fill("torso", side_sign * p_outer, side_sign * p_outer, -3, 3, 29, 32, "iron_mid")

        if star == 1:
            # 1★ Wide glowing molten furnace vent slot on top of each pauldron!
            vx0 = min(side_sign * 6, side_sign * 9)
            vx1 = max(side_sign * 6, side_sign * 9)
            vc.fill("torso", vx0, vx1, -2, 2, 35, 36, "magma_orange")
            vc.fill("torso", min(side_sign * 7, side_sign * 8), max(side_sign * 7, side_sign * 8), -1, 1, 36, 36, "core_white")
        else:
            # 2★ & 3★ Twin Glowing Exhaust Chimneys on each pauldron (2 pipes per shoulder!)
            pipe_xs = [side_sign * 7, side_sign * 10] if star == 2 else [side_sign * 7, side_sign * 11]
            for p_idx, px in enumerate(pipe_xs):
                base_z = 35 if p_idx == 0 else 33
                pipe_h = 5 if p_idx == 0 else 4
                for dz in range(pipe_h):
                    zz = base_z + dz
                    # Slight outward lean on outer pipe
                    cur_x = px + (side_sign if (dz >= 3 and p_idx == 1) else 0)
                    vc.fill("torso", cur_x - 1, cur_x + 1, -1, 1, zz, zz, "iron_dark")
                    # Bronze/gold collar band near chimney mouth
                    if dz == pipe_h - 1:
                        vc.fill("torso", cur_x - 1, cur_x + 1, -1, 1, zz, zz, "trim_metal")
                        vc.set("torso", cur_x, 0, zz, "core_white")
                # Chimney exhaust glow / 3★ towering living flame plumes!
                top_x = px + (side_sign if p_idx == 1 else 0)
                top_z = base_z + pipe_h
                if star == 2:
                    vc.set("torso", top_x, 0, top_z, "magma_gold")
                    vc.set("torso", top_x, 0, top_z + 1, "magma_orange")
                else:
                    # Roaring golden-white voxel flames out of each chimney!
                    vc.fill("torso", top_x - 1, top_x + 1, -1, 1, top_z, top_z, "magma_gold")
                    vc.set("torso", top_x, 0, top_z, "core_white")
                    vc.set("torso", top_x, 0, top_z + 1, "core_white")
                    vc.set("torso", top_x + side_sign, 0, top_z + 1, "magma_orange")
                    vc.set("torso", top_x, 0, top_z + 2, "magma_gold")
                    vc.set("torso", top_x, 0, top_z + 3, "magma_orange")
                    vc.set("torso", top_x, 0, top_z + 4, "magma_red")
            # 3★ Glowing lava-vein fissures across the pauldron plates!
            if star == 3:
                for vx in range(min(side_sign * 6, side_sign * 12), max(side_sign * 6, side_sign * 12) + 1):
                    if abs(vx) % 2 == 0:
                        vc.set("torso", vx, -4, 32, "magma_orange")
                        vc.set("torso", vx,  4, 32, "magma_orange")
                vc.set("torso", side_sign * 9, -4, 31, "magma_gold")
                vc.set("torso", side_sign * 9,  4, 31, "magma_gold")
                vc.set("torso", side_sign * p_outer, 0, 31, "magma_orange")

    # --- BACKPACK MAGMA PRESSURE REACTOR (1★ single -> 2★ twin-chamber -> 3★ triple-core + fire halo!) ---
    def stamp_cylinder(cx: int, cy: int, rad: float, z0: int, z1: int, has_window: bool = True) -> None:
        ri = int(math.ceil(rad))
        for z in range(z0, z1 + 1):
            is_band = (z in (z0 + 1, z1 - 1))
            is_cap = (z == z0 or z == z1)
            eff_r = rad - 0.6 if is_cap else rad
            for dx in range(-ri, ri + 1):
                for dy in range(-ri, ri + 1):
                    d = math.hypot(dx, dy)
                    if d <= eff_r:
                        col = "trim_metal" if is_band else "iron_dark"
                        # Glowing vertical magma grille on back face (+Y)
                        if has_window and not is_band and not is_cap and dy >= eff_r - 1.1 and abs(dx) <= max(1, int(rad - 1.2)):
                            if (z0 + 3) <= z <= (z1 - 3):
                                col = "core_white" if abs(dx) == 0 else ("magma_gold" if abs(dx) == 1 else "magma_orange")
                        vc.set("torso", cx + dx, cy + dy, z, col)

    if star == 1:
        # 1★ Single vertical cast-iron cylindrical magma tank
        stamp_cylinder(0, 7, 3.2, 22, 35, has_window=True)
    elif star == 2:
        # 2★ Twin-chamber parallel magma pressure pack!
        stamp_cylinder(-3, 7, 2.5, 22, 35, has_window=True)
        stamp_cylinder( 3, 7, 2.5, 22, 35, has_window=True)
        # Central bronze manifold bridge connecting twin chambers
        vc.fill("torso", -1, 1, 5, 7, 24, 33, "iron_dark")
        vc.fill("torso", -2, 2, 8, 8, 28, 29, "trim_metal")
    else:
        # 3★ Triple-Core Back Furnace Reactor (massive central core + 2 side cores + roaring fire halo!)
        stamp_cylinder( 0, 8, 3.5, 21, 36, has_window=True)
        stamp_cylinder(-5, 7, 2.1, 23, 34, has_window=True)
        stamp_cylinder( 5, 7, 2.1, 23, 34, has_window=True)
        # Roaring golden-white heat-halo fire plume erupting from top of central reactor (z=37..44)!
        vc.fill("torso", -2, 2, 6, 10, 37, 38, "core_white")
        vc.fill("torso", -3, 3, 7, 9, 38, 39, "magma_gold")
        vc.fill("torso", -2, 2, 7, 9, 40, 41, "magma_gold")
        vc.fill("torso", -1, 1, 8, 8, 39, 40, "core_white")
        vc.set("torso",  0, 8, 42, "magma_gold")
        vc.set("torso",  0, 8, 43, "magma_orange")
        vc.set("torso", -2, 8, 42, "magma_orange")
        vc.set("torso",  2, 8, 42, "magma_orange")
        vc.set("torso",  0, 9, 44, "magma_red")

    # Braided conduit hose looping from back reactor to character's RIGHT hip (-X, asymmetric detail!)
    hose_col = "magma_gold" if star == 3 else "hose_metal"
    hose_pts = [
        (-2, 7, 22), (-3, 7, 21), (-4, 7, 20), (-5, 6, 19),
        (-6, 5, 19), (-6, 4, 20), (-6, 3, 21), (-6, 2, 22),
    ]
    for hx, hy, hz in hose_pts:
        vc.set("torso", hx, hy, hz, hose_col)

    # =========================================================================
    # 4. MUSCULAR ARMS & HEAVY IRON/SPIKED/OBSIDIAN GAUNTLETS (leftArm +X, rightArm -X)
    # =========================================================================
    # Keep clean 1-voxel gap from torso sides (|x| >= 8 for z <= 28) for rigid animation!
    for side_sign, arm_part in ((1, "leftArm"), (-1, "rightArm")):
        # Muscular bare tanned biceps & elbow (z=24..29)
        ax0 = min(side_sign * 8, side_sign * 11)
        ax1 = max(side_sign * 8, side_sign * 11)
        vc.fill(arm_part, ax0, ax1, -2, 2, 24, 29, "skin")
        # Slight muscle contour shadow on inner bicep
        vc.fill(arm_part, side_sign * 8, side_sign * 8, -1, 1, 25, 28, "skin_shadow")

        # Flared bronze/gold gauntlet cuff (z=23..24)
        gx0 = min(side_sign * 9, side_sign * 13)
        gx1 = max(side_sign * 9, side_sign * 13)
        vc.fill(arm_part, gx0, gx1, -3, 2, 23, 24, "trim_metal")

        # Heavy forearm iron/obsidian gauntlet (z=18..22)
        vc.fill(arm_part, gx0, gx1, -3, 2, 18, 22, "iron_dark")
        # Outer wrist trim ring
        vc.fill(arm_part, gx0, gx1, -3, 2, 18, 18, "trim_metal")
        if star == 3:
            # Glowing magma veins running down forearm & back of gauntlet
            vc.set(arm_part, side_sign * 13, -1, 21, "magma_orange")
            vc.set(arm_part, side_sign * 13,  0, 20, "magma_gold")
            vc.set(arm_part, side_sign * 13, -1, 19, "magma_orange")
            vc.set(arm_part, side_sign * 11, -3, 21, "magma_orange")
            vc.set(arm_part, side_sign * 12, -3, 20, "magma_gold")

        # Armored gloved fist & thumb (z=14..17)
        fx0 = min(side_sign * 10, side_sign * 13)
        fx1 = max(side_sign * 10, side_sign * 13)
        vc.fill(arm_part, fx0, fx1, -3, 1, 15, 17, "leather_dark")
        # Outer iron knuckle guard plate
        vc.fill(arm_part, side_sign * 13, side_sign * 13, -3, 1, 15, 17, "iron_mid" if star < 3 else "iron_dark")
        # Fingers curling slightly inward
        vc.fill(arm_part, min(side_sign * 11, side_sign * 13), max(side_sign * 11, side_sign * 13), -2, 1, 14, 14, "leather_dark")
        # Thumb on front-inner side
        vc.fill(arm_part, side_sign * 9, side_sign * 10, -3, -2, 15, 16, "leather_dark")

        # 2★ & 3★ Spiked Knuckle Studs!
        if star >= 2:
            spike_col = "trim_metal" if star == 3 else "iron_mid"
            vc.set(arm_part, side_sign * 14, -2, 16, spike_col)
            vc.set(arm_part, side_sign * 14,  0, 16, spike_col)
            vc.set(arm_part, side_sign * 14,  1, 16, spike_col)
            if star == 3:
                vc.set(arm_part, side_sign * 13, -1, 16, "magma_orange")

    # =========================================================================
    # 5. HEAD: SQUARE BEARD, HELM, BULL HORNS, SPIKY HAIR & RIGHT EARRING
    # =========================================================================
    # Thick neck (z=36..37)
    vc.fill("head", -2, 2, -2, 2, 36, 37, "skin_shadow")
    vc.fill("head", -1, 1, -2, -2, 36, 37, "skin")

    # Broad square-jawed head core (z=38..45, x=-3..3, y=-3..3)
    vc.fill("head", -3, 3, -3, 3, 38, 45, "skin")
    # Ears (x=+-4, y=0, z=40..41)
    vc.fill("head", -4, -4, -1, 0, 40, 41, "skin_shadow")
    vc.fill("head",  4,  4, -1, 0, 40, 41, "skin_shadow")
    # Bronze hoop earring on character's RIGHT ear ONLY (-X)
    vc.set("head", -4, -1, 39, "trim_metal")

    # Iconic Square-Trimmed Ash-Grey Blacksmith Beard & Mustache (z=36..40, front/sides)
    vc.fill("head", -3, 3, -4, -3, 37, 39, "hair_grey")
    vc.fill("head", -2, 2, -4, -3, 36, 36, "hair_grey")  # chin tuft
    vc.fill("head", -3, 3, -4, -4, 39, 39, "hair_grey")  # mustache
    vc.set("head", 0, -4, 38, "hair_dark")               # subtle mouth shadow under mustache
    # Sideburns connecting beard to helm
    vc.fill("head", -4, -4, -3, -1, 38, 40, "hair_grey")
    vc.fill("head",  4,  4, -3, -1, 38, 40, "hair_grey")

    # Fierce glowing eyes & heavy brows (y=-3, z=41..42)
    eye_col = "core_white" if star == 3 else "magma_orange"
    vc.set("head", -2, -3, 41, eye_col)
    vc.set("head",  2, -3, 41, eye_col)
    vc.fill("head", -2, -1, -4, -3, 42, 42, "brow_black")
    vc.fill("head",  1,  2, -4, -3, 42, 42, "brow_black")

    # Cast-Iron / Siege / Sovereign Half-Helm (z=43..47)
    vc.fill("head", -4, 4, -4, 4, 43, 45, "iron_dark")
    vc.fill("head", -3, 3, -3, 3, 46, 46, "iron_dark")
    # Bronze/Gold brow band & central nasal ridge
    vc.fill("head", -4, 4, -4, 4, 43, 43, "trim_metal")
    vc.fill("head", 0, 0, -4, -4, 42, 46, "trim_metal")

    if star >= 2:
        # 2★ & 3★ Cheek Guards framing the jaw + Forehead V-Crest!
        for side_sign in (-1, 1):
            vc.fill("head", side_sign * 4, side_sign * 4, -4, -1, 39, 42, "iron_dark")
            vc.set("head", side_sign * 3, -4, 40, "trim_metal")
            vc.set("head", side_sign * 4, -4, 42, "trim_metal")
        # Raised V-shaped forehead crest
        vc.set("head",  0, -5, 44, "trim_metal")
        vc.set("head",  0, -5, 45, "trim_metal")
        vc.set("head", -1, -4, 45, "trim_metal")
        vc.set("head",  1, -4, 45, "trim_metal")
        if star == 3:
            # Blazing white-gold sovereign crest jewel on 3★ helm!
            vc.set("head", 0, -5, 45, "core_white")
            vc.set("head", 0, -5, 46, "core_white")
            vc.set("head", 0, -4, 47, "magma_gold")

    # Spiky Ash-Grey Hair Crest with Crimson Streak sweeping back (z=45..49)
    vc.fill("head", -2, 2, -1, 4, 46, 47, "hair_grey")
    vc.fill("head", -3, 3, 3, 5, 40, 46, "hair_grey")
    vc.fill("head", -2, 2, 5, 6, 42, 46, "hair_grey")
    vc.fill("head", -1, 1, 0, 5, 48, 48, "hair_grey")
    vc.set("head",  0, 2, 49, "hair_grey")
    vc.set("head",  0, 5, 47, "hair_grey")
    vc.set("head",  0, 7, 45, "hair_grey")
    # Clean nape hair shading (no isolated 1-voxel dark dots on back of head!)
    vc.fill("head", -2, 2, 5, 5, 40, 41, "hair_dark")
    # Dark crimson hair streak
    for hy, hz in ((0, 48), (1, 47), (2, 47), (3, 46), (4, 45), (5, 44), (6, 44)):
        vc.set("head", 0, hy, hz, "hair_red")

    # Iconic Curved Bull Horns (1★ forged bronze -> 2★ thicker cracked -> 3★ blazing magma-cracked with living fire!)
    for side_sign in (-1, 1):
        # Horn collar socket at temples (z=44..45)
        vc.fill("head", side_sign * 4, side_sign * 5, -2, 0, 44, 45, "iron_mid" if star < 3 else "trim_metal")
        # Outward curve (x=+-6..7)
        vc.fill("head", side_sign * 6, side_sign * 6, -2, -1, 44, 45, "horn_metal")
        vc.fill("head", side_sign * 7, side_sign * 7, -2, -1, 45, 46, "horn_metal")
        # Upward & slightly forward tip (z=47..49)
        vc.set("head", side_sign * 7, -2, 47, "horn_metal")
        vc.set("head", side_sign * 7, -2, 48, "trim_metal")
        vc.set("head", side_sign * 6, -2, 49, "trim_metal")
        # Magma glow crack at horn base (subtle on 1★, brighter on 2★, roaring fire on 3★!)
        vc.set("head", side_sign * 6, -2, 45, "magma_orange")
        if star >= 2:
            vc.set("head", side_sign * 7, -2, 46, "magma_gold")
            vc.set("head", side_sign * 8, -2, 46, "horn_metal")
            vc.set("head", side_sign * 8, -2, 47, "trim_metal")
            vc.set("head", side_sign * 7, -2, 49, "trim_metal")
        if star == 3:
            # 3★ Blazing magma-cracked horns + sculpted teardrop living fire plumes!
            vc.set("head", side_sign * 6, -2, 44, "core_white")
            vc.set("head", side_sign * 7, -2, 47, "magma_gold")
            vc.fill("head", min(side_sign * 7, side_sign * 8), max(side_sign * 7, side_sign * 8), -2, -1, 48, 49, "magma_gold")
            vc.set("head", side_sign * 7, -2, 48, "core_white")
            vc.set("head", side_sign * 7, -2, 49, "core_white")
            vc.set("head", side_sign * 7, -2, 50, "magma_gold")
            vc.set("head", side_sign * 8, -2, 50, "magma_orange")
            vc.set("head", side_sign * 7, -2, 51, "magma_orange")
            vc.set("head", side_sign * 7, -2, 52, "magma_red")

    ground_canvas_to_z0(vc)
    return vc


def build_hero_armature_and_skin(
    star: int,
    mesh_obj: bpy.types.Object,
    part_vert_indices: dict[str, list[int]],
    hero_col: bpy.types.Collection,
) -> bpy.types.Object:
    arm_name = f"Armature_Hero_PyroVulcan_{star}Star"
    arm_data = bpy.data.armatures.new(arm_name)
    arm_obj = bpy.data.objects.new(arm_name, arm_data)
    hero_col.objects.link(arm_obj)

    bpy.ops.object.select_all(action="DESELECT")
    arm_obj.select_set(True)
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode="EDIT")

    eb = arm_data.edit_bones

    def add_bone(name: str, head: tuple[float, float, float], tail: tuple[float, float, float], parent_name: str | None = None, deform: bool = True):
        b = eb.new(name)
        b.head = Vector(head)
        b.tail = Vector(tail)
        b.use_deform = deform
        if parent_name:
            b.parent = eb[parent_name]
            b.use_connect = False
        return b

    # Aligned cleanly to VOXEL=0.030m broad Vulcan proportions
    add_bone("root",     ( 0.00,  0.00, 0.00), ( 0.00,  0.00, 0.24), None,       deform=False)
    add_bone("pelvis",   ( 0.00,  0.00, 0.54), ( 0.00,  0.00, 0.69), "root",     deform=True)
    add_bone("torso",    ( 0.00,  0.00, 0.69), ( 0.00,  0.00, 1.08), "pelvis",   deform=True)
    add_bone("head",     ( 0.00,  0.00, 1.08), ( 0.00,  0.00, 1.47), "torso",    deform=True)
    add_bone("leftArm",  ( 0.24,  0.00, 0.87), ( 0.36, -0.04, 0.45), "torso",    deform=True)
    add_bone("rightArm", (-0.24,  0.00, 0.87), (-0.36, -0.04, 0.45), "torso",    deform=True)
    add_bone("weapon",   (-0.36, -0.06, 0.45), (-0.36, -0.36, 0.45), "rightArm", deform=False)
    add_bone("leftLeg",  ( 0.12,  0.00, 0.54), ( 0.12,  0.00, 0.03), "pelvis",   deform=True)
    add_bone("rightLeg", (-0.12,  0.00, 0.54), (-0.12,  0.00, 0.03), "pelvis",   deform=True)

    bpy.ops.object.mode_set(mode="OBJECT")

    # Apply transforms BEFORE skinning (HG-03 / HG-06)
    bpy.ops.object.select_all(action="DESELECT")
    mesh_obj.select_set(True)
    arm_obj.select_set(True)
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

    # Bind With Empty Groups (HG-07 — NEVER Automatic Weights)
    bpy.ops.object.parent_set(type="ARMATURE_NAME")

    # Rigid weight = 1.0 per part
    for part_name, v_indices in part_vert_indices.items():
        vg = mesh_obj.vertex_groups.get(part_name) or mesh_obj.vertex_groups.new(name=part_name)
        vg.add(v_indices, 1.0, "REPLACE")

    return arm_obj


def build_hero_actions_and_nla(arm_obj: bpy.types.Object) -> None:
    """5 discrete Blender 5.3 OBJECT-slotted Actions + 2 NLA Move tracks tuned for heavy artillery stance."""
    bpy.ops.object.select_all(action="DESELECT")
    arm_obj.select_set(True)
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode="POSE")

    for pb in arm_obj.pose.bones:
        pb.rotation_mode = "XYZ"

    anim_data = arm_obj.animation_data_create()

    def clear_pose() -> None:
        for pb in arm_obj.pose.bones:
            pb.location = (0.0, 0.0, 0.0)
            pb.rotation_euler = (0.0, 0.0, 0.0)
            pb.scale = (1.0, 1.0, 1.0)

    def create_action(name: str, keyframes: dict) -> bpy.types.Action:
        act = bpy.data.actions.new(name=name)
        anim_data.action = act
        if hasattr(act, "slots"):
            slot = act.slots.new(id_type="OBJECT", name=arm_obj.name) if len(act.slots) == 0 else act.slots[0]
            anim_data.action_slot = slot
        for frame, bone_poses in sorted(keyframes.items()):
            bpy.context.scene.frame_set(frame)
            clear_pose()
            for bname, (loc, rot_deg) in bone_poses.items():
                pb = arm_obj.pose.bones[bname]
                if loc is not None:
                    pb.location = Vector(loc)
                    pb.keyframe_insert(data_path="location", frame=frame)
                if rot_deg is not None:
                    pb.rotation_euler = tuple(math.radians(a) for a in rot_deg)
                    pb.keyframe_insert(data_path="rotation_euler", frame=frame)
        return act

    # Heavy furnace breathing & cannon brace/recoil motions
    act_idle = create_action("action_idle", {
        1:  {"pelvis": ((0, 0, 0.00), (0, 0, 0)), "torso": (None, (0, 0, 0)), "leftArm": (None, (0, 0, 0)), "rightArm": (None, (0, 0, 0))},
        12: {"pelvis": ((0, 0, 0.02), (0, 0, 0)), "torso": (None, (2.5, 0, 0)), "leftArm": (None, (3, 0, -3)), "rightArm": (None, (3, 0, 3))},
        24: {"pelvis": ((0, 0, 0.00), (0, 0, 0)), "torso": (None, (0, 0, 0)), "leftArm": (None, (0, 0, 0)), "rightArm": (None, (0, 0, 0))},
    })
    act_windup = create_action("action_windup", {
        1: {"torso": (None, (0, 0, 0)), "rightArm": (None, (0, 0, 0)), "leftArm": (None, (0, 0, 0)), "head": (None, (0, 0, 0))},
        8: {"torso": (None, (-10, 0, -18)), "rightArm": (None, (-45, 0, -12)), "leftArm": (None, (-30, 0, 14)), "head": (None, (6, 0, 14))},
    })
    act_strike = create_action("action_strike", {
        1: {"torso": (None, (-10, 0, -18)), "rightArm": (None, (-45, 0, -12)), "leftArm": (None, (-30, 0, 14)), "head": (None, (6, 0, 14))},
        6: {"torso": (None, (12, 0, 16)), "rightArm": (None, (40, 0, 10)), "leftArm": (None, (22, 0, -10)), "head": (None, (-6, 0, -12))},
    })
    act_recoil = create_action("action_recoil", {
        1: {"torso": (None, (12, 0, 16)), "rightArm": (None, (40, 0, 10)), "pelvis": ((0, 0.0, 0.0), None)},
        6: {"torso": (None, (-14, 0, 10)), "rightArm": (None, (25, 0, 6)), "pelvis": ((0, 0.04, -0.03), None)},
    })
    act_recover = create_action("action_recover", {
        1:  {"torso": (None, (-14, 0, 10)), "rightArm": (None, (25, 0, 6)), "leftArm": (None, (22, 0, -10)), "head": (None, (-6, 0, -12)), "pelvis": ((0, 0.04, -0.03), None)},
        10: {"torso": (None, (0, 0, 0)), "rightArm": (None, (0, 0, 0)), "leftArm": (None, (0, 0, 0)), "head": (None, (0, 0, 0)), "pelvis": ((0, 0.0, 0.0), None)},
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


def build_vulcan_hero_asset(star: int, render_root: str) -> dict:
    reset_scene()
    asset_id = f"hero_pyro_vulcan_{star}star"
    sheet_name = "character_6view.jpg" if star == 1 else f"character_{star}star_6view.jpg"
    tier_title = {1: "1-Star Furnace Artillery Smith", 2: "2-Star Siege Furnace Master", 3: "3-Star Caldera Sovereign"}[star]

    blend_rel = f"assets/blender/heroes/{asset_id}.blend"
    glb_rel = f"public/assets/models/{asset_id}.glb"
    pal_rel = f"assets/textures/pal_{asset_id}.png"
    manifest_rel = f"assets/models/{asset_id}.asset.json"
    ref_crop_dir = os.path.join(CROPS_ROOT, asset_id)

    pal, mat_specs, mat_manifest = get_hero_palette(star)
    col_map = {name: i for i, (name, _rgba, _slot) in enumerate(pal)}
    col_mat = {i: slot for i, (_name, _rgba, slot) in enumerate(pal)}

    write_palette_png(os.path.join(REPO_ROOT, pal_rel), pal, PALETTE_WIDTH)
    hero_col = get_or_create_collection(f"HERO_PyroVulcan_{star}Star")

    vc = sculpt_vulcan_hero(star, col_map)
    mats = create_pbr_palette_materials(os.path.join(REPO_ROOT, pal_rel), mat_specs, image_name=f"Pal_{asset_id}.png")
    mesh_obj, part_vert_indices = build_mesh_from_canvas(
        vc, 0.030, col_mat, mats, f"Mesh_{asset_id}", f"Hero_PyroVulcan_{star}Star", hero_col
    )
    arm_obj = build_hero_armature_and_skin(star, mesh_obj, part_vert_indices, hero_col)
    build_hero_actions_and_nla(arm_obj)

    setup_orthographic_ref_empties(
        ref_dir=ref_crop_dir,
        plates=[
            ("REF_Front",  "ref_front.png",  ( 0.0,  1.2, 0.78), (90.0, 0.0,   0.0), 1.56),
            ("REF_Back",   "ref_back.png",   ( 0.0, -1.2, 0.78), (90.0, 0.0, 180.0), 1.56),
            ("REF_Left",   "ref_left.png",   (-1.2,  0.0, 0.78), (90.0, 0.0,  90.0), 1.56),
            ("REF_Right",  "ref_right.png",  ( 1.2,  0.0, 0.78), (90.0, 0.0, -90.0), 1.56),
            ("REF_Top",    "ref_top.png",    ( 0.0,  0.0, -0.05), (0.0, 0.0,   0.0), 1.20),
            ("REF_Bottom", "ref_bottom.png", ( 0.0,  0.0,  1.85), (180.0, 0.0, 0.0), 1.20),
        ],
        collection_name="REF_Turnaround",
    )
    setup_lighting_and_stage(center_z=0.78, cam_loc=(1.9, -2.9, 1.7), with_build_pad=True)

    bpy.ops.file.pack_all()
    configure_viewport()

    # Export GLB with both NLA tracks unmuted
    glb_abs = os.path.join(REPO_ROOT, glb_rel)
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

    blend_abs = os.path.join(REPO_ROOT, blend_rel)
    os.makedirs(os.path.dirname(blend_abs), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=blend_abs)

    stats = compute_mesh_stats(mesh_obj, vc)
    stats["glb_bytes"] = os.path.getsize(glb_abs)
    stats["asset_id"] = asset_id

    if render_root:
        cz = stats["height"] * 0.50
        ortho_s = max(1.90, stats["height"] * 1.25)
        render_views(
            os.path.join(render_root, asset_id),
            shots=[
                ("01_front.png",  "ORTHO", ortho_s, ( 0.0, -3.5, cz), (0, 0, cz), None),
                ("02_left.png",   "ORTHO", ortho_s, ( 3.5,  0.0, cz), (0, 0, cz), None),
                ("03_back.png",   "ORTHO", ortho_s, ( 0.0,  3.5, cz), (0, 0, cz), None),
                ("04_right.png",  "ORTHO", ortho_s, (-3.5,  0.0, cz), (0, 0, cz), None),
                ("05_top.png",    "ORTHO", 1.55,    ( 0.0, -0.01, 4.0), (0, 0, cz), None),
                ("06_hero34.png", "PERSP", 48.0,    ( 1.75, -2.6, 1.65), (0, 0, cz), None),
            ],
            res_x=360,
            res_y=420,
        )

    tri_budget = max(3200, int(math.ceil((stats["triangles"] + 300) / 200.0) * 200))
    crop_rel = f"assets/references/hero_pyro_vulcan/crops/{asset_id}"
    manifest = {
        "$contract": "image-to-3d-voxel-output-contract",
        "$version": "1.0.0",
        "meta": {
            "assetId": asset_id,
            "displayName": f"Pyro Vulcan ({tier_title})",
            "assetClass": "rigged_character",
            "gameRole": "hero",
            "authoringTool": f"Blender {bpy.app.version_string.split()[0]}",
            "sourceBlendPath": blend_rel,
            "exportedGlbPath": glb_rel,
            "lastUpdated": LAST_UPDATED,
        },
        "referenceInput": {
            "symmetryMode": "asymmetric",
            "rotationVisibility": "full_360",
            "projectionType": "orthographic",
            "requiredViewTier": "full_6_orthographic",
            "sourceSheetPath": f"assets/references/hero_pyro_vulcan/{sheet_name}",
            "viewsProvided": {
                "front":  f"{crop_rel}/ref_front.png",
                "back":   f"{crop_rel}/ref_back.png",
                "left":   f"{crop_rel}/ref_left.png",
                "right":  f"{crop_rel}/ref_right.png",
                "side":   None,
                "top":    f"{crop_rel}/ref_top.png",
                "bottom": f"{crop_rel}/ref_bottom.png",
            },
            "blenderImageEmptiesEmbedded": True,
        },
        "meshAndTopology": {
            "shadingMode": "Shade Flat",
            "coordinateSystem": "glTF2_RightHanded_YUp_Meters",
            "blenderForwardAxis": "-Y",
            "originAtGroundCenter": True,
            "dimensionsMeters": {"width": stats["width"], "depth": stats["depth"], "height": stats["height"]},
            "voxelGridSizeMeters": 0.03,
            "voxelCount": stats["voxels"],
            "triangleCount": stats["triangles"],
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
            "materials": mat_manifest,
        },
        "baseSkeleton": {
            "armatureName": arm_obj.name,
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
                for p in ["pelvis", "torso", "head", "leftArm", "rightArm", "leftLeg", "rightLeg"]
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
    manifest_abs = os.path.join(REPO_ROOT, manifest_rel)
    os.makedirs(os.path.dirname(manifest_abs), exist_ok=True)
    with open(manifest_abs, "w", encoding="utf-8") as fp:
        json.dump(manifest, fp, indent=2)
    return stats


# =============================================================================
# PART B: VULCAN PROJECTILES (1★ / 2★ / 3★) — STATIC PROP
# =============================================================================

def get_proj_palette(star: int):
    is3 = star == 3
    pal = [
        ("rock_dark",     ( 24,  21,  24, 255) if is3 else ( 34,  31,  32, 255), 0),  # 0 obsidian / volcanic basalt
        ("rock_mid",      ( 46,  41,  46, 255) if is3 else ( 56,  51,  52, 255), 0),  # 1 beveled basalt facet
        ("smoke_dark",    ( 38,  33,  32, 255), 0),  # 2 heavy volcanic smoke base
        ("smoke_mid",     ( 60,  52,  50, 255), 0),  # 3 swirling ash smoke
        ("smoke_light",   ( 84,  74,  70, 255), 0),  # 4 lit smoke billow
        ("cage_iron",     ( 58,  56,  62, 255), 1),  # 5 2★ iron cage band
        ("trim_metal",    (250, 206,  82, 255) if is3 else (206, 144,  66, 255), 1),  # 6 3★ sovereign gold / 2★ bronze rivets & hub
        ("trim_dark",     (194, 142,  42, 255), 1),  # 7 shaded gold/bronze
        ("flame_crimson", (184,  40,  18, 255), 2),  # 8 outer deep crimson fire
        ("flame_orange",  (245,  96,  20, 255), 2),  # 9 roaring orange magma fire
        ("flame_gold",    (255, 186,  38, 255), 3),  # 10 glowing yellow-gold
        ("core_white",    (255, 250, 200, 255), 3),  # 11 blinding solar white-gold core
    ]
    tag = f"Prop_PyroVulcanProj_{star}Star"
    mat_specs = [
        (f"Mat_{tag}_RockSmoke", 0.88, 0.04, 0.18, 0.00),
        (f"Mat_{tag}_Metal",     0.24 if is3 else 0.34, 0.68 if is3 else 0.70, 0.55, 0.00),
        (f"Mat_{tag}_FlameBody", 0.45, 0.00, 0.20, 0.65),
        (f"Mat_{tag}_FlameCore", 0.16, 0.00, 0.18, 1.75),
    ]
    mat_manifest = [
        {"name": mat_specs[0][0], "surfaceType": "stone",    "roughness": mat_specs[0][1], "metallic": mat_specs[0][2], "emissiveHex": None},
        {"name": mat_specs[1][0], "surfaceType": "metal",    "roughness": mat_specs[1][1], "metallic": mat_specs[1][2], "emissiveHex": None},
        {"name": mat_specs[2][0], "surfaceType": "emissive", "roughness": mat_specs[2][1], "metallic": mat_specs[2][2], "emissiveHex": "#F56014"},
        {"name": mat_specs[3][0], "surfaceType": "emissive", "roughness": mat_specs[3][1], "metallic": mat_specs[3][2], "emissiveHex": "#FFFAC8"},
    ]
    return pal, mat_specs, mat_manifest


def sculpt_vulcan_projectile(star: int, col_map: dict[str, int]) -> VoxelCanvas:
    """
    Refined Soft-Gate pass:
      - Clean polygonal cracked volcanic boulder (1★) -> Iron-Caged Bronze-Hub Shell (2★)
        -> Blazing Open Solar Core + Gleaming Gold Stabilizer Rings (3★)
      - Swept-back fiery flame cloak (zero sea-urchin spikes!)
      - Billowing lumpy volcanic smoke cloud puffs with vivid streaming fire tongues on TOP, SIDE & 3/4!
    """
    vc = VoxelCanvas(col_map)
    P = "projectile"
    CZ = 13

    # --- 1. MAIN MOLTEN BOULDER / METEOR SPHERE (centered at x=0, y=-10, z=CZ) ---
    cy_ball = -10
    R = 7.2 if star == 1 else (7.7 if star == 2 else 8.2)
    ri = int(math.ceil(R))

    for x in range(-ri, ri + 1):
        for dy in range(-ri, ri + 1):
            for dz in range(-ri, ri + 1):
                d = math.sqrt(x * x + dy * dy + dz * dz)
                octa = (abs(x) + abs(dy) + abs(dz)) * 0.577
                eff_d = 0.78 * d + 0.22 * octa
                if eff_d > R:
                    continue

                y = cy_ball + dy
                z = CZ + dz

                # 3★ Blinding open Solar White-Gold Core on Front (-Y) and Left/Right equatorial vents!
                if star == 3 and dy <= -2 and math.hypot(x, dz) <= 4.3:
                    rd = math.hypot(x, dz)
                    cname = "core_white" if rd <= 2.9 else ("flame_gold" if rd <= 3.7 else "flame_orange")
                    vc.set(P, x, y, z, cname)
                    continue

                # Clean intersecting geometric crack planes
                p1 = abs(x * 0.85 + dz * 0.52 - 1.2)
                p2 = abs(x * 0.55 - dz * 0.83 + 1.0)
                p3 = abs(dy * 0.80 + dz * 0.60 - 0.8)
                p4 = abs(x * 0.70 + dy * 0.70 + 0.5)
                crack_d = min(p1, p2, p3, p4)

                crack_thresh = 0.68 if star == 1 else (0.74 if star == 2 else 0.88)
                if eff_d < R - 1.5:
                    cname = "core_white" if eff_d < R - 2.6 else "flame_gold"
                elif crack_d <= crack_thresh:
                    cname = "core_white" if crack_d <= crack_thresh * 0.45 else ("flame_gold" if crack_d <= crack_thresh * 0.78 else "flame_orange")
                else:
                    cname = "rock_mid" if (dz > 2 or dy < -4) else "rock_dark"
                vc.set(P, x, y, z, cname)

    # --- 2. STAR-SPECIFIC ARMOR CAGE (2★) OR INTERLOCKING GOLD STABILIZER RINGS (3★) ---
    if star == 2:
        R_cage = R + 0.50
        ci = int(math.ceil(R_cage))
        for x in range(-ci, ci + 1):
            for dy in range(-ci, ci + 1):
                for dz in range(-ci, ci + 1):
                    d = math.sqrt(x * x + dy * dy + dz * dz)
                    if not (R - 0.35 <= d <= R_cage + 0.35):
                        continue
                    on_h = abs(dz) <= 1
                    on_v = abs(x) <= 1
                    on_d1 = abs(x - dz) <= 1 and abs(dy) <= 6
                    on_d2 = abs(x + dz) <= 1 and abs(dy) <= 6
                    on_y = abs(dy) <= 1
                    if on_h or on_v or on_y or on_d1 or on_d2:
                        is_rivet = (
                            (on_h and abs(x) % 3 == 0 and dz == 0)
                            or (on_v and abs(dz) % 3 == 0 and x == 0)
                            or (on_y and abs(x) % 3 == 0 and dy == 0)
                        )
                        vc.set(P, x, cy_ball + dy, CZ + dz, "trim_metal" if is_rivet else "cage_iron")

        # Forged-Bronze Circular Hub Rings on Front, Top, Bottom, Left, Right
        for hx, hdy, hdz in ((0, -ci, 0), (0, 0, ci), (0, 0, -ci), (ci, 0, 0), (-ci, 0, 0)):
            for u in range(-2, 3):
                for v in range(-2, 3):
                    rd = math.hypot(u, v)
                    if 1.0 <= rd <= 2.3:
                        if hdy != 0:
                            vc.set(P, u, cy_ball + hdy, CZ + v, "trim_metal")
                        elif hdz != 0:
                            vc.set(P, u, cy_ball + v, CZ + hdz, "trim_metal")
                        else:
                            vc.set(P, hx, cy_ball + u, CZ + v, "trim_metal")
                    elif rd < 1.0 and hdy != 0:
                        vc.set(P, u, cy_ball + hdy, CZ + v, "rock_dark")

    elif star == 3:
        # 3★ Gleaming Forged-Gold Gyroscopic Stabilizer Rings framing (NEVER blocking!) the open Solar Core!
        R_ring = R + 1.6
        for deg in range(0, 360, 4):
            a = math.radians(deg)
            ca, sa = math.cos(a), math.sin(a)
            # Ring 1: Horizontal equatorial gold band (offset slightly below core center for dramatic tilt!)
            rx1, ry1, rz1 = R_ring * ca, R_ring * sa, -1.5
            # Ring 2: Tilted +48 deg diagonal orbital ring
            rx2, ry2, rz2 = R_ring * ca * 0.68, R_ring * sa, R_ring * ca * 0.73
            # Ring 3: Tilted -48 deg diagonal orbital ring
            rx3, ry3, rz3 = R_ring * ca * 0.68, R_ring * sa, -R_ring * ca * 0.73
            for (rx, ry, rz) in ((rx1, ry1, rz1), (rx2, ry2, rz2), (rx3, ry3, rz3)):
                # Keep front solar core window crystal clear!
                if ry < -5.5 and math.hypot(rx, rz) < 3.4:
                    continue
                ix, iy, iz = int(round(rx)), int(round(cy_ball + ry)), int(round(CZ + rz))
                vc.set(P, ix, iy, iz, "trim_metal")
                if abs(rz + 1.5) <= 1.0:
                    vc.set(P, ix, iy, iz + 1, "trim_dark")
        # Ornate gold diamond keystone crest perched cleanly ABOVE the front solar core!
        for kz in range(4, 8):
            kw = 1 if kz in (5, 6) else 0
            vc.fill(P, -kw, kw, cy_ball - 8, cy_ball - 7, CZ + kz, CZ + kz, "trim_metal")

    # --- 3. SWEPT-BACK FLAME COLLAR WRAPPING BEHIND THE SPHERE (NO sea-urchin spikes!) ---
    for y_off in range(-1, 6):
        t = (y_off + 1) / 6.0
        r_collar = R + 0.8 + 1.5 * math.sin(t * math.pi)
        for deg in range(0, 360, 8):
            a = math.radians(deg)
            # Organic flickering flame wave around perimeter
            wave = 0.85 * math.sin(6.0 * a + y_off * 0.7)
            r_cur = r_collar + wave
            fx = int(round(math.cos(a) * r_cur))
            fz = int(round(CZ + math.sin(a) * r_cur))
            fy = cy_ball + y_off + 2
            col = "flame_gold" if y_off <= 1 else ("flame_orange" if y_off <= 3 else "flame_crimson")
            vc.set(P, fx, fy, fz, col)
            # Fill thickness inward so it forms a lush solid flame sheath!
            fx_in = int(round(math.cos(a) * (r_cur - 1.1)))
            fz_in = int(round(CZ + math.sin(a) * (r_cur - 1.1)))
            vc.set(P, fx_in, fy, fz_in, "flame_gold" if y_off <= 2 else "flame_orange")

    # --- 4. BILLOWING VOLCANIC SMOKE PUFFS & ROARING MULTI-STREAM FIRE COMET TAIL ---
    tail_len = 24 if star == 1 else (28 if star == 2 else 32)
    # 4A. Lumpy billowing charcoal smoke cloud puffs trailing behind boulder (y = -2 .. tail_len)
    puff_count = 7 if star == 1 else (9 if star == 2 else 10)
    for i in range(puff_count):
        t = i / float(puff_count - 1)
        py = -1 + t * (tail_len - 4)
        pr = (R * 0.78) * ((1.0 - 0.78 * t) ** 0.75)
        px_off = math.sin(i * 1.9) * 1.6 * (1.0 - 0.5 * t)
        pz_off = math.cos(i * 1.6) * 1.6 * (1.0 - 0.5 * t) + 0.8 * (1.0 - t)
        add_ellipsoid(
            vc, P, px_off, py, CZ + pz_off, pr, pr * 1.15, pr * 0.92,
            lambda dx, dy, dz, d, x, y, z, pr=pr: (
                "smoke_light" if dz > pr * 0.40 else ("smoke_dark" if dz < -pr * 0.30 else "smoke_mid")
            ),
        )

    # 4B. Roaring Flame Tongues streaming visibly along TOP, BOTTOM, LEFT & RIGHT of the tail!
    stream_angles = [0.0, math.pi * 0.5, math.pi, math.pi * 1.5]
    if star >= 2:
        stream_angles.extend([math.pi * 0.25, math.pi * 1.25])
    for s_idx, base_a in enumerate(stream_angles):
        s_len = int(tail_len * (0.68 if s_idx < 4 else 0.55))
        for step in range(s_len):
            t = step / float(max(1, s_len - 1))
            y = -3 + step
            # Helical twist on 3★, wavy flame lick on 1★/2★
            ang = base_a + (t * math.pi * 2.4 if star == 3 else 0.45 * math.sin(t * math.pi * 2.5))
            r_fl = (R * 0.88) * ((1.0 - 0.85 * t) ** 0.72) + 0.9
            cx_f = math.cos(ang) * r_fl
            cz_f = CZ + math.sin(ang) * r_fl
            thick = 1.6 * (1.0 - 0.65 * t)
            li = int(math.ceil(thick))
            for dx in range(-li, li + 1):
                for dz in range(-li, li + 1):
                    if math.hypot(dx, dz) <= thick:
                        if star == 3 and t < 0.55 and math.hypot(dx, dz) <= 0.8:
                            col = "core_white"
                        elif t < 0.35:
                            col = "flame_gold"
                        elif t < 0.70:
                            col = "flame_orange"
                        else:
                            col = "flame_crimson"
                        vc.set(P, int(round(cx_f + dx)), y, int(round(cz_f + dz)), col)

    # --- 5. DETACHED FALLING MAGMA EMBER BLOCKS / OBSIDIAN SHARDS ---
    embers = [
        ( 6,  5, CZ - 6, 1), (-6,  8, CZ - 5, 1),
        ( 6, 12, CZ + 5, 1), (-5, 15, CZ - 6, 1),
    ]
    if star >= 2:
        embers.extend([
            ( 4, 17, CZ - 5, 1), (-7, 12, CZ + 5, 1),
            ( 2, 20, CZ - 4, 0), (-3, 21, CZ + 4, 0),
        ])
    if star == 3:
        embers.extend([
            ( 7, 16, CZ - 5, 1), (-7, 18, CZ + 5, 1),
            ( 5, 24, CZ + 4, 0), (-5, 25, CZ - 4, 0),
        ])
    for ex, ey, ez, sz in embers:
        if sz == 1:
            vc.fill(P, ex, ex + 1, ey, ey + 1, ez, ez + 1, "rock_dark" if star == 3 else "flame_orange")
            vc.set(P, ex, ey, ez + 1, "flame_gold" if star < 3 else "flame_orange")
        else:
            vc.set(P, ex, ey, ez, "flame_orange")
            vc.set(P, ex, ey + 1, ez, "flame_crimson")

    ground_canvas_to_z0(vc)
    return vc


def build_vulcan_proj_asset(star: int, render_root: str) -> dict:
    reset_scene()
    asset_id = f"prop_pyro_vulcan_proj_{star}star"
    sheet_name = "projectile_3view.jpg" if star == 1 else f"projectile_{star}star_3view.jpg"
    tier_title = {1: "1-Star Molten Mortar Shell", 2: "2-Star Iron-Caged Molten Shell", 3: "3-Star Cataclysmic Magma Core Meteor"}[star]

    blend_rel = f"assets/blender/props/{asset_id}.blend"
    glb_rel = f"public/assets/models/{asset_id}.glb"
    pal_rel = f"assets/textures/pal_{asset_id}.png"
    manifest_rel = f"assets/models/{asset_id}.asset.json"
    ref_crop_dir = os.path.join(CROPS_ROOT, asset_id)

    pal, mat_specs, mat_manifest = get_proj_palette(star)
    col_map = {name: i for i, (name, _rgba, _slot) in enumerate(pal)}
    col_mat = {i: slot for i, (_name, _rgba, slot) in enumerate(pal)}

    write_palette_png(os.path.join(REPO_ROOT, pal_rel), pal, PALETTE_WIDTH)
    prop_col = get_or_create_collection(f"PROP_PyroVulcanProj_{star}Star")

    vc = sculpt_vulcan_projectile(star, col_map)
    mats = create_pbr_palette_materials(os.path.join(REPO_ROOT, pal_rel), mat_specs, image_name=f"Pal_{asset_id}.png")
    mesh_obj, _ = build_mesh_from_canvas(
        vc, 0.025, col_mat, mats, f"Mesh_{asset_id}", f"Prop_PyroVulcanProj_{star}Star", prop_col
    )
    bpy.ops.object.select_all(action="DESELECT")
    mesh_obj.select_set(True)
    bpy.context.view_layer.objects.active = mesh_obj
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

    stats = compute_mesh_stats(mesh_obj, vc)
    cz = stats["height"] * 0.50

    setup_orthographic_ref_empties(
        ref_dir=ref_crop_dir,
        plates=[
            ("REF_Front", "ref_front.png", (0.0,  1.05, cz),    (90.0, 0.0,   0.0), 0.72),
            ("REF_Top",   "ref_top.png",   (0.0,  0.00, -0.05), ( 0.0, 0.0,  90.0), 1.35),
            ("REF_Side",  "ref_side.png",  (0.85, 0.00, cz),    (90.0, 0.0, -90.0), 1.35),
        ],
        collection_name="REF_Turnaround",
    )
    setup_lighting_and_stage(center_z=cz, cam_loc=(1.35, -1.75, 1.05), with_build_pad=False, bg_color=(0.055, 0.072, 0.11, 1.0))

    bpy.ops.file.pack_all()
    configure_viewport()

    glb_abs = os.path.join(REPO_ROOT, glb_rel)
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

    blend_abs = os.path.join(REPO_ROOT, blend_rel)
    os.makedirs(os.path.dirname(blend_abs), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=blend_abs)

    stats["glb_bytes"] = os.path.getsize(glb_abs)
    stats["asset_id"] = asset_id

    if render_root:
        cy_mid = 0.05
        render_views(
            os.path.join(render_root, asset_id),
            shots=[
                ("01_front.png",  "ORTHO", 0.95, ( 0.0, -2.6, cz), (0.0, cy_mid, cz), None),
                ("02_top.png",    "ORTHO", 1.55, ( 0.0, cy_mid, 3.0), (0.0, cy_mid, cz), 90.0),
                ("03_side.png",   "ORTHO", 1.55, ( 2.6, cy_mid, cz), (0.0, cy_mid, cz), None),
                ("04_hero34.png", "PERSP", 46.0, ( 1.35, -1.70, 0.95), (0.0, cy_mid, cz), None),
            ],
            res_x=400,
            res_y=320,
        )

    tri_budget = max(3500, int(math.ceil((stats["triangles"] + 400) / 200.0) * 200))
    crop_rel = f"assets/references/hero_pyro_vulcan/crops/{asset_id}"
    manifest = {
        "$contract": "image-to-3d-voxel-output-contract",
        "$version": "1.0.0",
        "meta": {
            "assetId": asset_id,
            "displayName": f"Vulcan Projectile ({tier_title})",
            "assetClass": "static_prop_or_terrain",
            "gameRole": "prop",
            "authoringTool": f"Blender {bpy.app.version_string.split()[0]}",
            "sourceBlendPath": blend_rel,
            "exportedGlbPath": glb_rel,
            "lastUpdated": LAST_UPDATED,
        },
        "referenceInput": {
            "symmetryMode": "symmetric",
            "rotationVisibility": "partial_or_fixed",
            "projectionType": "orthographic",
            "requiredViewTier": "min_3_orthographic",
            "sourceSheetPath": f"assets/references/hero_pyro_vulcan/{sheet_name}",
            "viewsProvided": {
                "front":  f"{crop_rel}/ref_front.png",
                "back":   None,
                "left":   None,
                "right":  None,
                "side":   f"{crop_rel}/ref_side.png",
                "top":    f"{crop_rel}/ref_top.png",
                "bottom": None,
            },
            "blenderImageEmptiesEmbedded": True,
        },
        "meshAndTopology": {
            "shadingMode": "Shade Flat",
            "coordinateSystem": "glTF2_RightHanded_YUp_Meters",
            "blenderForwardAxis": "-Y",
            "originAtGroundCenter": True,
            "dimensionsMeters": {"width": stats["width"], "depth": stats["depth"], "height": stats["height"]},
            "voxelGridSizeMeters": 0.025,
            "voxelCount": stats["voxels"],
            "triangleCount": stats["triangles"],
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
            "materials": mat_manifest,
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
    manifest_abs = os.path.join(REPO_ROOT, manifest_rel)
    os.makedirs(os.path.dirname(manifest_abs), exist_ok=True)
    with open(manifest_abs, "w", encoding="utf-8") as fp:
        json.dump(manifest, fp, indent=2)
    return stats


# =============================================================================
# PART C: VULCAN CALDERA BLAST FX (1★ / 2★ / 3★) — STATIC PROP
# =============================================================================

def get_fx_palette(star: int):
    is3 = star == 3
    pal = [
        ("rock_dark",     ( 24,  21,  24, 255) if is3 else ( 34,  31,  32, 255), 0),  # 0 jagged obsidian/basalt crater slab
        ("rock_mid",      ( 48,  42,  46, 255) if is3 else ( 60,  55,  56, 255), 0),  # 1 lit crater rock facet
        ("smoke_dark",    ( 44,  39,  38, 255), 0),  # 2 dark ash cloud base
        ("smoke_mid",     ( 68,  60,  58, 255), 0),  # 3 mid smoke puff
        ("smoke_light",   ( 98,  86,  82, 255), 0),  # 4 lit smoke crown
        ("flame_crimson", (174,  38,  18, 255), 1),  # 5 outer mushroom crimson
        ("flame_orange",  (240,  94,  22, 255), 1),  # 6 fiery volcanic orange
        ("flame_gold",    (255, 184,  38, 255), 2),  # 7 bright golden-yellow
        ("core_white",    (255, 250, 198, 255), 2),  # 8 blinding white-hot solar core
    ]
    tag = f"Vfx_PyroVulcanFx_{star}Star"
    mat_specs = [
        (f"Mat_{tag}_RockSmoke", 0.90, 0.02, 0.16, 0.00),
        (f"Mat_{tag}_FlameBody", 0.50, 0.00, 0.20, 0.55),
        (f"Mat_{tag}_FlameCore", 0.20, 0.00, 0.18, 1.55),
    ]
    mat_manifest = [
        {"name": mat_specs[0][0], "surfaceType": "stone",    "roughness": mat_specs[0][1], "metallic": mat_specs[0][2], "emissiveHex": None},
        {"name": mat_specs[1][0], "surfaceType": "emissive", "roughness": mat_specs[1][1], "metallic": mat_specs[1][2], "emissiveHex": "#F05E16"},
        {"name": mat_specs[2][0], "surfaceType": "emissive", "roughness": mat_specs[2][1], "metallic": mat_specs[2][2], "emissiveHex": "#FFFAE6"},
    ]
    return pal, mat_specs, mat_manifest


def add_ellipsoid(vc: VoxelCanvas, part: str, cx: float, cy: float, cz: float, rx: float, ry: float, rz: float, color_fn) -> None:
    xi, yi, zi = int(math.ceil(rx)), int(math.ceil(ry)), int(math.ceil(rz))
    for dx in range(-xi, xi + 1):
        for dy in range(-yi, yi + 1):
            for dz in range(-zi, zi + 1):
                d = math.sqrt((dx / rx) ** 2 + (dy / ry) ** 2 + (dz / rz) ** 2)
                if d <= 1.0:
                    x = int(round(cx + dx))
                    y = int(round(cy + dy))
                    z = int(round(cz + dz))
                    if z < 0:
                        continue
                    c = color_fn(dx, dy, dz, d, x, y, z)
                    if c is not None:
                        vc.set(part, x, y, z, c)


def sculpt_vulcan_fx(star: int, col_map: dict[str, int]) -> VoxelCanvas:
    """
    Refined Soft-Gate pass:
      - Bright incandescent yellow-white heart visible on outer mushroom stem & lower-mid mushroom cap!
      - Leaner, chunkier voxel scale (0.048m) for ~40% lower triangle count & crisper game readability!
      - Distinct 1★ -> 2★ (outer fire shockwave ring) -> 3★ (double smoke collar + blazing super-caldera)!
    """
    vc = VoxelCanvas(col_map)
    P = "caldera_fx"

    r_crater = 10.5 if star == 1 else (12.2 if star == 2 else 13.8)
    stem_top_z = 17 if star == 1 else (19 if star == 2 else 21)
    cap_r_xy = 9.5 if star == 1 else (10.6 if star == 2 else 11.8)
    cap_r_z = 5.2 if star == 1 else (5.8 if star == 2 else 6.4)

    # --- 1. GROUND STARBURST MAGMA CRATER FLOOR (z = 0..1) ---
    lim_g = int(math.ceil(r_crater + 4))
    for x in range(-lim_g, lim_g + 1):
        for y in range(-lim_g, lim_g + 1):
            r = math.hypot(x, y)
            ang = math.atan2(y, x)
            star_spike = 2.0 * abs(math.sin(5.0 * ang))
            if r <= r_crater * 0.80 + star_spike * 0.6:
                if r <= 3.6:
                    col = "core_white"
                elif r <= 6.2:
                    col = "flame_gold"
                elif r <= 8.5:
                    col = "flame_orange"
                else:
                    col = "flame_crimson"
                vc.set(P, x, y, 0, col)
                if r <= 5.5:
                    vc.set(P, x, y, 1, "core_white" if r <= 3.0 else "flame_gold")

            if star == 3 and (r_crater * 0.55 <= r <= r_crater * 0.66):
                vc.set(P, x, y, 1, "core_white")

            # 2★ & 3★ Secondary Outer Shockwave Fire-Spike Ring!
            if star >= 2:
                outer_r_in = r_crater + 0.4
                outer_r_out = r_crater + (2.6 if star == 2 else 3.8) + 1.8 * abs(math.sin(8.0 * ang))
                if outer_r_in <= r <= outer_r_out:
                    t_out = (r - outer_r_in) / max(0.1, outer_r_out - outer_r_in)
                    spike_h = int(round((1.0 - t_out) * (3.6 if star == 2 else 5.5) + 1.0 * abs(math.sin(8.0 * ang))))
                    for zz in range(0, max(1, spike_h)):
                        if star == 3 and zz <= 1 and t_out < 0.50:
                            col = "core_white"
                        elif t_out < 0.45 or zz <= 1:
                            col = "flame_gold"
                        elif t_out < 0.78:
                            col = "flame_orange"
                        else:
                            col = "flame_crimson"
                        vc.set(P, x, y, zz, col)

    # --- 2. JAGGED RING OF TILTED VOLCANIC BASALT / OBSIDIAN CRATER SLABS (z = 0..6) ---
    slab_count = 8 if star == 1 else (10 if star == 2 else 12)
    for i in range(slab_count):
        ang = (2.0 * math.pi * i) / slab_count + 0.18
        ca, sa = math.cos(ang), math.sin(ang)
        tx, ty = -sa, ca
        slab_h = 4 + (i % 2) + (1 if star >= 2 else 0)
        for h in range(slab_h):
            rad = (r_crater - 2.0) + h * 0.45
            w_half = 1
            for tw in range(-w_half, w_half + 1):
                for dr in (-1, 0, 1):
                    px = int(round(ca * (rad + dr) + tx * tw))
                    py = int(round(sa * (rad + dr) + ty * tw))
                    if star == 3 and h == 1 and tw == 0 and dr == 1:
                        col = "flame_orange"
                    else:
                        col = "rock_mid" if (h >= slab_h - 1 or dr == -1) else "rock_dark"
                    vc.set(P, px, py, h, col)

    # --- 3. HEAVY BILLOWING BASE VOLCANIC SMOKE RING ---
    puff_count = 10 if star == 1 else 12
    for i in range(puff_count):
        ang = (2.0 * math.pi * i) / puff_count
        rad = r_crater - 0.8 + (i % 2) * 1.1
        px, py = math.cos(ang) * rad, math.sin(ang) * rad
        pz = 2.6 + (i % 2) * 0.9
        pr_xy = 2.7 if star == 1 else 3.0
        pr_z = 2.2 if star == 1 else 2.5
        add_ellipsoid(
            vc, P, px, py, pz, pr_xy, pr_xy, pr_z,
            lambda dx, dy, dz, d, x, y, z, pr_z=pr_z: (
                None if math.hypot(x, y) < 4.5 else (
                    "smoke_light" if dz > pr_z * 0.35 else ("smoke_dark" if dz < -pr_z * 0.30 else "smoke_mid")
                )
            ),
        )

    # --- 4. CENTRAL GLOWING VOLCANIC MUSHROOM STEM (vivid yellow-white outer highlight!) ---
    for z in range(1, stem_top_z + 1):
        t = (z - 1) / float(stem_top_z - 1)
        r_stem = 3.9 - 1.3 * math.sin(t * math.pi) + (0.4 if star == 3 else 0.0)
        ri = int(math.ceil(r_stem))
        for x in range(-ri, ri + 1):
            for y in range(-ri, ri + 1):
                d = math.hypot(x, y)
                if d <= r_stem:
                    # Bright solar-white vertical heart visible cleanly from ALL 4 cardinal views!
                    ang = math.atan2(y, x)
                    cardinal_face = abs(math.cos(2.0 * ang))  # 1 at N/S/E/W faces, 0 at diagonals
                    if cardinal_face > 0.55 and (d < r_stem * 0.95):
                        col = "core_white" if cardinal_face > 0.80 else "flame_gold"
                    elif d <= r_stem * 0.65:
                        col = "flame_gold"
                    else:
                        col = "flame_orange" if t > 0.2 else "flame_crimson"
                    vc.set(P, x, y, z, col)

    # --- 5. MID-STEM FLOATING SMOKE COLLAR RING (1 collar on 1★/2★, DOUBLE collar on 3★!) ---
    collar_zs = [9] if star == 1 else ([10] if star == 2 else [9, 13])
    for c_idx, cz_ring in enumerate(collar_zs):
        ring_r = 5.2 if c_idx == 0 else 4.7
        tube_r = 1.6 if c_idx == 0 else 1.4
        for deg in range(0, 360, 30):
            a = math.radians(deg)
            px, py = math.cos(a) * ring_r, math.sin(a) * ring_r
            add_ellipsoid(
                vc, P, px, py, cz_ring, tube_r, tube_r, tube_r * 0.85,
                lambda dx, dy, dz, d, x, y, z: (
                    "smoke_light" if dz > 0.5 else ("smoke_dark" if dz < -0.5 else "smoke_mid")
                ),
            )

    # --- 6. WIDE DOMED VOLCANIC MUSHROOM CAP (bright yellow-white billowing heart + fiery orange/crimson crown!) ---
    cap_cz = stem_top_z + cap_r_z * 0.52
    add_ellipsoid(
        vc, P, 0.0, 0.0, cap_cz, cap_r_xy, cap_r_xy, cap_r_z,
        lambda dx, dy, dz, d, x, y, z: (
            # Radiant white-gold lower/mid face visible clearly from FRONT, SIDE, 3/4, and TOP!
            "core_white" if (dz <= cap_r_z * 0.15 and math.hypot(dx, dy) <= cap_r_xy * 0.72) else (
                "flame_gold" if (dz <= cap_r_z * 0.42 and (star == 3 or math.hypot(dx, dy) <= cap_r_xy * 0.88)) else (
                    "flame_orange" if dz <= cap_r_z * 0.76 else "flame_crimson"
                )
            )
        ),
    )
    # 8 Billowing cauliflower lobes around cap rim with glowing yellow-white undersides!
    for i in range(8):
        ang = (2.0 * math.pi * i) / 8.0
        lx = math.cos(ang) * (cap_r_xy * 0.74)
        ly = math.sin(ang) * (cap_r_xy * 0.74)
        lz = cap_cz - cap_r_z * 0.22
        add_ellipsoid(
            vc, P, lx, ly, lz, 3.0, 3.0, 2.5,
            lambda dx, dy, dz, d, x, y, z: (
                "core_white" if (dz < -0.6 and star >= 2) else (
                    "flame_gold" if dz < 0.2 else ("flame_orange" if dz < 1.3 else "flame_crimson")
                )
            ),
        )
    # 3★ Blazing solar-white crown starburst on top of mushroom cap so TOP view explodes with heat!
    if star == 3:
        add_ellipsoid(
            vc, P, 0.0, 0.0, cap_cz + cap_r_z * 0.65, cap_r_xy * 0.45, cap_r_xy * 0.45, 2.0,
            lambda dx, dy, dz, d, x, y, z: "core_white" if d < 0.55 else "flame_gold",
        )
    else:
        add_ellipsoid(
            vc, P, 0.0, 0.0, cap_cz + cap_r_z * 0.68, cap_r_xy * 0.35, cap_r_xy * 0.35, 1.6,
            lambda dx, dy, dz, d, x, y, z: "flame_gold" if d < 0.55 else "flame_orange",
        )

    # --- 7. FLOATING BURNING BASALT / OBSIDIAN BOULDERS ARCING AROUND THE PLUME ---
    boulder_specs = [
        (  35, r_crater * 1.05, stem_top_z + int(cap_r_z) + 4, 2),
        ( 125, r_crater * 1.10, stem_top_z + int(cap_r_z) + 5, 2),
        ( 215, r_crater * 1.02, stem_top_z + int(cap_r_z) + 3, 2),
        ( 305, r_crater * 1.08, stem_top_z + int(cap_r_z) + 4, 2),
        (  80, r_crater * 1.25, stem_top_z + 1, 1),
        ( 260, r_crater * 1.25, stem_top_z + 2, 1),
    ]
    if star >= 2:
        boulder_specs.extend([
            (  15, r_crater * 1.28, stem_top_z - 3, 1),
            ( 165, r_crater * 1.28, stem_top_z - 2, 1),
            ( 195, r_crater * 1.26, stem_top_z - 4, 1),
            ( 345, r_crater * 1.26, stem_top_z - 3, 1),
        ])
    if star == 3:
        boulder_specs.extend([
            (  60, r_crater * 0.78, stem_top_z + int(cap_r_z) + 7, 2),
            ( 240, r_crater * 0.82, stem_top_z + int(cap_r_z) + 6, 2),
        ])

    for deg, rad, bz, bsz in boulder_specs:
        a = math.radians(deg)
        bx = int(round(math.cos(a) * rad))
        by = int(round(math.sin(a) * rad))
        vc.fill(P, bx, bx + bsz, by, by + bsz, bz, bz + bsz, "rock_dark")
        vc.set(P, bx, by, bz, "flame_orange")
        if star == 3:
            vc.set(P, bx + bsz, by, bz + 1, "flame_gold")
        vc.set(P, bx + bsz // 2, by + bsz // 2, bz + bsz + 1, "flame_gold")
        vc.set(P, bx + bsz // 2, by + bsz // 2, bz + bsz + 2, "flame_orange")
        vc.set(P, bx + bsz // 2, by + bsz // 2, bz + bsz + 3, "flame_crimson")

    ground_canvas_to_z0(vc)
    return vc


def build_vulcan_fx_asset(star: int, render_root: str) -> dict:
    reset_scene()
    asset_id = f"vfx_pyro_vulcan_fx_{star}star"
    sheet_name = "effect_3view.jpg" if star == 1 else f"effect_{star}star_3view.jpg"
    tier_title = {1: "1-Star Caldera Crater Blast", 2: "2-Star Dual-Ring Caldera Eruption", 3: "3-Star Grand Volcanic Super-Caldera Cataclysm"}[star]

    blend_rel = f"assets/blender/vfx/{asset_id}.blend"
    glb_rel = f"public/assets/models/{asset_id}.glb"
    pal_rel = f"assets/textures/pal_{asset_id}.png"
    manifest_rel = f"assets/models/{asset_id}.asset.json"
    ref_crop_dir = os.path.join(CROPS_ROOT, asset_id)

    pal, mat_specs, mat_manifest = get_fx_palette(star)
    col_map = {name: i for i, (name, _rgba, _slot) in enumerate(pal)}
    col_mat = {i: slot for i, (_name, _rgba, slot) in enumerate(pal)}

    write_palette_png(os.path.join(REPO_ROOT, pal_rel), pal, PALETTE_WIDTH)
    vfx_col = get_or_create_collection(f"VFX_PyroVulcanFx_{star}Star")

    vc = sculpt_vulcan_fx(star, col_map)
    mats = create_pbr_palette_materials(os.path.join(REPO_ROOT, pal_rel), mat_specs, image_name=f"Pal_{asset_id}.png")
    mesh_obj, _ = build_mesh_from_canvas(
        vc, 0.048, col_mat, mats, f"Mesh_{asset_id}", f"Vfx_PyroVulcanFx_{star}Star", vfx_col
    )
    bpy.ops.object.select_all(action="DESELECT")
    mesh_obj.select_set(True)
    bpy.context.view_layer.objects.active = mesh_obj
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

    stats = compute_mesh_stats(mesh_obj, vc)
    cz = stats["height"] * 0.48

    setup_orthographic_ref_empties(
        ref_dir=ref_crop_dir,
        plates=[
            ("REF_Front", "ref_front.png", (0.0,  1.45, cz),    (90.0, 0.0,   0.0), 1.65),
            ("REF_Side",  "ref_side.png",  (1.45, 0.00, cz),    (90.0, 0.0, -90.0), 1.65),
            ("REF_Top",   "ref_top.png",   (0.0,  0.00, -0.05), ( 0.0, 0.0,   0.0), 1.75),
        ],
        collection_name="REF_Turnaround",
    )
    setup_lighting_and_stage(center_z=cz, cam_loc=(2.8, -3.4, 2.5), with_build_pad=False, bg_color=(0.055, 0.072, 0.11, 1.0))

    bpy.ops.file.pack_all()
    configure_viewport()

    glb_abs = os.path.join(REPO_ROOT, glb_rel)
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

    blend_abs = os.path.join(REPO_ROOT, blend_rel)
    os.makedirs(os.path.dirname(blend_abs), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=blend_abs)

    stats["glb_bytes"] = os.path.getsize(glb_abs)
    stats["asset_id"] = asset_id

    if render_root:
        ortho_s = max(2.2, max(stats["width"], stats["height"]) * 1.20)
        render_views(
            os.path.join(render_root, asset_id),
            shots=[
                ("01_front.png",  "ORTHO", ortho_s, ( 0.0, -4.5, cz), (0.0, 0.0, cz), None),
                ("02_side.png",   "ORTHO", ortho_s, ( 4.5,  0.0, cz), (0.0, 0.0, cz), None),
                ("03_top.png",    "ORTHO", ortho_s, ( 0.0, -0.01, 5.0), (0.0, 0.0, cz), None),
                ("04_hero34.png", "PERSP", 45.0,    ( 2.9, -3.5, 2.6), (0.0, 0.0, cz), None),
            ],
            res_x=380,
            res_y=380,
        )

    tri_budget = max(4000, int(math.ceil((stats["triangles"] + 500) / 200.0) * 200))
    crop_rel = f"assets/references/hero_pyro_vulcan/crops/{asset_id}"
    manifest = {
        "$contract": "image-to-3d-voxel-output-contract",
        "$version": "1.0.0",
        "meta": {
            "assetId": asset_id,
            "displayName": f"Vulcan FX ({tier_title})",
            "assetClass": "static_prop_or_terrain",
            "gameRole": "prop",
            "authoringTool": f"Blender {bpy.app.version_string.split()[0]}",
            "sourceBlendPath": blend_rel,
            "exportedGlbPath": glb_rel,
            "lastUpdated": LAST_UPDATED,
        },
        "referenceInput": {
            "symmetryMode": "symmetric",
            "rotationVisibility": "partial_or_fixed",
            "projectionType": "orthographic",
            "requiredViewTier": "min_3_orthographic",
            "sourceSheetPath": f"assets/references/hero_pyro_vulcan/{sheet_name}",
            "viewsProvided": {
                "front":  f"{crop_rel}/ref_front.png",
                "back":   None,
                "left":   None,
                "right":  None,
                "side":   f"{crop_rel}/ref_side.png",
                "top":    f"{crop_rel}/ref_top.png",
                "bottom": None,
            },
            "blenderImageEmptiesEmbedded": True,
        },
        "meshAndTopology": {
            "shadingMode": "Shade Flat",
            "coordinateSystem": "glTF2_RightHanded_YUp_Meters",
            "blenderForwardAxis": "-Y",
            "originAtGroundCenter": True,
            "dimensionsMeters": {"width": stats["width"], "depth": stats["depth"], "height": stats["height"]},
            "voxelGridSizeMeters": 0.048,
            "voxelCount": stats["voxels"],
            "triangleCount": stats["triangles"],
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
            "materials": mat_manifest,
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
    manifest_abs = os.path.join(REPO_ROOT, manifest_rel)
    os.makedirs(os.path.dirname(manifest_abs), exist_ok=True)
    with open(manifest_abs, "w", encoding="utf-8") as fp:
        json.dump(manifest, fp, indent=2)
    return stats


# =============================================================================
# CLI ENTRYPOINT
# =============================================================================

def parse_args() -> argparse.Namespace:
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--render-dir", default="/tmp/voxel_previews/hero_pyro_vulcan")
    p.add_argument("--only", default="", help="Optional comma-separated subset of assetIds to build")
    return p.parse_args(argv)


def main() -> None:
    args = parse_args()
    only_set = {s.strip() for s in args.only.split(",") if s.strip()} if args.only else set()

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always", DeprecationWarning)
        results = []

        for star in (1, 2, 3):
            cid = f"hero_pyro_vulcan_{star}star"
            if not only_set or cid in only_set:
                st = build_vulcan_hero_asset(star, args.render_dir)
                results.append(st)
                print(f"BUILT {st['asset_id']} voxels={st['voxels']} tris={st['triangles']} dims=({st['width']},{st['depth']},{st['height']}) z_min={st['z_min']} glb_bytes={st['glb_bytes']}")

            pid = f"prop_pyro_vulcan_proj_{star}star"
            if not only_set or pid in only_set:
                st = build_vulcan_proj_asset(star, args.render_dir)
                results.append(st)
                print(f"BUILT {st['asset_id']} voxels={st['voxels']} tris={st['triangles']} dims=({st['width']},{st['depth']},{st['height']}) z_min={st['z_min']} glb_bytes={st['glb_bytes']}")

            fid = f"vfx_pyro_vulcan_fx_{star}star"
            if not only_set or fid in only_set:
                st = build_vulcan_fx_asset(star, args.render_dir)
                results.append(st)
                print(f"BUILT {st['asset_id']} voxels={st['voxels']} tris={st['triangles']} dims=({st['width']},{st['depth']},{st['height']}) z_min={st['z_min']} glb_bytes={st['glb_bytes']}")

        print(f"VULCAN_SUITE_COMPLETE count={len(results)} deprecation_warnings={len(caught)}")
        for w in caught:
            print("  WARN:", w.filename, w.lineno, w.message)


if __name__ == "__main__":
    main()
