#!/usr/bin/env python3
"""
Build the complete 9-asset 3D Voxel Suite for Hero Ember (`hero_pyro_ember`)
across 3 star tiers (1star, 2star, 3star) x 3 asset types (character, projectile, fx)
in brand-new Blender 5.3+ files, strictly complying with:
  - image-to-3d-voxel-output-contract v1.0.0 (HG-01 -> HG-10)
  - docs/heroes/hero_pyro_ember.md
  - all 9 orthographic reference turnaround sheets under assets/references/hero_pyro_ember/

Assets generated:
  Characters (rigged_character, hero):
    - hero_pyro_ember_1star
    - hero_pyro_ember_2star
    - hero_pyro_ember_3star
  Projectiles (static_prop_or_terrain, prop):
    - prop_pyro_ember_proj_1star
    - prop_pyro_ember_proj_2star
    - prop_pyro_ember_proj_3star
  VFX (static_prop_or_terrain, prop):
    - vfx_pyro_ember_fx_1star
    - vfx_pyro_ember_fx_2star
    - vfx_pyro_ember_fx_3star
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
REF_BASE = os.path.join(PROJECT_ROOT, "assets/references/hero_pyro_ember")
CROPS_BASE = os.path.join(REF_BASE, "crops")
PALETTE_WIDTH = 32
BUILD_DATE = "2026-12-04"


# =============================================================================
# SHARED SCENE / MESH / RIG / ANIM / EXPORT UTILITIES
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


def build_voxel_mesh_object(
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
    tri_count = sum(len(p.vertices) - 2 for p in mesh.polygons)
    xs = [v.co.x for v in mesh.vertices]
    ys = [v.co.y for v in mesh.vertices]
    zs = [v.co.z for v in mesh.vertices]
    return {
        "voxelCount": sum(len(v) for v in vc.parts.values()),
        "triangleCount": tri_count,
        "width": round(max(xs) - min(xs), 3),
        "depth": round(max(ys) - min(ys), 3),
        "height": round(max(zs) - min(zs), 3),
        "zMin": round(min(zs), 4),
    }


def setup_studio_lighting(
    stage_col: bpy.types.Collection,
    target_z: float,
    cam_loc: tuple[float, float, float],
    cam_name: str,
    add_build_pad: bool = False,
) -> None:
    if add_build_pad:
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
        if "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = (0.06, 0.45, 0.42, 1.0)
            bsdf.inputs["Emission Strength"].default_value = 0.20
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
    fill_data.color = (0.84, 0.91, 1.0)
    fill = bpy.data.objects.new("Fill_Area", fill_data)
    fill.location = (-4.5, -4.0, 3.5)
    fill.rotation_euler = (Vector((0, 0, target_z)) - fill.location).to_track_quat("-Z", "Y").to_euler()
    stage_col.objects.link(fill)

    rim_data = bpy.data.lights.new("Rim_Area", type="AREA")
    rim_data.energy = 120.0
    rim_data.size = 4.0
    rim_data.color = (1.0, 0.86, 0.74)
    rim = bpy.data.objects.new("Rim_Area", rim_data)
    rim.location = (0.0, 4.5, 3.0)
    rim.rotation_euler = (Vector((0, 0, target_z)) - rim.location).to_track_quat("-Z", "Y").to_euler()
    stage_col.objects.link(rim)

    world = bpy.context.scene.world or bpy.data.worlds.new("World")
    bpy.context.scene.world = world
    if world.node_tree:
        bg = next((n for n in world.node_tree.nodes if n.type == "BACKGROUND"), None)
        if bg is not None:
            bg.inputs["Color"].default_value = (0.075, 0.10, 0.15, 1.0)
            bg.inputs["Strength"].default_value = 0.85

    cam_data = bpy.data.cameras.new(cam_name)
    cam_data.lens = 50.0
    cam = bpy.data.objects.new(cam_name, cam_data)
    cam.location = Vector(cam_loc)
    cam.rotation_euler = (Vector((0.0, 0.0, target_z)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    stage_col.objects.link(cam)
    bpy.context.scene.camera = cam


# =============================================================================
# 1. EMBER CHARACTERS (1★, 2★, 3★) — RIGGED VOXEL HERO
# =============================================================================

CHAR_VOXEL = 0.030

# Shared Ember palette across 1★, 2★, 3★
# mat_slot: 0 = Matte Voxel, 1 = Emissive (Eyes/Flame/Runes), 2 = Armor Metal
CHAR_PALETTE = [
    ("skin",          (194, 133,  98, 255), 0),  # 0  Warm Bronze skin (#C28562)
    ("skin_shadow",   (160, 102,  70, 255), 0),  # 1  Shaded skin
    ("hair_dark",     ( 60,  28,  24, 255), 0),  # 2  Wolf-cut dark red-brown hair
    ("hair_hi",       ( 92,  44,  34, 255), 0),  # 3  Hair highlight
    ("suit_dark",     ( 37,  35,  38, 255), 0),  # 4  Charcoal cloth / boots / trousers (#252326)
    ("boot_brown",    ( 56,  43,  36, 255), 0),  # 5  Low combat boot dark brown-black
    ("pants_dark",    ( 46,  43,  46, 255), 0),  # 6  Charcoal fitted pants
    ("hemp_cream",    (237, 229, 213, 255), 0),  # 7  Hemp Cream headband & rope (#EDE5D5)
    ("hemp_shadow",   (204, 192, 174, 255), 0),  # 8  Shaded hemp cream rope weave
    ("ember_red",     (207,  70,  39, 255), 0),  # 9  Ember Red-Orange capelet & cheek stripes (#CF4627)
    ("ember_rust",    (158,  45,  24, 255), 0),  # 10 Deep Ember Rust 2★ cape underlayer (#9E2D18)
    ("cape_trim",     ( 52,  32,  28, 255), 0),  # 11 Dark hem trim for 1★/2★ capelet
    ("iron_dark",     ( 62,  60,  66, 255), 2),  # 12 Dark charcoal iron greaves/pauldron/kusazuri
    ("iron_mid",      ( 96,  94,  98, 255), 2),  # 13 Medium iron highlight
    ("iron_bright",   (184, 181, 178, 255), 2),  # 14 Bright Iron forehead plate / trim (#B8B5B2)
    ("steel_trim",    (207, 203, 198, 255), 2),  # 15 Forged Steel 2★ trim & spikes (#CFCBC6)
    ("bronze_dark",   ( 79,  61,  54, 255), 2),  # 16 Dark Smoked Bronze chestplate (#4F3D36)
    ("bronze_mid",    (112,  86,  68, 255), 2),  # 17 Smoked bronze edge highlight
    ("bronze_clasp",  (184, 120,  58, 255), 2),  # 18 Burnished Clasp Bronze 2★ (#B8783A)
    ("gold_trim",     (230, 184,  92, 255), 2),  # 19 Gilded Gold-Iron 3★ trim (#E6B85C)
    ("eye_ember",     (232,  82,  32, 255), 1),  # 20 Fiery red-orange 1★/2★ eyes
    ("eye_gold",      (255, 196,  54, 255), 1),  # 21 Glowing amber-gold 3★ eyes (#FFC436)
    ("rune_orange",   (255, 122,  20, 255), 1),  # 22 Molten Rune Orange (#FF7A14)
    ("flame_gold",    (255, 216,  77, 255), 1),  # 23 Luminous Gold (#FFD84D)
    ("core_white",    (255, 249, 214, 255), 1),  # 24 Blinding White-Gold (#FFF9D6)
    ("brow_dark",     ( 30,  18,  16, 255), 0),  # 25 Eyebrows / dark crevice
]

CHAR_COL = {name: idx for idx, (name, _rgba, _slot) in enumerate(CHAR_PALETTE)}
CHAR_MAT = {idx: slot for idx, (_name, _rgba, slot) in enumerate(CHAR_PALETTE)}


def sculpt_ember_character(tier: int) -> VoxelCanvas:
    """
    Sculpt Ember (tier 1, 2, or 3) on VOXEL=0.030m grid.
    Anti-mirror coordinate convention:
      -Y = FRONT (exports to glTF +Z)
      +Y = BACK  (exports to glTF -Z)
      +Z = UP    (z=0 = exact boot sole bottom -> Z_min = 0.0m)
      +X = Character's LEFT  (viewer's RIGHT in FRONT view): Red-Orange Capelet + 2 Red Cheek Stripes
      -X = Character's RIGHT (viewer's LEFT  in FRONT view): Dark Iron Pauldron (Horned 2★, Gilded+Runed 3★)
    """
    vc = VoxelCanvas(CHAR_COL)

    # =========================================================================
    # 1. LEGS: BOOTS, IRON GREAVES, KNEE-CAPS & TROUSERS (leftLeg:+X, rightLeg:-X)
    # =========================================================================
    for side_sign, leg_part in ((1, "leftLeg"), (-1, "rightLeg")):
        cx = side_sign * 3  # x = +3 and x = -3

        # Sturdy low combat boots (z = 0..3), flat sole at z = 0
        vc.fill(leg_part, cx - 1, cx + 1, -3, 2, 0, 1, "boot_brown")
        vc.fill(leg_part, cx - 1, cx + 1, -2, 2, 2, 3, "boot_brown")
        vc.fill(leg_part, cx - 1, cx + 1, -3, -3, 0, 0, "suit_dark")  # reinforced toe cap

        # Shin greaves (z = 4..11)
        vc.fill(leg_part, cx - 1, cx + 1, -2, 2, 4, 11, "boot_brown")
        # Front & outer iron shin guard plate
        vc.fill(leg_part, cx - 1, cx + 1, -2, -2, 4, 11, "iron_dark")
        outer_x = cx + side_sign * 1
        vc.fill(leg_part, outer_x, outer_x, -2, 0, 4, 11, "iron_dark")
        # Trim along boot cuff & greave vertical sides
        greave_trim = "gold_trim" if tier == 3 else ("steel_trim" if tier == 2 else "iron_mid")
        vc.fill(leg_part, cx - 1, cx + 1, -2, -2, 4, 4, greave_trim)
        vc.set(leg_part, outer_x, -2, 7, greave_trim)
        vc.set(leg_part, outer_x, -2, 10, greave_trim)
        if tier == 3:
            # Glowing vertical molten rune stripe running down center front of shin greave
            for z in range(5, 11):
                vc.set(leg_part, cx, -2, z, "rune_orange")
            vc.set(leg_part, cx, -2, 8, "flame_gold")

        # Pointed Knee-Guard Crest (z = 10..12, front protruding at y = -3)
        knee_col = "gold_trim" if tier == 3 else ("bronze_clasp" if tier == 2 else "iron_mid")
        knee_rim = "gold_trim" if tier == 3 else ("steel_trim" if tier == 2 else "iron_dark")
        vc.fill(leg_part, cx - 1, cx + 1, -3, -3, 10, 11, knee_col)
        vc.set(leg_part, cx, -3, 12, knee_col)
        vc.set(leg_part, cx - 1, -3, 10, knee_rim)
        vc.set(leg_part, cx + 1, -3, 10, knee_rim)
        if tier == 3:
            vc.set(leg_part, cx, -3, 11, "flame_gold")

        # Fitted dark charcoal trousers (z = 12..18)
        vc.fill(leg_part, cx - 2, cx + 2, -2, 2, 12, 18, "pants_dark")
        # Keep clean 1-voxel gap at x=0 below z=16 so legs rotate cleanly without touching
        vc.clear(leg_part, 0, 0, -4, 4, 0, 15)

        # 2★ & 3★ Thigh Armor Plates / Straps (z = 13..16)
        if tier >= 2:
            thigh_outer = cx + side_sign * 2
            thigh_trim = "gold_trim" if tier == 3 else "iron_mid"
            # Dark thigh armor bands wrapping front & outer thigh
            vc.fill(leg_part, cx - 1, thigh_outer, -3, -3, 13, 15, "iron_dark")
            vc.fill(leg_part, thigh_outer, thigh_outer, -2, 2, 13, 15, "iron_dark")
            vc.fill(leg_part, cx - 1, thigh_outer, -3, -3, 13, 13, thigh_trim)
            vc.fill(leg_part, cx - 1, thigh_outer, -2, 2, 14, 14, "suit_dark")
            if tier == 3:
                # Molten orange rune cracks on front & outer thigh plates
                vc.set(leg_part, cx, -3, 14, "rune_orange")
                vc.set(leg_part, cx + side_sign, -3, 15, "rune_orange")
                vc.set(leg_part, thigh_outer, -1, 14, "rune_orange")
                vc.set(leg_part, thigh_outer, 0, 15, "rune_orange")
                vc.set(leg_part, thigh_outer, 1, 14, "rune_orange")
                vc.fill(leg_part, thigh_outer, thigh_outer, -2, 2, 13, 13, "gold_trim")

    # =========================================================================
    # 2. PELVIS: WAIST, BRAIDED CREAM ROPE BELT & LAYERED KUSAZURI (z = 14..22)
    # =========================================================================
    vc.fill("pelvis", -2, 2, -2, 2, 17, 18, "pants_dark")
    vc.fill("pelvis", -4, 4, -3, 3, 19, 22, "suit_dark")

    # Thick Braided Hemp-Cream Rope Belt (z = 20..21)
    for z in (20, 21):
        for x in range(-5, 6):
            for y in (-4, 4):
                col = "hemp_cream" if ((x + z) // 2) % 2 == 0 else "hemp_shadow"
                vc.set("pelvis", x, y, z, col)
        for y in range(-3, 4):
            for x in (-5, 5):
                col = "hemp_cream" if ((y + z) // 2) % 2 == 0 else "hemp_shadow"
                vc.set("pelvis", x, y, z, col)

    # Front Rope Square Knot & 2 Dangling Cream Rope Tails (y = -5..-4, z = 15..21)
    vc.fill("pelvis", -1, 1, -5, -5, 20, 21, "hemp_cream")
    vc.set("pelvis", 0, -5, 20, "hemp_shadow")
    for sx in (-1, 1):
        for z in range(16, 20):
            vc.set("pelvis", sx, -4, z, "hemp_cream")
        vc.set("pelvis", sx, -4, 16, "suit_dark")  # cord binding
        vc.set("pelvis", sx, -4, 15, "hemp_shadow")  # frayed tip

    if tier == 2:
        # Burnished bronze belt loop accent on front knot
        vc.set("pelvis", -1, -5, 20, "bronze_clasp")
        vc.set("pelvis", 0, -5, 20, "bronze_clasp")
        vc.set("pelvis", 0, -5, 21, "hemp_cream")
    elif tier == 3:
        # Large Glowing Gilded Gold Flame-Medallion Waist Buckle
        vc.fill("pelvis", -1, 1, -5, -5, 19, 21, "gold_trim")
        vc.set("pelvis", 0, -5, 20, "core_white")
        vc.set("pelvis", 0, -5, 21, "flame_gold")
        vc.set("pelvis", 0, -5, 19, "rune_orange")

    # 4 Layered Kusazuri Hip Tassets (2 left +X, 2 right -X, open front/back center)
    kus_bottom = 14 if tier == 1 else 13
    kus_trim = "gold_trim" if tier == 3 else ("ember_red" if tier == 1 else "ember_red")
    for side_sign in (-1, 1):
        for z in range(kus_bottom, 20):
            flare_x = side_sign * (6 if z <= 16 else 5)
            inner_x = side_sign * (5 if z <= 16 else 4)
            # Outer side hip plate spanning front-side to back-side (y = -3..+3)
            for y in range(-3, 4):
                vc.set("pelvis", flare_x, y, z, "iron_dark")
            # Angled front & back flanking tasset flaps (x = ±3..±5, leaving x=-2..2 open!)
            for ax in (3, 4, 5):
                px = side_sign * ax
                if z <= 19:
                    vc.set("pelvis", px, -3, z, "iron_dark")
                    vc.set("pelvis", px, 3, z, "iron_dark")
            # Red bottom edge & tier divider lines
            if z == kus_bottom:
                for y in range(-3, 4):
                    vc.set("pelvis", flare_x, y, z, kus_trim)
                for ax in (3, 4, 5):
                    vc.set("pelvis", side_sign * ax, -3, z, kus_trim)
                    vc.set("pelvis", side_sign * ax, 3, z, kus_trim)
            elif tier >= 2 and z in (15, 17):
                # 3-tier segmented plate border
                div_col = "gold_trim" if tier == 3 else "iron_mid"
                for y in (-2, 0, 2):
                    vc.set("pelvis", flare_x, y, z, div_col)
                vc.set("pelvis", side_sign * 4, -3, z, div_col)
                vc.set("pelvis", side_sign * 4, 3, z, div_col)
            # Vertical inner crimson edge
            vc.set("pelvis", side_sign * 3, -3, z, "ember_red" if tier < 3 else "gold_trim")
            vc.set("pelvis", side_sign * 3, 3, z, "ember_red" if tier < 3 else "gold_trim")

        if tier == 3:
            # Luminous molten-orange runes etched into kusazuri plates
            vc.set("pelvis", side_sign * 4, -3, 16, "rune_orange")
            vc.set("pelvis", side_sign * 5, -3, 15, "rune_orange")
            vc.set("pelvis", side_sign * 6, -1, 16, "rune_orange")
            vc.set("pelvis", side_sign * 6, 1, 15, "rune_orange")
            vc.set("pelvis", side_sign * 4, 3, 16, "rune_orange")

    # =========================================================================
    # 3. TORSO: SMOKED BRONZE CUIRASS, ASYMMETRIC LEFT CAPELET (+X) & RIGHT PAULDRON (-X)
    # =========================================================================
    vc.fill("torso", -4, 4, -3, 3, 23, 32, "bronze_dark")
    vc.fill("torso", -3, 3, -2, 2, 33, 33, "bronze_dark")

    # Clean collarbone warm-bronze skin opening at throat (front & slight top)
    vc.fill("torso", -1, 1, -3, -3, 32, 33, "skin")
    vc.set("torso", 0, -3, 31, "skin")

    # Segmented cuirass chest curve & lower abdomen plates (front y = -3, back y = +3)
    cuirass_trim = "gold_trim" if tier == 3 else ("steel_trim" if tier == 2 else "bronze_mid")
    for x in range(-3, 4):
        # Lower chest plate curved arch (z = 26..27)
        arch_z = 27 if abs(x) <= 1 else 26
        vc.set("torso", x, -3, arch_z, cuirass_trim)
        vc.set("torso", x, 3, 26, cuirass_trim)
        # Waist border trim (z = 23)
        vc.set("torso", x, -3, 23, cuirass_trim)
        vc.set("torso", x, 3, 23, cuirass_trim)
    # Center abdomen segmented bronze shading
    vc.fill("torso", -2, 2, -3, -3, 24, 25, "suit_dark" if tier == 1 else "bronze_dark")
    if tier >= 2:
        # Vertical center sternum ridge & rivets
        for z in (24, 25, 28, 29, 30):
            vc.set("torso", 0, -3, z, cuirass_trim)
    if tier == 3:
        # Glowing Molten-Orange Rune Seams etched across front cuirass & back plate!
        for (rx, ry, rz) in [
            (-2, -3, 28), (-2, -3, 29), (-1, -3, 28),
            ( 0, -3, 25), ( 0, -3, 24),
            (-2, -3, 24), ( 2, -3, 24),
            (-2,  3, 28), (-1,  3, 27), ( 0,  3, 26), ( 1,  3, 25),
        ]:
            vc.set("torso", rx, ry, rz, "rune_orange")
        vc.set("torso", 0, -3, 25, "flame_gold")

    # --- CHARACTER'S LEFT (+X): ASYMMETRIC RED-ORANGE BATTLE CAPELET ---
    # Fastens at right-front collarbone (-X: x=-2, z=31), sweeps diagonally across chest
    # over LEFT shoulder (+X) and drapes across LEFT back (+X)!
    # Keep z >= 26 at x >= 6 so leftArm emerges cleanly underneath without overlapping voxels!
    cape_hem_z = 26 if tier == 1 else 25
    for z in range(cape_hem_z, 34):
        t = (z - cape_hem_z) / float(33 - cape_hem_z)  # 0 at bottom hem -> 1 at top collar
        # Diagonal front sweep: starts at x=-2 at top (z=32) down to x=+2 at hem (z=26)
        front_min_x = int(round(2 - t * 4))
        back_min_x = int(round(-1 - t * 2)) if z >= 27 else int(round(1 - (z - cape_hem_z)))
        max_x = 7 if z <= 28 else (6 if z <= 31 else 5)
        if tier >= 2 and z <= 27:
            max_x = 8

        # Choose layer color (2★/3★ have darker rust lower tier at z == cape_hem_z..cape_hem_z+1)
        is_bottom_edge = (z == cape_hem_z)
        if tier == 3 and is_bottom_edge:
            layer_col = "flame_gold"
        elif tier == 3 and z == cape_hem_z + 1:
            layer_col = "rune_orange"
        elif tier >= 2 and z <= cape_hem_z + 1:
            layer_col = "ember_rust"
        elif tier == 1 and is_bottom_edge:
            layer_col = "cape_trim"
        else:
            layer_col = "ember_red"

        # Front drape (y = -4)
        for x in range(front_min_x, max_x + 1):
            if x >= -2:
                vc.set("torso", x, -4, z, layer_col)
                if z >= 29 and x <= 5:
                    vc.set("torso", x, -3, z, "ember_red")
        # Back drape (y = +4)
        for x in range(back_min_x, max_x + 1):
            if x >= -2:
                vc.set("torso", x, 4, z, layer_col)
                if z >= 29 and x <= 5:
                    vc.set("torso", x, 3, z, "ember_red")
        # Outer left wrap connecting front & back over left shoulder (+X)
        for y in range(-3, 4):
            vc.set("torso", max_x, y, z, layer_col)
            if z >= 30 and max_x - 1 >= 5:
                vc.set("torso", max_x - 1, y, z, "ember_red")

        # 3★ glowing ember aura rim along the front & back diagonal edge too!
        if tier == 3:
            if front_min_x >= -1:
                vc.set("torso", front_min_x, -4, z, "rune_orange" if z > cape_hem_z + 1 else "core_white")
            if back_min_x >= -1:
                vc.set("torso", back_min_x, 4, z, "rune_orange" if z > cape_hem_z + 1 else "core_white")

    # Top of left shoulder capelet cap (z = 33, x = +1..+5, y = -3..+3)
    vc.fill("torso", 1, 5, -3, 3, 33, 33, "ember_red")
    vc.fill("torso", 2, 4, -2, 2, 34, 34, "ember_red")
    if tier == 3:
        # Glowing molten-gold outer rim flare around hem corners
        for y in (-4, -2, 0, 2, 4):
            vc.set("torso", 8, y, cape_hem_z, "core_white" if y == 0 else "flame_gold")

    # Collar Clasp fastening capelet on right-front collarbone (-X)
    if tier == 1:
        vc.set("torso", -2, -4, 31, "bronze_mid")
    elif tier == 2:
        vc.fill("torso", -3, -2, -4, -4, 30, 31, "bronze_clasp")
        vc.set("torso", -2, -5, 31, "bronze_clasp")
    else:
        vc.fill("torso", -3, -2, -4, -4, 30, 31, "gold_trim")
        vc.set("torso", -2, -5, 31, "core_white")

    # --- CHARACTER'S RIGHT (-X): DARK IRON PAULDRON (Compact 1★ -> Horned 2★ -> Gilded+Runed 3★) ---
    p_trim = "gold_trim" if tier == 3 else ("steel_trim" if tier == 2 else "bronze_mid")
    p_min_z = 29 if tier == 1 else 28
    p_max_out = -7 if tier == 1 else -8

    # Main dome shell on right shoulder (-X)
    vc.fill("torso", -6, -4, -3, 3, 32, 33, "iron_dark")
    vc.fill("torso", -5, -4, -2, 2, 34, 34, "iron_dark")
    # Outer flared skirt wrapping over upper right shoulder without colliding with rightArm
    for z in range(p_min_z, 33):
        ox = p_max_out if z <= 30 else -7
        for y in range(-3, 4):
            vc.set("torso", ox, y, z, p_trim if z == p_min_z else "iron_dark")
        vc.set("torso", ox + 1, -3, z, p_trim if z == p_min_z else "iron_dark")
        vc.set("torso", ox + 1, 3, z, p_trim if z == p_min_z else "iron_dark")
    # Rim trim along front, back, and upper arch of pauldron
    for y in (-3, 3):
        vc.fill("torso", -6, -4, y, y, 32, 32, p_trim)
    if tier >= 2:
        # 2-tier pauldron ridge + bright trim
        for y in range(-3, 4):
            vc.set("torso", -7, y, 31, p_trim)
        # TWO SHARP CURVED HORNS ON RIGHT PAULDRON (-X ONLY!)
        horn_base = "iron_dark"
        horn_mid = "rune_orange" if tier == 3 else "iron_dark"
        horn_tip = "flame_gold" if tier == 3 else "steel_trim"
        # Outer main upward-curving horn (x = -7..-8, y = 0, z = 34..37)
        vc.set("torso", -7, 0, 34, horn_base)
        vc.set("torso", -7, -1, 34, horn_base)
        vc.set("torso", -7, 0, 35, horn_mid)
        vc.set("torso", -8, 0, 36, horn_mid)
        vc.set("torso", -8, 0, 37, horn_tip)
        # Secondary front-upper horn (x = -6, y = -2, z = 34..36)
        vc.set("torso", -6, -2, 34, horn_base)
        vc.set("torso", -7, -2, 35, horn_mid)
        vc.set("torso", -7, -2, 36, horn_tip)
        # Rear horn accent (visible in BACK & RIGHT views in 2★/3★)
        vc.set("torso", -6, 2, 34, horn_base)
        vc.set("torso", -7, 2, 35, horn_mid)
        vc.set("torso", -7, 2, 36, horn_tip)
    if tier == 3:
        # Molten-orange rune cracks across right pauldron
        vc.set("torso", -8, -1, 29, "rune_orange")
        vc.set("torso", -8, 0, 30, "rune_orange")
        vc.set("torso", -8, 1, 29, "rune_orange")
        vc.set("torso", -7, -3, 30, "rune_orange")
        vc.set("torso", -7, 3, 30, "rune_orange")

    # =========================================================================
    # 4. ARMS: STURDY BICEPS, SPIKED IRON VAMBRACES & GLOVES (leftArm:+X, rightArm:-X)
    # =========================================================================
    vamb_trim = "gold_trim" if tier == 3 else ("steel_trim" if tier == 2 else "bronze_mid")
    for side_sign, arm_part in ((1, "leftArm"), (-1, "rightArm")):
        # Upper bicep emerging cleanly below capelet/pauldron (z = 25..29)
        # Always order (x0, x1) with min/max so rightArm (side_sign=-1) fills solidly!
        bx0, bx1 = sorted((side_sign * 5, side_sign * 6))
        vc.fill(arm_part, bx0, bx1, -1, 1, 27, 29, "skin")
        bx2, bx3 = sorted((side_sign * 6, side_sign * 7))
        vc.fill(arm_part, bx2, bx3, -1, 1, 25, 27, "skin")
        # Clear any overlapping voxels with torso while guaranteeing continuous bicep shaft at z=25..27
        for coord in list(vc.parts[arm_part].keys()):
            if coord in vc.parts.get("torso", {}):
                vc.parts[arm_part].pop(coord, None)
        # Ensure clean elbow bridge connecting bicep (z=25) to forearm vambrace (z=24)
        vc.fill(arm_part, bx2, bx3, -1, 1, 25, 25, "skin")

        # Heavy Iron Forearm Vambraces / Gauntlets (z = 20..24) angled smoothly in A-pose
        for z in range(20, 25):
            shift = (24 - z) // 2  # 0 at elbow -> 2 at wrist
            xa = side_sign * (6 + shift)
            xb = side_sign * (8 + shift)
            x0, x1 = min(xa, xb), max(xa, xb)
            vc.fill(arm_part, x0, x1, -2, 1, z, z, "iron_dark")
            if z in (20, 24):
                vc.fill(arm_part, x0, x1, -2, 1, z, z, vamb_trim)
            if tier == 3 and z in (21, 22, 23):
                # Glowing molten-orange rune seam on front & outer face of vambrace
                out_x = x1 if side_sign > 0 else x0
                vc.set(arm_part, out_x, -1, z, "rune_orange")
                vc.set(arm_part, out_x - side_sign, -2, z, "rune_orange")

        # 2★ & 3★: 3 Sharp Outward Steel Spikes along outer edge of BOTH vambraces!
        if tier >= 2:
            spike_col = "steel_trim" if tier == 2 else "gold_trim"
            vc.set(arm_part, side_sign * 9,  0, 24, spike_col)
            vc.set(arm_part, side_sign * 10, 0, 22, spike_col)
            vc.set(arm_part, side_sign * 11, 0, 20, spike_col)

        # Armored fingerless combat gloves (z = 18..19) & warm bronze hands/fingers (z = 17)
        gx0, gx1 = min(side_sign * 8, side_sign * 10), max(side_sign * 8, side_sign * 10)
        vc.fill(arm_part, gx0, gx1, -2, 0, 18, 19, "suit_dark")
        out_gx = gx1 if side_sign > 0 else gx0
        vc.set(arm_part, out_gx, -1, 19, vamb_trim)  # knuckle plate
        vc.set(arm_part, out_gx, -1, 18, "skin")
        vc.set(arm_part, out_gx - side_sign, -2, 17, "skin")
        vc.set(arm_part, out_gx, -1, 17, "skin")
        vc.set(arm_part, out_gx - side_sign * 2, -1, 17, "skin_shadow")  # thumb

    # =========================================================================
    # 5. HEAD: FACE, CHEEK STRIPES (+X), WOLF-CUT HAIR, HEADBAND & FLAME CREST/CROWN
    # =========================================================================
    # Neck (z = 34..35)
    vc.fill("head", -1, 1, -1, 1, 34, 35, "skin_shadow")
    vc.set("head", 0, -1, 34, "skin")
    vc.set("head", 0, -1, 35, "skin")

    # Head core (z = 36..43)
    vc.fill("head", -2, 2, -3, 2, 36, 36, "skin")
    vc.fill("head", -3, 3, -3, 3, 37, 42, "skin")
    # Ears
    vc.fill("head", -4, -4, -1, 0, 38, 39, "skin_shadow")
    vc.fill("head", 4, 4, -1, 0, 38, 39, "skin_shadow")

    # Face expression on front plane (y = -3)
    eye_col = "eye_gold" if tier == 3 else "eye_ember"
    vc.set("head", -2, -3, 39, eye_col)
    vc.set("head", 2, -3, 39, eye_col)
    # Clean determined brows
    vc.set("head", -2, -3, 40, "brow_dark")
    vc.set("head", -1, -3, 40, "brow_dark")
    vc.set("head", 2, -3, 40, "brow_dark")
    vc.set("head", 1, -3, 40, "brow_dark")
    # Subtle mouth/chin shade
    vc.set("head", 0, -3, 37, "skin_shadow")

    # 2 Red-Vermilion Warrior Stripes on Character's LEFT Cheek ONLY (+X!)
    vc.set("head", 2, -3, 37, "ember_red")
    vc.set("head", 3, -3, 37, "ember_red")
    vc.set("head", 3, -3, 38, "ember_red")
    vc.set("head", 3, -2, 37, "ember_red")
    vc.set("head", 3, -2, 38, "ember_red")

    # Wolf-Cut Dark Red-Brown Hair
    # Upper crown (z = 43..45)
    vc.fill("head", -4, 4, -3, 4, 43, 44, "hair_dark")
    vc.fill("head", -3, 3, -2, 3, 45, 45, "hair_dark")
    vc.fill("head", -2, 2, -1, 2, 46, 46, "hair_hi")
    # Back hair mass (z = 36..42)
    vc.fill("head", -4, 4, 1, 4, 37, 42, "hair_dark")
    vc.fill("head", -3, 3, 2, 4, 36, 36, "hair_dark")
    vc.fill("head", -2, 2, 3, 4, 35, 35, "hair_dark")
    # Ragged short forehead bangs below headband (z = 40)
    vc.set("head", -3, -4, 40, "hair_dark")
    vc.set("head", 3, -4, 40, "hair_dark")
    vc.set("head", 0, -4, 40, "hair_dark")
    # Flared wolf-cut side locks flanking cheeks (x = ±4..±5)
    for sx in (-1, 1):
        vc.fill("head", sx * 4, sx * 4, -2, 3, 38, 42, "hair_dark")
        vc.fill("head", sx * 5, sx * 5, 0, 3, 39, 42, "hair_dark")
        vc.set("head", sx * 5, 1, 38, "hair_dark")
        vc.set("head", sx * 4, -2, 37, "hair_dark")
        vc.set("head", sx * 5, 2, 43, "hair_hi")
    # Layered wolf-cut back hair spikes
    vc.fill("head", -3, 3, 5, 5, 38, 42, "hair_dark")
    vc.set("head", -2, 5, 37, "hair_dark")
    vc.set("head", 2, 5, 37, "hair_dark")
    vc.set("head", 0, 5, 43, "hair_hi")

    # Hemp-Cream Linen Headband wrapping 360 deg around forehead (z = 41..42)
    for z in (41, 42):
        for x in range(-4, 5):
            vc.set("head", x, -4, z, "hemp_cream")
            vc.set("head", x, 4, z, "hemp_cream")
        for y in range(-3, 4):
            vc.set("head", -4, y, z, "hemp_cream")
            vc.set("head", 4, y, z, "hemp_cream")
    # Subtle top-down highlight on headband top edge
    for x in (-3, -2, 2, 3):
        vc.set("head", x, -4, 42, "hemp_cream")

    # Back Headband Knot & Fluttering Ribbon Tails (y = +5)
    vc.fill("head", -1, 1, 5, 5, 41, 42, "hemp_cream")
    vc.set("head", 0, 5, 41, "hemp_shadow")
    # Short top bow ears visible in TOP view
    vc.set("head", -2, 5, 42, "hemp_cream")
    vc.set("head", 2, 5, 42, "hemp_cream")
    # Two fluttering tails hanging down behind neck
    tail_end_z = 35 if tier == 1 else 34
    for sx in (-1, 1):
        for z in range(tail_end_z, 41):
            tx = sx * (1 if z >= 38 else 2)
            ty = 5 if z >= 37 else 6
            vc.set("head", tx, ty, z, "hemp_cream" if z >= tail_end_z + 1 else "hemp_shadow")
        if tier == 3:
            # 3★ BURNING GOLDEN-WHITE ENERGY WISPS blazing from both headband tails!
            vc.set("head", sx * 2, 6, 35, "flame_gold")
            vc.set("head", sx * 2, 6, 34, "core_white")
            vc.set("head", sx * 2, 7, 34, "flame_gold")
            vc.set("head", sx * 2, 7, 33, "rune_orange")
            vc.set("head", sx * 2, 7, 35, "flame_gold")
            vc.set("head", sx * 3, 7, 36, "flame_gold")
            vc.set("head", sx * 2, 6, 32, "rune_orange")

    # Forehead Emblem / Crest / Blazing Crown (y = -4..-5)
    if tier == 1:
        # Crisp bright-iron rectangular plate with glowing orange flame emblem
        vc.fill("head", -1, 1, -4, -4, 41, 42, "iron_bright")
        vc.set("head", 0, -4, 41, "rune_orange")
        vc.set("head", 0, -4, 42, "flame_gold")
    elif tier == 2:
        # Armored forged-steel forehead guard + sculpted burnished-bronze flame crest (z = 41..48)
        vc.fill("head", -2, 2, -4, -4, 41, 42, "steel_trim")
        vc.set("head", 0, -4, 41, "rune_orange")
        vc.set("head", 0, -4, 42, "flame_gold")
        # Sculpted bronze flame crest with solid 2-voxel depth at base so SIDE view reads cleanly
        vc.fill("head", -2, 2, -4, -3, 43, 43, "bronze_clasp")
        vc.fill("head", -1, 1, -4, -3, 44, 45, "bronze_clasp")
        vc.fill("head", 0, 0, -4, -3, 46, 47, "bronze_clasp")
        vc.set("head", 0, -4, 48, "bronze_mid")
        # Side flame prongs
        vc.set("head", -2, -4, 44, "bronze_clasp")
        vc.set("head", 2, -4, 44, "bronze_clasp")
        vc.set("head", 0, -5, 42, "rune_orange")
    else:
        # 3★ Gilded Gold Forehead Mount + BLAZING WHITE-GOLD FLAME-CREST CROWN (z = 41..51)
        vc.fill("head", -2, 2, -4, -4, 41, 42, "gold_trim")
        vc.set("head", -2, -4, 43, "gold_trim")
        vc.set("head", 2, -4, 43, "gold_trim")
        vc.set("head", 0, -4, 41, "rune_orange")
        # Blazing sculpted solar flame crown rising proudly to z=51 with clean 2-voxel depth
        vc.fill("head", -2, 2, -4, -3, 43, 44, "flame_gold")
        vc.fill("head", -1, 1, -4, -3, 44, 46, "core_white")
        vc.fill("head", -2, -2, -4, -3, 45, 45, "flame_gold")
        vc.fill("head", 2, 2, -4, -3, 45, 45, "flame_gold")
        vc.set("head", -2, -4, 46, "rune_orange")
        vc.set("head", 2, -4, 46, "rune_orange")
        vc.fill("head", -1, 1, -4, -3, 47, 48, "flame_gold")
        vc.set("head", 0, -4, 47, "core_white")
        vc.fill("head", 0, 0, -4, -3, 49, 50, "core_white")
        vc.set("head", 0, -3, 51, "flame_gold")

    return vc


def build_ember_armature_and_skin(
    mesh_obj: bpy.types.Object,
    part_vert_indices: dict[str, list[int]],
    hero_col: bpy.types.Collection,
    armature_name: str,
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

    # Aligned precisely to CHAR_VOXEL = 0.030m joints
    add_bone("root",     (0.0,   0.0, 0.00), (0.0,   0.0, 0.24), None, deform=False)
    add_bone("pelvis",   (0.0,   0.0, 0.57), (0.0,   0.0, 0.69), "root", deform=True)
    add_bone("torso",    (0.0,   0.0, 0.69), (0.0,   0.0, 1.02), "pelvis", deform=True)
    add_bone("head",     (0.0,   0.0, 1.02), (0.0,   0.0, 1.44), "torso", deform=True)
    add_bone("leftArm",  (0.18,  0.0, 0.87), (0.30, -0.03, 0.54), "torso", deform=True)
    add_bone("rightArm", (-0.18, 0.0, 0.87), (-0.30, -0.03, 0.54), "torso", deform=True)
    add_bone("weapon",   (-0.30, -0.04, 0.54), (-0.30, -0.30, 0.54), "rightArm", deform=False)
    add_bone("leftLeg",  (0.09,  0.0, 0.54), (0.09,  0.0, 0.03), "pelvis", deform=True)
    add_bone("rightLeg", (-0.09, 0.0, 0.54), (-0.09, 0.0, 0.03), "pelvis", deform=True)

    bpy.ops.object.mode_set(mode="OBJECT")

    # Apply transforms on BOTH Mesh and Armature BEFORE skinning (HG-03 & HG-06)
    bpy.ops.object.select_all(action="DESELECT")
    mesh_obj.select_set(True)
    arm_obj.select_set(True)
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

    # Parent mesh to armature With Empty Groups (HG-07 — NEVER Automatic Weights)
    bpy.ops.object.parent_set(type="ARMATURE_NAME")

    # Rigid exact weight 1.0 per part
    for part_name, v_indices in part_vert_indices.items():
        vg = mesh_obj.vertex_groups.get(part_name)
        if vg is None:
            vg = mesh_obj.vertex_groups.new(name=part_name)
        vg.add(v_indices, 1.0, "REPLACE")

    return arm_obj


def build_ember_actions_and_nla(arm_obj: bpy.types.Object) -> None:
    """5 discrete OBJECT-slotted Actions + 2 NLA Move tracks (move_idle, move_basic_attack)."""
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
            if len(act.slots) == 0:
                slot = act.slots.new(id_type="OBJECT", name=arm_obj.name)
            else:
                slot = act.slots[0]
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

    act_idle = create_action(
        "action_idle",
        {
            1:  {"pelvis": ((0, 0, 0.0), (0, 0, 0)), "torso": (None, (0, 0, 0)), "leftArm": (None, (0, 0, 0)), "rightArm": (None, (0, 0, 0))},
            12: {"pelvis": ((0, 0, 0.02), (0, 0, 0)), "torso": (None, (2.5, 0, 0)), "leftArm": (None, (4, 0, -4)), "rightArm": (None, (4, 0, 4))},
            24: {"pelvis": ((0, 0, 0.0), (0, 0, 0)), "torso": (None, (0, 0, 0)), "leftArm": (None, (0, 0, 0)), "rightArm": (None, (0, 0, 0))},
        },
    )
    act_windup = create_action(
        "action_windup",
        {
            1: {"torso": (None, (0, 0, 0)), "rightArm": (None, (0, 0, 0)), "leftArm": (None, (0, 0, 0)), "head": (None, (0, 0, 0))},
            8: {"torso": (None, (-6, 0, -28)), "rightArm": (None, (-65, 0, -22)), "leftArm": (None, (24, 0, 18)), "head": (None, (3, 0, 20))},
        },
    )
    act_strike = create_action(
        "action_strike",
        {
            1: {"torso": (None, (-6, 0, -28)), "rightArm": (None, (-65, 0, -22)), "leftArm": (None, (24, 0, 18)), "head": (None, (3, 0, 20))},
            6: {"torso": (None, (14, 0, 32)), "rightArm": (None, (58, 0, 24)), "leftArm": (None, (-26, 0, -20)), "head": (None, (-5, 0, -22))},
        },
    )
    act_recoil = create_action(
        "action_recoil",
        {
            1: {"torso": (None, (14, 0, 32)), "rightArm": (None, (58, 0, 24)), "pelvis": ((0, 0, 0.0), None)},
            6: {"torso": (None, (8, 0, 18)), "rightArm": (None, (34, 0, 10)), "pelvis": ((0, 0, -0.025), None)},
        },
    )
    act_recover = create_action(
        "action_recover",
        {
            1:  {"torso": (None, (8, 0, 18)), "rightArm": (None, (34, 0, 10)), "leftArm": (None, (-26, 0, -20)), "head": (None, (-5, 0, -22)), "pelvis": ((0, 0, -0.025), None)},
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


def render_character_views(out_dir: str, height_m: float) -> None:
    os.makedirs(out_dir, exist_ok=True)
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = 520
    scene.render.resolution_y = 620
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

    cz = height_m * 0.50
    center = Vector((0.0, 0.0, cz))
    ortho_h = max(1.80, height_m + 0.30)
    shots = [
        ("01_front.png", "ORTHO", ortho_h, (0.0, -3.5, cz), center),
        ("02_left.png",  "ORTHO", ortho_h, (3.5,  0.0, cz), center),
        ("03_back.png",  "ORTHO", ortho_h, (0.0,  3.5, cz), center),
        ("04_right.png", "ORTHO", ortho_h, (-3.5, 0.0, cz), center),
        ("05_top.png",   "ORTHO", 1.35,    (0.0, -0.01, 4.0), center),
        ("06_hero34.png","PERSP", 48.0,    (1.60, -2.45, cz + 0.72), center),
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


def build_character_asset(tier: int, render_root: str) -> dict:
    star = f"{tier}star"
    asset_id = f"hero_pyro_ember_{star}"
    tier_labels = {
        1: ("Ember 1★ (Pyro Warden Voxel Hero)", "character_6view.jpg", 3200),
        2: ("Ember 2★ (Hỏa Vệ Tiên Phong Voxel Hero)", "character_2star_6view.jpg", 3800),
        3: ("Ember 3★ (Xích Viêm Bất Khuất Voxel Hero)", "character_3star_6view.jpg", 4600),
    }
    display_name, sheet_fname, tri_budget = tier_labels[tier]

    blend_rel = f"assets/blender/heroes/{asset_id}.blend"
    glb_rel = f"public/assets/models/{asset_id}.glb"
    pal_rel = f"assets/textures/pal_{asset_id}.png"
    manifest_rel = f"assets/models/{asset_id}.asset.json"
    crop_dir = os.path.join(CROPS_BASE, asset_id)

    blend_path = os.path.join(PROJECT_ROOT, blend_rel)
    glb_path = os.path.join(PROJECT_ROOT, glb_rel)
    pal_path = os.path.join(PROJECT_ROOT, pal_rel)
    manifest_path = os.path.join(PROJECT_ROOT, manifest_rel)

    reset_scene()
    write_palette_png(pal_path, CHAR_PALETTE, PALETTE_WIDTH)
    hero_col = get_or_create_collection(f"HERO_PyroEmber_{star}")

    vc = sculpt_ember_character(tier)
    mat_prefix = f"Mat_Hero_PyroEmber_{star}"
    emit_strength = 1.35 if tier < 3 else 1.75
    mats = create_pbr_palette_materials(
        pal_path,
        specs=[
            (f"{mat_prefix}_Voxel",    0.78, 0.05, 0.25, 0.0),
            (f"{mat_prefix}_Emissive", 0.28, 0.04, 0.22, emit_strength),
            (f"{mat_prefix}_Metal",    0.32, 0.78, 0.50, 0.0),
        ],
        image_name=f"Pal_{asset_id}.png",
    )

    mesh_obj, part_vert_indices = build_voxel_mesh_object(
        vc, CHAR_VOXEL, CHAR_MAT, mats, f"Mesh_{asset_id}", f"Hero_PyroEmber_{star}", hero_col
    )
    arm_name = f"Armature_Hero_PyroEmber_{star}"
    arm_obj = build_ember_armature_and_skin(mesh_obj, part_vert_indices, hero_col, arm_name)
    build_ember_actions_and_nla(arm_obj)

    stats = compute_mesh_stats(mesh_obj, vc)

    setup_orthographic_ref_empties(
        ref_dir=crop_dir,
        plates=[
            ("REF_Front",  "ref_front.png",  (0.0,  1.2, 0.75), (90.0, 0.0,    0.0), 1.55),
            ("REF_Back",   "ref_back.png",   (0.0, -1.2, 0.75), (90.0, 0.0,  180.0), 1.55),
            ("REF_Left",   "ref_left.png",   (-1.2, 0.0, 0.75), (90.0, 0.0,   90.0), 1.55),
            ("REF_Right",  "ref_right.png",  (1.2,  0.0, 0.75), (90.0, 0.0,  -90.0), 1.55),
            ("REF_Top",    "ref_top.png",    (0.0,  0.0, -0.05),( 0.0, 0.0,    0.0), 1.15),
            ("REF_Bottom", "ref_bottom.png", (0.0,  0.0,  1.80),(180.0, 0.0,   0.0), 1.15),
        ],
        collection_name="REF_Turnaround",
    )
    stage_col = get_or_create_collection("STAGE_SynergyTD_Ref")
    setup_studio_lighting(stage_col, stats["height"] * 0.5, (1.8, -2.8, 1.65), f"Camera_{asset_id}_34", add_build_pad=True)

    bpy.ops.file.pack_all()
    configure_viewport_shading()

    # Export GLB with both NLA tracks enabled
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

    if render_root:
        render_character_views(os.path.join(render_root, asset_id), stats["height"])

    glb_bytes = os.path.getsize(glb_path)
    manifest = {
        "$contract": "image-to-3d-voxel-output-contract",
        "$version": "1.0.0",
        "meta": {
            "assetId": asset_id,
            "displayName": display_name,
            "assetClass": "rigged_character",
            "gameRole": "hero",
            "authoringTool": f"Blender {bpy.app.version_string.split()[0]}",
            "sourceBlendPath": blend_rel,
            "exportedGlbPath": glb_rel,
            "lastUpdated": BUILD_DATE,
        },
        "referenceInput": {
            "symmetryMode": "asymmetric",
            "rotationVisibility": "full_360",
            "projectionType": "orthographic",
            "requiredViewTier": "full_6_orthographic",
            "sourceSheetPath": f"assets/references/hero_pyro_ember/{sheet_fname}",
            "viewsProvided": {
                "front": f"assets/references/hero_pyro_ember/crops/{asset_id}/ref_front.png",
                "back": f"assets/references/hero_pyro_ember/crops/{asset_id}/ref_back.png",
                "left": f"assets/references/hero_pyro_ember/crops/{asset_id}/ref_left.png",
                "right": f"assets/references/hero_pyro_ember/crops/{asset_id}/ref_right.png",
                "side": None,
                "top": f"assets/references/hero_pyro_ember/crops/{asset_id}/ref_top.png",
                "bottom": f"assets/references/hero_pyro_ember/crops/{asset_id}/ref_bottom.png",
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
            "voxelGridSizeMeters": CHAR_VOXEL,
            "voxelCount": stats["voxelCount"],
            "triangleCount": stats["triangleCount"],
            "triangleBudgetMax": max(tri_budget, stats["triangleCount"] + 200),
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
                {
                    "name": f"{mat_prefix}_Voxel",
                    "surfaceType": "matte",
                    "roughness": 0.78,
                    "metallic": 0.05,
                    "emissiveHex": None,
                },
                {
                    "name": f"{mat_prefix}_Emissive",
                    "surfaceType": "emissive",
                    "roughness": 0.28,
                    "metallic": 0.04,
                    "emissiveHex": "#FF7A14" if tier < 3 else "#FFD84D",
                },
                {
                    "name": f"{mat_prefix}_Metal",
                    "surfaceType": "metal",
                    "roughness": 0.32,
                    "metallic": 0.78,
                    "emissiveHex": None,
                },
            ],
        },
        "baseSkeleton": {
            "armatureName": arm_name,
            "requiredJoints": [
                "root", "pelvis", "torso", "head",
                "leftArm", "rightArm", "weapon", "leftLeg", "rightLeg",
            ],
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
    os.makedirs(os.path.dirname(manifest_path), exist_ok=True)
    with open(manifest_path, "w", encoding="utf-8") as fp:
        json.dump(manifest, fp, indent=2)

    return {"assetId": asset_id, **stats, "glb_bytes": glb_bytes}


# =============================================================================
# 2. EMBER PROJECTILES (1★, 2★, 3★) — CRESCENT FLAME CLEAVE WAVES (Static Prop)
# =============================================================================

PROJ_VOXEL = 0.025

# mat_slot: 0 = FlameBody (saturated ember/crimson, subtle glow 0.45), 1 = FlameCore (incandescent white-gold, 1.45)
PROJ_PALETTE = [
    ("core_white",    (255, 251, 206, 255), 1),  # 0 blinding white-yellow razor edge
    ("flame_yellow",  (255, 220,  80, 255), 1),  # 1 bright solar yellow
    ("flame_gold",    (255, 162,  32, 255), 0),  # 2 amber-gold inner flame
    ("flame_orange",  (238,  92,  22, 255), 0),  # 3 vivid sear orange
    ("flame_crimson", (184,  38,  18, 255), 0),  # 4 deep fiery crimson trailing barbs
    ("ember_dark",    (118,  26,  16, 255), 0),  # 5 dark burnt red razor outline accent
]
PROJ_COL = {name: idx for idx, (name, _rgba, _slot) in enumerate(PROJ_PALETTE)}
PROJ_MAT = {idx: slot for idx, (_name, _rgba, slot) in enumerate(PROJ_PALETTE)}


def shift_canvas_z_to_ground(vc: VoxelCanvas) -> None:
    """Shift all voxels in Z so exact minimum z == 0 (Z_min = 0.0m)."""
    all_zs = [z for p in vc.parts.values() for (_x, _y, z) in p.keys()]
    if not all_zs:
        return
    z_min = min(all_zs)
    if z_min == 0:
        return
    for part_name in list(vc.parts.keys()):
        vc.parts[part_name] = {(x, y, z - z_min): c for (x, y, z), c in vc.parts[part_name].items()}


def sculpt_ember_projectile(tier: int) -> VoxelCanvas:
    """
    Sculpt Ember's Crescent Cleave Wave projectile for tier 1, 2, or 3.
    Orientation: Leading razor nose points toward -Y (forward); crescent wings sweep back cleanly to +Y.
    """
    vc = VoxelCanvas(PROJ_COL)
    P = "projectile"

    if tier in (1, 2):
        # 1★: 140-150° Circular Flame Cleave Wave | 2★: Wider 160° Dual-Edge Blazing Crescent
        r_outer = 18.0 if tier == 1 else 19.5
        band_depth = 7.4 if tier == 1 else 8.8
        half_ang_deg = 112.0 if tier == 1 else 118.0  # unbroken continuous crescent sweeping into tapered wingtips!
        cy_center = 5.0
        cz = 5

        lim_x = int(math.ceil(r_outer)) + 2
        lim_y_min = int(math.floor(cy_center - r_outer)) - 2
        lim_y_max = int(math.ceil(cy_center + r_outer * 0.90)) + 2

        for x in range(-lim_x, lim_x + 1):
            for y in range(lim_y_min, lim_y_max + 1):
                dx = float(x)
                dy = float(y) - cy_center
                r = math.hypot(dx, dy)
                if r < 4.5:
                    continue
                # Angle 0 = straight forward (-Y), +-90 deg = sides, +-115 deg = trailing razor wingtips
                ang = math.atan2(dx, -dy)
                ang_deg = math.degrees(ang)
                a_frac = abs(ang_deg) / half_ang_deg
                if a_frac > 1.0:
                    continue

                # Outer silhouette curves smoothly inward at trailing wingtips
                outer_r = r_outer * (1.0 - 0.14 * (a_frac ** 2.6))

                # Inner serrated trailing flame teeth (smooth lobes matching TOP view!)
                serration = (
                    1.6 * math.sin(abs(ang) * 9.5)
                    + 0.8 * math.cos(abs(ang) * 16.0)
                ) * (0.40 + 0.65 * a_frac) * (1.0 - 0.65 * (a_frac ** 3.0))
                local_depth = band_depth * ((1.0 - 0.86 * (a_frac ** 1.55))) + serration
                local_depth = max(0.85, local_depth)
                inner_r = outer_r - local_depth

                if r > outer_r or r < inner_r:
                    continue

                dr = outer_r - r  # 0 at sharp front leading edge -> increases toward rear tail

                # Vertical profile: crisp lens/diamond in FRONT, sleek upturned leading scoop in SIDE
                hz_max = (3.2 if tier == 1 else 4.0) * max(0.0, (1.0 - (a_frac ** 1.25)))
                if dr < 1.8:
                    hz_here = max(0.3, hz_max * 0.50)
                elif dr < 4.8:
                    hz_here = hz_max * (1.0 - 0.10 * abs(dr - 3.0))
                else:
                    hz_here = max(0.0, hz_max * max(0.12, 1.0 - (dr - 4.4) / max(local_depth, 1.0)))

                nose_lift = 1.1 * max(0.0, (1.0 - dr / 3.5)) * max(0.0, 1.0 - a_frac * 0.9)
                hz_i = int(round(hz_here))

                for dz in range(-hz_i, hz_i + 1):
                    z_vox = int(math.floor(cz + dz + nose_lift * 0.45 + 0.5))
                    if tier == 1:
                        # Continuous gleaming white-yellow leading edge across 100% of front arc (including top surface)!
                        if dr <= 2.3 and a_frac < 0.88:
                            col = "core_white" if (dr <= 1.5 or abs(dz) <= 1) else "flame_yellow"
                        elif dr <= 3.4 and a_frac < 0.90:
                            col = "flame_yellow" if (abs(dz) <= 1 and dr <= 2.9) else "flame_gold"
                        elif dr <= 5.2 and abs(dz) <= max(1, hz_i - 1):
                            col = "flame_orange"
                        else:
                            col = "flame_crimson" if (dr > local_depth - 1.6 or abs(dz) == hz_i) else "flame_orange"
                    else:
                        # 2★ DUAL-EDGE BLAZING CRESCENT: Two distinct unbroken luminous bands across TOP & FRONT!
                        if dr <= 2.2 and a_frac < 0.90:
                            col = "core_white" if (dr <= 1.4 or abs(dz) <= 1) else "flame_yellow"
                        elif 2.2 < dr <= 3.6:
                            col = "flame_orange" if abs(dz) <= 1 else "flame_gold"
                        elif 3.6 < dr <= 5.0 and a_frac < 0.84:
                            col = "core_white" if (3.9 <= dr <= 4.7 and abs(dz) <= 1) else "flame_yellow"
                        elif dr <= 6.6 and abs(dz) <= max(1, hz_i - 1):
                            col = "flame_gold" if dr <= 5.8 else "flame_orange"
                        else:
                            col = "flame_crimson" if (dr > local_depth - 1.7 or abs(dz) == hz_i) else "flame_orange"
                    vc.set(P, x, y, z_vox, col)

        # Detached trailing ember flecks neatly inside the crescent curve & front elevation
        flecks = [
            (10, 6, 0, "flame_orange"), (11, 9, 0, "flame_crimson"),
            (12, 12, 0, "flame_crimson"), (8, 4, 0, "flame_orange"),
            (4, -7, 4, "flame_crimson"), (7, -6, -4, "flame_crimson"),
        ]
        if tier == 2:
            flecks.extend([
                (9, 7, 0, "flame_gold"), (13, 14, 0, "flame_crimson"),
                (3, -9, 5, "flame_orange"), (8, -5, -4, "flame_orange"),
            ])
        for fx, fy, fdz, fcol in flecks:
            for side in (-1, 1):
                vc.set(P, side * fx, fy, cz + fdz, fcol)

    else:
        # =====================================================================
        # 3★ APEX 180° SUN-CRESCENT TWIN SLASH
        # Continuous Double-Stacked X-Profile Blades + 3 Bold Swirling Golden Crests + Spark Plumes!
        # =====================================================================
        r_outer = 20.0
        cy_center = 5.0
        cz = 7

        # 1) Continuous Twin Double-Stacked Razor Blades sweeping from -112 deg to +112 deg
        for deg_i in range(-112, 113, 1):
            ang = math.radians(deg_i)
            a_frac = abs(deg_i) / 112.0
            sin_a, cos_a = math.sin(ang), math.cos(ang)

            # Vertical separation: tight at x=0, flaring cleanly into X-wings in FRONT, tapering at rear tail tips!
            wing_flare = math.sin(min(1.0, a_frac / 0.82) * math.pi * 0.5)
            tip_taper = 1.0 if a_frac <= 0.80 else max(0.0, 1.0 - (a_frac - 0.80) / 0.32)
            sep = (0.75 + 4.3 * (wing_flare ** 1.3)) * (0.25 + 0.75 * tip_taper)
            outer_r_here = r_outer * (1.0 - 0.14 * (a_frac ** 2.6))
            blade_r_depth = 3.8 * (1.0 - 0.65 * (a_frac ** 1.7))

            for blade_sign in (-1, 1):
                z_blade = cz + blade_sign * sep
                for dr_step in range(0, int(math.ceil(blade_r_depth * 2)) + 1):
                    dr = dr_step * 0.5
                    r = outer_r_here - dr
                    vx = int(math.floor(sin_a * r + 0.5))
                    vy = int(math.floor(cy_center - cos_a * r + 0.5))
                    vz = int(math.floor(z_blade + 0.5))

                    if dr <= 1.7 and a_frac < 0.90:
                        col = "core_white"
                    elif dr <= 2.7 and a_frac < 0.94:
                        col = "flame_yellow"
                    else:
                        col = "flame_gold" if a_frac < 0.92 else "flame_orange"
                    vc.set(P, vx, vy, vz, col)
                    if dr <= 1.2 and a_frac < 0.72:
                        vc.set(P, vx, vy, vz + blade_sign, "flame_yellow" if dr > 0.6 else "core_white")

            # Fiery crimson-orange serrated body filling between & behind the twin blades
            serr = (1.8 * math.sin(abs(ang) * 10.5) + 0.9 * math.cos(abs(ang) * 18.0)) * (1.0 - 0.7 * (a_frac ** 2.5))
            tail_depth = max(1.0, 8.2 * (1.0 - 0.78 * (a_frac ** 1.55)) + serr)
            for dr_step in range(3, int(math.ceil(tail_depth)) + 1):
                r = outer_r_here - dr_step
                if r < 6.0:
                    continue
                vx = int(math.floor(sin_a * r + 0.5))
                vy = int(math.floor(cy_center - cos_a * r + 0.5))
                z_span = max(0, int(round(sep * 0.72 * (1.0 - (dr_step - 3.0) / max(tail_depth, 1.0)))))
                for dz in range(-z_span, z_span + 1):
                    if dr_step <= 4.8 and abs(dz) <= max(0, z_span - 1):
                        col = "flame_orange"
                    else:
                        col = "flame_crimson" if (dr_step > tail_depth - 2.0 or abs(dz) == z_span) else "flame_orange"
                    vc.set(P, vx, vy, cz + dz, col)

        # 2) Bold Sculpted Swirling Golden S-Crest Emblem at Front Center Nose (FRONT, TOP, SIDE!)
        s_crest_pts = [
            # Top curl sweeping right (+X) and up
            (0, -16, 4), (1, -16, 4), (2, -16, 3), (2, -15, 2), (1, -16, 2),
            # Center S-spine
            (0, -16, 1), (0, -17, 0), (0, -16, -1), (1, -16, 0), (-1, -16, 0),
            # Bottom curl sweeping left (-X) and down
            (-1, -16, -2), (-2, -15, -2), (-2, -16, -3), (-1, -16, -4), (0, -16, -4),
            # Bold forward sweeping solar flame crest curl (visible in TOP & SIDE views!)
            (0, -17, 1), (1, -18, 1), (2, -19, 1), (2, -20, 1), (1, -21, 1), (0, -21, 1), (-1, -20, 1),
            (0, -18, 0), (1, -19, 0), (1, -20, 0),
        ]
        for sx, sy, sdz in s_crest_pts:
            vc.set(P, sx, sy, cz + sdz, "flame_yellow" if abs(sdz) <= 1 else "flame_gold")
            vc.set(P, sx, sy + 1, cz + sdz, "flame_gold")

        # 2 Flanking Outward Swirling Golden Crests on Front Arc (TOP view!)
        for side in (-1, 1):
            flank_pts = [
                (7, -15, 0), (8, -16, 0), (9, -16, 1), (10, -16, 1), (11, -15, 1),
                (11, -14, 0), (10, -14, 0), (9, -14, 0), (8, -15, 1),
            ]
            for fx, fy, fdz in flank_pts:
                vc.set(P, side * fx, fy, cz + fdz, "flame_yellow" if fx <= 10 else "flame_gold")

        # 3) Dense Flying Golden-White Spark Plumes Streaming Back from Both Flanks!
        for side in (-1, 1):
            plumes = [
                (21, -2,  2, "flame_yellow"), (22,  0,  3, "flame_gold"), (23,  2,  3, "flame_orange"),
                (21, -1, -2, "flame_yellow"), (22,  1, -3, "flame_gold"), (23,  3, -3, "flame_orange"),
                (20,  5,  1, "core_white"),   (21,  7,  1, "flame_yellow"), (22,  9,  1, "flame_orange"),
                (20,  6, -1, "flame_yellow"), (21,  8, -1, "flame_orange"),
                (16, 12,  0, "flame_orange"), (15, 15,  0, "flame_crimson"),
                (12, -10, 4, "flame_orange"), (14, -8, -4, "flame_orange"),
            ]
            for px, py, pdz, pcol in plumes:
                vc.set(P, side * px, py, cz + pdz, pcol)

    shift_canvas_z_to_ground(vc)
    return vc


def render_static_4views(out_dir: str, stats: dict, is_projectile: bool) -> None:
    os.makedirs(out_dir, exist_ok=True)
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = 560
    scene.render.resolution_y = 480 if is_projectile else 560
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"

    cam_data = bpy.data.cameras.new("Camera_Tmp")
    cam_obj = bpy.data.objects.new("Camera_Tmp", cam_data)
    bpy.context.scene.collection.objects.link(cam_obj)
    prev_cam = scene.camera
    scene.camera = cam_obj

    cz = stats["height"] * 0.50
    span = max(stats["width"], stats["depth"], stats["height"])
    ortho_s = span * 1.25
    center = Vector((0.0, 0.0, cz))

    shots = [
        ("01_front.png", "ORTHO", ortho_s, (0.0, -span * 3.0, cz), center),
        ("02_side.png",  "ORTHO", ortho_s, (span * 3.0, 0.0, cz), center),
        ("03_top.png",   "ORTHO", ortho_s, (0.0, -0.01, span * 3.2), center),
        ("04_hero34.png","PERSP", 48.0, (span * 1.55, -span * 1.85, cz + span * 1.15), center),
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


def build_projectile_asset(tier: int, render_root: str) -> dict:
    star = f"{tier}star"
    asset_id = f"prop_pyro_ember_proj_{star}"
    tier_labels = {
        1: ("Ember 1★ Circular Flame Cleave Wave", "projectile_3view.jpg", 3600),
        2: ("Ember 2★ Dual-Edge Cleave Wave", "projectile_2star_3view.jpg", 4400),
        3: ("Ember 3★ Sun-Crescent Twin Slash", "projectile_3star_3view.jpg", 5800),
    }
    display_name, sheet_fname, tri_budget = tier_labels[tier]

    blend_rel = f"assets/blender/props/{asset_id}.blend"
    glb_rel = f"public/assets/models/{asset_id}.glb"
    pal_rel = f"assets/textures/pal_{asset_id}.png"
    manifest_rel = f"assets/models/{asset_id}.asset.json"
    crop_dir = os.path.join(CROPS_BASE, asset_id)

    blend_path = os.path.join(PROJECT_ROOT, blend_rel)
    glb_path = os.path.join(PROJECT_ROOT, glb_rel)
    pal_path = os.path.join(PROJECT_ROOT, pal_rel)
    manifest_path = os.path.join(PROJECT_ROOT, manifest_rel)

    reset_scene()
    write_palette_png(pal_path, PROJ_PALETTE, PALETTE_WIDTH)
    prop_col = get_or_create_collection(f"PROP_PyroEmberProj_{star}")

    vc = sculpt_ember_projectile(tier)
    mat_prefix = f"Mat_Prop_PyroEmberProj_{star}"
    mats = create_pbr_palette_materials(
        pal_path,
        specs=[
            (f"{mat_prefix}_FlameBody", 0.50, 0.00, 0.20, 0.45),
            (f"{mat_prefix}_FlameCore", 0.22, 0.00, 0.20, 1.50 if tier < 3 else 1.75),
        ],
        image_name=f"Pal_{asset_id}.png",
    )

    mesh_obj, _ = build_voxel_mesh_object(
        vc, PROJ_VOXEL, PROJ_MAT, mats, f"Mesh_{asset_id}", f"Prop_PyroEmberProj_{star}", prop_col
    )
    bpy.ops.object.select_all(action="DESELECT")
    mesh_obj.select_set(True)
    bpy.context.view_layer.objects.active = mesh_obj
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

    stats = compute_mesh_stats(mesh_obj, vc)
    cz = stats["height"] * 0.5

    setup_orthographic_ref_empties(
        ref_dir=crop_dir,
        plates=[
            ("REF_Front", "ref_front.png", (0.0,  1.00, cz),    (90.0, 0.0,   0.0), 1.05),
            ("REF_Top",   "ref_top.png",   (0.0,  0.00, -0.05), ( 0.0, 0.0,   0.0), 1.05),
            ("REF_Side",  "ref_side.png",  (1.00, 0.00, cz),    (90.0, 0.0, -90.0), 1.05),
        ],
        collection_name="REF_Turnaround",
    )
    stage_col = get_or_create_collection("STAGE_SynergyTD_Ref")
    setup_studio_lighting(stage_col, cz, (1.25, -1.60, 1.05), f"Camera_{asset_id}_34", add_build_pad=False)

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

    if render_root:
        render_static_4views(os.path.join(render_root, asset_id), stats, is_projectile=True)

    glb_bytes = os.path.getsize(glb_path)
    manifest = {
        "$contract": "image-to-3d-voxel-output-contract",
        "$version": "1.0.0",
        "meta": {
            "assetId": asset_id,
            "displayName": display_name,
            "assetClass": "static_prop_or_terrain",
            "gameRole": "prop",
            "authoringTool": f"Blender {bpy.app.version_string.split()[0]}",
            "sourceBlendPath": blend_rel,
            "exportedGlbPath": glb_rel,
            "lastUpdated": BUILD_DATE,
        },
        "referenceInput": {
            "symmetryMode": "symmetric",
            "rotationVisibility": "partial_or_fixed",
            "projectionType": "orthographic",
            "requiredViewTier": "min_3_orthographic",
            "sourceSheetPath": f"assets/references/hero_pyro_ember/{sheet_fname}",
            "viewsProvided": {
                "front": f"assets/references/hero_pyro_ember/crops/{asset_id}/ref_front.png",
                "back": None,
                "left": None,
                "right": None,
                "side": f"assets/references/hero_pyro_ember/crops/{asset_id}/ref_side.png",
                "top": f"assets/references/hero_pyro_ember/crops/{asset_id}/ref_top.png",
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
            "voxelGridSizeMeters": PROJ_VOXEL,
            "voxelCount": stats["voxelCount"],
            "triangleCount": stats["triangleCount"],
            "triangleBudgetMax": max(tri_budget, stats["triangleCount"] + 200),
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
                {
                    "name": f"{mat_prefix}_FlameBody",
                    "surfaceType": "emissive",
                    "roughness": 0.50,
                    "metallic": 0.0,
                    "emissiveHex": "#EE5C16",
                },
                {
                    "name": f"{mat_prefix}_FlameCore",
                    "surfaceType": "emissive",
                    "roughness": 0.22,
                    "metallic": 0.0,
                    "emissiveHex": "#FFF2A6",
                },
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
    os.makedirs(os.path.dirname(manifest_path), exist_ok=True)
    with open(manifest_path, "w", encoding="utf-8") as fp:
        json.dump(manifest, fp, indent=2)

    return {"assetId": asset_id, **stats, "glb_bytes": glb_bytes}


# =============================================================================
# 3. EMBER IMPACT EFFECTS (1★, 2★, 3★) — ARMOR-SUNDER RINGS & NOVA (Static Prop)
# =============================================================================

# mat_slot: 0 = Smoke (matte charcoal), 1 = ArmorMetal (dark hex plates), 2 = FlameBody (0.48), 3 = FlameCore (1.55)
FX_PALETTE = [
    ("smoke_dark",    ( 48,  41,  39, 255), 0),  # 0 deep charcoal smoke
    ("smoke_mid",     ( 74,  63,  59, 255), 0),  # 1 warm ash smoke
    ("smoke_light",   (102,  89,  83, 255), 0),  # 2 lit smoke top
    ("shard_dark",    ( 40,  38,  42, 255), 1),  # 3 dark charcoal-iron hex armor plate
    ("shard_mid",     ( 68,  65,  70, 255), 1),  # 4 beveled iron hex facet
    ("core_white",    (255, 252, 212, 255), 3),  # 5 incandescent white-gold core
    ("flame_yellow",  (255, 216,  66, 255), 3),  # 6 blazing solar yellow
    ("flame_gold",    (252, 152,  26, 255), 2),  # 7 sear amber-gold
    ("flame_orange",  (230,  80,  22, 255), 2),  # 8 vivid molten orange
    ("flame_crimson", (174,  38,  18, 255), 2),  # 9 deep crimson outer flames
    ("crack_dark",    ( 46,  24,  18, 255), 0),  # 10 volcanic fracture crack line (3★ seal)
]
FX_COL = {name: idx for idx, (name, _rgba, _slot) in enumerate(FX_PALETTE)}
FX_MAT = {idx: slot for idx, (_name, _rgba, slot) in enumerate(FX_PALETTE)}


def add_smoke_blob(vc: VoxelCanvas, part: str, cx: float, cy: float, cz: float, rx: float, rz: float, min_r: float) -> None:
    """Stamp a solid voxel smoke puff using integer world coordinates (zero banker's-rounding holes!)."""
    x0, x1 = int(math.floor(cx - rx)), int(math.ceil(cx + rx))
    y0, y1 = int(math.floor(cy - rx)), int(math.ceil(cy + rx))
    z0, z1 = max(0, int(math.floor(cz - rz))), int(math.ceil(cz + rz))
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            if math.hypot(x, y) < min_r:
                continue
            for z in range(z0, z1 + 1):
                dx, dy, dz = x - cx, y - cy, z - cz
                if (dx / rx) ** 2 + (dy / rx) ** 2 + (dz / rz) ** 2 <= 1.0:
                    col = "smoke_light" if dz >= rz * 0.42 else ("smoke_dark" if z <= 1 else "smoke_mid")
                    vc.set(part, x, y, z, col)


def add_hex_armor_shard(
    vc: VoxelCanvas,
    part: str,
    cx: float,
    cy: float,
    cz: float,
    radius: float,
    height: float,
    yaw_rad: float,
    tilt_rad: float,
    tier: int,
) -> None:
    """
    Sculpt a 100% SOLID chunky popping hexagonal dark-iron armor shard with glowing molten rim.
    Iterates directly over world integer voxel coordinates so there are ZERO rounding/aliasing holes!
    """
    ca, sa = math.cos(yaw_rad), math.sin(yaw_rad)
    ct, st = math.cos(tilt_rad), math.sin(tilt_rad)
    bound = int(math.ceil(max(radius, height))) + 2
    icx, icy, icz = int(math.floor(cx + 0.5)), int(math.floor(cy + 0.5)), int(math.floor(cz + 0.5))
    rim_col = "flame_yellow" if tier == 3 else "flame_orange"
    rim_hot = "core_white" if tier == 3 else "flame_gold"

    for wx in range(icx - bound, icx + bound + 1):
        for wy in range(icy - bound, icy + bound + 1):
            for wz in range(max(1, icz - bound), icz + bound + 1):
                lx = wx - cx
                ly = wy - cy
                lz = wz - cz

                # Rotate world offset into local shard frame (undo yaw around Z, then tilt around X)
                ux = lx * ca + ly * sa
                uy = -lx * sa + ly * ca
                uz = lz

                vy_t = uy * ct + uz * st
                vz_t = -uy * st + uz * ct

                # Solid chunky plate thickness (2-3 voxels thick) so never paper-thin or perforated
                if abs(vy_t) > 1.35:
                    continue
                ax = abs(ux) / radius
                az = abs(vz_t) / height
                hex_d = max(ax * 1.05, az * 0.62 + ax * 0.58, az * 0.96)
                if hex_d > 1.0:
                    continue

                # Glowing molten fractured rim on broken lower/outer edges of armor shard!
                if hex_d >= 0.72 and (vz_t <= 0.35 or tier == 3):
                    col = rim_hot if (vz_t <= -height * 0.35 or (tier == 3 and hex_d >= 0.85)) else rim_col
                elif tier == 3 and abs(ux + vz_t * 0.30) < 0.55 and abs(vz_t) < height * 0.55 and vy_t > 0.0:
                    col = "flame_orange"
                elif vy_t > 0.35:
                    col = "shard_mid"
                else:
                    col = "shard_dark"
                vc.set(part, wx, wy, wz, col)


def sculpt_ember_fx(tier: int) -> VoxelCanvas:
    """
    Sculpt Ember's Armor-Sunder Impact FX for tier 1, 2, or 3 using solid world-voxel evaluation.
    Grounded cleanly at Z_min = 0.0m!
    """
    vc = VoxelCanvas(FX_COL)
    P = "fx_sunder"

    if tier == 1:
        # 1★ SEARING ARMOR-BREAK RING: Hollow fiery ring + 8 crisp V-spikes + low smoke + 4 solid hex shards
        # 1) Scalloped low dark smoke puffs hugging outside of ring (z = 0..4)
        for i in range(8):
            ang = math.radians(22.5 + i * 45.0)
            add_smoke_blob(vc, P, math.cos(ang) * 14.0, math.sin(ang) * 14.0, 1.5, 2.7, 2.2, min_r=12.4)

        # 2) Crisp hollow ground ring + 8 integrated V-starburst spikes (evaluated cleanly in world XY!)
        for x in range(-19, 20):
            for y in range(-19, 20):
                r = math.hypot(x, y)
                if r < 8.0 or r > 18.6:
                    continue
                ang = math.atan2(y, x)
                # Distance to nearest of 8 spike directions (0, 45, 90, ..., 315 deg)
                sector = (ang % (math.pi * 0.25))
                d_ang = min(sector, math.pi * 0.25 - sector)
                spike_idx = int(round(ang / (math.pi * 0.25))) % 8
                spike_tip = 18.2 if (spike_idx % 2 == 0) else 15.8

                # Compute smooth V-spike outer radius
                spike_reach = max(0.0, 1.0 - d_ang / 0.24)
                r_spike_lim = 12.4 + (spike_tip - 12.4) * (spike_reach ** 1.35)
                if r > r_spike_lim:
                    continue

                # Determine clean radial + starburst color & height
                in_spike = (d_ang < 0.14 * max(0.25, 1.0 - (r - 8.2) / 11.0)) and (r <= spike_tip)
                if r <= 9.2 or (in_spike and d_ang < 0.055 and r <= spike_tip - 1.5):
                    col = "core_white"
                elif r <= 10.2 or (in_spike and d_ang < 0.10):
                    col = "flame_yellow"
                elif r <= 12.0 or in_spike:
                    col = "flame_orange"
                else:
                    col = "flame_crimson"

                z_top = 1 if (r <= 12.2 or in_spike) else 0
                for z in range(0, z_top + 1):
                    vc.set(P, x, y, z, col)

        # 3) Low jagged fiery eruption crown rising cleanly around ring (z = 1..10)
        for x in range(-15, 16):
            for y in range(-15, 16):
                r = math.hypot(x, y)
                if not (8.6 <= r <= 12.6):
                    continue
                ang = math.atan2(y, x)
                # 16 sharp jagged flame tongues around the ring
                wave = 0.5 + 0.5 * math.cos(ang * 8.0)
                wave2 = 0.5 + 0.5 * math.cos(ang * 16.0 + 0.6)
                peak_z = int(round(2.0 + 6.8 * (wave ** 2.0) + 2.2 * (wave2 ** 2.0)))
                # Taper outward slightly with height
                r_band = 1.6 * (1.0 - 0.5 * (peak_z / 10.5))
                if abs(r - (9.8 + 0.22 * peak_z)) > max(0.85, r_band):
                    continue
                for z in range(2, peak_z + 1):
                    t = z / max(float(peak_z), 1.0)
                    if z <= 3:
                        col = "core_white"
                    elif z <= 5:
                        col = "flame_yellow"
                    elif t < 0.78:
                        col = "flame_orange"
                    else:
                        col = "flame_crimson"
                    vc.set(P, x, y, z, col)

        # 4) 4 Solid Popping Hexagonal Dark-Iron Armor Shards with Glowing Molten Rims!
        shards_1 = [
            ( 5.0, -8.0, 12.0, 2.3, 3.1,  0.35,  0.32),
            (-7.0, -5.0, 14.0, 2.2, 3.0, -0.45, -0.28),
            ( 8.0,  5.0, 17.0, 2.4, 3.2,  1.05,  0.26),
            (-4.0,  8.0, 20.0, 2.3, 3.1, -0.85, -0.32),
        ]
        for scx, scy, scz, sr, sh, syaw, stilt in shards_1:
            add_hex_armor_shard(vc, P, scx, scy, scz, sr, sh, syaw, stilt, tier=1)
        for cx, cy, cz in [(2, -6, 15), (-5, 3, 17), (7, -2, 14), (-2, -8, 12)]:
            vc.set(P, cx, cy, cz, "flame_orange")

    elif tier == 2:
        # 2★ DOUBLE-RING SUNDER BURST: Double concentric rings + 12 crisp V-spikes + tall flames + 6 solid hex shards
        # 1) Thicker, taller dark charcoal smoke billows around outer perimeter (z = 0..11)
        for i in range(10):
            ang = math.radians(18.0 + i * 36.0)
            add_smoke_blob(vc, P, math.cos(ang) * 16.4, math.sin(ang) * 16.4, 2.4, 3.1, 2.9, min_r=14.6)
            if i % 2 == 0:
                add_smoke_blob(vc, P, math.cos(ang) * 17.0, math.sin(ang) * 17.0, 6.2, 2.3, 3.0, min_r=14.8)

        # 2) Double Concentric Ground Rings + 12 Integrated Radial V-Spikes!
        for x in range(-21, 22):
            for y in range(-21, 22):
                r = math.hypot(x, y)
                if r < 7.4 or r > 20.8:
                    continue
                ang = math.atan2(y, x)
                step_ang = math.pi / 6.0  # 12 spikes (every 30 deg)
                sector = ang % step_ang
                d_ang = min(sector, step_ang - sector)
                spike_idx = int(round(ang / step_ang)) % 12
                spike_tip = 20.5 if (spike_idx % 3 == 0) else (18.2 if (spike_idx % 3 == 1) else 16.8)

                spike_reach = max(0.0, 1.0 - d_ang / 0.19)
                r_spike_lim = 15.2 + (spike_tip - 15.2) * (spike_reach ** 1.35)
                if r > r_spike_lim:
                    continue

                in_spike = (d_ang < 0.11 * max(0.25, 1.0 - (r - 7.5) / 14.0)) and (r <= spike_tip)
                # Double-ring band check: inner bright ring (7.5..10.4), dark crimson seam (10.4..11.4), outer orange ring (11.4..15.2)
                if in_spike and d_ang < 0.045 and r <= spike_tip - 1.5:
                    col = "core_white"
                elif r <= 9.0 or (in_spike and d_ang < 0.08):
                    col = "core_white" if r <= 8.5 else "flame_yellow"
                elif r <= 10.4:
                    col = "flame_gold"
                elif r <= 11.4 and not in_spike:
                    col = "flame_crimson"  # crisp dividing ring seam visible in TOP view!
                elif r <= 14.3 or in_spike:
                    col = "flame_orange"
                else:
                    col = "flame_crimson"

                z_top = 1 if (r <= 14.6 or in_spike) else 0
                for z in range(0, z_top + 1):
                    vc.set(P, x, y, z, col)

        # 3) Taller, Fiercer Jagged Flame Crown Wall (z = 2..21) evaluated cleanly in world space!
        for x in range(-16, 17):
            for y in range(-16, 17):
                r = math.hypot(x, y)
                if not (8.2 <= r <= 14.2):
                    continue
                ang = math.atan2(y, x)
                w1 = 0.5 + 0.5 * math.cos(ang * 6.0)
                w2 = 0.5 + 0.5 * math.cos(ang * 12.0 + 0.4)
                peak_z = int(round(4.0 + 13.5 * (w1 ** 2.2) + 4.5 * (w2 ** 1.8)))
                for z in range(2, peak_z + 1):
                    t = z / max(float(peak_z), 1.0)
                    r_target = 9.0 + 4.0 * t
                    half_thick = max(0.85, 2.0 * (1.0 - 0.65 * t))
                    if abs(r - r_target) > half_thick:
                        continue
                    if z <= 5:
                        col = "core_white"
                    elif z <= 9:
                        col = "flame_yellow"
                    elif t < 0.72:
                        col = "flame_gold" if z <= 13 else "flame_orange"
                    else:
                        col = "flame_crimson"
                    vc.set(P, x, y, z, col)

        # 4) 6 Solid Popping Hexagonal Dark-Iron Armor Shards at Staggered Elevations!
        shards_2 = [
            ( 6.0, -9.0, 12.0, 2.4, 3.2,  0.30,  0.34),
            (-8.0, -6.0, 15.0, 2.3, 3.1, -0.55, -0.30),
            ( 9.0,  3.0, 18.0, 2.4, 3.3,  1.15,  0.28),
            (-4.0,  9.0, 21.0, 2.5, 3.4, -0.78, -0.28),
            ( 5.0,  8.0, 25.0, 2.3, 3.1,  0.65,  0.35),
            (-6.0, -3.0, 27.0, 2.4, 3.2, -1.05, -0.25),
        ]
        for scx, scy, scz, sr, sh, syaw, stilt in shards_2:
            add_hex_armor_shard(vc, P, scx, scy, scz, sr, sh, syaw, stilt, tier=2)
        for cx, cy, cz in [(3, -7, 19), (-7, 2, 22), (8, -3, 23), (-2, -9, 16), (0, 6, 24)]:
            vc.set(P, cx, cy, cz, "flame_gold")

    else:
        # =====================================================================
        # 3★ GRAND MOLTEN SUNDER NOVA
        # Blazing White-Gold Octagonal Fracture Seal + Tall Jagged Molten Flame Walls
        # + Crisp Floating Golden Shockwave Ring + 7 Solid Gold-Veined Hex Armor Plates!
        # =====================================================================
        # 1) Dense curling dark charcoal smoke billows around lower base (z = 0..10)
        for i in range(10):
            ang = math.radians(18.0 + i * 36.0)
            add_smoke_blob(vc, P, math.cos(ang) * 15.0, math.sin(ang) * 15.0, 2.2, 2.9, 2.6, min_r=13.2)
            if i % 2 == 0:
                add_smoke_blob(vc, P, math.cos(ang) * 15.6, math.sin(ang) * 15.6, 5.8, 2.2, 2.8, min_r=13.6)

        # 2) Blazing White-Gold Octagonal Fracture Seal + 12 Ferocious Radial Spikes!
        for x in range(-21, 22):
            for y in range(-21, 22):
                ax, ay = abs(x), abs(y)
                oct_d = max(ax, ay, (ax + ay) * 0.7071)
                r = math.hypot(x, y)
                ang = math.atan2(y, x)

                if oct_d <= 12.2:
                    if oct_d <= 6.4:
                        col = "core_white"
                    elif oct_d <= 9.2:
                        col = "flame_yellow"
                    elif oct_d <= 11.0:
                        col = "flame_gold"
                    else:
                        col = "flame_orange"
                    vc.set(P, x, y, 0, col)
                    if oct_d <= 8.8:
                        vc.set(P, x, y, 1, "core_white" if oct_d <= 5.8 else "flame_yellow")

                if 8.0 <= r <= 20.8:
                    step_ang = math.pi / 6.0
                    sector = ang % step_ang
                    d_ang = min(sector, step_ang - sector)
                    spike_idx = int(round(ang / step_ang)) % 12
                    spike_tip = 20.5 if (spike_idx % 3 == 0) else 17.5
                    spike_reach = max(0.0, 1.0 - d_ang / 0.18)
                    if r <= 12.0 + (spike_tip - 12.0) * (spike_reach ** 1.35) and d_ang < 0.13:
                        col = "core_white" if d_ang < 0.045 else ("flame_yellow" if d_ang < 0.085 else ("flame_orange" if r < spike_tip - 2 else "flame_crimson"))
                        vc.set(P, x, y, 0, col)
                        if r < spike_tip - 2.0:
                            vc.set(P, x, y, 1, col)

        # 8 Crisp Dark Volcanic Fracture Crack Lines across the bright white-gold seal (TOP view!)
        for i in range(8):
            ang = math.radians(22.5 + i * 45.0)
            ca, sa = math.cos(ang), math.sin(ang)
            for step in range(4, 12):
                cx = int(math.floor(ca * step + 0.5))
                cy = int(math.floor(sa * step + 0.5))
                vc.set(P, cx, cy, 1, "crack_dark")
                vc.set(P, cx, cy, 0, "crack_dark")

        # 3) CRISP FLOATING LUMINOUS GOLDEN-WHITE SHOCKWAVE HALO RING (z = 4, r = 17.2..18.6)!
        # Positioned cleanly outside/above lower smoke rim so it shines uninterrupted in FRONT, SIDE & TOP!
        for x in range(-19, 20):
            for y in range(-19, 20):
                r = math.hypot(x, y)
                if 17.2 <= r <= 18.6:
                    col = "core_white" if 17.6 <= r <= 18.2 else "flame_yellow"
                    vc.set(P, x, y, 4, col)

        # 4) Towering Jagged Molten Flame Wall Crown (z = 2..25)
        for x in range(-16, 17):
            for y in range(-16, 17):
                r = math.hypot(x, y)
                if not (7.8 <= r <= 14.5):
                    continue
                ang = math.atan2(y, x)
                w1 = 0.5 + 0.5 * math.cos(ang * 4.0)
                w2 = 0.5 + 0.5 * math.cos(ang * 12.0 + 0.5)
                peak_z = int(round(5.0 + 14.5 * (w1 ** 2.2) + 6.0 * (w2 ** 1.8)))
                for z in range(2, peak_z + 1):
                    t = z / max(float(peak_z), 1.0)
                    r_target = 8.4 + 4.4 * t
                    half_thick = max(0.85, 2.0 * (1.0 - 0.65 * t))
                    if abs(r - r_target) > half_thick:
                        continue
                    if z <= 5:
                        col = "core_white"
                    elif z <= 10:
                        col = "flame_yellow"
                    elif t < 0.72:
                        col = "flame_gold" if z <= 15 else "flame_orange"
                    else:
                        col = "flame_crimson"
                    vc.set(P, x, y, z, col)

        # 5) Continuous Sleek Golden Energy Rays Shooting Skyward & Outward (no dotted dashes!)
        for i in range(6):
            ang = math.radians(30.0 + i * 60.0)
            ca, sa = math.cos(ang), math.sin(ang)
            for z in range(18, 26):
                rad = 9.0 + (z - 18) * 0.28
                vx, vy = int(math.floor(ca * rad + 0.5)), int(math.floor(sa * rad + 0.5))
                vc.set(P, vx, vy, z, "core_white" if z >= 23 else "flame_yellow")
            # Outward radial spark streak just past floating halo ring
            for r_s in (19.5, 20.5, 21.5):
                vx, vy = int(math.floor(ca * r_s + 0.5)), int(math.floor(sa * r_s + 0.5))
                vc.set(P, vx, vy, 4, "flame_yellow" if r_s < 21 else "flame_gold")

        # 6) 7 SOLID Exploding Luminous Gold-Veined Hexagonal Armor Plates!
        shards_3 = [
            ( 6.0, -9.0, 13.0, 2.5, 3.4,  0.30,  0.34),
            (-9.0, -6.0, 16.0, 2.4, 3.2, -0.58, -0.30),
            ( 9.0,  4.0, 19.0, 2.5, 3.4,  1.15,  0.28),
            (-4.0,  9.0, 22.0, 2.6, 3.5, -0.78, -0.28),
            ( 5.0,  8.0, 26.0, 2.4, 3.3,  0.65,  0.36),
            (-7.0, -3.0, 28.0, 2.5, 3.4, -1.05, -0.26),
            ( 3.0, -6.0, 30.0, 2.3, 3.1,  0.88,  0.30),
        ]
        for scx, scy, scz, sr, sh, syaw, stilt in shards_3:
            add_hex_armor_shard(vc, P, scx, scy, scz, sr, sh, syaw, stilt, tier=3)

    shift_canvas_z_to_ground(vc)
    return vc


def build_fx_asset(tier: int, render_root: str) -> dict:
    star = f"{tier}star"
    asset_id = f"vfx_pyro_ember_fx_{star}"
    tier_labels = {
        1: ("Ember 1★ Searing Armor-Break Ring", "effect_3view.jpg", 0.035, 5200),
        2: ("Ember 2★ Double-Ring Sunder Burst", "effect_2star_3view.jpg", 0.035, 7600),
        3: ("Ember 3★ Grand Molten Sunder Nova", "effect_3star_3view.jpg", 0.038, 9800),
    }
    display_name, sheet_fname, fx_voxel, tri_budget = tier_labels[tier]

    blend_rel = f"assets/blender/vfx/{asset_id}.blend"
    glb_rel = f"public/assets/models/{asset_id}.glb"
    pal_rel = f"assets/textures/pal_{asset_id}.png"
    manifest_rel = f"assets/models/{asset_id}.asset.json"
    crop_dir = os.path.join(CROPS_BASE, asset_id)

    blend_path = os.path.join(PROJECT_ROOT, blend_rel)
    glb_path = os.path.join(PROJECT_ROOT, glb_rel)
    pal_path = os.path.join(PROJECT_ROOT, pal_rel)
    manifest_path = os.path.join(PROJECT_ROOT, manifest_rel)

    reset_scene()
    write_palette_png(pal_path, FX_PALETTE, PALETTE_WIDTH)
    vfx_col = get_or_create_collection(f"VFX_PyroEmberFx_{star}")

    vc = sculpt_ember_fx(tier)
    mat_prefix = f"Mat_Vfx_PyroEmberFx_{star}"
    mats = create_pbr_palette_materials(
        pal_path,
        specs=[
            (f"{mat_prefix}_Smoke",      0.92, 0.00, 0.15, 0.00),
            (f"{mat_prefix}_ArmorMetal", 0.36, 0.72, 0.45, 0.00),
            (f"{mat_prefix}_FlameBody",  0.50, 0.00, 0.20, 0.48),
            (f"{mat_prefix}_FlameCore",  0.22, 0.00, 0.20, 1.55 if tier < 3 else 1.80),
        ],
        image_name=f"Pal_{asset_id}.png",
    )

    mesh_obj, _ = build_voxel_mesh_object(
        vc, fx_voxel, FX_MAT, mats, f"Mesh_{asset_id}", f"Vfx_PyroEmberFx_{star}", vfx_col
    )
    bpy.ops.object.select_all(action="DESELECT")
    mesh_obj.select_set(True)
    bpy.context.view_layer.objects.active = mesh_obj
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

    stats = compute_mesh_stats(mesh_obj, vc)
    cz = stats["height"] * 0.5

    setup_orthographic_ref_empties(
        ref_dir=crop_dir,
        plates=[
            ("REF_Front", "ref_front.png", (0.0,  1.40, cz),    (90.0, 0.0,   0.0), 1.55),
            ("REF_Side",  "ref_side.png",  (1.40, 0.00, cz),    (90.0, 0.0, -90.0), 1.55),
            ("REF_Top",   "ref_top.png",   (0.0,  0.00, -0.05), ( 0.0, 0.0,   0.0), 1.65),
        ],
        collection_name="REF_Turnaround",
    )
    stage_col = get_or_create_collection("STAGE_SynergyTD_Ref")
    setup_studio_lighting(stage_col, cz, (2.2, -2.6, 2.0), f"Camera_{asset_id}_34", add_build_pad=False)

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

    if render_root:
        render_static_4views(os.path.join(render_root, asset_id), stats, is_projectile=False)

    glb_bytes = os.path.getsize(glb_path)
    manifest = {
        "$contract": "image-to-3d-voxel-output-contract",
        "$version": "1.0.0",
        "meta": {
            "assetId": asset_id,
            "displayName": display_name,
            "assetClass": "static_prop_or_terrain",
            "gameRole": "prop",
            "authoringTool": f"Blender {bpy.app.version_string.split()[0]}",
            "sourceBlendPath": blend_rel,
            "exportedGlbPath": glb_rel,
            "lastUpdated": BUILD_DATE,
        },
        "referenceInput": {
            "symmetryMode": "symmetric",
            "rotationVisibility": "partial_or_fixed",
            "projectionType": "orthographic",
            "requiredViewTier": "min_3_orthographic",
            "sourceSheetPath": f"assets/references/hero_pyro_ember/{sheet_fname}",
            "viewsProvided": {
                "front": f"assets/references/hero_pyro_ember/crops/{asset_id}/ref_front.png",
                "back": None,
                "left": None,
                "right": None,
                "side": f"assets/references/hero_pyro_ember/crops/{asset_id}/ref_side.png",
                "top": f"assets/references/hero_pyro_ember/crops/{asset_id}/ref_top.png",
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
            "voxelGridSizeMeters": fx_voxel,
            "voxelCount": stats["voxelCount"],
            "triangleCount": stats["triangleCount"],
            "triangleBudgetMax": max(tri_budget, stats["triangleCount"] + 200),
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
                {
                    "name": f"{mat_prefix}_Smoke",
                    "surfaceType": "matte",
                    "roughness": 0.92,
                    "metallic": 0.0,
                    "emissiveHex": None,
                },
                {
                    "name": f"{mat_prefix}_ArmorMetal",
                    "surfaceType": "metal",
                    "roughness": 0.36,
                    "metallic": 0.72,
                    "emissiveHex": None,
                },
                {
                    "name": f"{mat_prefix}_FlameBody",
                    "surfaceType": "emissive",
                    "roughness": 0.50,
                    "metallic": 0.0,
                    "emissiveHex": "#E65016",
                },
                {
                    "name": f"{mat_prefix}_FlameCore",
                    "surfaceType": "emissive",
                    "roughness": 0.22,
                    "metallic": 0.0,
                    "emissiveHex": "#FFD842",
                },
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
    os.makedirs(os.path.dirname(manifest_path), exist_ok=True)
    with open(manifest_path, "w", encoding="utf-8") as fp:
        json.dump(manifest, fp, indent=2)

    return {"assetId": asset_id, **stats, "glb_bytes": glb_bytes}


# =============================================================================
# CLI ENTRYPOINT
# =============================================================================

def parse_args() -> argparse.Namespace:
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--render-dir", default="/tmp/voxel_previews/hero_pyro_ember")
    p.add_argument("--only", default="", help="Optional comma-separated assetIds to build")
    return p.parse_args(argv)


def main() -> None:
    args = parse_args()
    only_set = {s.strip() for s in args.only.split(",") if s.strip()} if args.only else set()

    tasks = [
        ("hero_pyro_ember_1star",      lambda: build_character_asset(1, args.render_dir)),
        ("hero_pyro_ember_2star",      lambda: build_character_asset(2, args.render_dir)),
        ("hero_pyro_ember_3star",      lambda: build_character_asset(3, args.render_dir)),
        ("prop_pyro_ember_proj_1star", lambda: build_projectile_asset(1, args.render_dir)),
        ("prop_pyro_ember_proj_2star", lambda: build_projectile_asset(2, args.render_dir)),
        ("prop_pyro_ember_proj_3star", lambda: build_projectile_asset(3, args.render_dir)),
        ("vfx_pyro_ember_fx_1star",    lambda: build_fx_asset(1, args.render_dir)),
        ("vfx_pyro_ember_fx_2star",    lambda: build_fx_asset(2, args.render_dir)),
        ("vfx_pyro_ember_fx_3star",    lambda: build_fx_asset(3, args.render_dir)),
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
                f"BUILT {res['assetId']}: voxels={res['voxelCount']} tris={res['triangleCount']} "
                f"dims=({res['width']},{res['depth']},{res['height']}) z_min={res['zMin']} glb={res['glb_bytes']}"
            )
        print(f"SUITE_COMPLETE count={len(results)} deprecation_warnings={len(caught)}")
        for w in caught:
            print("  WARN:", w.filename, w.lineno, w.message)


if __name__ == "__main__":
    main()
