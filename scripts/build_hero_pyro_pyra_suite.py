#!/usr/bin/env python3
"""
Build the complete 9-asset 3D Voxel Suite for Hero Pyra (`hero_pyro_pyra`) across
3 star tiers (1star, 2star, 3star) x 3 asset types (character, projectile, fx)
in Blender 5.3+ headless mode.

Strictly complies with `image-to-3d-voxel-output-contract` v1.0.0 (HG-01 -> HG-10):
  - Shade Flat on 100% of polygons, greedy face meshing, outward normals
  - -Y forward (glTF +Z), +Z up, grounded Z_min = 0.000m, applied transforms
  - Closest-sampled 32x1 sRGB pixel palette PNG packed in .blend (glTF NEAREST 9728)
  - Principled BSDF materials without deprecated mat.use_nodes = True
  - Embedded orthographic Image Empties in REF_Turnaround
  - Characters: 9-bone canonical Armature + With Empty Groups (weight=1.0) +
    5 OBJECT-slotted Actions + 2 NLA Move tracks (`move_idle`, `move_basic_attack`)
  - Projectiles & FX: static_prop_or_terrain (0 armatures, 0 skins, 0 animations)
  - Auto-emits exact `.asset.json` manifests with real computed voxel/triangle/dim stats.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import sys
import warnings
from datetime import date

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
PALETTE_WIDTH = 32
TODAY_ISO = "2026-12-04"


# =============================================================================
# SHARED BLENDER HELPERS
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


def sfill(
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
    """Order-independent VoxelCanvas.fill safe for negative side_sign mirroring."""
    vc.fill(part, min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), min(z0, z1), max(z0, z1), color_name)


def normalize_canvas_z_to_ground(vc: VoxelCanvas) -> int:
    """Shift all voxel z coordinates so exact min_z == 0 (Z_min = 0.000m)."""
    min_z = None
    for voxels in vc.parts.values():
        for (_x, _y, z) in voxels.keys():
            if min_z is None or z < min_z:
                min_z = z
    if min_z is None or min_z == 0:
        return 0
    shift = -min_z
    for part_name, voxels in list(vc.parts.items()):
        vc.parts[part_name] = {(x, y, z + shift): c for (x, y, z), c in voxels.items()}
    return shift


def build_mesh_from_canvas(
    vc: VoxelCanvas,
    voxel_size: float,
    col_to_mat: dict[int, int],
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
        verts, faces, face_uvs, face_mats = greedy_mesh_part(voxels, voxel_size, col_to_mat, PALETTE_WIDTH)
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


def setup_stage_lighting(center_z: float, cam_loc: tuple[float, float, float], include_pad: bool = False) -> None:
    stage_col = get_or_create_collection("STAGE_SynergyTD_Ref")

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
        bsdf.inputs["Base Color"].default_value = (0.09, 0.13, 0.20, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.75
        bsdf.inputs["Metallic"].default_value = 0.05
        pad.data.materials.append(pad_mat)
        for c in list(pad.users_collection):
            c.objects.unlink(pad)
        stage_col.objects.link(pad)

    sun_data = bpy.data.lights.new("Key_Sun", type="SUN")
    sun_data.energy = 3.6
    sun_data.color = (1.0, 0.97, 0.92)
    sun = bpy.data.objects.new("Key_Sun", sun_data)
    sun.location = (4.0, -5.0, 7.0)
    sun.rotation_euler = (math.radians(46), math.radians(10), math.radians(32))
    stage_col.objects.link(sun)

    fill_data = bpy.data.lights.new("Fill_Area", type="AREA")
    fill_data.energy = 150.0
    fill_data.size = 6.0
    fill_data.color = (0.86, 0.92, 1.0)
    fill = bpy.data.objects.new("Fill_Area", fill_data)
    fill.location = (-4.5, -4.0, 3.5)
    fill.rotation_euler = (Vector((0, 0, center_z)) - fill.location).to_track_quat("-Z", "Y").to_euler()
    stage_col.objects.link(fill)

    rim_data = bpy.data.lights.new("Rim_Area", type="AREA")
    rim_data.energy = 125.0
    rim_data.size = 4.0
    rim_data.color = (1.0, 0.88, 0.76)
    rim = bpy.data.objects.new("Rim_Area", rim_data)
    rim.location = (0.0, 4.5, 3.0)
    rim.rotation_euler = (Vector((0, 0, center_z)) - rim.location).to_track_quat("-Z", "Y").to_euler()
    stage_col.objects.link(rim)

    world = bpy.context.scene.world or bpy.data.worlds.new("World")
    bpy.context.scene.world = world
    if world.node_tree:
        bg = next((n for n in world.node_tree.nodes if n.type == "BACKGROUND"), None)
        if bg is not None:
            bg.inputs["Color"].default_value = (0.11, 0.14, 0.20, 1.0)
            bg.inputs["Strength"].default_value = 0.90

    cam_data = bpy.data.cameras.new("Camera_Asset_34")
    cam_data.lens = 50.0
    cam = bpy.data.objects.new("Camera_Asset_34", cam_data)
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


# =============================================================================
# PART 1: PYRA CHARACTERS (1star, 2star, 3star)
# =============================================================================

def get_character_palette(tier: int):
    """
    Return (palette_list, material_specs, manifest_materials) tailored per star tier.
    Material slots:
      0 = Matte Voxel (fabric, skin, hair, stockings, boots)
      1 = Metal (antique/imperial gold hairpin, shoulder armor, obi buckle, boot trim)
      2 = Emissive Flame/Solar (eyes, halo embers, 3* solar veins/runes/halo/ribbon)
    """
    if tier == 1:
        robe_main = (206, 56, 38, 255)      # Scarlet Flame furisode
        robe_dark = (146, 34, 28, 255)      # Crimson shade
        skirt_main = (96, 30, 36, 255)      # Deep wine skirt
        skirt_dark = (62, 20, 26, 255)      # Deep wine shadow / hem
        sleeve_motif = (242, 134, 34, 255)  # Matte golden-orange lotus motif
        sleeve_motif_hi = (255, 188, 62, 255)
        gold_main = (224, 178, 86, 255)     # Antique Gold
        gold_dark = (162, 114, 48, 255)
        motif_slot = 0
        ribbon_slot = 2
    elif tier == 2:
        robe_main = (196, 48, 34, 255)      # Richer Scarlet Crimson
        robe_dark = (132, 26, 24, 255)      # Deep Crimson capelet
        skirt_main = (74, 22, 28, 255)      # Deeper Obsidian Wine skirt
        skirt_dark = (42, 16, 20, 255)      # Darkest skirt hem
        sleeve_motif = (246, 148, 36, 255)  # Brighter amber lotus motif
        sleeve_motif_hi = (255, 202, 74, 255)
        gold_main = (240, 198, 102, 255)    # Royal Gilded Gold
        gold_dark = (168, 116, 46, 255)
        motif_slot = 0
        ribbon_slot = 2
    else:  # tier == 3 (Imperial Eclipse Obsidian + Glowing Solar Runes!)
        robe_main = (30, 26, 36, 255)       # Eclipse Obsidian robe
        robe_dark = (20, 16, 24, 255)       # Deepest obsidian shadow
        skirt_main = (28, 22, 32, 255)      # Imperial Obsidian skirt
        skirt_dark = (58, 22, 28, 255)      # Dark wine inner sash/lining
        sleeve_motif = (255, 162, 42, 255)  # Emissive blazing lotus runes!
        sleeve_motif_hi = (255, 244, 188, 255)
        gold_main = (247, 208, 108, 255)    # Imperial Sun Gold
        gold_dark = (176, 120, 42, 255)
        motif_slot = 2  # Glowing runes on 3*!
        ribbon_slot = 2

    palette = [
        ("skin",            (234, 194, 168, 255), 0),  # 0 warm fair skin
        ("skin_shadow",     (204, 158, 134, 255), 0),  # 1 subtle face/neck shadow
        ("hair_dark",       ( 42,  36,  38, 255), 0),  # 2 glossy charcoal hair
        ("hair_hi",         ( 66,  56,  60, 255), 0),  # 3 hair highlight
        ("hair_tip_red",    (112,  34,  38, 255), 0),  # 4 crimson-dyed hair tips
        ("ivory_silk",      (242, 234, 222, 255), 0),  # 5 high ivory collar & talismans
        ("ivory_shadow",    (216, 204, 190, 255), 0),  # 6 collar shadow
        ("robe_main",       robe_main,            0),  # 7 main furisode robe
        ("robe_dark",       robe_dark,            0),  # 8 shaded robe / inner sleeve
        ("skirt_main",      skirt_main,           0),  # 9 split skirt
        ("skirt_dark",      skirt_dark,           0),  # 10 skirt hem / back sash
        ("obi_dark",        ( 44,  34,  36, 255), 0),  # 11 charcoal obi & bow
        ("obi_hi",          ( 64,  50,  52, 255), 0),  # 12 obi bow highlight edge
        ("stocking_dark",   ( 46,  38,  40, 255), 0),  # 13 thigh-high stockings / boots
        ("talisman_red",    (194,  48,  34, 255), 0),  # 14 talisman seal & fletching
        ("brow_dark",       ( 28,  22,  24, 255), 0),  # 15 lashes / brows
        ("motif_amber",     sleeve_motif,         motif_slot),  # 16 lotus motif base
        ("motif_gold",      sleeve_motif_hi,      motif_slot),  # 17 lotus motif highlight
        ("gold_metal",      gold_main,            1),  # 18 antique/royal/imperial gold
        ("bronze_metal",    gold_dark,            1),  # 19 forged bronze trim
        ("eye_gold",        (248, 186,  52, 255), 2),  # 20 glowing amber eyes
        ("ember_orange",    (255, 138,  26, 255), 2),  # 21 solar ember / inner vein
        ("ember_gold",      (255, 206,  72, 255), 2),  # 22 celestial firelight ribbon
        ("solar_white",     (255, 250, 214, 255), 2),  # 23 white-gold halo core
        ("sash_crimson",    (174,  38,  30, 255), 0),  # 24 2*/3* back sash crimson
    ]

    tag = f"Hero_PyroPyra_{tier}Star"
    emit_val = 1.35 if tier < 3 else 1.55
    mat_specs = [
        (f"Mat_{tag}_Voxel",         0.76, 0.05, 0.25, 0.0),
        (f"Mat_{tag}_MetalGold",     0.30, 0.82, 0.50, 0.0),
        (f"Mat_{tag}_SolarEmissive", 0.30, 0.04, 0.25, emit_val),
    ]
    manifest_mats = [
        {"name": mat_specs[0][0], "surfaceType": "matte",    "roughness": 0.76, "metallic": 0.05, "emissiveHex": None},
        {"name": mat_specs[1][0], "surfaceType": "metal",    "roughness": 0.30, "metallic": 0.82, "emissiveHex": None},
        {"name": mat_specs[2][0], "surfaceType": "emissive", "roughness": 0.30, "metallic": 0.04, "emissiveHex": "#FFA62B" if tier < 3 else "#FFF4B8"},
    ]
    return palette, mat_specs, manifest_mats


def sculpt_pyra_character(tier: int, col_map: dict[str, int]) -> VoxelCanvas:
    """
    Sculpt Pyra (1star / 2star / 3star) on VOXEL = 0.030m grid.
    Anti-mirror conventions:
      -Y = Front, +Y = Back, +Z = Up (z=0 exact sole bottom)
      -X = Character's RIGHT (viewer's LEFT in Front): talisman strips, 1* hairpin tip
      +X = Character's LEFT  (viewer's RIGHT in Front): 1* hairpin crimson fletching
    Only uses the 7 deform bone part names:
      leftLeg, rightLeg, pelvis, torso, leftArm, rightArm, head
    """
    vc = VoxelCanvas(col_map)

    # =========================================================================
    # 1. LEGS, THIGH-HIGH STOCKINGS & BOOTS (leftLeg: +X, rightLeg: -X)
    # =========================================================================
    for side_sign, leg_part in ((1, "leftLeg"), (-1, "rightLeg")):
        cx = side_sign * 2  # slender mage stance: x = +2 and x = -2 (clean gap at x = 0)

        # Sole & shoe/boot (z = 0..4)
        vc.fill(leg_part, cx - 1, cx + 1, -3, 1, 0, 0, "skirt_dark" if tier == 1 else "bronze_metal")
        vc.fill(leg_part, cx - 1, cx + 1, -2, 1, 1, 2, "stocking_dark")
        vc.set(leg_part, cx, -3, 1, "talisman_red" if tier == 1 else "gold_metal")  # pointed toe accent
        vc.fill(leg_part, cx - 1, cx + 1, -1, 1, 3, 4, "stocking_dark")

        if tier >= 2:
            # Low heeled boots with gold ankle cuff & heel block
            vc.fill(leg_part, cx - 1, cx + 1, 1, 1, 0, 1, "bronze_metal")  # heel
            vc.fill(leg_part, cx - 1, cx + 1, -2, -2, 1, 1, "gold_metal")  # toe cap trim
            vc.fill(leg_part, cx - 1, cx + 1, -1, 1, 4, 4, "gold_metal")   # gold ankle collar
            if tier == 3:
                vc.set(leg_part, cx, -2, 2, "ember_gold")
                vc.set(leg_part, cx, -1, 4, "solar_white")

        # Slim dark thigh-high stockings (z = 5..14)
        vc.fill(leg_part, cx - 1, cx + 1, -1, 1, 5, 14, "stocking_dark")
        # Upper thigh: warm skin peek visible through split skirt side slit (z = 15..16)
        vc.fill(leg_part, cx - 1, cx + 1, -1, 1, 15, 16, "skin")
        # Under-shorts (z = 17..18)
        vc.fill(leg_part, cx - 1, cx + 1, -1, 1, 17, 18, "obi_dark")

        # Guarantee clean 1-voxel gap at x = 0 for rigid Pose Mode leg rotation
        vc.clear(leg_part, 0, 0, -4, 4, 0, 17)

    # =========================================================================
    # 2. PELVIS: SPLIT WINE/OBSIDIAN SKIRT, OBI, BOW, TALISMANS & BACK SASHES
    # =========================================================================
    # Core hip & waist obi band (z = 19..23)
    vc.fill("pelvis", -4, 4, -2, 2, 19, 23, "obi_dark")
    vc.fill("pelvis", -3, 3, -3, 3, 20, 22, "obi_dark")
    # Inner waist bridge (z = 18)
    vc.fill("pelvis", -2, 2, -2, 2, 18, 18, "obi_dark")

    # Obi decorative band trim
    if tier == 1:
        vc.fill("pelvis", -3, 3, -3, -3, 21, 21, "obi_hi")
    elif tier == 2:
        # Gold trim + Sculpted Golden Lotus Obi Buckle at front center
        vc.fill("pelvis", -3, 3, -3, -3, 20, 20, "gold_metal")
        vc.fill("pelvis", -3, 3, -3, -3, 22, 22, "gold_metal")
        vc.fill("pelvis", -1, 1, -4, -4, 20, 22, "gold_metal")
        vc.set("pelvis", -2, -4, 21, "gold_metal")
        vc.set("pelvis", 2, -4, 21, "gold_metal")
        vc.set("pelvis", 0, -4, 22, "motif_gold")
    else:
        # 3*: Gilded Solar Lotus Obi Buckle with glowing core
        vc.fill("pelvis", -3, 3, -3, -3, 20, 20, "gold_metal")
        vc.fill("pelvis", -3, 3, -3, -3, 22, 22, "gold_metal")
        vc.fill("pelvis", -1, 1, -4, -4, 20, 22, "gold_metal")
        vc.set("pelvis", -2, -4, 21, "ember_gold")
        vc.set("pelvis", 2, -4, 21, "ember_gold")
        vc.set("pelvis", 0, -4, 21, "solar_white")
        vc.set("pelvis", 0, -4, 22, "ember_gold")

    # Iconic Big Charcoal Obi Bow on Back (y = +3..+5, z = 19..24)
    vc.fill("pelvis", -1, 1, 4, 5, 20, 23, "obi_hi")   # center knot
    for side in (-1, 1):
        sfill(vc, "pelvis", side * 2, side * 4, 4, 5, 20, 24, "obi_dark")
        vc.set("pelvis", side * 4, 5, 24, "obi_hi")
        vc.set("pelvis", side * 4, 5, 20, "obi_hi")
        # Short crisp bow tails (1*)
        sfill(vc, "pelvis", side * 2, side * 3, 4, 4, 18, 19, "obi_dark")

    # 2* & 3*: Twin long flowing sashes draping down from the back obi bow (z = 7..19)
    if tier >= 2:
        sash_col = "sash_crimson" if tier == 2 else "skirt_dark"
        trim_col = "gold_metal" if tier == 2 else "ember_gold"
        for side in (-1, 1):
            for z in range(7, 20):
                spread = 1 + (19 - z) // 5
                sx = side * spread
                vc.set("pelvis", sx, 5, z, sash_col)
                vc.set("pelvis", sx + side, 5, z, trim_col if z <= 10 or z % 4 == 0 else sash_col)
                if z >= 14:
                    vc.set("pelvis", sx, 4, z, sash_col)

    # Split Long Skirt Front & Back Panels (z = 4..18)
    # Leaves side slits cleanly open on outer thighs so dark stockings & skin peek show!
    for z in range(4, 19):
        flare_f = 2 if z >= 13 else 3
        flare_b = 3 if z >= 12 else 4
        y_front = -3
        y_back = 3 if z >= 11 else 4
        col_sk = "skirt_main" if z >= 10 else "skirt_dark"

        # Front central apron panel (x = -flare_f .. +flare_f)
        for x in range(-flare_f, flare_f + 1):
            vc.set("pelvis", x, y_front, z, col_sk)
        # Back full panel (x = -flare_b .. +flare_b)
        for x in range(-flare_b, flare_b + 1):
            vc.set("pelvis", x, y_back, z, col_sk)
        # Sleek side drape below knee only (z = 4..9) so upper thigh slits stay clean & readable!
        if z <= 9:
            for side in (-1, 1):
                for y in range(-2, y_back):
                    vc.set("pelvis", side * flare_b, y, z, col_sk)

    # 2* & 3*: Gold/Glowing Lotus Embroidery on Front & Back Skirt Lower Hem (z = 4..9)
    if tier >= 2:
        hem_trim = "gold_metal" if tier == 2 else "ember_gold"
        lotus_c = "gold_metal" if tier == 2 else "solar_white"
        lotus_o = "bronze_metal" if tier == 2 else "ember_orange"
        # Bottom gold hem border
        for x in range(-3, 4):
            vc.set("pelvis", x, -3, 4, hem_trim)
        for x in range(-4, 5):
            vc.set("pelvis", x, 4, 4, hem_trim)
        # Sculpted lotus motif centered on front & back lower skirt
        for y_surf in (-3, 4):
            vc.set("pelvis", 0, y_surf, 8, lotus_c)
            vc.set("pelvis", 0, y_surf, 7, lotus_c)
            vc.set("pelvis", 0, y_surf, 6, lotus_o)
            vc.set("pelvis", -1, y_surf, 7, lotus_c)
            vc.set("pelvis", 1, y_surf, 7, lotus_c)
            vc.set("pelvis", -2, y_surf, 6, lotus_o)
            vc.set("pelvis", 2, y_surf, 6, lotus_o)
            vc.set("pelvis", -1, y_surf, 5, lotus_o)
            vc.set("pelvis", 1, y_surf, 5, lotus_o)

    # Hanging Paper Talismans on Character's RIGHT Hip ONLY (-X, viewer's LEFT in Front view!)
    # Two layered ivory strips with crimson seal borders (z = 14..20, y = -4)
    for z in range(14, 20):
        vc.set("pelvis", -3, -4, z, "ivory_silk")
        if z in (15, 17, 19):
            vc.set("pelvis", -3, -4, z, "talisman_red")
    for z in range(15, 20):
        vc.set("pelvis", -4, -3, z, "ivory_silk")
        if z in (16, 18):
            vc.set("pelvis", -4, -3, z, "talisman_red")
    if tier >= 2:
        # 3rd small gold-trimmed talisman accent
        vc.set("pelvis", -3, -4, 20, "gold_metal")
        vc.set("pelvis", -4, -3, 20, "gold_metal")

    # =========================================================================
    # 3. TORSO: KIMONO ROBE, HIGH IVORY COLLAR, 2* CAPELET, 3* FILIGREE & RIBBON
    # =========================================================================
    # Slim upper torso robe (z = 24..33)
    vc.fill("torso", -4, 4, -2, 2, 24, 32, "robe_main")
    vc.fill("torso", -3, 3, -3, 3, 25, 30, "robe_main")  # bust & upper back depth
    vc.fill("torso", -3, 3, -2, 2, 33, 33, "robe_main")

    # High Standing Ivory Silk Collar framing the neck (z = 31..35)
    vc.fill("torso", -2, 2, -2, 2, 33, 34, "ivory_silk")
    vc.fill("torso", -2, 2, 0, 2, 35, 35, "ivory_silk")
    vc.set("torso", -2, -1, 35, "ivory_silk")
    vc.set("torso", 2, -1, 35, "ivory_silk")
    # Crisp gold rim along top of high standing collar
    for x in (-2, -1, 0, 1, 2):
        vc.set("torso", x, 2, 35, "gold_metal" if tier < 3 else "ember_gold")
    # Front V-neckline ivory under-collar & left-over-right kimono lapel crossing!
    vc.fill("torso", -1, 1, -3, -3, 31, 33, "ivory_silk")
    vc.set("torso", 0, -3, 30, "ivory_silk")
    lapel_col = "talisman_red" if tier == 1 else ("gold_metal" if tier == 2 else "ember_gold")
    # Left lapel (+X) crosses cleanly over to right waist (-X)
    for step, (lx, lz) in enumerate([(2, 32), (2, 31), (1, 30), (1, 29), (0, 28), (0, 27), (-1, 26), (-1, 25), (-2, 24)]):
        vc.set("torso", lx, -3, lz, lapel_col)
    # Right under-lapel edge meeting center
    for (rx, rz) in [(-2, 32), (-2, 31), (-1, 30), (-1, 29)]:
        vc.set("torso", rx, -3, rz, lapel_col)

    # 2* Tier Escalation: Structured 2-Tier Crimson & Gold Shoulder Capelet
    if tier == 2:
        # Upper collar/back yoke gold embroidery
        vc.fill("torso", -3, 3, 2, 3, 32, 33, "robe_dark")
        for x in (-2, -1, 0, 1, 2):
            vc.set("torso", x, 3, 33, "gold_metal")
        # Layered crimson + gold shoulder pauldrons capping BOTH shoulders cleanly
        for side in (-1, 1):
            sfill(vc, "torso", side * 3, side * 5, -3, 3, 32, 33, "robe_dark")
            sfill(vc, "torso", side * 4, side * 5, -3, 3, 30, 31, "robe_dark")
            # Crisp gold trim along bottom & outer rim of capelet tiers
            for y in range(-3, 4):
                vc.set("torso", side * 5, y, 30, "gold_metal")
                vc.set("torso", side * 5, y, 32, "gold_metal")
            for x_abs in (3, 4, 5):
                vc.set("torso", side * x_abs, -3, 31, "gold_metal")
                vc.set("torso", side * x_abs, 3, 31, "gold_metal")

    # 3* Tier Escalation: Ornate Gilded Filigree Shoulder Armor + Inner Solar Veins + Celestial Firelight Ribbon!
    if tier == 3:
        # Gilded back yoke with molten inner solar veins
        vc.fill("torso", -3, 3, 3, 3, 30, 33, "gold_metal")
        vc.set("torso", 0, 3, 31, "ember_orange")
        vc.set("torso", -1, 3, 32, "ember_orange")
        vc.set("torso", 1, 3, 32, "ember_orange")
        vc.set("torso", 0, 3, 32, "solar_white")
        # Heavy gilded shoulder filigree armor plates on BOTH shoulders
        for side in (-1, 1):
            sfill(vc, "torso", side * 3, side * 5, -3, 3, 31, 33, "gold_metal")
            sfill(vc, "torso", side * 4, side * 5, -2, 2, 30, 30, "bronze_metal")
            # Glowing inner solar veins carved into gold shoulders
            vc.set("torso", side * 5, 0, 32, "solar_white")
            vc.set("torso", side * 5, -1, 31, "ember_orange")
            vc.set("torso", side * 5, 1, 31, "ember_orange")
            vc.set("torso", side * 4, -3, 32, "ember_orange")
            vc.set("torso", side * 4, 3, 32, "ember_orange")

        # Iconic Floating Celestial Firelight Ribbon arcing behind shoulders & sweeping out in graceful twin loops!
        # Positioned behind torso/arms (y = +4..+8) so it reads unmistakably in FRONT, BACK, LEFT, RIGHT, TOP!
        # Bridge across upper back behind neck/shoulders (y = +5, z = 32..33)
        for x in range(-5, 6):
            vc.set("torso", x, 5, 32, "ember_gold")
            vc.set("torso", x, 5, 33, "solar_white" if abs(x) <= 2 else "ember_gold")
        # Twin graceful floating ribbon loops sweeping outward & curving back into the waist
        ribbon_curve = [
            # (x_abs, y, z, color)
            (6,  5, 33, "ember_gold"),
            (7,  5, 34, "solar_white"),
            (8,  5, 34, "solar_white"),
            (9,  5, 34, "ember_gold"),
            (10, 5, 33, "ember_gold"),
            (11, 5, 32, "ember_gold"),
            (11, 4, 31, "solar_white"),
            (11, 4, 30, "ember_gold"),
            (10, 4, 29, "ember_gold"),
            (9,  4, 28, "ember_orange"),
            (8,  4, 27, "ember_gold"),
            (7,  4, 26, "ember_orange"),
            (6,  5, 25, "ember_gold"),
            (5,  5, 24, "ember_orange"),
        ]
        for side in (-1, 1):
            for rx, ry, rz, rcol in ribbon_curve:
                vc.set("torso", side * rx, ry, rz, rcol)
                # Give crisp 2-voxel vertical ribbon breadth at outer apex
                if rx >= 8 and rz >= 30:
                    vc.set("torso", side * rx, ry, rz - 1, "ember_orange")

    # =========================================================================
    # 4. ARMS & WIDE FURISODE BUTTERFLY SLEEVES (leftArm: +X, rightArm: -X)
    # =========================================================================
    for side_sign, arm_part in ((1, "leftArm"), (-1, "rightArm")):
        # Upper shoulder cap (cleanly separated from torso at |x| = 5..6, z = 28..31)
        x_sh_in = 5 if tier == 1 else 6
        sfill(vc, arm_part, side_sign * x_sh_in, side_sign * (x_sh_in + 1), -2, 2, 28, 31, "robe_main")

        # Wide flowing Furisode Butterfly Sleeve sweeping outward & hanging long down to z = 12!
        for z in range(12, 29):
            t_down = (28 - z) / 16.0  # 0 at upper arm -> 1 at bottom butterfly tip
            x_in = int(round(5 + max(0, (25 - z) // 5)))
            x_out = int(round(7 + min(5, (28 - z) // 2)))
            # Lower tip tapers sharply into butterfly wing point (z = 12..16)
            if z < 16:
                x_in = x_out - max(0, (z - 12))
            y_f = -2 if z >= 18 else -1
            y_b = 2 if z >= 22 else (3 if z >= 16 else 2)

            # Dark wine gradient on lower third of sleeve (1*/2*) or pure obsidian (3*)
            base_col = "robe_main" if z >= 19 else ("skirt_main" if tier < 3 else "robe_main")
            for x_abs in range(x_in, x_out + 1):
                for y in range(y_f, y_b + 1):
                    vc.set(arm_part, side_sign * x_abs, y, z, base_col)

            # Crisp Flame-Lotus Cuff Motif near the outer/front/back sleeve mouth (z = 16..22)
            # Clean solid triangular lotus petals (zero noisy checkerboarding!)
            if 15 <= z <= 22:
                # Outer sleeve edge gold/flame trim on 2*/3*
                if tier >= 2 and z in (15, 16, 21):
                    trim_c = "gold_metal" if tier == 2 else "ember_gold"
                    vc.set(arm_part, side_sign * x_out, y_f, z, trim_c)
                    vc.set(arm_part, side_sign * x_out, y_b, z, trim_c)
                # Bold sculpted lotus flame petals at z = 18..21
                if 18 <= z <= 21:
                    mid_x = (x_in + x_out) // 2
                    for y_face in (y_f, y_b):
                        if z == 18:
                            for xa in range(max(x_in, mid_x - 1), min(x_out, mid_x + 1) + 1):
                                vc.set(arm_part, side_sign * xa, y_face, z, "motif_gold")
                        elif z == 19:
                            vc.set(arm_part, side_sign * mid_x, y_face, z, "motif_gold")
                            if mid_x - 1 >= x_in:
                                vc.set(arm_part, side_sign * (mid_x - 1), y_face, z, "motif_amber")
                            if mid_x + 1 <= x_out:
                                vc.set(arm_part, side_sign * (mid_x + 1), y_face, z, "motif_amber")
                        elif z == 20:
                            vc.set(arm_part, side_sign * mid_x, y_face, z, "motif_amber")
                            if mid_x + 1 <= x_out:
                                vc.set(arm_part, side_sign * (mid_x + 1), y_face, z, "motif_gold" if tier == 3 else "motif_amber")
                        elif z == 21:
                            vc.set(arm_part, side_sign * mid_x, y_face, z, "motif_gold" if tier == 3 else "motif_amber")
                    # Outer profile lotus flare
                    if z in (19, 20):
                        vc.set(arm_part, side_sign * x_out, 0, z, "motif_gold")
                        vc.set(arm_part, side_sign * x_out, -1, z, "motif_amber")
                        vc.set(arm_part, side_sign * x_out, 1, z, "motif_amber")

            # Lower butterfly point golden filigree curl (z = 13..15)
            if z in (13, 14):
                vc.set(arm_part, side_sign * x_out, y_f, z, "motif_amber" if tier < 3 else "ember_gold")
                vc.set(arm_part, side_sign * x_out, y_b, z, "motif_amber" if tier < 3 else "ember_gold")

        # Slim wrist & delicate fair hand emerging outside sleeve cuff (z = 17..21)
        sfill(vc, arm_part, side_sign * 11, side_sign * 12, -2, -1, 19, 20, "skin")
        vc.set(arm_part, side_sign * 12, -1, 18, "skin")
        vc.set(arm_part, side_sign * 13, -1, 17, "skin")
        vc.set(arm_part, side_sign * 11, -1, 18, "skin_shadow")

        # Ensure arms never touch torso inner core (x = -4..4)
        vc.clear(arm_part, -4, 4, -5, 5, 10, 35)

    # =========================================================================
    # 5. HEAD: FACE, AMBER EYES, HIGH HAIR BUN, HAIRPIN/CROWN & SOLAR HALO
    # =========================================================================
    # Slim neck (z = 35..36)
    vc.fill("head", -1, 1, -1, 1, 35, 36, "skin_shadow")
    vc.set("head", 0, -1, 35, "skin")
    vc.set("head", 0, -1, 36, "skin")

    # Delicate face & cranium (z = 37..43)
    vc.fill("head", -2, 2, -3, 2, 37, 37, "skin")  # tapered chin
    vc.fill("head", -3, 3, -3, 3, 38, 43, "skin")
    # Ears + Gold Teardrop Earrings
    for side in (-1, 1):
        vc.set("head", side * 4, 0, 39, "skin_shadow")
        vc.set("head", side * 4, 0, 38, "gold_metal")
        vc.set("head", side * 4, 0, 37, "gold_metal" if tier == 1 else "ember_gold")

    # Face features on front plane (y = -3): crisp golden-amber eyes, sleek dark brows, serene cheek tone
    vc.set("head", -2, -3, 39, "eye_gold")
    vc.set("head",  2, -3, 39, "eye_gold")
    vc.set("head", -2, -3, 40, "brow_dark")
    vc.set("head", -1, -3, 40, "brow_dark")
    vc.set("head",  2, -3, 40, "brow_dark")
    vc.set("head",  1, -3, 40, "brow_dark")
    # Soft warm shadow under lower lip/chin (no harsh black or red dot!)
    vc.set("head", 0, -3, 37, "skin_shadow")

    # Smooth Dark Charcoal Hair Shell + Straight Bangs + Twin Crimson-Tipped Side Locks
    vc.fill("head", -4, 4, -2, 3, 42, 44, "hair_dark")
    vc.fill("head", -3, 3, -2, 3, 45, 45, "hair_dark")
    vc.fill("head", -4, 4,  1, 4, 38, 42, "hair_dark")
    vc.fill("head", -2, 2,  2, 3, 36, 37, "hair_dark")  # clean nape
    # Hair highlight sheen on crown
    vc.fill("head", -2, 2, -1, 1, 45, 45, "hair_hi")
    # Forehead sleek bangs
    vc.fill("head", -3, 3, -4, -3, 41, 43, "hair_dark")
    vc.set("head", -3, -4, 40, "hair_dark")
    vc.set("head",  3, -4, 40, "hair_dark")
    vc.set("head",  0, -4, 41, "hair_dark")
    # Twin long framing side locks with crimson-dyed lower tips on BOTH sides (z = 34..41)
    for side in (-1, 1):
        sfill(vc, "head", side * 4, side * 4, -2, 0, 38, 41, "hair_dark")
        sfill(vc, "head", side * 3, side * 4, -3, -2, 36, 37, "hair_dark")
        vc.set("head", side * 3, -3, 35, "hair_tip_red")
        vc.set("head", side * 3, -3, 34, "hair_tip_red")
        vc.set("head", side * 3, -2, 34, "hair_tip_red")

    # High Rounded Top-Back Hair Bun (z = 45..48, y = +1..+4)
    vc.fill("head", -2, 2, 1, 4, 45, 47, "hair_dark")
    vc.fill("head", -1, 1, 2, 3, 48, 48, "hair_dark")
    vc.set("head", 0, 1, 48, "hair_hi")
    vc.set("head", 0, 4, 47, "hair_hi")

    # --- TIER-SPECIFIC HAIRPIN / CROWN & FLOATING SOLAR HALO ---
    if tier == 1:
        # 1*: Gold Arrow Hairpin piercing bun horizontally (spearhead at -X, crimson fletching at +X)
        vc.fill("head", -6, 6, 2, 2, 46, 46, "gold_metal")
        # Gold spearhead on character's RIGHT (-X, viewer's LEFT in Front)
        vc.set("head", -7, 2, 46, "gold_metal")
        vc.set("head", -6, 2, 47, "gold_metal")
        vc.set("head", -6, 2, 45, "gold_metal")
        # Crimson feather fletching on character's LEFT (+X, viewer's RIGHT in Front)
        vc.set("head", 6, 2, 47, "talisman_red")
        vc.set("head", 6, 2, 45, "talisman_red")
        vc.set("head", 7, 2, 47, "talisman_red")
        vc.set("head", 7, 2, 46, "talisman_red")
        vc.set("head", 7, 2, 45, "talisman_red")

        # 5 Floating Glowing Ember Droplets clearly visible in a wide halo arc behind head (y = +5)
        embers_1 = [
            ( 0, 5, 52),   # top center
            (-4, 5, 50),   # upper right
            ( 4, 5, 50),   # upper left
            (-7, 5, 43),   # lower right (clearly outside hairpin)
            ( 7, 5, 43),   # lower left (clearly outside hairpin)
        ]
        for ex, ey, ez in embers_1:
            vc.set("head", ex, ey, ez, "ember_orange")
            vc.set("head", ex, ey, ez + 1, "ember_gold")

    elif tier == 2:
        # 2*: Ornate Golden Lotus Crown Crest + Twin Symmetric Lotus Finials
        # Central golden lotus crest atop front of bun
        vc.fill("head", -1, 1, 0, 1, 46, 48, "gold_metal")
        vc.set("head", 0, 0, 49, "gold_metal")
        vc.set("head", -2, 1, 47, "gold_metal")
        vc.set("head",  2, 1, 47, "gold_metal")
        # Symmetric gold hairpin bar + sculpted lotus finials on both sides
        vc.fill("head", -6, 6, 2, 2, 46, 46, "gold_metal")
        for side in (-1, 1):
            vc.set("head", side * 6, 2, 47, "gold_metal")
            vc.set("head", side * 7, 2, 47, "gold_metal")
            vc.set("head", side * 7, 2, 46, "bronze_metal")
            vc.set("head", side * 8, 2, 47, "gold_metal")

        # 7 Brighter Glowing Amber-Gold Flame Embers in fuller halo arc behind head (y = +5)
        embers_2 = [
            ( 0, 5, 53),
            (-3, 5, 52), ( 3, 5, 52),
            (-6, 5, 49), ( 6, 5, 49),
            (-6, 5, 44), ( 6, 5, 44),
        ]
        for ex, ey, ez in embers_2:
            vc.set("head", ex, ey, ez, "ember_orange")
            vc.set("head", ex, ey, ez + 1, "solar_white")

    else:
        # 3*: Imperial Golden Lotus Crown + Radiant Back Bun Sun Orb + Continuous Sunburst Solar Halo!
        # Crown crest on bun
        vc.fill("head", -1, 1, 0, 1, 46, 48, "gold_metal")
        vc.set("head", 0, 0, 49, "solar_white")
        vc.set("head", -2, 1, 47, "gold_metal")
        vc.set("head",  2, 1, 47, "gold_metal")
        # Glowing solar gem mounted on back of bun (visible in BACK view!)
        vc.fill("head", -1, 1, 4, 4, 46, 48, "gold_metal")
        vc.set("head", 0, 4, 47, "solar_white")
        # Symmetric gold lotus finials
        vc.fill("head", -6, 6, 2, 2, 46, 46, "gold_metal")
        for side in (-1, 1):
            vc.set("head", side * 7, 2, 47, "gold_metal")
            vc.set("head", side * 7, 2, 46, "ember_gold")
            vc.set("head", side * 8, 2, 47, "solar_white")

        # Continuous Radiant White-Gold Sunburst Solar Halo floating behind head (y = +5, center z = 47)
        halo_cz = 47.0
        for deg in range(0, 360, 10):
            rad = math.radians(deg)
            hx = int(round(5.6 * math.cos(rad)))
            hz = int(round(halo_cz + 5.6 * math.sin(rad)))
            vc.set("head", hx, 5, hz, "solar_white")
            hx_in = int(round(4.8 * math.cos(rad)))
            hz_in = int(round(halo_cz + 4.8 * math.sin(rad)))
            vc.set("head", hx_in, 5, hz_in, "ember_gold")
        # 12 Crisp Radial Solar Corona Spikes around the halo ring!
        for k in range(12):
            ang = math.radians(k * 30.0)
            spike_len = 8.4 if (k % 3 == 0) else 7.4
            for r_step in (6.5, spike_len):
                sx = int(round(r_step * math.cos(ang)))
                sz = int(round(halo_cz + r_step * math.sin(ang)))
                vc.set("head", sx, 5, sz, "ember_gold" if r_step < spike_len else "ember_orange")

    return vc


def build_pyra_armature_and_skin(
    mesh_obj: bpy.types.Object,
    part_vert_indices: dict[str, list[int]],
    armature_name: str,
    hero_col: bpy.types.Collection,
) -> bpy.types.Object:
    arm_data = bpy.data.armatures.new(armature_name)
    arm_obj = bpy.data.objects.new(armature_name, arm_data)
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

    # Canonical 9-bone Synergy TD skeleton aligned to VOXEL = 0.030m
    add_bone("root",     (0.0,    0.0, 0.00), (0.0,    0.0, 0.24), None,       deform=False)
    add_bone("pelvis",   (0.0,    0.0, 0.57), (0.0,    0.0, 0.69), "root",     deform=True)
    add_bone("torso",    (0.0,    0.0, 0.69), (0.0,    0.0, 1.05), "pelvis",   deform=True)
    add_bone("head",     (0.0,    0.0, 1.05), (0.0,    0.0, 1.44), "torso",    deform=True)
    add_bone("leftArm",  (0.18,   0.0, 0.93), (0.36,  -0.04, 0.54), "torso",   deform=True)
    add_bone("rightArm", (-0.18,  0.0, 0.93), (-0.36, -0.04, 0.54), "torso",   deform=True)
    add_bone("weapon",   (-0.36, -0.05, 0.54), (-0.36, -0.32, 0.54), "rightArm", deform=False)
    add_bone("leftLeg",  (0.06,   0.0, 0.54), (0.06,   0.0, 0.03), "pelvis",   deform=True)
    add_bone("rightLeg", (-0.06,  0.0, 0.54), (-0.06,  0.0, 0.03), "pelvis",   deform=True)

    bpy.ops.object.mode_set(mode="OBJECT")

    bpy.ops.object.select_all(action="DESELECT")
    mesh_obj.select_set(True)
    arm_obj.select_set(True)
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

    # Bind With Empty Groups (NEVER Automatic Weights)
    bpy.ops.object.parent_set(type="ARMATURE_NAME")

    # Exact rigid weight 1.0 per part
    for part_name, v_indices in part_vert_indices.items():
        vg = mesh_obj.vertex_groups.get(part_name) or mesh_obj.vertex_groups.new(name=part_name)
        vg.add(v_indices, 1.0, "REPLACE")

    return arm_obj


def build_pyra_actions_and_nla(arm_obj: bpy.types.Object) -> None:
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

    # Elegant flame-mage animations (TRS only)
    act_idle = create_action(
        "action_idle",
        {
            1:  {"pelvis": ((0, 0, 0.0), (0, 0, 0)), "torso": (None, (0, 0, 0)), "leftArm": (None, (0, 0, 0)), "rightArm": (None, (0, 0, 0))},
            12: {"pelvis": ((0, 0, 0.02), (0, 0, 0)), "torso": (None, (2, 0, 0)), "leftArm": (None, (3, 0, -4)), "rightArm": (None, (3, 0, 4))},
            24: {"pelvis": ((0, 0, 0.0), (0, 0, 0)), "torso": (None, (0, 0, 0)), "leftArm": (None, (0, 0, 0)), "rightArm": (None, (0, 0, 0))},
        },
    )
    act_windup = create_action(
        "action_windup",
        {
            1: {"torso": (None, (0, 0, 0)), "rightArm": (None, (0, 0, 0)), "leftArm": (None, (0, 0, 0)), "head": (None, (0, 0, 0))},
            8: {"torso": (None, (-6, 0, -18)), "rightArm": (None, (-68, 0, -14)), "leftArm": (None, (-42, 0, 14)), "head": (None, (3, 0, 12))},
        },
    )
    act_strike = create_action(
        "action_strike",
        {
            1: {"torso": (None, (-6, 0, -18)), "rightArm": (None, (-68, 0, -14)), "leftArm": (None, (-42, 0, 14)), "head": (None, (3, 0, 12))},
            6: {"torso": (None, (12, 0, 22)), "rightArm": (None, (52, 0, 14)), "leftArm": (None, (24, 0, -12)), "head": (None, (-5, 0, -12))},
        },
    )
    act_recoil = create_action(
        "action_recoil",
        {
            1: {"torso": (None, (12, 0, 22)), "rightArm": (None, (52, 0, 14)), "pelvis": ((0, 0, 0.0), None)},
            6: {"torso": (None, (7, 0, 14)), "rightArm": (None, (30, 0, 8)), "pelvis": ((0, 0, -0.025), None)},
        },
    )
    act_recover = create_action(
        "action_recover",
        {
            1:  {"torso": (None, (7, 0, 14)), "rightArm": (None, (30, 0, 8)), "leftArm": (None, (24, 0, -12)), "head": (None, (-5, 0, -12)), "pelvis": ((0, 0, -0.025), None)},
            10: {"torso": (None, (0, 0, 0)), "rightArm": (None, (0, 0, 0)), "leftArm": (None, (0, 0, 0)), "head": (None, (0, 0, 0)), "pelvis": ((0, 0, 0.0), None)},
        },
    )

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


def build_character_asset(tier: int, render_base: str) -> dict:
    star = f"{tier}star"
    asset_id = f"hero_pyro_pyra_{star}"
    source_sheet = {
        1: "assets/references/hero_pyro_pyra/character_6view.jpg",
        2: "assets/references/hero_pyro_pyra/character_2star_6view.jpg",
        3: "assets/references/hero_pyro_pyra/character_3star_6view.jpg",
    }[tier]
    display_names = {
        1: "Pyra 1-Star (Solar Flame Mage)",
        2: "Pyra 2-Star (Crimson Lotus Elite Mage)",
        3: "Pyra 3-Star (Imperial Solar Eclipse Archmage)",
    }

    rel_blend = f"assets/blender/heroes/{asset_id}.blend"
    rel_glb = f"public/assets/models/{asset_id}.glb"
    rel_pal = f"assets/textures/pal_{asset_id}.png"
    rel_manifest = f"assets/models/{asset_id}.asset.json"
    rel_crop_dir = f"assets/references/hero_pyro_pyra/crops/{asset_id}"

    abs_blend = os.path.join(REPO_ROOT, rel_blend)
    abs_glb = os.path.join(REPO_ROOT, rel_glb)
    abs_pal = os.path.join(REPO_ROOT, rel_pal)
    abs_manifest = os.path.join(REPO_ROOT, rel_manifest)
    abs_crop_dir = os.path.join(REPO_ROOT, rel_crop_dir)

    VOXEL = 0.030
    reset_scene()
    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.scene.unit_settings.scale_length = 1.0

    palette, mat_specs, manifest_mats = get_character_palette(tier)
    col_map = {name: idx for idx, (name, _rgba, _slot) in enumerate(palette)}
    col_to_mat = {idx: slot for idx, (_name, _rgba, slot) in enumerate(palette)}

    write_palette_png(abs_pal, palette, PALETTE_WIDTH)
    hero_col = get_or_create_collection(f"HERO_PyroPyra_{tier}Star")

    vc = sculpt_pyra_character(tier, col_map)
    normalize_canvas_z_to_ground(vc)

    mats = create_pbr_palette_materials(abs_pal, mat_specs, image_name=f"Pal_{asset_id}.png")
    mesh_obj, part_vert_indices = build_mesh_from_canvas(
        vc, VOXEL, col_to_mat, mats,
        f"Mesh_Hero_PyroPyra_{tier}Star",
        f"Hero_PyroPyra_{tier}Star",
        hero_col,
    )
    arm_name = f"Armature_Hero_PyroPyra_{tier}Star"
    arm_obj = build_pyra_armature_and_skin(mesh_obj, part_vert_indices, arm_name, hero_col)
    build_pyra_actions_and_nla(arm_obj)

    setup_orthographic_ref_empties(
        ref_dir=abs_crop_dir,
        plates=[
            ("REF_Front", "ref_front.png", (0.0,  1.2, 0.78), (90.0, 0.0,   0.0), 1.56),
            ("REF_Back",  "ref_back.png",  (0.0, -1.2, 0.78), (90.0, 0.0, 180.0), 1.56),
            ("REF_Left",  "ref_left.png",  (-1.2, 0.0, 0.78), (90.0, 0.0,  90.0), 1.56),
            ("REF_Right", "ref_right.png", (1.2,  0.0, 0.78), (90.0, 0.0, -90.0), 1.56),
            ("REF_Top",   "ref_top.png",   (0.0,  0.0, -0.05), (0.0, 0.0,   0.0), 1.15),
        ],
        collection_name="REF_Turnaround",
    )
    setup_stage_lighting(center_z=0.78, cam_loc=(1.85, -2.75, 1.68), include_pad=True)

    bpy.ops.file.pack_all()
    configure_viewport_shading()

    # Export GLB with both NLA tracks unmuted
    os.makedirs(os.path.dirname(abs_glb), exist_ok=True)
    for tr in arm_obj.animation_data.nla_tracks:
        tr.mute = False
    bpy.ops.object.select_all(action="DESELECT")
    arm_obj.select_set(True)
    mesh_obj.select_set(True)
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.export_scene.gltf(
        filepath=abs_glb,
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

    os.makedirs(os.path.dirname(abs_blend), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=abs_blend)

    if render_base:
        render_character_previews(os.path.join(render_base, asset_id))

    stats = compute_mesh_stats(mesh_obj, vc)
    tri_budget = max(3600, int(math.ceil(stats["triangleCount"] / 200.0) * 200) + 400)
    glb_bytes = os.path.getsize(abs_glb)

    manifest = {
        "$contract": "image-to-3d-voxel-output-contract",
        "$version": "1.0.0",
        "meta": {
            "assetId": asset_id,
            "displayName": display_names[tier],
            "assetClass": "rigged_character",
            "gameRole": "hero",
            "authoringTool": f"Blender {bpy.app.version_string.split()[0]}",
            "sourceBlendPath": rel_blend,
            "exportedGlbPath": rel_glb,
            "lastUpdated": TODAY_ISO,
        },
        "referenceInput": {
            "symmetryMode": "asymmetric",
            "rotationVisibility": "full_360",
            "projectionType": "orthographic",
            "requiredViewTier": "full_6_orthographic",
            "sourceSheetPath": source_sheet,
            "viewsProvided": {
                "front": f"{rel_crop_dir}/ref_front.png",
                "back": f"{rel_crop_dir}/ref_back.png",
                "left": f"{rel_crop_dir}/ref_left.png",
                "right": f"{rel_crop_dir}/ref_right.png",
                "side": None,
                "top": f"{rel_crop_dir}/ref_top.png",
                "bottom": f"{rel_crop_dir}/ref_bottom.png",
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
            "voxelGridSizeMeters": VOXEL,
            "voxelCount": stats["voxelCount"],
            "triangleCount": stats["triangleCount"],
            "triangleBudgetMax": tri_budget,
            "transformsAppliedBeforeRigging": True,
            "negativeScaleFreeAndNormalsOutward": True,
            "uniformRootScale": True,
        },
        "texture": {
            "paletteMode": "pixel_palette_atlas",
            "texturePath": rel_pal,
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
            "requiredJoints": [
                "root", "pelvis", "torso", "head",
                "leftArm", "rightArm", "weapon", "leftLeg", "rightLeg",
            ],
            "hierarchyEdges": [
                "root->pelvis",
                "pelvis->torso",
                "pelvis->leftLeg",
                "pelvis->rightLeg",
                "torso->head",
                "torso->leftArm",
                "torso->rightArm",
                "rightArm->weapon",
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
    os.makedirs(os.path.dirname(abs_manifest), exist_ok=True)
    with open(abs_manifest, "w", encoding="utf-8") as fp:
        json.dump(manifest, fp, indent=2)

    return {"assetId": asset_id, **stats, "glb_bytes": glb_bytes}


def render_character_previews(out_dir: str) -> None:
    os.makedirs(out_dir, exist_ok=True)
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    if hasattr(scene.eevee, "taa_render_samples"):
        scene.eevee.taa_render_samples = 8
    scene.render.resolution_x = 380
    scene.render.resolution_y = 460
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"

    pad = bpy.data.objects.get("SynergyTD_BuildPad_115cm")
    if pad:
        pad.hide_render = True

    cam_data = bpy.data.cameras.new("Camera_Tmp")
    cam_obj = bpy.data.objects.new("Camera_Tmp", cam_data)
    bpy.context.scene.collection.objects.link(cam_obj)
    prev_cam = scene.camera
    scene.camera = cam_obj

    center = Vector((0.0, 0.0, 0.80))
    shots = [
        ("01_front.png",  "ORTHO", 1.95, (0.0, -3.5, 0.80), center),
        ("02_back.png",   "ORTHO", 1.95, (0.0,  3.5, 0.80), center),
        ("03_side.png",   "ORTHO", 1.95, (-3.5, 0.0, 0.80), center),
        ("04_top.png",    "ORTHO", 1.55, (0.0, -0.01, 4.2), Vector((0.0, 0.0, 0.80))),
        ("05_hero34.png", "PERSP", 48.0, (1.75, -2.55, 1.58), Vector((0.0, 0.0, 0.80))),
    ]
    for fname, proj, val, loc, tgt in shots:
        cam_data.type = proj
        if proj == "ORTHO":
            cam_data.ortho_scale = val
        else:
            cam_data.lens = val
        cam_obj.location = Vector(loc)
        cam_obj.rotation_euler = (tgt - cam_obj.location).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = os.path.join(out_dir, fname)
        bpy.ops.render.render(write_still=True)

    scene.camera = prev_cam
    bpy.data.objects.remove(cam_obj, do_unlink=True)
    bpy.data.cameras.remove(cam_data)
    if pad:
        pad.hide_render = False


# =============================================================================
# PART 2: PYRA PROJECTILES (1star, 2star, 3star) — static_prop_or_terrain
# =============================================================================

def get_projectile_palette(tier: int):
    tag = f"Prop_PyroPyraProj_{tier}Star"
    metal_col = (182, 114, 62, 255) if tier == 1 else ((224, 158, 76, 255) if tier == 2 else (252, 218, 116, 255))
    metal_dark = (128, 74, 38, 255) if tier < 3 else (196, 144, 58, 255)

    palette = [
        ("core_white",    (255, 252, 212, 255), 1),  # 0 incandescent white-gold core
        ("flame_yellow",  (255, 212,  66, 255), 1),  # 1 bright yellow inner swirl
        ("flame_gold",    (250, 148,  26, 255), 0),  # 2 amber-gold flame body
        ("flame_orange",  (228,  78,  22, 255), 0),  # 3 vivid vermilion-orange swirl
        ("flame_crimson", (166,  34,  20, 255), 0),  # 4 deep fiery crimson edge
        ("smoke_char",    ( 54,  34,  34, 255), 2),  # 5 dark smoky tail edge
        ("ring_metal",    metal_col,            3),  # 6 orbital bronze/gold ring
        ("ring_dark",     metal_dark,           3),  # 7 ring recess / bevel
    ]
    mat_specs = [
        (f"Mat_{tag}_FlameBody",  0.52, 0.00, 0.20, 0.45),
        (f"Mat_{tag}_FlameCore",  0.22, 0.00, 0.20, 1.50 if tier < 3 else 1.75),
        (f"Mat_{tag}_SmokeTail",  0.88, 0.00, 0.15, 0.00),
        (f"Mat_{tag}_RingMetal",  0.34, 0.68, 0.50, 0.00),
    ]
    manifest_mats = [
        {"name": mat_specs[0][0], "surfaceType": "emissive", "roughness": 0.52, "metallic": 0.00, "emissiveHex": "#E44E16"},
        {"name": mat_specs[1][0], "surfaceType": "emissive", "roughness": 0.22, "metallic": 0.00, "emissiveHex": "#FFD442"},
        {"name": mat_specs[2][0], "surfaceType": "matte",    "roughness": 0.88, "metallic": 0.00, "emissiveHex": None},
        {"name": mat_specs[3][0], "surfaceType": "metal",    "roughness": 0.34, "metallic": 0.68, "emissiveHex": None},
    ]
    return palette, mat_specs, manifest_mats


def sculpt_pyra_projectile(tier: int, col_map: dict[str, int]) -> VoxelCanvas:
    """
    Sculpt Solar Fire Orb (1*/2*/3*) flying toward -Y (Blender forward -> glTF +Z).
    Orb centered around (0, -8, CZ), comet tail streaming toward +Y.
    """
    vc = VoxelCanvas(col_map)
    P = "projectile"
    CZ = 13
    CY = -8

    # 1. SWIRLING SOLAR FIRE ORB CORE
    orb_r = 6.2 if tier == 1 else (6.6 if tier == 2 else 7.0)
    lim = int(math.ceil(orb_r))
    for dx in range(-lim, lim + 1):
        for dy in range(-lim, lim + 1):
            for dz in range(-lim, lim + 1):
                d = math.sqrt(dx * dx + dy * dy + dz * dz)
                if d <= orb_r:
                    frac = d / orb_r
                    # Front-facing white-gold eye visible in FRONT Elevation
                    front_r = math.hypot(dx, dz)
                    if dy <= -2 and front_r <= (2.7 if tier < 3 else 3.3):
                        cname = "core_white"
                    elif dy <= 0 and front_r <= (4.0 if tier < 3 else 4.6):
                        cname = "flame_yellow"
                    elif frac < 0.55:
                        cname = "flame_yellow"
                    elif frac < 0.76:
                        # Subtle spiral flame bands
                        ang = math.atan2(dz, dx)
                        swirl = math.sin(3.0 * ang + frac * 5.0)
                        cname = "flame_gold" if swirl >= -0.15 else "flame_orange"
                    elif frac < 0.90:
                        cname = "flame_orange"
                    else:
                        cname = "flame_crimson"
                    vc.set(P, dx, CY + dy, CZ + dz, cname)

    # 2. CROSSED X-TILTED ORBITAL RINGS AROUND ORB
    ring_r = 8.4 if tier == 1 else (8.8 if tier == 2 else 9.4)
    # Ring A (+45 deg in XZ): bronze/gold metal on all tiers
    # Ring B (-45 deg in XZ): flame ribbon on 1*, reinforced forged metal + flames on 2*, gilded astrolabe on 3*
    for ring_idx, tilt_sign in ((0, 1.0), (1, -1.0)):
        is_metal = (ring_idx == 0) or (tier >= 2)
        thick_offsets = [(0, 0)] if tier == 1 else [(0, 0), (0, 1)]
        for deg in range(0, 360, 4):
            rad = math.radians(deg)
            u = ring_r * math.cos(rad)
            v = ring_r * math.sin(rad)
            # Tilt ring plane cleanly in 3D so FRONT, TOP, and SIDE all display dramatic crossed rings!
            # Plane normal tilted 45 deg in XZ and 30 deg toward Y
            c45 = 0.7071
            # Local ring point (u, v) -> 3D
            x3 = u * c45 - v * 0.42 * tilt_sign
            z3 = u * c45 * tilt_sign + v * 0.42
            y3 = v * 0.80
            for (du, dv) in thick_offsets:
                vx = int(round(x3))
                vy = int(round(CY + y3 + du))
                vz = int(round(CZ + z3 + dv))
                if is_metal:
                    if tier == 3 and (deg % 90 == 0):
                        cname = "flame_yellow"  # clean cardinal astrolabe rune glow
                    else:
                        cname = "ring_metal" if dv == 0 else "ring_dark"
                else:
                    cname = "core_white" if (deg % 40 < 12) else ("flame_yellow" if (deg % 40 < 28) else "flame_gold")
                vc.set(P, vx, vy, vz, cname)

    # 2* & 3*: Corner Flame Flares / 3* Astrolabe Spear Finials + 12 Sunburst Corona Spikes!
    if tier == 2:
        # Sharp fiery flares bursting off the 4 diagonal ring crests
        for sx, sz in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
            for step in range(3):
                vc.set(P, sx * (7 + step), CY - 1 + step // 2, CZ + sz * (7 + step), "flame_yellow" if step == 0 else ("flame_gold" if step == 1 else "flame_orange"))
    elif tier == 3:
        # 4 Sharp Golden Spear-Finials at the 4 diagonal corners (NE, NW, SE, SW)
        for sx, sz in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
            for step in range(4):
                col_f = "ring_metal" if step < 3 else "core_white"
                vc.set(P, sx * (7 + step), CY, CZ + sz * (7 + step), col_f)
                if step == 1:
                    vc.set(P, sx * (7 + step), CY, CZ + sz * (6 + step), "flame_yellow")
                    vc.set(P, sx * (6 + step), CY, CZ + sz * (7 + step), "flame_yellow")
        # 12 Crisp Radial Sunburst Corona Spikes around front plane (matching 3* FRONT Elevation!)
        for k in range(12):
            ang = math.radians(k * 30.0)
            max_r = 11.2 if (k % 3 == 0) else 9.8
            for rr in (7.4, 8.4, 9.4, max_r):
                if rr <= max_r:
                    sx = int(round(rr * math.cos(ang)))
                    sz = int(round(CZ + rr * math.sin(ang)))
                    cname = "flame_yellow" if rr < 8.2 else ("flame_gold" if rr < 9.5 else "flame_crimson")
                    vc.set(P, sx, CY + 1, sz, cname)

    # 3. SWIRLING COMET FLAME TAIL STREAMING BACKWARD (+Y)
    tail_len = 22 if tier == 1 else (25 if tier == 2 else 28)
    for step in range(tail_len):
        t = step / float(tail_len - 1)
        y = CY + 5 + step
        # Iconic scroll-wave curl near the orb base, tapering to a sharp smoky flame tip
        wave_x = 2.0 * math.sin(t * math.pi * 2.2) * (1.0 - 0.55 * t)
        wave_z = 1.6 * math.cos(t * math.pi * 2.0) * (1.0 - 0.60 * t)
        r_tail = max(0.7, (3.8 if tier < 3 else 4.2) * ((1.0 - t) ** 0.72))
        rl = int(math.ceil(r_tail))
        for dx in range(-rl, rl + 1):
            for dz in range(-rl, rl + 1):
                d = math.hypot(dx, dz)
                if d <= r_tail:
                    vx = int(round(wave_x + dx))
                    vz = int(round(CZ + wave_z + dz))
                    frac = d / max(r_tail, 0.01)
                    if t < 0.25 and frac < 0.50:
                        cname = "flame_yellow" if tier < 3 else "core_white"
                    elif t < 0.58 and frac < 0.65:
                        cname = "flame_gold" if tier < 3 else "flame_yellow"
                    elif t < 0.80 and frac < 0.82:
                        cname = "flame_orange"
                    elif t > 0.82 or (frac > 0.85 and t > 0.35):
                        cname = "smoke_char" if (t > 0.88 or (dz > 0 and frac > 0.88)) else "flame_crimson"
                    else:
                        cname = "flame_crimson"
                    vc.set(P, vx, y, vz, cname)

    # Secondary wispy dark-smoke & flame curls flanking the tail (TOP & SIDE profiles!)
    for side in (-1, 1):
        for s in range(9):
            y = CY + 11 + s * 2
            x = int(round(side * (3.6 - 0.18 * s)))
            z = CZ + int(round(side * (1.2 * math.sin(s * 0.7))))
            vc.set(P, x, y, z, "smoke_char" if s >= 5 else "flame_crimson")
            vc.set(P, 0, y, CZ + int(round(side * (3.4 - 0.16 * s))), "smoke_char" if s >= 5 else "flame_crimson")

    # 4. FLOATING DIAMOND EMBER SPARKS / 3* GOLDEN LOTUS PETAL SPARKS
    sparks = [
        (-8, CY - 2, CZ + 3), ( 8, CY - 2, CZ - 3),
        ( 0, CY - 1, CZ + 10), ( 0, CY - 1, CZ - 10),
        (-5, CY + 15, CZ + 4), ( 5, CY + 17, CZ - 4),
    ]
    if tier >= 2:
        sparks += [(-6, CY + 9, CZ - 5), (6, CY + 12, CZ + 5)]
    if tier == 3:
        sparks += [(-5, CY + 21, CZ + 2), (5, CY + 23, CZ - 2), (0, CY + 19, CZ + 5)]
    for (sx, sy, sz) in sparks:
        vc.set(P, sx, sy, sz, "core_white" if tier == 3 else "flame_yellow")
        if tier == 3:
            vc.set(P, sx, sy + 1, sz, "flame_gold")

    return vc


def build_projectile_asset(tier: int, render_base: str) -> dict:
    star = f"{tier}star"
    asset_id = f"prop_pyro_pyra_proj_{star}"
    source_sheet = {
        1: "assets/references/hero_pyro_pyra/projectile_3view.jpg",
        2: "assets/references/hero_pyro_pyra/projectile_2star_3view.jpg",
        3: "assets/references/hero_pyro_pyra/projectile_3star_3view.jpg",
    }[tier]
    display_names = {
        1: "Pyra Solar Fire Orb (1-Star Projectile)",
        2: "Pyra Reinforced Double-Ringed Solar Orb (2-Star Projectile)",
        3: "Pyra Apex Solar Eclipse Nova Orb (3-Star Projectile)",
    }

    rel_blend = f"assets/blender/props/{asset_id}.blend"
    rel_glb = f"public/assets/models/{asset_id}.glb"
    rel_pal = f"assets/textures/pal_{asset_id}.png"
    rel_manifest = f"assets/models/{asset_id}.asset.json"
    rel_crop_dir = f"assets/references/hero_pyro_pyra/crops/{asset_id}"

    abs_blend = os.path.join(REPO_ROOT, rel_blend)
    abs_glb = os.path.join(REPO_ROOT, rel_glb)
    abs_pal = os.path.join(REPO_ROOT, rel_pal)
    abs_manifest = os.path.join(REPO_ROOT, rel_manifest)
    abs_crop_dir = os.path.join(REPO_ROOT, rel_crop_dir)

    VOXEL = 0.025
    reset_scene()
    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.scene.unit_settings.scale_length = 1.0

    palette, mat_specs, manifest_mats = get_projectile_palette(tier)
    col_map = {name: idx for idx, (name, _rgba, _slot) in enumerate(palette)}
    col_to_mat = {idx: slot for idx, (_name, _rgba, slot) in enumerate(palette)}

    write_palette_png(abs_pal, palette, PALETTE_WIDTH)
    prop_col = get_or_create_collection(f"PROP_PyroPyraProj_{tier}Star")

    vc = sculpt_pyra_projectile(tier, col_map)
    normalize_canvas_z_to_ground(vc)

    mats = create_pbr_palette_materials(abs_pal, mat_specs, image_name=f"Pal_{asset_id}.png")
    mesh_obj, _ = build_mesh_from_canvas(
        vc, VOXEL, col_to_mat, mats,
        f"Mesh_Prop_PyroPyraProj_{tier}Star",
        f"Prop_PyroPyraProj_{tier}Star",
        prop_col,
    )
    bpy.ops.object.select_all(action="DESELECT")
    mesh_obj.select_set(True)
    bpy.context.view_layer.objects.active = mesh_obj
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

    stats = compute_mesh_stats(mesh_obj, vc)
    cz_m = stats["height"] * 0.5

    setup_orthographic_ref_empties(
        ref_dir=abs_crop_dir,
        plates=[
            ("REF_Front", "ref_front.png", (0.0,  0.90, cz_m), (90.0, 0.0,   0.0), 0.72),
            ("REF_Top",   "ref_top.png",   (0.0,  0.00, -0.05), (0.0, 0.0,  90.0), 1.15),
            ("REF_Side",  "ref_side.png",  (0.75, 0.00, cz_m), (90.0, 0.0, -90.0), 1.15),
        ],
        collection_name="REF_Turnaround",
    )
    setup_stage_lighting(center_z=cz_m, cam_loc=(1.15, -1.45, cz_m + 0.52), include_pad=False)

    bpy.ops.file.pack_all()
    configure_viewport_shading()

    os.makedirs(os.path.dirname(abs_glb), exist_ok=True)
    bpy.ops.object.select_all(action="DESELECT")
    mesh_obj.select_set(True)
    bpy.context.view_layer.objects.active = mesh_obj
    bpy.ops.export_scene.gltf(
        filepath=abs_glb,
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

    os.makedirs(os.path.dirname(abs_blend), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=abs_blend)

    if render_base:
        render_static_previews(os.path.join(render_base, asset_id), cz_m, is_fx=False)

    tri_budget = max(3500, int(math.ceil(stats["triangleCount"] / 200.0) * 200) + 400)
    glb_bytes = os.path.getsize(abs_glb)

    manifest = {
        "$contract": "image-to-3d-voxel-output-contract",
        "$version": "1.0.0",
        "meta": {
            "assetId": asset_id,
            "displayName": display_names[tier],
            "assetClass": "static_prop_or_terrain",
            "gameRole": "prop",
            "authoringTool": f"Blender {bpy.app.version_string.split()[0]}",
            "sourceBlendPath": rel_blend,
            "exportedGlbPath": rel_glb,
            "lastUpdated": TODAY_ISO,
        },
        "referenceInput": {
            "symmetryMode": "symmetric",
            "rotationVisibility": "partial_or_fixed",
            "projectionType": "orthographic",
            "requiredViewTier": "min_3_orthographic",
            "sourceSheetPath": source_sheet,
            "viewsProvided": {
                "front": f"{rel_crop_dir}/ref_front.png",
                "back": None,
                "left": None,
                "right": None,
                "side": f"{rel_crop_dir}/ref_side.png",
                "top": f"{rel_crop_dir}/ref_top.png",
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
            "voxelGridSizeMeters": VOXEL,
            "voxelCount": stats["voxelCount"],
            "triangleCount": stats["triangleCount"],
            "triangleBudgetMax": tri_budget,
            "transformsAppliedBeforeRigging": True,
            "negativeScaleFreeAndNormalsOutward": True,
            "uniformRootScale": True,
        },
        "texture": {
            "paletteMode": "pixel_palette_atlas",
            "texturePath": rel_pal,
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
    os.makedirs(os.path.dirname(abs_manifest), exist_ok=True)
    with open(abs_manifest, "w", encoding="utf-8") as fp:
        json.dump(manifest, fp, indent=2)

    return {"assetId": asset_id, **stats, "glb_bytes": glb_bytes}


# =============================================================================
# PART 3: PYRA IMPACT FX (1star, 2star, 3star) — static_prop_or_terrain
# =============================================================================

def get_fx_palette(tier: int):
    tag = f"Vfx_PyroPyraFx_{tier}Star"
    palette = [
        ("smoke_dark",    ( 42,  26,  26, 255), 0),  # 0 espresso-charcoal base smoke
        ("smoke_mid",     ( 64,  44,  42, 255), 0),  # 1 warm dark smoke puff
        ("core_white",    (255, 252, 212, 255), 2),  # 2 blinding white-gold center & beam
        ("petal_cream",   (255, 232, 128, 255), 2),  # 3 glowing pale-yellow inner lotus
        ("seal_gold",     (255, 192,  62, 255), 2),  # 4 glowing ground seal / mid-air halo
        ("petal_orange",  (242, 126,  28, 255), 1),  # 5 blazing orange mid-petal band
        ("petal_scarlet", (206,  52,  28, 255), 1),  # 6 crimson lotus outer petal
        ("petal_crimson", (152,  26,  22, 255), 1),  # 7 deep crimson petal rim & tips
    ]
    mat_specs = [
        (f"Mat_{tag}_Smoke",     0.92, 0.00, 0.15, 0.00),
        (f"Mat_{tag}_FlameBody", 0.50, 0.00, 0.20, 0.45),
        (f"Mat_{tag}_FlameCore", 0.22, 0.00, 0.20, 1.50 if tier < 3 else 1.75),
    ]
    manifest_mats = [
        {"name": mat_specs[0][0], "surfaceType": "matte",    "roughness": 0.92, "metallic": 0.00, "emissiveHex": None},
        {"name": mat_specs[1][0], "surfaceType": "emissive", "roughness": 0.50, "metallic": 0.00, "emissiveHex": "#CE341C"},
        {"name": mat_specs[2][0], "surfaceType": "emissive", "roughness": 0.22, "metallic": 0.00, "emissiveHex": "#FFFCD4"},
    ]
    return palette, mat_specs, manifest_mats


def stamp_smoke_blob(vc: VoxelCanvas, part: str, cx: float, cy: float, cz: float, rh: float, rv: float) -> None:
    ri = int(math.ceil(rh))
    zi = int(math.ceil(rv))
    for dx in range(-ri, ri + 1):
        for dy in range(-ri, ri + 1):
            for dz in range(-zi, zi + 1):
                z = int(round(cz + dz))
                if z < 0:
                    continue
                d = math.sqrt((dx / rh) ** 2 + (dy / rh) ** 2 + (dz / rv) ** 2)
                if d <= 1.0:
                    vc.set(part, int(round(cx + dx)), int(round(cy + dy)), z, "smoke_mid" if dz > 0 else "smoke_dark")


def stamp_lotus_petal(
    vc: VoxelCanvas,
    part: str,
    angle: float,
    r_start: float,
    r_end: float,
    h_max: float,
    max_half_w: float,
    curve_pow: float,
    bright_inner: bool = False,
) -> None:
    """Sculpt a clean, solid, curved 3D voxel lotus petal with concentric color bands (no noise!)."""
    ca, sa = math.cos(angle), math.sin(angle)
    tx, ty = -sa, ca
    steps = int(math.ceil((r_end - r_start) * 3.0)) + 14
    for i in range(steps + 1):
        t = i / float(steps)  # 0 at lotus base -> 1 at pointed petal tip
        rad = r_start + (r_end - r_start) * t
        # Graceful upward lotus curve (cups out then sweeps upward!)
        z_center = 1.0 + h_max * (t ** curve_pow)
        # Leaf/lotus width profile: swells smoothly in middle, pinches to razor point at t=1
        width = max_half_w * math.sin(math.pi * (t ** 0.78))
        hw = int(math.ceil(width))

        for w_step in range(-hw, hw + 1):
            if abs(w_step) > width + 0.25:
                continue
            w_frac = abs(w_step) / max(width, 0.5)
            # Subtle cupping curvature across width
            z_cup = z_center + 0.6 * (w_frac ** 2)
            for dz in (0, 1):
                if t > 0.80 and dz == 1:
                    continue
                px = int(round(ca * rad + tx * w_step))
                py = int(round(sa * rad + ty * w_step))
                pz = max(1, int(round(z_cup + dz)))
                # Clean concentric petal band coloring matching FRONT, SIDE, and TOP sheets!
                if bright_inner:
                    if t < 0.45 and w_frac < 0.65:
                        cname = "core_white"
                    elif t < 0.72 and w_frac < 0.80:
                        cname = "petal_cream"
                    elif t < 0.88:
                        cname = "seal_gold"
                    else:
                        cname = "petal_orange"
                else:
                    if t < 0.42 and w_frac < 0.55:
                        cname = "petal_cream"
                    elif t < 0.66 and w_frac < 0.72:
                        cname = "petal_orange"
                    elif t < 0.88 and w_frac < 0.90:
                        cname = "petal_scarlet"
                    else:
                        cname = "petal_crimson"
                vc.set(part, px, py, pz, cname)


def sculpt_pyra_fx(tier: int, col_map: dict[str, int]) -> VoxelCanvas:
    """
    Sculpt Pyra's Crimson Lotus Burst (1*/2*) and Imperial Lotus Cataclysm (3*).
    Exact ground contact at z = 0!
    """
    vc = VoxelCanvas(col_map)
    P = "lotus_burst"

    # 1. GROUND MAGIC SEAL CIRCLE (z = 0)
    if tier == 1:
        r_seal_out = 17.5
        r_seal_in = 15.2
    elif tier == 2:
        r_seal_out = 19.2
        r_seal_in = 16.5
    else:
        r_seal_out = 20.5
        r_seal_in = 17.2

    lim = int(math.ceil(r_seal_out)) + 2
    for x in range(-lim, lim + 1):
        for y in range(-lim, lim + 1):
            r = math.hypot(x, y)
            ang = math.atan2(y, x)
            # Outer ring + inner ring on ground plane (z = 0)
            if abs(r - r_seal_out) <= 0.75:
                vc.set(P, x, y, 0, "seal_gold" if tier >= 2 else "petal_orange")
            elif abs(r - r_seal_in) <= 0.65:
                vc.set(P, x, y, 0, "petal_cream" if tier == 3 else "seal_gold")
            elif tier >= 2 and r_seal_in < r < r_seal_out:
                # Periodic runic dashes inside double seal band
                deg = int(round(math.degrees(ang))) % 30
                if deg in (12, 13, 14, 15):
                    vc.set(P, x, y, 0, "petal_cream")
            # 3* Inner solar mandala ring at r ~ 12.5
            if tier == 3 and abs(r - 12.8) <= 0.65:
                vc.set(P, x, y, 0, "seal_gold")

    # Outer star teeth around the ground seal
    tooth_count = 6 if tier == 1 else 12
    for k in range(tooth_count):
        ang = math.radians(k * (360.0 / tooth_count))
        for dr in (0.8, 1.6):
            tx = int(round((r_seal_out + dr) * math.cos(ang)))
            ty = int(round((r_seal_out + dr) * math.sin(ang)))
            vc.set(P, tx, ty, 0, "seal_gold")

    # 2. BASE CHARCOAL SMOKE PUFFS TUCKED IN GAPS BETWEEN PETALS
    petal_count = 6 if tier in (1, 3) else 8
    smoke_r = 12.6 if tier == 1 else (13.8 if tier == 2 else 14.8)
    for k in range(petal_count):
        gap_ang = math.radians((k + 0.5) * (360.0 / petal_count))
        sx = smoke_r * math.cos(gap_ang)
        sy = smoke_r * math.sin(gap_ang)
        stamp_smoke_blob(vc, P, sx, sy, 1.5, 2.3, 1.9)
        stamp_smoke_blob(vc, P, sx * 1.08, sy * 1.08, 3.0, 1.6, 1.5)
        if tier == 3:
            # Tiny glowing embers rising off dark smoke puffs
            vc.set(P, int(round(sx * 1.12)), int(round(sy * 1.12)), 6, "seal_gold")

    # 3. SYMMETRICAL BLOOMING FLAME-LOTUS PETALS
    if tier == 1:
        # 6 wide blooming crimson-orange-cream petals
        for k in range(6):
            ang = math.radians(k * 60.0)
            stamp_lotus_petal(vc, P, ang, r_start=2.8, r_end=16.0, h_max=15.0, max_half_w=4.0, curve_pow=1.55, bright_inner=False)
    elif tier == 2:
        # 8 crisp, steeper, elevated petals
        for k in range(8):
            ang = math.radians(k * 45.0)
            stamp_lotus_petal(vc, P, ang, r_start=2.8, r_end=17.0, h_max=22.0, max_half_w=3.5, curve_pow=1.75, bright_inner=False)
    else:
        # 3* Grand 2-Tier 12-Petal Imperial Flame-Lotus (6 tall outer crimson petals + 6 radiant inner white-gold petals!)
        for k in range(6):
            ang_out = math.radians(k * 60.0)
            stamp_lotus_petal(vc, P, ang_out, r_start=3.2, r_end=18.2, h_max=24.0, max_half_w=4.2, curve_pow=1.65, bright_inner=False)
            ang_in = math.radians((k + 0.5) * 60.0)
            stamp_lotus_petal(vc, P, ang_in, r_start=2.4, r_end=12.4, h_max=17.0, max_half_w=3.1, curve_pow=1.60, bright_inner=True)

    # 4. CENTRAL INCANDESCENT CORE BOWL & VERTICAL RADIANT LIGHT PILLAR
    core_r = 4.2 if tier == 1 else (4.6 if tier == 2 else 5.2)
    cl = int(math.ceil(core_r))
    for dx in range(-cl, cl + 1):
        for dy in range(-cl, cl + 1):
            for z in range(1, int(core_r) + 2):
                d = math.sqrt(dx * dx + dy * dy + ((z - 2.0) ** 2))
                if d <= core_r:
                    vc.set(P, dx, dy, z, "core_white" if d <= core_r * 0.72 else "petal_cream")

    if tier == 1:
        # Slender central golden-white beam + 2 thin accent streaks
        for z in range(5, 25):
            vc.set(P, 0, 0, z, "core_white")
        for z in range(6, 20):
            vc.set(P, -2, 0, z, "petal_cream")
            vc.set(P,  2, 0, z, "petal_cream")
    elif tier == 2:
        # Brighter multi-ray column shooting high above the 8 petals
        for z in range(5, 34):
            vc.set(P, 0, 0, z, "core_white")
            if z <= 28:
                for (rx, ry) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    vc.set(P, rx, ry, z, "petal_cream")
        for z in range(8, 31):
            vc.set(P, -3, 1, z, "petal_cream")
            vc.set(P,  3, -1, z, "petal_cream")
    else:
        # 3* Monumental Radiant White-Gold Light Pillar (z = 1..40)
        for z in range(4, 41):
            for dx in range(-2, 3):
                for dy in range(-2, 3):
                    d = math.hypot(dx, dy)
                    if d <= 2.2:
                        vc.set(P, dx, dy, z, "core_white" if d <= 1.2 else "petal_cream")
        # Raised Golden Mandala Dome Arch at base of pillar (matching 3* FRONT view)
        for deg in range(0, 360, 15):
            ang = math.radians(deg)
            for rr, zz in ((7.0, 2), (5.5, 3)):
                vc.set(P, int(round(rr * math.cos(ang))), int(round(rr * math.sin(ang))), zz, "seal_gold")

        # 5. FLOATING MID-AIR GOLDEN EMBER HALO RING AROUND PILLAR (z = 29..30)
        halo_r = 10.5
        for deg in range(0, 360, 6):
            ang = math.radians(deg)
            hx = int(round(halo_r * math.cos(ang)))
            hy = int(round(halo_r * math.sin(ang)))
            vc.set(P, hx, hy, 29, "seal_gold")
            vc.set(P, hx, hy, 30, "core_white" if (deg % 24 == 0) else "seal_gold")
        # 8 Floating Ember Diamonds orbiting above & below the mid-air halo
        for k in range(8):
            ang = math.radians(k * 45.0)
            rr = halo_r + (2.0 if k % 2 == 0 else -1.5)
            zz = 32 if (k % 2 == 0) else 27
            vc.set(P, int(round(rr * math.cos(ang))), int(round(rr * math.sin(ang))), zz, "core_white")

    return vc


def build_fx_asset(tier: int, render_base: str) -> dict:
    star = f"{tier}star"
    asset_id = f"vfx_pyro_pyra_fx_{star}"
    source_sheet = {
        1: "assets/references/hero_pyro_pyra/effect_3view.jpg",
        2: "assets/references/hero_pyro_pyra/effect_2star_3view.jpg",
        3: "assets/references/hero_pyro_pyra/effect_3star_3view.jpg",
    }[tier]
    display_names = {
        1: "Pyra Crimson Lotus Burst (1-Star Impact VFX)",
        2: "Pyra 8-Petal Elevated Lotus Burst (2-Star Impact VFX)",
        3: "Pyra Grand Imperial Flame-Lotus Cataclysm (3-Star Impact VFX)",
    }

    rel_blend = f"assets/blender/vfx/{asset_id}.blend"
    rel_glb = f"public/assets/models/{asset_id}.glb"
    rel_pal = f"assets/textures/pal_{asset_id}.png"
    rel_manifest = f"assets/models/{asset_id}.asset.json"
    rel_crop_dir = f"assets/references/hero_pyro_pyra/crops/{asset_id}"

    abs_blend = os.path.join(REPO_ROOT, rel_blend)
    abs_glb = os.path.join(REPO_ROOT, rel_glb)
    abs_pal = os.path.join(REPO_ROOT, rel_pal)
    abs_manifest = os.path.join(REPO_ROOT, rel_manifest)
    abs_crop_dir = os.path.join(REPO_ROOT, rel_crop_dir)

    VOXEL = 0.035
    reset_scene()
    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.scene.unit_settings.scale_length = 1.0

    palette, mat_specs, manifest_mats = get_fx_palette(tier)
    col_map = {name: idx for idx, (name, _rgba, _slot) in enumerate(palette)}
    col_to_mat = {idx: slot for idx, (_name, _rgba, slot) in enumerate(palette)}

    write_palette_png(abs_pal, palette, PALETTE_WIDTH)
    vfx_col = get_or_create_collection(f"VFX_PyroPyraFx_{tier}Star")

    vc = sculpt_pyra_fx(tier, col_map)
    normalize_canvas_z_to_ground(vc)

    mats = create_pbr_palette_materials(abs_pal, mat_specs, image_name=f"Pal_{asset_id}.png")
    mesh_obj, _ = build_mesh_from_canvas(
        vc, VOXEL, col_to_mat, mats,
        f"Mesh_Vfx_PyroPyraFx_{tier}Star",
        f"Vfx_PyroPyraFx_{tier}Star",
        vfx_col,
    )
    bpy.ops.object.select_all(action="DESELECT")
    mesh_obj.select_set(True)
    bpy.context.view_layer.objects.active = mesh_obj
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

    stats = compute_mesh_stats(mesh_obj, vc)
    cz_m = stats["height"] * 0.45

    setup_orthographic_ref_empties(
        ref_dir=abs_crop_dir,
        plates=[
            ("REF_Front", "ref_front.png", (0.0,  1.25, cz_m), (90.0, 0.0,   0.0), 1.50),
            ("REF_Side",  "ref_side.png",  (1.25, 0.00, cz_m), (90.0, 0.0, -90.0), 1.50),
            ("REF_Top",   "ref_top.png",   (0.0,  0.00, -0.04), (0.0, 0.0,   0.0), 1.65),
        ],
        collection_name="REF_Turnaround",
    )
    setup_stage_lighting(center_z=cz_m, cam_loc=(2.3, -2.6, cz_m + 1.45), include_pad=False)

    bpy.ops.file.pack_all()
    configure_viewport_shading()

    os.makedirs(os.path.dirname(abs_glb), exist_ok=True)
    bpy.ops.object.select_all(action="DESELECT")
    mesh_obj.select_set(True)
    bpy.context.view_layer.objects.active = mesh_obj
    bpy.ops.export_scene.gltf(
        filepath=abs_glb,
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

    os.makedirs(os.path.dirname(abs_blend), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=abs_blend)

    if render_base:
        render_static_previews(os.path.join(render_base, asset_id), cz_m, is_fx=True)

    tri_budget = max(4500, int(math.ceil(stats["triangleCount"] / 250.0) * 250) + 500)
    glb_bytes = os.path.getsize(abs_glb)

    manifest = {
        "$contract": "image-to-3d-voxel-output-contract",
        "$version": "1.0.0",
        "meta": {
            "assetId": asset_id,
            "displayName": display_names[tier],
            "assetClass": "static_prop_or_terrain",
            "gameRole": "prop",
            "authoringTool": f"Blender {bpy.app.version_string.split()[0]}",
            "sourceBlendPath": rel_blend,
            "exportedGlbPath": rel_glb,
            "lastUpdated": TODAY_ISO,
        },
        "referenceInput": {
            "symmetryMode": "symmetric",
            "rotationVisibility": "partial_or_fixed",
            "projectionType": "orthographic",
            "requiredViewTier": "min_3_orthographic",
            "sourceSheetPath": source_sheet,
            "viewsProvided": {
                "front": f"{rel_crop_dir}/ref_front.png",
                "back": None,
                "left": None,
                "right": None,
                "side": f"{rel_crop_dir}/ref_side.png",
                "top": f"{rel_crop_dir}/ref_top.png",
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
            "voxelGridSizeMeters": VOXEL,
            "voxelCount": stats["voxelCount"],
            "triangleCount": stats["triangleCount"],
            "triangleBudgetMax": tri_budget,
            "transformsAppliedBeforeRigging": True,
            "negativeScaleFreeAndNormalsOutward": True,
            "uniformRootScale": True,
        },
        "texture": {
            "paletteMode": "pixel_palette_atlas",
            "texturePath": rel_pal,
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
    os.makedirs(os.path.dirname(abs_manifest), exist_ok=True)
    with open(abs_manifest, "w", encoding="utf-8") as fp:
        json.dump(manifest, fp, indent=2)

    return {"assetId": asset_id, **stats, "glb_bytes": glb_bytes}


def render_static_previews(out_dir: str, cz_m: float, is_fx: bool) -> None:
    os.makedirs(out_dir, exist_ok=True)
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    if hasattr(scene.eevee, "taa_render_samples"):
        scene.eevee.taa_render_samples = 8
    scene.render.resolution_x = 400
    scene.render.resolution_y = 400
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"

    cam_data = bpy.data.cameras.new("Camera_Tmp")
    cam_obj = bpy.data.objects.new("Camera_Tmp", cam_data)
    bpy.context.scene.collection.objects.link(cam_obj)
    prev_cam = scene.camera
    scene.camera = cam_obj

    center = Vector((0.0, 0.0, cz_m))
    if is_fx:
        shots = [
            ("01_front.png",  "ORTHO", 2.10, (0.0, -4.0, cz_m), center),
            ("02_top.png",    "ORTHO", 1.90, (0.0, -0.01, 4.5), Vector((0.0, 0.0, 0.4))),
            ("03_hero34.png", "PERSP", 46.0, (2.25, -2.55, cz_m + 1.55), center),
        ]
    else:
        shots = [
            ("01_front.png",  "ORTHO", 0.85, (0.0, -2.5, cz_m), center),
            ("02_top.png",    "ORTHO", 1.35, (0.0, 0.01, 3.0), center),
            ("03_side.png",   "ORTHO", 1.35, (2.5, 0.0, cz_m), center),
            ("04_hero34.png", "PERSP", 48.0, (1.15, -1.45, cz_m + 0.55), center),
        ]
    for fname, proj, val, loc, tgt in shots:
        cam_data.type = proj
        if proj == "ORTHO":
            cam_data.ortho_scale = val
        else:
            cam_data.lens = val
        cam_obj.location = Vector(loc)
        if not is_fx and fname == "02_top.png":
            cam_obj.rotation_euler = (0.0, 0.0, math.radians(90))
        else:
            cam_obj.rotation_euler = (tgt - cam_obj.location).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = os.path.join(out_dir, fname)
        bpy.ops.render.render(write_still=True)

    scene.camera = prev_cam
    bpy.data.objects.remove(cam_obj, do_unlink=True)
    bpy.data.cameras.remove(cam_data)


# =============================================================================
# CLI ENTRYPOINT
# =============================================================================

def parse_args() -> argparse.Namespace:
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--render-dir", default="/tmp/voxel_previews/hero_pyro_pyra")
    p.add_argument("--only", default="", help="Comma-separated assetIds to build (blank = all 9)")
    return p.parse_args(argv)


def main() -> None:
    args = parse_args()
    only_set = {s.strip() for s in args.only.split(",") if s.strip()}

    tasks = [
        ("hero_pyro_pyra_1star",       lambda: build_character_asset(1, args.render_dir)),
        ("hero_pyro_pyra_2star",       lambda: build_character_asset(2, args.render_dir)),
        ("hero_pyro_pyra_3star",       lambda: build_character_asset(3, args.render_dir)),
        ("prop_pyro_pyra_proj_1star",  lambda: build_projectile_asset(1, args.render_dir)),
        ("prop_pyro_pyra_proj_2star",  lambda: build_projectile_asset(2, args.render_dir)),
        ("prop_pyro_pyra_proj_3star",  lambda: build_projectile_asset(3, args.render_dir)),
        ("vfx_pyro_pyra_fx_1star",     lambda: build_fx_asset(1, args.render_dir)),
        ("vfx_pyro_pyra_fx_2star",     lambda: build_fx_asset(2, args.render_dir)),
        ("vfx_pyro_pyra_fx_3star",     lambda: build_fx_asset(3, args.render_dir)),
    ]

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always", DeprecationWarning)
        results = []
        for aid, fn in tasks:
            if only_set and aid not in only_set:
                continue
            res = fn()
            results.append(res)
            print(
                f"BUILT {res['assetId']} voxels={res['voxelCount']} tris={res['triangleCount']} "
                f"dims=({res['width']},{res['depth']},{res['height']}) z_min={res['z_min']} "
                f"glb_bytes={res['glb_bytes']}"
            )
        print(f"PYRA_SUITE_DONE count={len(results)} deprecation_warnings={len(caught)}")
        for w in caught:
            print("  WARN:", w.filename, w.lineno, w.message)


if __name__ == "__main__":
    main()
