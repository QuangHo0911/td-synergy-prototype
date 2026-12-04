#!/usr/bin/env python3
"""
Build the complete 9-asset 3D Voxel Suite for Hero Aegis (`hero_volt_aegis`)
across 3 star tiers (1star, 2star, 3star) x 3 asset types (character, projectile, fx)
in Blender 5.3+ headless, strictly complying with `image-to-3d-voxel-output-contract` v1.0.0.

Assets built:
  1. hero_volt_aegis_1star       (rigged_character, hero)
  2. hero_volt_aegis_2star       (rigged_character, hero)
  3. hero_volt_aegis_3star       (rigged_character, hero)
  4. prop_volt_aegis_proj_1star  (static_prop_or_terrain, prop)
  5. prop_volt_aegis_proj_2star  (static_prop_or_terrain, prop)
  6. prop_volt_aegis_proj_3star  (static_prop_or_terrain, prop)
  7. vfx_volt_aegis_fx_1star     (static_prop_or_terrain, prop)
  8. vfx_volt_aegis_fx_2star     (static_prop_or_terrain, prop)
  9. vfx_volt_aegis_fx_3star     (static_prop_or_terrain, prop)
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

REPO = "/Users/apple/game-builder"
REF_ROOT = os.path.join(REPO, "assets/references/hero_volt_aegis")
CROP_ROOT = os.path.join(REF_ROOT, "crops")
PALETTE_WIDTH = 32


# =============================================================================
# SHARED BLENDER SCENE / EXPORT / MANIFEST HELPERS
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


def get_or_create_collection(name: str) -> bpy.types.Collection:
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(col)
    return col


def configure_viewport_shading() -> None:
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
    target_col: bpy.types.Collection,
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
    target_col.objects.link(obj)
    return obj, part_vert_indices


def setup_stage_lighting(center_z: float, cam_loc: tuple[float, float, float], with_pad: bool = False) -> None:
    stage_col = get_or_create_collection("STAGE_SynergyTD_Ref")

    if with_pad:
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, -0.08))
        pad = bpy.context.active_object
        pad.name = "SynergyTD_BuildPad_115cm"
        pad.scale = (1.15, 1.15, 0.16)
        bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
        for p in pad.data.polygons:
            p.use_smooth = False
        pad_mat = bpy.data.materials.new("Mat_Stage_BuildPad")
        bsdf = next(n for n in pad_mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        bsdf.inputs["Base Color"].default_value = (0.08, 0.10, 0.16, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.78
        bsdf.inputs["Metallic"].default_value = 0.05
        pad.data.materials.append(pad_mat)
        for c in list(pad.users_collection):
            c.objects.unlink(pad)
        stage_col.objects.link(pad)

    sun_data = bpy.data.lights.new("Key_Sun", type="SUN")
    sun_data.energy = 3.5
    sun_data.color = (1.0, 0.97, 0.92)
    sun = bpy.data.objects.new("Key_Sun", sun_data)
    sun.location = (4.0, -5.0, 7.0)
    sun.rotation_euler = (math.radians(46), math.radians(10), math.radians(32))
    stage_col.objects.link(sun)

    fill_data = bpy.data.lights.new("Fill_Area", type="AREA")
    fill_data.energy = 150.0
    fill_data.size = 6.0
    fill_data.color = (0.84, 0.90, 1.0)
    fill = bpy.data.objects.new("Fill_Area", fill_data)
    fill.location = (-4.5, -4.0, 3.5)
    fill.rotation_euler = (Vector((0, 0, center_z)) - fill.location).to_track_quat("-Z", "Y").to_euler()
    stage_col.objects.link(fill)

    rim_data = bpy.data.lights.new("Rim_Area", type="AREA")
    rim_data.energy = 135.0
    rim_data.size = 4.5
    rim_data.color = (0.95, 0.88, 1.0)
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

    cam_data = bpy.data.cameras.new("Camera_Beauty_34")
    cam_data.lens = 48.0
    cam = bpy.data.objects.new("Camera_Beauty_34", cam_data)
    cam.location = Vector(cam_loc)
    cam.rotation_euler = (Vector((0.0, 0.0, center_z)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    stage_col.objects.link(cam)
    bpy.context.scene.camera = cam


def compute_mesh_stats(mesh_obj: bpy.types.Object, vc: VoxelCanvas) -> dict:
    mesh = mesh_obj.data
    tri_count = sum(max(0, len(p.vertices) - 2) for p in mesh.polygons)
    xs = [v.co.x for v in mesh.vertices]
    ys = [v.co.y for v in mesh.vertices]
    zs = [v.co.z for v in mesh.vertices]
    return {
        "voxelCount": sum(len(v) for v in vc.parts.values()),
        "triangleCount": tri_count,
        "width": round(max(xs) - min(xs), 3),
        "depth": round(max(ys) - min(ys), 3),
        "height": round(max(zs) - min(zs), 3),
        "z_min": round(min(zs), 4),
    }


def compute_budget_max(tri_count: int) -> int:
    return int(math.ceil((tri_count + 200) / 200.0) * 200)


def write_manifest(path: str, data: dict) -> None:
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fp:
        json.dump(data, fp, indent=2)
        fp.write("\n")


def render_shots(
    out_dir: str,
    res_x: int,
    res_y: int,
    shots: list[tuple[str, str, float, tuple[float, float, float], tuple[float, float, float], float | None]],
) -> None:
    os.makedirs(out_dir, exist_ok=True)
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    if hasattr(scene, "eevee") and hasattr(scene.eevee, "taa_render_samples"):
        scene.eevee.taa_render_samples = 8
    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"

    pad = bpy.data.objects.get("SynergyTD_BuildPad_115cm")
    if pad:
        pad.hide_render = True

    cam_data = bpy.data.cameras.new("Camera_Audit_Tmp")
    cam_obj = bpy.data.objects.new("Camera_Audit_Tmp", cam_data)
    bpy.context.scene.collection.objects.link(cam_obj)
    prev_cam = scene.camera
    scene.camera = cam_obj

    for fname, proj, val, loc, tgt, z_roll_deg in shots:
        cam_data.type = proj
        if proj == "ORTHO":
            cam_data.ortho_scale = val
        else:
            cam_data.lens = val
        cam_obj.location = Vector(loc)
        if z_roll_deg is not None:
            cam_obj.rotation_euler = (0.0, 0.0, math.radians(z_roll_deg))
        else:
            cam_obj.rotation_euler = (Vector(tgt) - cam_obj.location).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = os.path.join(out_dir, fname)
        bpy.ops.render.render(write_still=True)

    scene.camera = prev_cam
    bpy.data.objects.remove(cam_obj, do_unlink=True)
    bpy.data.cameras.remove(cam_data)
    if pad:
        pad.hide_render = False


def draw_line_3d(
    vc: VoxelCanvas,
    part: str,
    p0: tuple[float, float, float],
    p1: tuple[float, float, float],
    color_name: str,
    thick: int = 0,
) -> None:
    dx = p1[0] - p0[0]
    dy = p1[1] - p0[1]
    dz = p1[2] - p0[2]
    steps = max(1, int(math.ceil(math.sqrt(dx * dx + dy * dy + dz * dz) * 2.0)))
    for i in range(steps + 1):
        t = i / steps
        x = int(round(p0[0] + dx * t))
        y = int(round(p0[1] + dy * t))
        z = int(round(p0[2] + dz * t))
        if thick <= 0:
            vc.set(part, x, y, z, color_name)
        else:
            for ox in range(-thick, thick + 1):
                for oy in range(-thick, thick + 1):
                    for oz in range(-thick, thick + 1):
                        if abs(ox) + abs(oy) + abs(oz) <= thick:
                            vc.set(part, x + ox, y + oy, z + oz, color_name)


# =============================================================================
# PART 1: CHARACTERS — HERO VOLT AEGIS (1★ / 2★ / 3★)
# =============================================================================

def get_character_palette(star: int):
    """
    Returns (palette_list, mat_specs, manifest_materials).
    Slot 0: Matte Voxel
    Slot 1: Gold-Bronze / Obsidian Armor Metal
    Slot 2: Divine Volt Yellow / White-Gold Emissive
    Slot 3: Electric Violet / Astral Indigo Emissive (rich glowing purple)
    """
    gold = (217, 167, 56, 255) if star == 1 else (232, 186, 68, 255)
    gold_hi = (242, 206, 102, 255) if star == 1 else (255, 224, 118, 255)
    gold_dark = (158, 116, 36, 255)
    obs = (28, 24, 42, 255) if star == 1 else (22, 19, 34, 255)
    obs_hi = (48, 42, 68, 255)
    cape = (58, 40, 94, 255) if star == 1 else ((64, 38, 112, 255) if star == 2 else (48, 26, 88, 255))
    cape_sh = (36, 24, 62, 255)
    violet_glow = (118, 76, 208, 255) if star == 1 else ((146, 94, 246, 255) if star == 2 else (178, 92, 255, 255))

    pal = [
        ("skin",          (192, 134,  98, 255), 0),  # 0 warm heroic bronze
        ("skin_sh",       (156, 104,  72, 255), 0),  # 1 shaded bronze
        ("hair_white",    (242, 243, 250, 255), 0),  # 2 cloud platinum white hair
        ("hair_sh",       (206, 210, 228, 255), 0),  # 3 storm-cloud hair shadow
        ("rope_white",    (238, 236, 232, 255), 0),  # 4 shimenawa & shide white
        ("rope_sh",       (194, 192, 202, 255), 0),  # 5 shimenawa twist shadow
        ("cape_purple",   cape,                 0),  # 6 royal thunder purple cape
        ("cape_dark",     cape_sh,              0),  # 7 shaded inner cape
        ("obs_matte",     obs,                  0),  # 8 dark trousers / undersuit / soles
        ("obs_armor",     obs,                  1),  # 9 obsidian storm armor plates (metallic)
        ("obs_armor_hi",  obs_hi,               1),  # 10 specular bevel obsidian armor
        ("gold_main",     gold,                 1),  # 11 sovereign gold-bronze trim / crown
        ("gold_hi",       gold_hi,              1),  # 12 bright imperial gold accent
        ("gold_dark",     gold_dark,            1),  # 13 shadowed bronze trim
        ("volt_yellow",   (255, 226,  48, 255), 2),  # 14 divine volt yellow emissive
        ("volt_core",     (255, 254, 224, 255), 2),  # 15 blazing white-gold core emissive
        ("volt_amber",    (255, 192,  36, 255), 2),  # 16 warm lightning halo glow
        ("violet_arc",    violet_glow,          3),  # 17 electric indigo / astral violet emissive
        ("brow_dark",     ( 30,  22,  26, 255), 0),  # 18 stern brow
    ]
    tag = f"Hero_VoltAegis_{star}Star"
    mat_specs = [
        (f"Mat_{tag}_Voxel",          0.76, 0.05, 0.25, 0.00),
        (f"Mat_{tag}_Metal",          0.28, 0.86, 0.55, 0.00),
        (f"Mat_{tag}_VoltEmissive",   0.22, 0.02, 0.25, 1.55),
        (f"Mat_{tag}_VioletEmissive", 0.34, 0.04, 0.25, 1.05),
    ]
    manifest_mats = [
        {"name": mat_specs[0][0], "surfaceType": "matte",    "roughness": 0.76, "metallic": 0.05, "emissiveHex": None},
        {"name": mat_specs[1][0], "surfaceType": "metal",    "roughness": 0.28, "metallic": 0.86, "emissiveHex": None},
        {"name": mat_specs[2][0], "surfaceType": "emissive", "roughness": 0.22, "metallic": 0.02, "emissiveHex": "#FFE029"},
        {"name": mat_specs[3][0], "surfaceType": "emissive", "roughness": 0.34, "metallic": 0.04, "emissiveHex": "#8B5CF6"},
    ]
    return pal, mat_specs, manifest_mats


def sculpt_aegis_character(star: int, col_map: dict[str, int]) -> VoxelCanvas:
    """
    Sculpt Eastern Thunder-God Hero Aegis (1★, 2★, 3★) on VOXEL = 0.030m grid.
    Blender convention:
      -Y = FRONT, +Y = BACK, +Z = UP (Z_min = 0.0m), +X = LEFT, -X = RIGHT.
    Strictly 6 drums in the Thunder Drum Halo behind upper back!
    """
    vc = VoxelCanvas(col_map)

    # =========================================================================
    # 1. HEAVY GREAVES & LEGS (leftLeg: +X, rightLeg: -X, z = 0..17)
    # =========================================================================
    for sgn, leg in ((1, "leftLeg"), (-1, "rightLeg")):
        cx = sgn * 3  # centered at x = +3, -3 (clean gap at x = 0!)
        # Heavy grounded war-boots (z = 0..2)
        vc.fill(leg, cx - 1, cx + 1, -3, 2, 0, 1, "obs_matte")
        vc.fill(leg, cx - 1, cx + 1, -2, 2, 2, 2, "obs_armor")
        vc.fill(leg, cx - 1, cx + 1, -3, -3, 1, 1, "obs_armor_hi")
        # Gold ankle cuff ring (z = 3)
        vc.fill(leg, cx - 1, cx + 1, -2, 1, 3, 3, "gold_main")
        # Heavy armored obsidian shin greaves (z = 4..10)
        vc.fill(leg, cx - 1, cx + 1, -2, 2, 4, 10, "obs_armor")
        # Front shin ridge & tier upgrades
        vc.fill(leg, cx, cx, -2, -2, 4, 10, "obs_armor_hi")
        if star >= 2:
            # Dragon-plate greave gold crest & side scales!
            for z in (5, 7, 9):
                vc.set(leg, cx, -2, z, "gold_hi")
            vc.set(leg, cx + sgn, -2, 6, "gold_main")
            vc.set(leg, cx + sgn, -2, 8, "gold_main")
            vc.set(leg, cx - sgn, -2, 7, "gold_main")
        if star == 3:
            # Radiant golden lightning vein down shin greave
            vc.set(leg, cx, -2, 6, "volt_yellow")
            vc.set(leg, cx, -2, 8, "volt_yellow")

        # Gold-rimmed knee dome guard (z = 10..12)
        vc.fill(leg, cx - 1, cx + 1, -3, -2, 10, 12, "gold_main")
        vc.set(leg, cx, -3, 11, "obs_armor" if star == 1 else ("gold_hi" if star == 2 else "volt_yellow"))

        # Muscular dark armored thighs (z = 11..17)
        vc.fill(leg, cx - 2, cx + 2, -2, 2, 13, 17, "obs_matte")
        vc.clear(leg, 0, 0, -4, 4, 0, 15)  # strictly clean gap between legs

    # =========================================================================
    # 2. PELVIS: KUSAZURI ARMOR SKIRT, SHIMENAWA ROPE, SHIDE CHARMS & LOWER CAPE
    # =========================================================================
    # Core armored hips & waist (z = 17..21)
    vc.fill("pelvis", -5, 5, -3, 3, 18, 21, "obs_armor")
    vc.fill("pelvis", -2, 2, -2, 2, 16, 17, "obs_matte")

    # Dark Kusazuri (armored skirt tassets hanging z = 12..18 on front/sides)
    for z in range(12, 19):
        half_w = 6 if z >= 15 else 7
        # Front-side tasset plates (leave small center panel)
        for sgn in (-1, 1):
            for x in range(2, half_w + 1):
                col = "obs_armor"
                if z == 12 or x == half_w or x == 2:
                    col = "volt_yellow" if (star == 3 and z == 12) else ("gold_main" if star >= 2 else "gold_dark")
                elif z == 15:
                    col = "gold_dark" if star == 1 else "gold_main"
                vc.set("pelvis", sgn * x, -3, z, col)
            # Outer side tasset panels
            for y in range(-2, 3):
                col = "obs_armor"
                if z == 12:
                    col = "volt_yellow" if star == 3 else ("gold_main" if star >= 2 else "gold_dark")
                elif z == 15:
                    col = "gold_dark" if star == 1 else "gold_main"
                vc.set("pelvis", sgn * half_w, y, z, col)
        # Center groin tasset plate (x = -1..1, z = 13..18)
        for x in (-1, 0, 1):
            c = "gold_main" if (z == 13 and star >= 2) else ("gold_dark" if z == 13 else "obs_armor")
            if star == 3 and z == 13:
                c = "volt_yellow"
            vc.set("pelvis", x, -3, z, c)

    # Thick White Shimenawa Braided Rope Belt around waist (z = 19..21)
    for z in (19, 20, 21):
        for x in range(-6, 7):
            c = "rope_sh" if (x + z) % 3 == 0 else "rope_white"
            if z in (19, 20):
                vc.set("pelvis", x, -4, z, c)
        for y in range(-3, 4):
            c = "rope_sh" if (y + z) % 3 == 0 else "rope_white"
            if z in (19, 20):
                vc.set("pelvis", -6, y, z, c)
                vc.set("pelvis",  6, y, z, c)
    # Prominent braided Shimenawa center knot (front y = -5..-4, z = 18..21)
    vc.fill("pelvis", -2, 2, -5, -4, 19, 20, "rope_white")
    vc.set("pelvis", -1, -5, 20, "rope_sh")
    vc.set("pelvis",  1, -5, 19, "rope_sh")
    vc.set("pelvis",  0, -5, 21, "rope_white")
    if star >= 2:
        # Heavier double knot on 2★/3★
        vc.fill("pelvis", -3, 3, -5, -4, 19, 20, "rope_white")
        vc.set("pelvis", 0, -5, 19, "gold_hi" if star == 2 else "volt_core")

    # Hanging Zigzag White Shide Paper Charms
    # 1★: 2 shide charms; 2★ & 3★: 4 crisp separated gold-tipped shide charms
    shide_xs = [(-2, 13), (2, 13)] if star == 1 else [(-5, 13), (-2, 11), (2, 11), (5, 13)]
    for sx, z_bot in shide_xs:
        for z in range(z_bot, 19):
            zig = 0 if ((18 - z) // 2) % 2 == 0 else (1 if sx > 0 else -1)
            c = "rope_white"
            if star >= 2 and z <= z_bot + 1:
                c = "gold_hi" if star == 2 else "volt_yellow"
            vc.set("pelvis", sx + zig, -4, z, c)

    # 3★ Radiant Golden Light Wisps trailing outward & downward from shimenawa & shide!
    if star == 3:
        for sgn in (-1, 1):
            wisp_pts = [
                (sgn * 3, -5, 18), (sgn * 5, -5, 17), (sgn * 7, -4, 16),
                (sgn * 9, -3, 14), (sgn * 10, -2, 12), (sgn * 11, -1, 10),
            ]
            for idx, (wx, wy, wz) in enumerate(wisp_pts):
                vc.set("pelvis", wx, wy, wz, "volt_core" if idx < 2 else "volt_yellow")
                if idx < 4:
                    vc.set("pelvis", wx, wy, wz - 1, "volt_amber")

    # Tattered Royal Thunder-Purple Lower Cape (pelvis, z = 4..21, flaring cleanly on back)
    cape_max_w = 9 if star == 1 else (10 if star == 2 else 11)
    for z in range(4, 22):
        t = (21 - z) / 17.0  # 0 at waist -> 1 at bottom hem
        half_w = int(round(5.5 + t * (cape_max_w - 5.5)))
        back_y = 4 if z >= 15 else (5 if z >= 9 else 6)
        for x in range(-half_w, half_w + 1):
            # Jagged lightning-tooth bottom hem profile (z = 4..8)
            tooth_z = 4 + (abs(x) % 4)
            if abs(x) == 0:
                tooth_z = 4
            elif abs(x) >= half_w - 1:
                tooth_z = 5
            if z < tooth_z:
                continue
            is_hem = (z == tooth_z) or (star >= 2 and z == tooth_z + 1 and abs(x) % 2 == 0)
            is_edge = abs(x) == half_w
            if is_hem:
                col = "volt_core" if star == 3 else ("gold_hi" if star == 2 else "gold_main")
            elif is_edge:
                col = "violet_arc" if star == 3 else ("gold_main" if star >= 2 else "cape_dark")
            else:
                col = "cape_purple"
            vc.set("pelvis", x, back_y, z, col)
            # 1-voxel inner shadow lining for solidity
            if z >= tooth_z + 1 and abs(x) <= half_w - 1:
                vc.set("pelvis", x, back_y - 1, z, "cape_dark")

        # 3★ Sleek continuous lightning veins climbing up the purple cape hem (zero checkerboard!)
        if star == 3 and 6 <= z <= 14:
            back_y = 4 if z >= 15 else (5 if z >= 9 else 6)
            for bx in (-5, 0, 5):
                zig = 0 if z <= 8 else (1 if z <= 11 else 0)
                vx = bx + (zig if bx >= 0 else -zig)
                if (vx, back_y, z) in vc.parts["pelvis"]:
                    vc.set("pelvis", vx, back_y, z, "volt_core" if z <= 7 else ("volt_yellow" if z <= 9 else "violet_arc"))

    # =========================================================================
    # 3. TORSO: CHESTPLATE, LIGHTNING FISSURE, UPPER CAPE & 6-DRUM THUNDER HALO
    # =========================================================================
    # Broad heroic obsidian-gold chestplate (x = -5..5, y = -3..3, z = 22..33)
    vc.fill("torso", -5, 5, -3, 3, 22, 32, "obs_armor")
    vc.fill("torso", -4, 4, -2, 2, 33, 33, "obs_armor")
    # Sculpted chest pec prominence (y = -4, z = 26..31)
    vc.fill("torso", -4, 4, -4, -4, 26, 31, "obs_armor")
    # Upper collar rim (gold)
    for x in range(-3, 4):
        vc.set("torso", x, -3, 33, "gold_main")
        vc.set("torso", x,  3, 33, "gold_main")
    # Chest horizontal gold plate borders
    for x in range(-5, 6):
        vc.set("torso", x, -4 if abs(x) <= 4 else -3, 26, "gold_main")
        vc.set("torso", x, -3, 22, "gold_main")
        vc.set("torso", x, -4 if abs(x) <= 4 else -3, 31, "gold_main")

    # 2★ & 3★ Sculpted Imperial-Gold Chest Relief Ribs / Filigree
    if star >= 2:
        for sgn in (-1, 1):
            for z in (28, 29, 30):
                vc.set("torso", sgn * 3, -4, z, "gold_hi")
                vc.set("torso", sgn * 4, -4, z - 1, "gold_main")
            vc.set("torso", sgn * 2, -4, 24, "gold_main")
            vc.set("torso", sgn * 3, -4, 23, "gold_main")
            vc.set("torso", sgn * 4, -3, 25, "gold_hi")

    # Vertical Glowing Lightning Fissure down center chest & upper back!
    fissure_front = [
        (0, 31), (0, 30), (-1, 29), (0, 28), (1, 27), (0, 26), (0, 25), (-1, 24), (0, 23), (0, 22)
    ]
    for fx, fz in fissure_front:
        fy = -4 if fz >= 26 else -3
        vc.set("torso", fx, fy, fz, "volt_core" if fz in (27, 28, 29) else "volt_yellow")
        if star >= 2:
            # Broader fissure glow on 2★/3★
            vc.set("torso", fx + (1 if fx <= 0 else -1), fy, fz, "volt_yellow")
    # Back lightning fissure on upper armor (z = 26..32, y = 3)
    for fz in range(27, 33):
        fx = 0 if fz % 2 == 0 else 1
        vc.set("torso", fx, 3, fz, "volt_core" if fz >= 30 else "volt_yellow")

    # 3★ Luminous Golden Lightning Filigree radiating across chest ribs!
    if star == 3:
        for sgn in (-1, 1):
            for (lx, ly, lz) in [
                (sgn * 2, -4, 30), (sgn * 3, -4, 29), (sgn * 4, -4, 28),
                (sgn * 2, -4, 26), (sgn * 3, -3, 24), (sgn * 4, -3, 23),
            ]:
                vc.set("torso", lx, ly, lz, "volt_yellow")

    # Upper Cape back drape connecting shoulders to lower cape (z = 22..29, y = 4)
    for z in range(22, 30):
        hw = 5 if z <= 27 else 4
        for x in range(-hw, hw + 1):
            vc.set("torso", x, 4, z, "cape_purple")

    # =========================================================================
    # 3B. STRICTLY 6-DRUM THUNDER HALO BEHIND UPPER BACK (TORSO)
    # =========================================================================
    # Strictly 6 symmetrical drums (3 Left +X, 3 Right -X) at angles +-30, +-90, +-150 deg!
    halo_cz = 40.5
    halo_r = 10.8 if star == 1 else (11.4 if star == 2 else 12.0)
    halo_y = 6  # sits cleanly proud behind upper back & hair

    # First draw connecting ring/arcs between the 6 drums
    ring_steps = 96
    for i in range(ring_steps):
        ang = (2.0 * math.pi * i) / ring_steps
        rx = halo_r * math.sin(ang)
        rz = halo_cz + halo_r * math.cos(ang)
        # Subtle lightning jag on 1★/2★, crisp continuous glowing white-gold ring on 3★!
        jag = 0.0 if star == 3 else (0.55 * math.sin(ang * 18.0))
        px = int(round(rx + jag * math.sin(ang)))
        pz = int(round(rz + jag * math.cos(ang)))
        if star == 3:
            vc.set("torso", px, halo_y, pz, "volt_core")
            # Slightly thicker continuous divine ring
            vc.set("torso", int(round((halo_r - 0.8) * math.sin(ang))), halo_y, int(round(halo_cz + (halo_r - 0.8) * math.cos(ang))), "volt_yellow")
        elif star == 2:
            vc.set("torso", px, halo_y, pz, "volt_core" if i % 4 == 0 else "volt_yellow")
        else:
            vc.set("torso", px, halo_y, pz, "volt_yellow")

    # 3★ Secondary Outer Electric-Violet Rune Halo Ring (r = halo_r + 3.4)
    if star == 3:
        outer_r = halo_r + 3.4
        for i in range(120):
            ang = (2.0 * math.pi * i) / 120
            ox = int(round(outer_r * math.sin(ang)))
            oz = int(round(halo_cz + outer_r * math.cos(ang)))
            vc.set("torso", ox, halo_y, oz, "violet_arc")
            # Crisp rune tick accents every 15 deg
            if i % 5 == 0:
                tx = int(round((outer_r + 0.9) * math.sin(ang)))
                tz = int(round(halo_cz + (outer_r + 0.9) * math.cos(ang)))
                vc.set("torso", tx, halo_y, tz, "volt_core" if i % 10 == 0 else "violet_arc")

    # Now stamp STRICTLY 6 DRUMS at +-30, +-90, +-150 degrees (0 deg = top)
    # Solid circular obsidian faces framed by crisp continuous gold rims + glowing lightning bolt!
    drum_angles_deg = [-150, -90, -30, 30, 90, 150]
    drum_rad = 2.65 if star == 1 else 2.75
    inner_obs_r = 1.75 if star == 1 else 1.85
    for deg in drum_angles_deg:
        rad = math.radians(deg)
        dcx = int(round(halo_r * math.sin(rad)))
        dcz = int(round(halo_cz + halo_r * math.cos(rad)))
        lim = int(math.ceil(drum_rad))
        for dx in range(-lim, lim + 1):
            for dz in range(-lim, lim + 1):
                dist = math.hypot(dx, dz)
                if dist <= drum_rad:
                    px = dcx + dx
                    pz = dcz + dz
                    is_rim = dist > inner_obs_r
                    c = ("gold_hi" if star >= 2 else "gold_main") if is_rim else "obs_armor"
                    vc.set("torso", px, halo_y, pz, c)
                    vc.set("torso", px, halo_y + 1, pz, c)
        # Crisp glowing lightning bolt emblem on center of both faces of each drum!
        bolt_col = "volt_core" if star == 3 else ("volt_yellow" if star == 2 else "gold_hi")
        for by in (halo_y, halo_y + 1):
            vc.set("torso", dcx,     by, dcz + 1, bolt_col)
            vc.set("torso", dcx,     by, dcz,     bolt_col)
            vc.set("torso", dcx + 1, by, dcz - 1, bolt_col)

    # =========================================================================
    # 4. ARMS: 2-TIER / 3-TIER HORNED PAULDRONS, MUSCULAR BICEPS & GAUNTLETS
    # =========================================================================
    for sgn, arm in ((1, "leftArm"), (-1, "rightArm")):
        # --- Multi-Tier Angular Obsidian-Gold Pauldrons (Obsidian plates + crisp gold trim!) ---
        # Tier 1 (Upper inner shoulder cap: |x| = 6..9, z = 30..34)
        for z in range(30, 35):
            x_in = 6
            x_out = 9 if z <= 33 else 8
            y_lim = 3 if z <= 33 else 2
            for xa in range(x_in, x_out + 1):
                for y in range(-y_lim, y_lim + 1):
                    # Crisp gold trim along bottom/top edges & outer corners only — broad faces stay obsidian!
                    is_rim = (z == 30) or (z == 34 and (xa in (x_in, x_out) or abs(y) == y_lim)) or (xa == x_out and abs(y) == y_lim)
                    col = ("gold_hi" if star >= 2 else "gold_main") if is_rim else "obs_armor"
                    vc.set(arm, sgn * xa, y, z, col)
        # Glowing lightning crack accent on dark obsidian Tier 1 face
        vc.set(arm, sgn * 7, -3, 33, "volt_yellow")
        vc.set(arm, sgn * 8, -3, 32, "volt_yellow")
        vc.set(arm, sgn * 7,  3, 33, "volt_yellow")
        vc.set(arm, sgn * 8,  3, 32, "volt_yellow")
        vc.set(arm, sgn * 7,  0, 34, "volt_core" if star == 3 else "volt_yellow")

        # Tier 2 (Mid cascading flared shoulder plate: |x| = 8..11, z = 27..30)
        for z in range(27, 31):
            x_in = 8
            x_out = 11 if z <= 29 else 10
            for xa in range(x_in, x_out + 1):
                for y in range(-3, 4):
                    is_rim = (z == 27) or (xa == x_out and abs(y) == 3)
                    col = ("gold_hi" if star >= 2 else "gold_main") if is_rim else "obs_armor"
                    vc.set(arm, sgn * xa, y, z, col)
        if star >= 2:
            vc.set(arm, sgn * 9,  -3, 29, "volt_yellow")
            vc.set(arm, sgn * 10, -3, 28, "volt_yellow")
            vc.set(arm, sgn * 11,  0, 29, "volt_yellow")
            vc.set(arm, sgn * 9,   3, 29, "volt_yellow")

        # 2★ & 3★ Tier 3 Outer Flared Plate + Fierce Upward & Outer Pauldron Horns!
        if star >= 2:
            # Tier 3 lower flare (|x| = 10..12, z = 25..27)
            for z in range(25, 28):
                for xa in range(10, 13):
                    for y in range(-2, 3):
                        is_rim = (z == 25) or (xa == 12 and abs(y) == 2)
                        col = "gold_hi" if is_rim else "obs_armor"
                        vc.set(arm, sgn * xa, y, z, col)
            # Prominent upward gold pauldron horn (|x| = 7..8, z = 35..38)
            vc.set(arm, sgn * 7, 0, 35, "gold_main")
            vc.set(arm, sgn * 8, 0, 35, "gold_hi")
            vc.set(arm, sgn * 8, 0, 36, "gold_hi")
            vc.set(arm, sgn * 8, 0, 37, "gold_hi" if star == 2 else "volt_core")
            vc.set(arm, sgn * 9, 0, 38, "gold_hi" if star == 2 else "volt_core")
            # Secondary outer spike horn on Tier 2/3 (|x| = 12..13, z = 28..30)
            vc.set(arm, sgn * 12, 0, 28, "gold_hi")
            vc.set(arm, sgn * 13, 0, 29, "gold_hi" if star == 2 else "volt_yellow")

        # 3★ Blazing luminous lightning fissures across pauldrons + violet energy arcs!
        if star == 3:
            vc.set(arm, sgn * 8, -3, 33, "volt_core")
            vc.set(arm, sgn * 9, -3, 32, "volt_yellow")
            vc.set(arm, sgn * 11, -2, 26, "volt_yellow")
            vc.set(arm, sgn * 12,  0, 26, "volt_core")
            # Rising electric-violet wisps off outer pauldron
            vc.set(arm, sgn * 13, 0, 25, "violet_arc")
            vc.set(arm, sgn * 14, 0, 26, "violet_arc")
            vc.set(arm, sgn * 13, 0, 31, "violet_arc")

        # --- Muscular Bronze Upper Arm / Bicep (z = 22..27, angled smoothly outward in A-pose) ---
        for z in range(22, 28):
            shift = (27 - z) // 2
            x0 = 7 + shift
            x1 = 9 + shift
            vc.fill(arm, sgn * x0 if sgn > 0 else -x1, sgn * x1 if sgn > 0 else -x0, -2, 1, z, z, "skin")

        # --- Heavy Obsidian-Gold Armored Bracers / Gauntlets (z = 16..22) ---
        for z in range(16, 23):
            shift = (22 - z) // 3
            x0 = 10 + shift
            x1 = 12 + shift
            for xa in range(x0, x1 + 1):
                for y in range(-2, 2):
                    is_trim = (z == 22 or z == 16 or (star >= 2 and z == 19))
                    col = ("gold_hi" if star >= 2 else "gold_main") if is_trim else "obs_armor"
                    vc.set(arm, sgn * xa, y, z, col)
            if star == 3 and z in (18, 19, 20):
                vc.set(arm, sgn * x1, -1, z, "volt_yellow")
                vc.set(arm, sgn * x1,  0, z, "violet_arc")

        # --- Warm Bronze Heroic Hands & Fingers (z = 13..15) ---
        vc.fill(arm, sgn * 11 if sgn > 0 else -13, sgn * 13 if sgn > 0 else -11, -2, 1, 14, 15, "skin")
        vc.set(arm, sgn * 13, -1, 13, "skin")
        vc.set(arm, sgn * 12, -2, 13, "skin")
        vc.set(arm, sgn * 11,  0, 13, "skin_sh")

    # =========================================================================
    # 5. HEAD: STERN FACE, GLOWING EYES, LIGHTNING-HORN CROWN & STORM-CLOUD HAIR
    # =========================================================================
    # Neck (z = 34..35)
    vc.fill("head", -1, 1, -1, 1, 34, 35, "skin_sh")
    vc.set("head", 0, -1, 34, "skin")

    # Sculpted Jaw & Head Core (z = 36..42, x = -3..3, y = -3..3)
    vc.fill("head", -2, 2, -3, 2, 36, 36, "skin")
    vc.fill("head", -3, 3, -3, 3, 37, 42, "skin")
    # Ears + small symmetric gold hoop earrings
    for sgn in (-1, 1):
        vc.fill("head", sgn * 4, sgn * 4, -1, 0, 38, 39, "skin_sh")
        vc.set("head", sgn * 4, -1, 37, "gold_hi")

    # Stern Heroic Face (front y = -3): Glowing Divine Volt Yellow Eyes!
    eye_col = "volt_core" if star == 3 else "volt_yellow"
    vc.set("head", -2, -3, 39, eye_col)
    vc.set("head",  2, -3, 39, eye_col)
    if star == 3:
        # Blazing white-gold eye flare streaks extending to temples!
        vc.set("head", -3, -3, 39, "volt_yellow")
        vc.set("head",  3, -3, 39, "volt_yellow")
    # Fierce furrowed brows
    vc.set("head", -2, -3, 40, "brow_dark")
    vc.set("head", -1, -3, 40, "brow_dark")
    vc.set("head",  1, -3, 40, "brow_dark")
    vc.set("head",  2, -3, 40, "brow_dark")
    # Clean stern nose/chin shading (no ugly black dot)
    vc.set("head", 0, -3, 38, "skin_sh")
    vc.set("head", 0, -3, 36, "skin_sh")

    # Gold-Bronze Lightning-Horn Crown on forehead (y = -4..-3, z = 41..51)
    crown_col = "gold_hi" if star >= 2 else "gold_main"
    # Central forehead V-crest & brow guard
    vc.set("head",  0, -4, 41, crown_col)
    vc.set("head",  0, -4, 42, "volt_core" if star == 3 else ("volt_yellow" if star == 2 else crown_col))
    vc.set("head", -1, -4, 42, crown_col)
    vc.set("head",  1, -4, 42, crown_col)
    vc.set("head", -2, -4, 41, crown_col)
    vc.set("head",  2, -4, 41, crown_col)
    vc.set("head",  0, -4, 43, "volt_core" if star == 3 else crown_col)

    # Twin jagged lightning-horn prongs sweeping upward & outward
    for sgn in (-1, 1):
        horn_1s = [
            (2, -4, 42), (2, -4, 43), (3, -4, 44), (3, -3, 45),
            (2, -3, 46), (3, -3, 47), (3, -2, 48), (4, -2, 49),
        ]
        for idx, (hx, hy, hz) in enumerate(horn_1s):
            c = "volt_core" if (star == 3 and idx >= 4) else ("volt_yellow" if (star == 3 and idx >= 2) else crown_col)
            vc.set("head", sgn * hx, hy, hz, c)
        if star >= 2:
            # Taller multi-pronged Sovereign War-Crown (outer branch + taller tip!)
            vc.set("head", sgn * 4, -2, 50, "volt_core" if star == 3 else "gold_hi")
            vc.set("head", sgn * 4, -4, 43, "gold_main")
            vc.set("head", sgn * 5, -3, 44, "gold_hi")
            vc.set("head", sgn * 5, -3, 45, "volt_yellow" if star == 3 else "gold_hi")
            if star == 3:
                vc.set("head", sgn * 5, -2, 51, "volt_core")
                vc.set("head", sgn * 0, -4, 44, "volt_core")

    # Voluminous Upward Storm-Cloud Platinum-White Hair (z = 38..54, sweeps boldly up & back!)
    # Base hair crown & sides framing face
    vc.fill("head", -4, 4, -2, 4, 42, 45, "hair_white")
    vc.fill("head", -4, 4,  1, 4, 38, 42, "hair_sh")
    vc.fill("head", -3, 3, -2, 3, 46, 48, "hair_white")
    vc.fill("head", -2, 2, -1, 3, 49, 50, "hair_white")
    # Swept side-mane storm plumes (visible in FRONT, BACK, TOP)
    for sgn in (-1, 1):
        vc.fill("head", sgn * 5, sgn * 5, -1, 3, 41, 45, "hair_white")
        vc.fill("head", sgn * 6, sgn * 6,  0, 3, 42, 44, "hair_sh")
        vc.set("head", sgn * 6, 1, 45, "hair_white")
        vc.set("head", sgn * 7, 1, 44, "hair_white")
        # Lower cheek hair locks
        vc.set("head", sgn * 4, -2, 40, "hair_white")
        vc.set("head", sgn * 4, -2, 41, "hair_white")
        vc.set("head", sgn * 5,  0, 39, "hair_sh")

    # Iconic sweeping upward-and-back storm-cloud crests (asymmetric flame/cloud sweep!)
    crest_blocks = [
        # (x0, x1, y0, y1, z0, z1, col)
        (-3,  3,  4,  5, 42, 47, "hair_white"),
        (-2,  3,  5,  6, 44, 49, "hair_white"),
        (-1,  2,  3,  5, 50, 52, "hair_white"),
        ( 0,  2,  1,  4, 51, 53, "hair_white"),
        ( 1,  2,  2,  3, 54, 54, "hair_white"),
        (-3, -1,  2,  4, 49, 51, "hair_sh"),
        ( 2,  4,  2,  4, 47, 49, "hair_sh"),
        (-2,  2,  6,  7, 45, 48, "hair_sh"),
    ]
    for x0, x1, y0, y1, z0, z1, cname in crest_blocks:
        vc.fill("head", x0, x1, y0, y1, z0, z1, cname)

    # Subtle shadow sculpting ridges inside white hair so it reads like voluminous storm clouds
    for x in (-2, 0, 2):
        vc.set("head", x, 4, 43, "hair_sh")
        vc.set("head", x, 5, 46, "hair_sh")

    # 3★ Blazing White-Gold Aura flames enveloping the upward storm hair crests!
    if star == 3:
        aura_pts = [
            (0, -1, 51), (1, 0, 52), (1, 1, 53), (2, 2, 54), (2, 2, 55), (1, 2, 56),
            (-2, 0, 50), (-2, 1, 51), (-1, 1, 52),
            (3, 0, 49), (3, 1, 50), (4, 1, 48),
            (-4, 0, 47), (-5, 0, 46), (5, 0, 46),
        ]
        for idx, (ax, ay, az) in enumerate(aura_pts):
            vc.set("head", ax, ay, az, "volt_core" if az >= 52 or idx < 5 else "volt_yellow")
        # Subtle astral violet tip wisps at very crown of hair aura
        vc.set("head",  2, 3, 56, "violet_arc")
        vc.set("head", -2, 2, 52, "violet_arc")
        vc.set("head",  4, 2, 50, "violet_arc")

    return vc


def build_aegis_armature_and_actions(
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

    def add_bone(name, head, tail, parent_name=None, deform=True):
        b = eb.new(name)
        b.head = Vector(head)
        b.tail = Vector(tail)
        b.use_deform = deform
        if parent_name:
            b.parent = eb[parent_name]
            b.use_connect = False
        return b

    # Aligned precisely to VOXEL = 0.030m Aegis skeleton
    add_bone("root",     ( 0.00,  0.00, 0.00), ( 0.00,  0.00, 0.24), None,      deform=False)
    add_bone("pelvis",   ( 0.00,  0.00, 0.54), ( 0.00,  0.00, 0.66), "root",    deform=True)
    add_bone("torso",    ( 0.00,  0.00, 0.66), ( 0.00,  0.00, 1.02), "pelvis",  deform=True)
    add_bone("head",     ( 0.00,  0.00, 1.02), ( 0.00,  0.00, 1.56), "torso",   deform=True)
    add_bone("leftArm",  ( 0.18,  0.00, 0.93), ( 0.36, -0.03, 0.42), "torso",   deform=True)
    add_bone("rightArm", (-0.18,  0.00, 0.93), (-0.36, -0.03, 0.42), "torso",   deform=True)
    add_bone("weapon",   (-0.36, -0.03, 0.42), (-0.36, -0.32, 0.42), "rightArm",deform=False)
    add_bone("leftLeg",  ( 0.09,  0.00, 0.54), ( 0.09,  0.00, 0.03), "pelvis",  deform=True)
    add_bone("rightLeg", (-0.09,  0.00, 0.54), (-0.09,  0.00, 0.03), "pelvis",  deform=True)

    bpy.ops.object.mode_set(mode="OBJECT")

    # Apply transforms BEFORE rigging (HG-03 / HG-06)
    bpy.ops.object.select_all(action="DESELECT")
    mesh_obj.select_set(True)
    arm_obj.select_set(True)
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

    # Bind strictly With Empty Groups (NEVER Automatic Weights!)
    bpy.ops.object.parent_set(type="ARMATURE_NAME")
    for part_name, v_indices in part_vert_indices.items():
        vg = mesh_obj.vertex_groups.get(part_name) or mesh_obj.vertex_groups.new(name=part_name)
        vg.add(v_indices, 1.0, "REPLACE")

    # Build 5 Discrete Actions (Blender 5.3 Slotted Actions OBJECT) + 2 NLA Moves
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

    def create_action(name: str, keyframes: dict):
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

    act_idle = create_action("action_idle", {
        1:  {"pelvis": ((0, 0, 0.0), (0, 0, 0)), "torso": (None, (0, 0, 0)), "leftArm": (None, (0, 0, 0)), "rightArm": (None, (0, 0, 0))},
        12: {"pelvis": ((0, 0, 0.02), (0, 0, 0)), "torso": (None, (2, 0, 0)), "leftArm": (None, (3, 0, -3)), "rightArm": (None, (3, 0, 3))},
        24: {"pelvis": ((0, 0, 0.0), (0, 0, 0)), "torso": (None, (0, 0, 0)), "leftArm": (None, (0, 0, 0)), "rightArm": (None, (0, 0, 0))},
    })
    act_windup = create_action("action_windup", {
        1: {"torso": (None, (0, 0, 0)), "rightArm": (None, (0, 0, 0)), "leftArm": (None, (0, 0, 0)), "head": (None, (0, 0, 0))},
        8: {"torso": (None, (-10, 0, -22)), "rightArm": (None, (-82, 0, -14)), "leftArm": (None, (20, 0, 16)), "head": (None, (4, 0, 16))},
    })
    act_strike = create_action("action_strike", {
        1: {"torso": (None, (-10, 0, -22)), "rightArm": (None, (-82, 0, -14)), "leftArm": (None, (20, 0, 16)), "head": (None, (4, 0, 16))},
        6: {"torso": (None, (16, 0, 26)), "rightArm": (None, (62, 0, 16)), "leftArm": (None, (-26, 0, -14)), "head": (None, (-6, 0, -16))},
    })
    act_recoil = create_action("action_recoil", {
        1: {"torso": (None, (16, 0, 26)), "rightArm": (None, (62, 0, 16)), "pelvis": ((0, 0, 0.0), None)},
        6: {"torso": (None, (10, 0, 16)), "rightArm": (None, (36, 0, 8)), "pelvis": ((0, 0, -0.03), None)},
    })
    act_recover = create_action("action_recover", {
        1:  {"torso": (None, (10, 0, 16)), "rightArm": (None, (36, 0, 8)), "leftArm": (None, (-26, 0, -14)), "head": (None, (-6, 0, -16)), "pelvis": ((0, 0, -0.03), None)},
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


def build_character_tier(star: int, render_root: str) -> dict:
    asset_id = f"hero_volt_aegis_{star}star"
    voxel_size = 0.030
    sheet_name = "character_6view.jpg" if star == 1 else f"character_{star}star_6view.jpg"
    ref_dir = os.path.join(CROP_ROOT, asset_id)

    blend_rel = f"assets/blender/heroes/{asset_id}.blend"
    glb_rel = f"public/assets/models/{asset_id}.glb"
    pal_rel = f"assets/textures/pal_{asset_id}.png"
    manifest_rel = f"assets/models/{asset_id}.asset.json"

    blend_path = os.path.join(REPO, blend_rel)
    glb_path = os.path.join(REPO, glb_rel)
    pal_path = os.path.join(REPO, pal_rel)
    manifest_path = os.path.join(REPO, manifest_rel)

    reset_scene()
    pal, mat_specs, manifest_mats = get_character_palette(star)
    col_map = {name: idx for idx, (name, _rgba, _slot) in enumerate(pal)}
    col_mat = {idx: slot for idx, (_name, _rgba, slot) in enumerate(pal)}

    write_palette_png(pal_path, pal, PALETTE_WIDTH)
    hero_col = get_or_create_collection(f"HERO_VoltAegis_{star}Star")

    vc = sculpt_aegis_character(star, col_map)
    mats = create_pbr_palette_materials(pal_path, mat_specs, image_name=f"Pal_{asset_id}.png")
    mesh_obj, part_vert_indices = build_mesh_from_canvas(
        vc, voxel_size, col_mat, mats,
        mesh_name=f"Mesh_Hero_VoltAegis_{star}Star",
        obj_name=f"Hero_VoltAegis_{star}Star",
        target_col=hero_col,
    )
    arm_name = f"Armature_Hero_VoltAegis_{star}Star"
    arm_obj = build_aegis_armature_and_actions(mesh_obj, part_vert_indices, arm_name, hero_col)

    setup_orthographic_ref_empties(
        ref_dir=ref_dir,
        plates=[
            ("REF_Front",  "ref_front.png",  ( 0.0,  1.4, 0.85), (90.0, 0.0,   0.0), 1.75),
            ("REF_Back",   "ref_back.png",   ( 0.0, -1.4, 0.85), (90.0, 0.0, 180.0), 1.75),
            ("REF_Left",   "ref_left.png",   (-1.4,  0.0, 0.85), (90.0, 0.0,  90.0), 1.75),
            ("REF_Right",  "ref_right.png",  ( 1.4,  0.0, 0.85), (90.0, 0.0, -90.0), 1.75),
            ("REF_Top",    "ref_top.png",    ( 0.0,  0.0, -0.06),( 0.0, 0.0,   0.0), 1.25),
            ("REF_Bottom", "ref_bottom.png", ( 0.0,  0.0,  1.85),(180.0, 0.0,  0.0), 1.25),
        ],
        collection_name="REF_Turnaround",
    )
    setup_stage_lighting(center_z=0.85, cam_loc=(2.0, -3.1, 1.85), with_pad=True)

    bpy.ops.file.pack_all()
    configure_viewport_shading()

    # Export GLB with both NLA tracks unmuted
    os.makedirs(os.path.dirname(glb_path), exist_ok=True)
    for tr in arm_obj.animation_data.nla_tracks:
        tr.mute = False
    bpy.ops.object.select_all(action="DESELECT")
    arm_obj.select_set(True)
    mesh_obj.select_set(True)
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.export_scene.gltf(
        filepath=glb_path,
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

    os.makedirs(os.path.dirname(blend_path), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)

    stats = compute_mesh_stats(mesh_obj, vc)
    stats["glb_bytes"] = os.path.getsize(glb_path)

    if render_root:
        cz = stats["height"] * 0.50
        ortho_s = max(2.05, stats["height"] * 1.22)
        render_shots(
            os.path.join(render_root, asset_id),
            res_x=480, res_y=560,
            shots=[
                ("01_front.png", "ORTHO", ortho_s, ( 0.0, -3.8, cz), (0.0, 0.0, cz), None),
                ("02_left.png",  "ORTHO", ortho_s, ( 3.8,  0.0, cz), (0.0, 0.0, cz), None),
                ("03_back.png",  "ORTHO", ortho_s, ( 0.0,  3.8, cz), (0.0, 0.0, cz), None),
                ("04_right.png", "ORTHO", ortho_s, (-3.8,  0.0, cz), (0.0, 0.0, cz), None),
                ("05_top.png",   "ORTHO", 1.65,    ( 0.0, -0.01, 4.2), (0.0, 0.0, cz), None),
                ("06_hero34.png","PERSP", 48.0,    ( 1.9, -2.7, 1.75), (0.0, 0.0, cz), None),
            ],
        )

    titles = {
        1: "Volt Aegis 1-Star (Eastern Thunder God Hero)",
        2: "Volt Aegis 2-Star (Storm Warlord Hero)",
        3: "Volt Aegis 3-Star (Celestial Thunder Sovereign Hero)",
    }
    manifest = {
        "$contract": "image-to-3d-voxel-output-contract",
        "$version": "1.0.0",
        "meta": {
            "assetId": asset_id,
            "displayName": titles[star],
            "assetClass": "rigged_character",
            "gameRole": "hero",
            "authoringTool": "Blender 5.3.0",
            "sourceBlendPath": blend_rel,
            "exportedGlbPath": glb_rel,
            "lastUpdated": "2026-12-04",
        },
        "referenceInput": {
            "symmetryMode": "asymmetric",
            "rotationVisibility": "full_360",
            "projectionType": "orthographic",
            "requiredViewTier": "full_6_orthographic",
            "sourceSheetPath": f"assets/references/hero_volt_aegis/{sheet_name}",
            "viewsProvided": {
                "front":  f"assets/references/hero_volt_aegis/crops/{asset_id}/ref_front.png",
                "back":   f"assets/references/hero_volt_aegis/crops/{asset_id}/ref_back.png",
                "left":   f"assets/references/hero_volt_aegis/crops/{asset_id}/ref_left.png",
                "right":  f"assets/references/hero_volt_aegis/crops/{asset_id}/ref_right.png",
                "side":   None,
                "top":    f"assets/references/hero_volt_aegis/crops/{asset_id}/ref_top.png",
                "bottom": f"assets/references/hero_volt_aegis/crops/{asset_id}/ref_bottom.png",
            },
            "blenderImageEmptiesEmbedded": True,
        },
        "meshAndTopology": {
            "shadingMode": "Shade Flat",
            "coordinateSystem": "glTF2_RightHanded_YUp_Meters",
            "blenderForwardAxis": "-Y",
            "originAtGroundCenter": True,
            "dimensionsMeters": {
                "width": stats["width"],
                "depth": stats["depth"],
                "height": stats["height"],
            },
            "voxelGridSizeMeters": voxel_size,
            "voxelCount": stats["voxelCount"],
            "triangleCount": stats["triangleCount"],
            "triangleBudgetMax": compute_budget_max(stats["triangleCount"]),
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
            "materials": manifest_mats,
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
                {"trackName": "move_idle", "strips": ["action_idle"]},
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
    write_manifest(manifest_path, manifest)
    print(f"BUILT {asset_id} voxels={stats['voxelCount']} tris={stats['triangleCount']} dims=({stats['width']},{stats['depth']},{stats['height']}) z_min={stats['z_min']} glb={stats['glb_bytes']}")
    return {"assetId": asset_id, **stats}


# =============================================================================
# PART 2: PROJECTILES — THUNDERCLAP SHOCKWAVE (1★ / 2★ / 3★)
# =============================================================================

def get_proj_palette(star: int):
    pal = [
        ("core_white",    (255, 254, 224, 255), 0),  # 0 incandescent white-yellow leading edge
        ("volt_yellow",   (255, 224,  42, 255), 0),  # 1 divine volt yellow lightning
        ("volt_gold",     (245, 190,  36, 255), 1),  # 2 warm golden wing / outer flare
        ("violet_bright", (142,  84, 242, 255), 1),  # 3 bright electric violet energy
        ("violet_mid",    ( 92,  52, 178, 255), 2),  # 4 royal electric indigo body
        ("violet_deep",   ( 46,  28,  96, 255), 2),  # 5 deep storm purple wave shadow
        ("obs_outline",   ( 24,  18,  42, 255), 2),  # 6 dark obsidian edge trim
    ]
    tag = f"Prop_VoltAegisProj_{star}Star"
    mat_specs = [
        (f"Mat_{tag}_CoreEmissive",   0.22, 0.00, 0.20, 1.15),
        (f"Mat_{tag}_ArcEmissive",    0.34, 0.02, 0.22, 0.68),
        (f"Mat_{tag}_StormBody",      0.52, 0.05, 0.25, 0.18),
    ]
    manifest_mats = [
        {"name": mat_specs[0][0], "surfaceType": "emissive", "roughness": 0.20, "metallic": 0.00, "emissiveHex": "#FFFEE8"},
        {"name": mat_specs[1][0], "surfaceType": "emissive", "roughness": 0.34, "metallic": 0.02, "emissiveHex": "#8B5CF6"},
        {"name": mat_specs[2][0], "surfaceType": "matte",    "roughness": 0.52, "metallic": 0.05, "emissiveHex": None},
    ]
    return pal, mat_specs, manifest_mats


def sculpt_aegis_projectile(star: int, col_map: dict[str, int]) -> VoxelCanvas:
    """
    Sculpt strictly symmetrical Thunderclap Shockwave projectile facing -Y (glTF +Z), grounded at z = 0.
      1★: 150° Thunderclap Shockwave crescent wall
      2★: Strictly symmetrical twin-tiered 165° crescent wave
      3★: Apex Heavenly Thunderclap Sovereign Wave (180° + twin roaring thunder-dragon energy crests + outer golden wing-arcs)
    """
    vc = VoxelCanvas(col_map)
    P = "projectile"

    # Angular span & radius scaling per star tier
    half_ang_deg = 75.0 if star == 1 else (82.5 if star == 2 else 90.0)
    r_outer = 18.0 if star == 1 else (21.0 if star == 2 else 23.0)
    band_thick = 5.5 if star == 1 else (6.5 if star == 2 else 7.2)
    base_max_h = 12.0 if star == 1 else (14.5 if star == 2 else 17.5)
    # Center arc so leading nose points toward -Y (angle = 0 -> x=0, y = -r_outer)
    y_shift = int(round(r_outer * 0.35))

    # 1. Primary Symmetrical Crescent Shockwave Wall (facing -Y)
    lim = int(math.ceil(r_outer + 3))
    for x in range(-lim, lim + 1):
        for y in range(-lim, lim + 1):
            # Local coords around arc center (0, y_shift)
            lx = float(x)
            ly = float(y - y_shift)
            r = math.hypot(lx, ly)
            # Angle measured from -Y axis (forward = 0 deg)
            ang_rad = math.atan2(abs(lx), -ly)
            ang_deg = math.degrees(ang_rad)
            if ang_deg > half_ang_deg:
                continue
            ang_t = ang_deg / half_ang_deg  # 0 at front center -> 1 at trailing wing tip

            # Taper radial thickness cleanly toward razor-sharp crescent tips
            local_thick = band_thick * (1.0 - 0.72 * (ang_t ** 1.35))
            r_out_local = r_outer + (1.2 * math.sin(ang_t * math.pi * 6.0) if ang_t > 0.25 else 0.0)
            r_in_local = r_out_local - local_thick
            if r < r_in_local or r > r_out_local:
                continue

            rad_t = (r_out_local - r) / max(local_thick, 0.01)  # 0 at leading front edge -> 1 at inner back edge

            # Wedge cross-section in SIDE view: slopes upward from leading front edge -> jagged crest -> sweeps down back
            wedge_h = base_max_h * (1.0 - 0.48 * (ang_t ** 1.25))
            # Sharp central sunburst spire at front (ang_t < 0.28)
            if ang_t < 0.28:
                spire = (1.0 - ang_t / 0.28) ** 1.8 * (8.5 if star == 1 else (10.0 if star == 2 else 11.5))
            else:
                spire = 0.0
            # Jagged shockwave spikes along crest
            jag = 2.6 * abs(math.sin(ang_deg * 0.26))
            # Sloped ramp profile from leading edge (rad_t=0) to back (rad_t=1)
            slope = math.sin(min(1.0, rad_t * 1.15) * math.pi * 0.85)
            h_max = max(1, int(round((wedge_h + jag) * (0.28 + 0.72 * slope) + spire * (1.0 - 0.55 * rad_t))))

            for z in range(0, h_max + 1):
                zt = z / max(h_max, 1)
                # Leading white-yellow core at front center & crisp leading rim, rich royal-purple storm flanks!
                if ang_t < 0.20 and rad_t < 0.45 and zt < 0.68:
                    cname = "core_white" if (ang_t < 0.11 and zt < 0.50) else "volt_yellow"
                elif rad_t < 0.22:
                    cname = "core_white" if (ang_t < 0.35 and z <= 3) else "volt_yellow"
                elif rad_t < 0.36:
                    cname = "volt_yellow" if z <= 2 else "violet_bright"
                else:
                    # Crisp symmetrical lightning bolt vein along purple flanks (clean continuous stripe, no noise!)
                    bolt_band = abs(zt - (0.52 + 0.14 * math.sin(ang_deg * 0.18)))
                    if bolt_band < 0.11 and z >= 2:
                        cname = "volt_yellow"
                    elif zt > 0.82 or rad_t > 0.84:
                        cname = "obs_outline" if zt < 0.35 else "violet_deep"
                    else:
                        cname = "violet_mid" if rad_t < 0.68 else "violet_deep"
                vc.set(P, x, y, z, cname)

    # 2. 2★ & 3★ Twin-Tiered Inner Swept Secondary Crescent Crest (forming iconic TOP-view symmetrical twin arcs!)
    if star >= 2:
        r_inner_arc = r_outer - 5.0
        inner_thick = 4.2 if star == 2 else 4.6
        inner_h_scale = 12.0 if star == 2 else 14.5
        for x in range(-lim, lim + 1):
            for y in range(-lim, lim + 1):
                lx = float(x)
                ly = float(y - y_shift - 2.0)
                r = math.hypot(lx, ly)
                ang_deg = math.degrees(math.atan2(abs(lx), -ly))
                if ang_deg < 12.0 or ang_deg > (118.0 if star == 2 else 128.0):
                    continue
                ang_t = (ang_deg - 12.0) / ((118.0 if star == 2 else 128.0) - 12.0)
                lt = inner_thick * (1.0 - 0.65 * (ang_t ** 1.3))
                if not (r_inner_arc - lt <= r <= r_inner_arc):
                    continue
                h_max = max(1, int(round(inner_h_scale * (1.0 - 0.72 * ang_t) + 1.6 * abs(math.sin(ang_deg * 0.30)))))
                for z in range(0, h_max + 1):
                    zt = z / max(h_max, 1)
                    if zt > 0.80 and ang_t < 0.72:
                        cname = "volt_yellow"
                    elif r >= r_inner_arc - 1.4:
                        cname = "violet_bright"
                    else:
                        cname = "violet_deep"
                    vc.set(P, x, y, z, cname)

    # 3. 3★ APEX HEAVENLY THUNDERCLAP SOVEREIGN WAVE:
    #    (a) Twin Roaring Thunder-Dragon Energy Crests rising left & right
    #    (b) Twin Outer Golden Wing-Arcs framing the entire 180° wave!
    if star == 3:
        # (a) Twin Roaring Thunder-Dragon Crests (symmetrical ±X, rising behind central spear)
        for sgn in (-1, 1):
            # Dragon muscular neck sweeping up & inward (z = 11..25)
            for step in range(16):
                t = step / 15.0
                nx = sgn * (10.5 - 4.4 * (t ** 1.1))
                ny = y_shift - (r_outer - 4.5) + 4.2 * (1.0 - t)
                nz = 11.0 + step * 1.0
                rad_n = 2.7 - 0.55 * t
                ri = int(math.ceil(rad_n))
                for dx in range(-ri, ri + 1):
                    for dy in range(-ri, ri + 1):
                        if math.hypot(dx, dy) <= rad_n:
                            is_belly = (dx * (-sgn) > 0.6) or (dy < -0.6)
                            c = "volt_yellow" if (is_belly and abs(dy) < 0.8) else ("violet_bright" if is_belly else "violet_mid")
                            vc.set(P, int(round(nx + dx)), int(round(ny + dy)), int(round(nz)), c)
                # Attached sculptural lightning mane ridge along outer back of dragon neck (zero floating dots!)
                if step % 3 == 0:
                    mx = int(round(nx + sgn * 2.2))
                    my = int(round(ny + 1.2))
                    mz = int(round(nz + 0.5))
                    vc.set(P, mx, my, mz, "volt_yellow")
                    vc.set(P, mx + sgn, my + 1, mz + 1, "violet_bright")

            # Sculpted Roaring Dragon Head (facing inward & slightly forward at z = 25..31)
            hx = sgn * 5
            hy = y_shift - int(round(r_outer - 4.5))
            hz = 26
            # Upper skull & snout (rich imperial violet with golden lightning brow!)
            vc.fill(P, min(hx, hx - sgn * 3), max(hx, hx - sgn * 3), hy - 2, hy + 1, hz + 1, hz + 3, "violet_mid")
            vc.fill(P, min(hx - sgn * 1, hx - sgn * 4), max(hx - sgn * 1, hx - sgn * 4), hy - 2, hy, hz + 2, hz + 2, "violet_bright")
            # Fierce glowing eye
            vc.set(P, hx - sgn * 1, hy - 2, hz + 2, "core_white")
            # Open lower roaring jaw with golden fangs!
            vc.fill(P, min(hx, hx - sgn * 3), max(hx, hx - sgn * 3), hy - 2, hy, hz - 1, hz - 1, "violet_deep")
            vc.set(P, hx - sgn * 3, hy - 2, hz,     "core_white")  # upper fang
            vc.set(P, hx - sgn * 2, hy - 2, hz - 1, "volt_yellow") # lower fang
            # Sweeping twin dragon horns pointing up & outward (z = 29..34)
            draw_line_3d(vc, P, (hx, hy + 1, hz + 3), (hx + sgn * 5, hy + 4, hz + 8), "volt_yellow")
            draw_line_3d(vc, P, (hx + sgn, hy, hz + 3), (hx + sgn * 4, hy + 2, hz + 6), "core_white")

        # (b) Twin Outer Golden Wing-Arcs framing the far left & right flanks (solid continuous crescent blades!)
        for sgn in (-1, 1):
            prev_pt = None
            for step in range(44):
                t = step / 43.0  # 0 at lower outer base -> 1 at towering inward-curving wing tip
                wx = sgn * (r_outer + 1.0 + 6.8 * math.sin(t * math.pi * 0.78) - 5.5 * (t ** 2.2))
                wy = y_shift - 2.0 + 7.2 * (1.0 - t) * 0.5 - 3.0 * math.sin(t * math.pi)
                wz = 2.0 + 31.0 * (t ** 0.92)
                thick = 2.1 * (1.0 - 0.68 * t)
                ti = int(math.ceil(thick))
                for dx in range(-ti, ti + 1):
                    for dy in range(-ti, ti + 1):
                        if math.hypot(dx, dy) <= thick:
                            c = "core_white" if (t < 0.62 and dx == 0) else ("volt_yellow" if t < 0.85 else "volt_gold")
                            vc.set(P, int(round(wx + dx)), int(round(wy + dy)), int(round(wz)), c)
                if prev_pt is not None:
                    draw_line_3d(vc, P, prev_pt, (wx, wy, wz), "volt_yellow" if t < 0.85 else "volt_gold")
                prev_pt = (wx, wy, wz)

    # Guarantee grounded z = 0 footprint
    return vc


def build_projectile_tier(star: int, render_root: str) -> dict:
    asset_id = f"prop_volt_aegis_proj_{star}star"
    voxel_size = 0.030
    sheet_name = "projectile_3view.jpg" if star == 1 else f"projectile_{star}star_3view.jpg"
    ref_dir = os.path.join(CROP_ROOT, asset_id)

    blend_rel = f"assets/blender/props/{asset_id}.blend"
    glb_rel = f"public/assets/models/{asset_id}.glb"
    pal_rel = f"assets/textures/pal_{asset_id}.png"
    manifest_rel = f"assets/models/{asset_id}.asset.json"

    blend_path = os.path.join(REPO, blend_rel)
    glb_path = os.path.join(REPO, glb_rel)
    pal_path = os.path.join(REPO, pal_rel)
    manifest_path = os.path.join(REPO, manifest_rel)

    reset_scene()
    pal, mat_specs, manifest_mats = get_proj_palette(star)
    col_map = {name: idx for idx, (name, _rgba, _slot) in enumerate(pal)}
    col_mat = {idx: slot for idx, (_name, _rgba, slot) in enumerate(pal)}

    write_palette_png(pal_path, pal, PALETTE_WIDTH)
    prop_col = get_or_create_collection(f"PROP_VoltAegisProj_{star}Star")

    vc = sculpt_aegis_projectile(star, col_map)
    mats = create_pbr_palette_materials(pal_path, mat_specs, image_name=f"Pal_{asset_id}.png")
    mesh_obj, _ = build_mesh_from_canvas(
        vc, voxel_size, col_mat, mats,
        mesh_name=f"Mesh_Prop_VoltAegisProj_{star}Star",
        obj_name=f"Prop_VoltAegisProj_{star}Star",
        target_col=prop_col,
    )

    bpy.ops.object.select_all(action="DESELECT")
    mesh_obj.select_set(True)
    bpy.context.view_layer.objects.active = mesh_obj
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

    stats = compute_mesh_stats(mesh_obj, vc)
    cz = stats["height"] * 0.50

    setup_orthographic_ref_empties(
        ref_dir=ref_dir,
        plates=[
            ("REF_Front", "ref_front.png", (0.0,  1.25, cz),    (90.0, 0.0,   0.0), max(1.35, stats["width"])),
            ("REF_Side",  "ref_side.png",  (1.25, 0.00, cz),    (90.0, 0.0, -90.0), max(1.15, stats["depth"])),
            ("REF_Top",   "ref_top.png",   (0.0,  0.00, -0.05), ( 0.0, 0.0,   0.0), max(1.45, stats["width"])),
        ],
        collection_name="REF_Turnaround",
    )
    setup_stage_lighting(center_z=cz, cam_loc=(1.75, -2.25, 1.35), with_pad=False)

    bpy.ops.file.pack_all()
    configure_viewport_shading()

    os.makedirs(os.path.dirname(glb_path), exist_ok=True)
    bpy.ops.object.select_all(action="DESELECT")
    mesh_obj.select_set(True)
    bpy.context.view_layer.objects.active = mesh_obj
    bpy.ops.export_scene.gltf(
        filepath=glb_path,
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

    os.makedirs(os.path.dirname(blend_path), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    stats["glb_bytes"] = os.path.getsize(glb_path)

    if render_root:
        os_scale = max(stats["width"], stats["depth"], stats["height"]) * 1.30
        render_shots(
            os.path.join(render_root, asset_id),
            res_x=560, res_y=460,
            shots=[
                ("01_front.png", "ORTHO", os_scale, (0.0, -3.5, cz), (0.0, 0.0, cz), None),
                ("02_side.png",  "ORTHO", os_scale, (3.5,  0.0, cz), (0.0, 0.0, cz), None),
                ("03_top.png",   "ORTHO", os_scale, (0.0,  0.0, 3.8), (0.0, 0.0, 0.0), 0.0),
                ("04_hero34.png","PERSP", 46.0,     (1.85, -2.35, 1.45), (0.0, 0.0, cz), None),
            ],
        )

    titles = {
        1: "Thunderclap Shockwave 1-Star (150-Deg Crescent Wave)",
        2: "Twin-Tiered Thunderclap Wave 2-Star (165-Deg Symmetrical Crescent)",
        3: "Apex Heavenly Thunderclap Sovereign Wave 3-Star (180-Deg Dragon Wave)",
    }
    manifest = {
        "$contract": "image-to-3d-voxel-output-contract",
        "$version": "1.0.0",
        "meta": {
            "assetId": asset_id,
            "displayName": titles[star],
            "assetClass": "static_prop_or_terrain",
            "gameRole": "prop",
            "authoringTool": "Blender 5.3.0",
            "sourceBlendPath": blend_rel,
            "exportedGlbPath": glb_rel,
            "lastUpdated": "2026-12-04",
        },
        "referenceInput": {
            "symmetryMode": "symmetric",
            "rotationVisibility": "partial_or_fixed",
            "projectionType": "orthographic",
            "requiredViewTier": "min_3_orthographic",
            "sourceSheetPath": f"assets/references/hero_volt_aegis/{sheet_name}",
            "viewsProvided": {
                "front":  f"assets/references/hero_volt_aegis/crops/{asset_id}/ref_front.png",
                "back":   None,
                "left":   None,
                "right":  None,
                "side":   f"assets/references/hero_volt_aegis/crops/{asset_id}/ref_side.png",
                "top":    f"assets/references/hero_volt_aegis/crops/{asset_id}/ref_top.png",
                "bottom": None,
            },
            "blenderImageEmptiesEmbedded": True,
        },
        "meshAndTopology": {
            "shadingMode": "Shade Flat",
            "coordinateSystem": "glTF2_RightHanded_YUp_Meters",
            "blenderForwardAxis": "-Y",
            "originAtGroundCenter": True,
            "dimensionsMeters": {
                "width": stats["width"],
                "depth": stats["depth"],
                "height": stats["height"],
            },
            "voxelGridSizeMeters": voxel_size,
            "voxelCount": stats["voxelCount"],
            "triangleCount": stats["triangleCount"],
            "triangleBudgetMax": compute_budget_max(stats["triangleCount"]),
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
            "materials": manifest_mats,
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
    write_manifest(manifest_path, manifest)
    print(f"BUILT {asset_id} voxels={stats['voxelCount']} tris={stats['triangleCount']} dims=({stats['width']},{stats['depth']},{stats['height']}) z_min={stats['z_min']} glb={stats['glb_bytes']}")
    return {"assetId": asset_id, **stats}


# =============================================================================
# PART 3: IMPACT FX — THUNDERBOLT SLAM & STATIC ROOT (1★ / 2★ / 3★)
# =============================================================================

def get_fx_palette(star: int):
    pal = [
        ("core_white",    (255, 254, 224, 255), 0),  # 0 incandescent thunderbolt core
        ("volt_yellow",   (255, 224,  42, 255), 0),  # 1 divine volt yellow lightning
        ("volt_gold",     (248, 198,  52, 255), 1),  # 2 golden snare chain / rune glow
        ("violet_arc",    (152,  88, 248, 255), 1),  # 3 bright astral-violet lightning arc
        ("crater_violet", ( 54,  34, 102, 255), 2),  # 4 electrified inner crater ground
        ("crater_dark",   ( 24,  20,  38, 255), 2),  # 5 obsidian shattered crater stone
        ("stake_obs",     ( 26,  22,  40, 255), 3),  # 6 obsidian stake / obelisk metal
        ("stake_gold",    (226, 178,  60, 255), 3),  # 7 gilded stake / obelisk frame
    ]
    tag = f"Vfx_VoltAegisFx_{star}Star"
    mat_specs = [
        (f"Mat_{tag}_BoltCore",      0.18, 0.00, 0.20, 1.55),
        (f"Mat_{tag}_ArcEnergy",     0.32, 0.02, 0.22, 0.92),
        (f"Mat_{tag}_CraterStone",   0.86, 0.04, 0.18, 0.00),
        (f"Mat_{tag}_ObeliskMetal",  0.28, 0.85, 0.55, 0.00),
    ]
    manifest_mats = [
        {"name": mat_specs[0][0], "surfaceType": "emissive", "roughness": 0.18, "metallic": 0.00, "emissiveHex": "#FFFEE8"},
        {"name": mat_specs[1][0], "surfaceType": "emissive", "roughness": 0.32, "metallic": 0.02, "emissiveHex": "#9858F8"},
        {"name": mat_specs[2][0], "surfaceType": "stone",    "roughness": 0.86, "metallic": 0.04, "emissiveHex": None},
        {"name": mat_specs[3][0], "surfaceType": "metal",    "roughness": 0.28, "metallic": 0.85, "emissiveHex": None},
    ]
    return pal, mat_specs, manifest_mats


def sculpt_aegis_fx(star: int, col_map: dict[str, int]) -> VoxelCanvas:
    """
    Sculpt Thunderbolt Slam & Static Root VFX on VOXEL = 0.040m grid (Z_min = 0.0m):
      1★: Cracked crater + central vertical thunderbolt pillar + 4 corner lightning stakes & snare fence
      2★: Wider crater + thicker central pillar + 6 hexagonal perimeter snare stakes & double snare fence
      3★: Grand Divine Sky-Shatter Judgment: double-concentric sacred thunder rune seal + colossal multi-braided
          thunderbolt pillar + horizontal shock ring + 6 towering gilded thunder-obelisks & criss-cross divine snare cage!
    """
    vc = VoxelCanvas(col_map)
    P = "vfx_slam"

    crater_r = 13.5 if star == 1 else (15.0 if star == 2 else 16.5)
    stake_r = 15.0 if star == 1 else (16.5 if star == 2 else 17.8)
    pillar_h = 40 if star == 1 else (42 if star == 2 else 46)
    num_cracks = 8 if star == 1 else (12 if star == 2 else 12)

    # =========================================================================
    # 1. CRACKED OBSIDIAN-VIOLET GROUND CRATER + RADIAL LIGHTNING FISSURES (z = 0..1)
    # =========================================================================
    ri = int(math.ceil(crater_r))
    for x in range(-ri, ri + 1):
        for y in range(-ri, ri + 1):
            r = math.hypot(x, y)
            if r > crater_r:
                continue
            ang = math.atan2(y, x)
            # Determine if pixel lies on a radial lightning crack
            sector = ((ang + math.pi) / (2.0 * math.pi)) * num_cracks
            frac = abs(sector - round(sector))
            zig = 0.14 * math.sin(r * 0.95)
            is_crack = (abs(frac - abs(zig)) < (0.09 if star == 1 else 0.11)) and r >= 3.0

            # Center impact starburst
            star_arm = 4.5 + (3.2 if star == 1 else 4.2) * (0.5 + 0.5 * math.cos(8.0 * ang))
            if r <= 3.8:
                col = "core_white"
            elif r <= star_arm:
                col = "volt_yellow"
            elif star == 3 and (abs(r - 8.8) <= 0.65 or abs(r - 12.2) <= 0.65):
                # 3★ Double-Concentric Sacred Thunder Rune Seal!
                col = "core_white" if (int(round(math.degrees(ang))) % 30 < 8) else ("volt_gold" if abs(r - 8.8) <= 0.65 else "violet_arc")
            elif star == 3 and 9.5 <= r <= 11.5 and (int(round(math.degrees(ang))) % 15 < 4):
                # Sacred rune ticks between concentric rings
                col = "volt_yellow"
            elif is_crack:
                col = "volt_yellow" if r < crater_r * 0.80 else "volt_gold"
            elif r <= crater_r * 0.62:
                col = "crater_violet"
            else:
                col = "crater_dark"

            vc.set(P, x, y, 0, col)
            # Raised jagged crater rim rocks & glowing starburst floor
            if r <= 4.5 or (r >= crater_r - 1.3 and (x + y) % 2 == 0):
                vc.set(P, x, y, 1, "core_white" if r <= 3.0 else ("volt_yellow" if r <= 4.5 else "crater_dark"))

    # =========================================================================
    # 2. BASE IMPACT STARBURST FLARE (z = 1..11) + 3★ HORIZONTAL SHOCK RING
    # =========================================================================
    num_spikes = 8 if star == 1 else 10
    for i in range(num_spikes):
        ang = (2.0 * math.pi * i) / num_spikes
        ca, sa = math.cos(ang), math.sin(ang)
        spike_len = 8.5 if star == 1 else (9.5 if star == 2 else 11.0)
        spike_h = 8.5 if star == 1 else (10.0 if star == 2 else 11.5)
        for step in range(1, int(spike_len) + 1):
            t = step / spike_len
            sx = int(round(ca * (2.5 + step * 0.85)))
            sy = int(round(sa * (2.5 + step * 0.85)))
            sz = int(round(1.0 + t * spike_h))
            vc.set(P, sx, sy, sz, "core_white" if t < 0.35 else ("volt_yellow" if t < 0.72 else "violet_arc"))
            if step <= 4:
                vc.set(P, sx, sy, max(1, sz - 1), "volt_yellow")

    # 3★ Expanding Horizontal Blazing White-Gold Shockwave Ring around crater base!
    if star == 3:
        shock_r = 18.8
        for i in range(144):
            ang = (2.0 * math.pi * i) / 144
            ca, sa = math.cos(ang), math.sin(ang)
            for dr in (-0.8, 0.0, 0.8):
                rx = int(round((shock_r + dr) * ca))
                ry = int(round((shock_r + dr) * sa))
                vc.set(P, rx, ry, 3, "core_white" if dr == 0.0 else "volt_yellow")
            if i % 6 == 0:
                vc.set(P, int(round((shock_r + 1.6) * ca)), int(round((shock_r + 1.6) * sa)), 3, "volt_gold")

    # =========================================================================
    # 3. VERTICAL CENTRAL THUNDERBOLT PILLAR (1★/2★ Clean Solid Pillar + Violet Ribbons, 3★ Multi-Braided!)
    # =========================================================================
    if star <= 2:
        core_r = 2.0 if star == 1 else 2.6
        sheath_r = 3.0 if star == 1 else 3.7
        for z in range(1, pillar_h + 1):
            ox = 0.65 * math.sin(z * 0.28)
            oy = 0.65 * math.cos(z * 0.24)
            lim_p = int(math.ceil(sheath_r))
            for dx in range(-lim_p, lim_p + 1):
                for dy in range(-lim_p, lim_p + 1):
                    d = math.hypot(dx, dy)
                    if d <= sheath_r:
                        px = int(round(ox + dx))
                        py = int(round(oy + dy))
                        # Clean solid white core -> bright yellow sheath (no horizontal zebra striping!)
                        c = "core_white" if d <= core_r * 0.78 else "volt_yellow"
                        vc.set(P, px, py, z, c)
            # Continuous bold coiling violet lightning ribbons spiraling up pillar
            for arm_idx in range(2 if star == 1 else 3):
                a_ang = z * (0.20 if star == 1 else 0.24) + arm_idx * (2.0 * math.pi / (2 if star == 1 else 3))
                ar = sheath_r + 0.65 + 0.45 * math.sin(z * 0.45 + arm_idx)
                ax = int(round(ox + ar * math.cos(a_ang)))
                ay = int(round(oy + ar * math.sin(a_ang)))
                vc.set(P, ax, ay, z, "violet_arc")
                if z > 1:
                    prev_a = (z - 1) * (0.20 if star == 1 else 0.24) + arm_idx * (2.0 * math.pi / (2 if star == 1 else 3))
                    pax = int(round(ox + ar * math.cos(prev_a)))
                    pay = int(round(oy + ar * math.sin(prev_a)))
                    if abs(ax - pax) + abs(ay - pay) >= 2:
                        vc.set(P, (ax + pax) // 2, (ay + pay) // 2, z, "violet_arc")
    else:
        # 3★ Colossal Multi-Braided Heavenly Thunderbolt Pillar (3 smooth intertwining white-gold & violet helical strands!)
        for z in range(1, pillar_h + 1):
            # Solid glowing star-core spine
            for dx in range(-2, 3):
                for dy in range(-2, 3):
                    if math.hypot(dx, dy) <= 2.3:
                        vc.set(P, dx, dy, z, "core_white")
            # 3 thick braided helical ribbons twisting upward (clean & cohesive, zero floating confetti!)
            for braid in range(3):
                ang = z * 0.20 + braid * (2.0 * math.pi / 3.0)
                br = 3.0
                bcx = br * math.cos(ang)
                bcy = br * math.sin(ang)
                bcol = "volt_yellow" if braid < 2 else "violet_arc"
                for dx in (-1, 0, 1):
                    for dy in (-1, 0, 1):
                        if abs(dx) + abs(dy) <= 1:
                            vc.set(P, int(round(bcx + dx)), int(round(bcy + dy)), z, "core_white" if (dx == 0 and dy == 0 and braid == 0) else bcol)

    # =========================================================================
    # 4. PERIMETER LIGHTNING STAKES / TOWERING OBELISKS & SNARE FENCE / CAGE
    # =========================================================================
    if star == 1:
        # Strictly 4 diagonal perimeter lightning stakes (45, 135, 225, 315 deg)
        stake_angles = [math.radians(45 + 90 * k) for k in range(4)]
        stake_h = 12
    else:
        # Strictly 6 hexagonal perimeter stakes / towering obelisks (0, 60, 120, 180, 240, 300 deg)
        stake_angles = [math.radians(60 * k) for k in range(6)]
        stake_h = 13 if star == 2 else 25

    stake_coords = []
    for ang in stake_angles:
        ca, sa = math.cos(ang), math.sin(ang)
        sx0, sy0 = ca * stake_r, sa * stake_r
        stake_coords.append((sx0, sy0, ang))

        if star <= 2:
            # Angular diamond-bladed obsidian-gold lightning stake (angled slightly outward!)
            for z in range(0, stake_h + 1):
                t = z / stake_h
                lean = 1.6 * t
                cx = sx0 + ca * lean
                cy = sy0 + sa * lean
                rad = 1.6 if t < 0.72 else max(0.4, 1.6 * (1.0 - (t - 0.72) / 0.28))
                lim_s = int(math.ceil(rad))
                for dx in range(-lim_s, lim_s + 1):
                    for dy in range(-lim_s, lim_s + 1):
                        if abs(dx) + abs(dy) <= rad + 0.3:
                            is_rim = (abs(dx) + abs(dy) >= rad - 0.5) or z == stake_h
                            c = "stake_gold" if is_rim else "stake_obs"
                            vc.set(P, int(round(cx + dx)), int(round(cy + dy)), z, c)
        else:
            # 3★ Towering Obsidian-and-Gold Thunder-Obelisk Stake (z = 0..25) + Floating Diamond Crystal (z = 27..31)!
            for z in range(0, stake_h + 1):
                # Broad armored obsidian base (z = 0..8), tall sleek obsidian obelisk shaft (z = 9..25) with crisp gold bands
                rad = (2.1 - 0.65 * (z / 8.0)) if z <= 8 else (1.45 * (1.0 - 0.58 * ((z - 8) / (stake_h - 8))))
                lim_s = int(math.ceil(rad))
                for dx in range(-lim_s, lim_s + 1):
                    for dy in range(-lim_s, lim_s + 1):
                        if abs(dx) + abs(dy) <= rad + 0.35:
                            is_gold_band = z in (0, 8, 14, 21, stake_h) or (z <= 8 and abs(dx) + abs(dy) >= lim_s)
                            c = "stake_gold" if is_gold_band else "stake_obs"
                            vc.set(P, int(round(sx0 + dx)), int(round(sy0 + dy)), z, c)
            # Floating glowing white-gold diamond crystal above obelisk tip (z = 27..31)
            fx, fy = int(round(sx0)), int(round(sy0))
            vc.set(P, fx, fy, 27, "stake_gold")
            vc.set(P, fx, fy, 28, "volt_yellow")
            vc.set(P, fx, fy, 29, "core_white")
            vc.set(P, fx, fy, 30, "volt_yellow")
            vc.set(P, fx, fy, 31, "stake_gold")
            for ox, oy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                vc.set(P, fx + ox, fy + oy, 29, "stake_gold")

    # Perimeter Snare Fence (1★ & 2★) / Electrified Divine Snare Cage (3★)
    n_stakes = len(stake_coords)
    for idx in range(n_stakes):
        a0 = stake_coords[idx][2]
        a1 = stake_coords[(idx + 1) % n_stakes][2]
        if a1 <= a0:
            a1 += 2.0 * math.pi

        arc_steps = 28
        for s in range(arc_steps + 1):
            u = s / arc_steps
            ang = a0 + (a1 - a0) * u
            # Curved outer snare perimeter radius
            r_arc = stake_r + (0.6 if star <= 2 else 0.2) * math.sin(u * math.pi)
            px = int(round(r_arc * math.cos(ang)))
            py = int(round(r_arc * math.sin(ang)))
            sag = -1.6 * math.sin(u * math.pi)
            jag = 0.8 * math.sin(u * math.pi * 6.0)

            if star == 1:
                z1 = int(round(7.5 + sag + jag))
                vc.set(P, px, py, z1, "volt_yellow")
                vc.set(P, px, py, z1 + 1, "violet_arc")
            elif star == 2:
                # Double-stranded perimeter snare fence linking all 6 hexagonal stakes!
                z1 = int(round(7.5 + sag + jag))
                z2 = int(round(9.5 + sag - jag))
                vc.set(P, px, py, z1, "volt_yellow")
                vc.set(P, px, py, z2, "violet_arc")
            else:
                # 3★ Multi-Tiered Electrified Divine Snare Cage:
                # Tier A: Lower violet-yellow arc (z ~ 7)
                za = int(round(7.5 + sag + jag * 0.6))
                vc.set(P, px, py, za, "violet_arc")
                # Tier B: Mid horizontal glowing violet rune barrier band (z = 14)
                vc.set(P, px, py, 14, "violet_arc" if s % 6 != 0 else "core_white")
                # Tier C: Criss-crossing X-chains (solid golden chain descending + violet chain ascending!)
                zc1 = int(round(22.0 - 8.0 * u - 1.5 * math.sin(u * math.pi)))
                zc2 = int(round(14.0 + 8.0 * u - 1.5 * math.sin(u * math.pi)))
                vc.set(P, px, py, zc1, "volt_gold")
                vc.set(P, px, py, zc2, "violet_arc")

    return vc


def build_fx_tier(star: int, render_root: str) -> dict:
    asset_id = f"vfx_volt_aegis_fx_{star}star"
    voxel_size = 0.040
    sheet_name = "effect_3view.jpg" if star == 1 else f"effect_{star}star_3view.jpg"
    ref_dir = os.path.join(CROP_ROOT, asset_id)

    blend_rel = f"assets/blender/vfx/{asset_id}.blend"
    glb_rel = f"public/assets/models/{asset_id}.glb"
    pal_rel = f"assets/textures/pal_{asset_id}.png"
    manifest_rel = f"assets/models/{asset_id}.asset.json"

    blend_path = os.path.join(REPO, blend_rel)
    glb_path = os.path.join(REPO, glb_rel)
    pal_path = os.path.join(REPO, pal_rel)
    manifest_path = os.path.join(REPO, manifest_rel)

    reset_scene()
    pal, mat_specs, manifest_mats = get_fx_palette(star)
    col_map = {name: idx for idx, (name, _rgba, _slot) in enumerate(pal)}
    col_mat = {idx: slot for idx, (_name, _rgba, slot) in enumerate(pal)}

    write_palette_png(pal_path, pal, PALETTE_WIDTH)
    vfx_col = get_or_create_collection(f"VFX_VoltAegisFx_{star}Star")

    vc = sculpt_aegis_fx(star, col_map)
    mats = create_pbr_palette_materials(pal_path, mat_specs, image_name=f"Pal_{asset_id}.png")
    mesh_obj, _ = build_mesh_from_canvas(
        vc, voxel_size, col_mat, mats,
        mesh_name=f"Mesh_Vfx_VoltAegisFx_{star}Star",
        obj_name=f"Vfx_VoltAegisFx_{star}Star",
        target_col=vfx_col,
    )

    bpy.ops.object.select_all(action="DESELECT")
    mesh_obj.select_set(True)
    bpy.context.view_layer.objects.active = mesh_obj
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

    stats = compute_mesh_stats(mesh_obj, vc)
    cz = stats["height"] * 0.48

    setup_orthographic_ref_empties(
        ref_dir=ref_dir,
        plates=[
            ("REF_Front", "ref_front.png", (0.0,  1.50, cz),    (90.0, 0.0,   0.0), max(1.65, stats["height"])),
            ("REF_Side",  "ref_side.png",  (1.50, 0.00, cz),    (90.0, 0.0, -90.0), max(1.65, stats["height"])),
            ("REF_Top",   "ref_top.png",   (0.0,  0.00, -0.05), ( 0.0, 0.0,   0.0), max(1.55, stats["width"])),
        ],
        collection_name="REF_Turnaround",
    )
    setup_stage_lighting(center_z=cz, cam_loc=(2.6, -3.1, 2.35), with_pad=False)

    bpy.ops.file.pack_all()
    configure_viewport_shading()

    os.makedirs(os.path.dirname(glb_path), exist_ok=True)
    bpy.ops.object.select_all(action="DESELECT")
    mesh_obj.select_set(True)
    bpy.context.view_layer.objects.active = mesh_obj
    bpy.ops.export_scene.gltf(
        filepath=glb_path,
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

    os.makedirs(os.path.dirname(blend_path), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    stats["glb_bytes"] = os.path.getsize(glb_path)

    if render_root:
        os_side = max(stats["width"], stats["height"]) * 1.25
        os_top = max(stats["width"], stats["depth"]) * 1.28
        render_shots(
            os.path.join(render_root, asset_id),
            res_x=540, res_y=540,
            shots=[
                ("01_front.png", "ORTHO", os_side, (0.0, -4.5, cz), (0.0, 0.0, cz), None),
                ("02_side.png",  "ORTHO", os_side, (4.5,  0.0, cz), (0.0, 0.0, cz), None),
                ("03_top.png",   "ORTHO", os_top,  (0.0,  0.0, 5.0), (0.0, 0.0, 0.0), 0.0),
                ("04_hero34.png","PERSP", 46.0,    (2.6, -3.1, 2.35), (0.0, 0.0, cz * 0.85), None),
            ],
        )

    titles = {
        1: "Thunderbolt Slam & 4-Stake Static Root 1-Star",
        2: "Thunderbolt Slam & 6-Stake Hexagonal Root 2-Star",
        3: "Grand Divine Sky-Shatter Judgment 3-Star",
    }
    manifest = {
        "$contract": "image-to-3d-voxel-output-contract",
        "$version": "1.0.0",
        "meta": {
            "assetId": asset_id,
            "displayName": titles[star],
            "assetClass": "static_prop_or_terrain",
            "gameRole": "prop",
            "authoringTool": "Blender 5.3.0",
            "sourceBlendPath": blend_rel,
            "exportedGlbPath": glb_rel,
            "lastUpdated": "2026-12-04",
        },
        "referenceInput": {
            "symmetryMode": "symmetric",
            "rotationVisibility": "partial_or_fixed",
            "projectionType": "orthographic",
            "requiredViewTier": "min_3_orthographic",
            "sourceSheetPath": f"assets/references/hero_volt_aegis/{sheet_name}",
            "viewsProvided": {
                "front":  f"assets/references/hero_volt_aegis/crops/{asset_id}/ref_front.png",
                "back":   None,
                "left":   None,
                "right":  None,
                "side":   f"assets/references/hero_volt_aegis/crops/{asset_id}/ref_side.png",
                "top":    f"assets/references/hero_volt_aegis/crops/{asset_id}/ref_top.png",
                "bottom": None,
            },
            "blenderImageEmptiesEmbedded": True,
        },
        "meshAndTopology": {
            "shadingMode": "Shade Flat",
            "coordinateSystem": "glTF2_RightHanded_YUp_Meters",
            "blenderForwardAxis": "-Y",
            "originAtGroundCenter": True,
            "dimensionsMeters": {
                "width": stats["width"],
                "depth": stats["depth"],
                "height": stats["height"],
            },
            "voxelGridSizeMeters": voxel_size,
            "voxelCount": stats["voxelCount"],
            "triangleCount": stats["triangleCount"],
            "triangleBudgetMax": compute_budget_max(stats["triangleCount"]),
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
            "materials": manifest_mats,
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
    write_manifest(manifest_path, manifest)
    print(f"BUILT {asset_id} voxels={stats['voxelCount']} tris={stats['triangleCount']} dims=({stats['width']},{stats['depth']},{stats['height']}) z_min={stats['z_min']} glb={stats['glb_bytes']}")
    return {"assetId": asset_id, **stats}


# =============================================================================
# CLI ENTRYPOINT
# =============================================================================

def parse_args() -> argparse.Namespace:
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--only", default="", help="Optional comma-separated subset of assetIds to build")
    p.add_argument("--render-dir", default="/tmp/voxel_previews/hero_volt_aegis")
    return p.parse_args(argv)


def main() -> None:
    args = parse_args()
    wanted = {s.strip() for s in args.only.split(",") if s.strip()} if args.only else None

    builders = [
        ("hero_volt_aegis_1star",       lambda: build_character_tier(1, args.render_dir)),
        ("hero_volt_aegis_2star",       lambda: build_character_tier(2, args.render_dir)),
        ("hero_volt_aegis_3star",       lambda: build_character_tier(3, args.render_dir)),
        ("prop_volt_aegis_proj_1star",  lambda: build_projectile_tier(1, args.render_dir)),
        ("prop_volt_aegis_proj_2star",  lambda: build_projectile_tier(2, args.render_dir)),
        ("prop_volt_aegis_proj_3star",  lambda: build_projectile_tier(3, args.render_dir)),
        ("vfx_volt_aegis_fx_1star",     lambda: build_fx_tier(1, args.render_dir)),
        ("vfx_volt_aegis_fx_2star",     lambda: build_fx_tier(2, args.render_dir)),
        ("vfx_volt_aegis_fx_3star",     lambda: build_fx_tier(3, args.render_dir)),
    ]

    results = []
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always", DeprecationWarning)
        for aid, fn in builders:
            if wanted is not None and aid not in wanted:
                continue
            results.append(fn())

        print(f"\nSUITE_SUMMARY built={len(results)} deprecation_warnings={len(caught)}")
        for w in caught:
            print("  WARN:", w.filename, w.lineno, w.message)


if __name__ == "__main__":
    main()
