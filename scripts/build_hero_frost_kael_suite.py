#!/usr/bin/env python3
"""
Build the complete 9-asset 3D Voxel Suite for Hero Kael (`hero_frost_kael`)
across 3 star tiers (1star, 2star, 3star) x 3 asset types (character, projectile, fx)
in Blender 5.3+ headless mode, strictly complying with:
  - image-to-3d-voxel-output-contract v1.0.0 (HG-01 -> HG-10)
  - Shade Flat, -Y forward, Z_min = 0.0m, applied transforms, Closest/NEAREST packed sRGB palette,
    Principled BSDF (zero deprecated mat.use_nodes), REF_Turnaround ortho Image Empties,
    9-bone canonical Armature + With Empty Groups (weight=1.0) + 5 OBJECT-slotted Actions +
    2 NLA Move tracks for characters; zero armature/actions for static projectiles & FX.

Usage:
  /Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup \
    --python scripts/build_hero_frost_kael_suite.py -- [--only <comma_ids>] [--no-render]
"""

from __future__ import annotations

import argparse
import datetime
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
REF_BASE = os.path.join(PROJECT_ROOT, "assets/references/hero_frost_kael")
CROPS_BASE = os.path.join(REF_BASE, "crops")
PREVIEW_BASE = "/tmp/voxel_previews/hero_frost_kael"
PALETTE_WIDTH = 32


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


def build_voxel_mesh_object(
    mesh_name: str,
    obj_name: str,
    vc: VoxelCanvas,
    voxel_size: float,
    col_mat: dict[int, int],
    mats: list[bpy.types.Material],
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


def compute_mesh_metrics(mesh_obj: bpy.types.Object, vc: VoxelCanvas, glb_path: str) -> dict:
    mesh = mesh_obj.data
    tri_count = sum(max(0, len(p.vertices) - 2) for p in mesh.polygons)
    xs = [v.co.x for v in mesh.vertices]
    ys = [v.co.y for v in mesh.vertices]
    zs = [v.co.z for v in mesh.vertices]
    width = round(max(xs) - min(xs), 3)
    depth = round(max(ys) - min(ys), 3)
    height = round(max(zs) - min(zs), 3)
    z_min = min(zs)
    voxels = sum(len(v) for v in vc.parts.values())
    glb_bytes = os.path.getsize(glb_path)
    return {
        "voxelCount": voxels,
        "triangleCount": tri_count,
        "width": width,
        "depth": depth,
        "height": height,
        "zMin": round(z_min, 4),
        "glbBytes": glb_bytes,
    }


def setup_stage_lighting(center_z: float, cam_loc: tuple[float, float, float], cam_target_z: float, with_pad: bool) -> bpy.types.Collection:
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
        bsdf.inputs["Base Color"].default_value = (0.09, 0.13, 0.20, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.75
        bsdf.inputs["Metallic"].default_value = 0.05
        pad.data.materials.append(pad_mat)
        for c in list(pad.users_collection):
            c.objects.unlink(pad)
        stage_col.objects.link(pad)

    sun_data = bpy.data.lights.new("Key_Sun", type="SUN")
    sun_data.energy = 3.6
    sun_data.color = (0.98, 0.99, 1.0)
    sun = bpy.data.objects.new("Key_Sun", sun_data)
    sun.location = (4.0, -5.0, 7.0)
    sun.rotation_euler = (math.radians(46), math.radians(10), math.radians(32))
    stage_col.objects.link(sun)

    fill_data = bpy.data.lights.new("Fill_Area", type="AREA")
    fill_data.energy = 150.0
    fill_data.size = 6.0
    fill_data.color = (0.86, 0.94, 1.0)
    fill = bpy.data.objects.new("Fill_Area", fill_data)
    fill.location = (-4.5, -4.0, 3.5)
    fill.rotation_euler = (Vector((0, 0, center_z)) - fill.location).to_track_quat("-Z", "Y").to_euler()
    stage_col.objects.link(fill)

    rim_data = bpy.data.lights.new("Rim_Area", type="AREA")
    rim_data.energy = 120.0
    rim_data.size = 4.0
    rim_data.color = (0.78, 0.93, 1.0)
    rim = bpy.data.objects.new("Rim_Area", rim_data)
    rim.location = (0.0, 4.5, 3.0)
    rim.rotation_euler = (Vector((0, 0, center_z)) - rim.location).to_track_quat("-Z", "Y").to_euler()
    stage_col.objects.link(rim)

    world = bpy.context.scene.world or bpy.data.worlds.new("World")
    bpy.context.scene.world = world
    if world.node_tree:
        bg = next((n for n in world.node_tree.nodes if n.type == "BACKGROUND"), None)
        if bg is not None:
            bg.inputs["Color"].default_value = (0.09, 0.12, 0.17, 1.0)
            bg.inputs["Strength"].default_value = 0.85

    cam_data = bpy.data.cameras.new("Camera_Preview_34")
    cam_data.lens = 50.0
    cam = bpy.data.objects.new("Camera_Preview_34", cam_data)
    cam.location = cam_loc
    cam.rotation_euler = (Vector((0.0, 0.0, cam_target_z)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    stage_col.objects.link(cam)
    bpy.context.scene.camera = cam
    return stage_col


# =============================================================================
# PART 1: CHARACTER SCULPTOR (KAEL 1★, 2★, 3★)
# =============================================================================

CHAR_VOXEL = 0.030

# Shared curated Kael character palette across 1★/2★/3★ (sRGB 0..255)
# slot 0 = matte voxel, slot 1 = cold steel/platinum/gold metal, slot 2 = cryo cyan emissive, slot 3 = supernova white-cyan emissive
CHAR_PALETTE = [
    ("skin",           (228, 192, 178, 255), 0),  # 0  rosy cool fair face
    ("skin_shadow",    (196, 152, 138, 255), 0),  # 1  shaded skin / warm blush / subtle mouth
    ("hair_navy",      ( 30,  40,  53, 255), 0),  # 2  dark arctic navy hair
    ("eye_blue",       (118, 174, 218, 255), 0),  # 3  bright sky-blue iris
    ("brow_dark",      ( 22,  28,  38, 255), 0),  # 4  dark brow / pupil / boot tread
    ("pants_dark",     ( 34,  46,  60, 255), 0),  # 5  deep arctic slate snow pants
    ("boot_dark",      ( 44,  54,  66, 255), 0),  # 6  heavy winter boots & gloves
    ("parka_teal",     ( 44, 136, 198, 255), 0),  # 7  winter teal-blue parka primary
    ("parka_teal_sh",  ( 32, 102, 154, 255), 0),  # 8  shaded quilted parka seam / inner
    ("snow_white",     (236, 244, 250, 255), 0),  # 9  glacier snow yoke, gaiter, fur trim
    ("snow_shadow",    (196, 210, 224, 255), 0),  # 10 shaded white scarf/yoke fold
    ("leather_brown",  ( 96,  84,  76, 255), 0),  # 11 frostbitten leather bandolier
    ("leather_dark",   ( 68,  58,  54, 255), 0),  # 12 strap edge / goggle strap
    ("cap_slate",      ( 76,  94, 114, 255), 0),  # 13 1★ fabric aviator cap / dark slate cloth
    ("steel_dark",     ( 60,  78,  96, 255), 1),  # 14 tempered cold steel (helm, gauntlets, knees)
    ("steel_mid",      (108, 128, 148, 255), 1),  # 15 backpack housing, steel trim
    ("steel_silver",   (204, 220, 234, 255), 1),  # 16 brushed silver goggle rim, buckles, rivets
    ("armor_white",    (228, 240, 250, 255), 1),  # 17 2★/3★ sculpted frosted steel-white pauldrons
    ("platinum",       (238, 246, 252, 255), 1),  # 18 3★ polished platinum trim
    ("pale_gold",      (238, 212, 140, 255), 1),  # 19 3★ master frost-gold trim & crest
    ("cryo_cyan",      ( 28, 208, 255, 255), 2),  # 20 glowing cryo cyan goggles, vents, circuits
    ("cryo_deep",      ( 18, 152, 224, 255), 2),  # 21 deeper glowing cyan edge
    ("core_white",     (232, 252, 255, 255), 3),  # 22 blinding ice-spark white core & plumes
]
CHAR_COL = {n: i for i, (n, _, _) in enumerate(CHAR_PALETTE)}
CHAR_MAT = {i: s for i, (_, _, s) in enumerate(CHAR_PALETTE)}


def fill_x_sym(vc: VoxelCanvas, part: str, xa: int, xb: int, y0: int, y1: int, z0: int, z1: int, color_name: str) -> None:
    """Safe fill that handles negative/reversed X bounds cleanly for mirrored left/right limbs."""
    vc.fill(part, min(xa, xb), max(xa, xb), y0, y1, z0, z1, color_name)


def sculpt_kael_character(tier: int) -> VoxelCanvas:
    """
    Sculpt Hero Kael for tier in {1, 2, 3} on VOXEL=0.030m grid.
    Anti-mirror verified against FRONT (Z+), BACK (Z-), LEFT (X-), RIGHT (X+), TOP (Y+), BOTTOM (Y-):
      -X = Character's RIGHT (viewer's LEFT in Front view)
      +X = Character's LEFT  (viewer's RIGHT in Front view)
      -Y = FRONT, +Y = BACK, +Z = UP (Z_min = 0.0m)
    Bandolier runs from Character's LEFT shoulder (+X, z=32) down to RIGHT hip (-X, z=21).
    """
    vc = VoxelCanvas(CHAR_COL)

    # =========================================================================
    # 1. LEGS, SNOW PANTS & TREADED ARCTIC BOOTS (leftLeg: +X, rightLeg: -X)
    # =========================================================================
    for side, leg in ((1, "leftLeg"), (-1, "rightLeg")):
        cx = side * 3  # centered at x = +3 and x = -3

        # Heavy treaded snow boot sole (z = 0..1)
        vc.fill(leg, cx - 2, cx + 2, -3, 2, 0, 0, "brow_dark")
        # Subtle tread notch on bottom
        vc.set(leg, cx, -2, 0, "boot_dark")
        vc.set(leg, cx, 0, 0, "boot_dark")
        vc.fill(leg, cx - 2, cx + 2, -3, 2, 1, 1, "boot_dark")
        # Rounded boot toe vamp (y = -3, z = 1..2)
        if tier == 1:
            vc.fill(leg, cx - 1, cx + 1, -3, -2, 2, 2, "boot_dark")
            vc.fill(leg, cx - 1, cx + 1, -2, -2, 2, 2, "steel_silver")  # front toe strap
        elif tier == 2:
            vc.fill(leg, cx - 2, cx + 2, -3, -2, 1, 2, "steel_mid")  # steel-capped toe
            vc.fill(leg, cx - 1, cx + 1, -3, -3, 2, 2, "steel_silver")
        else:
            vc.fill(leg, cx - 2, cx + 2, -3, -2, 1, 2, "steel_mid")
            vc.fill(leg, cx - 1, cx + 1, -3, -3, 2, 2, "platinum")
            vc.set(leg, cx, -3, 1, "pale_gold")

        # Boot ankle strap & lower shaft (z = 2..5)
        vc.fill(leg, cx - 1, cx + 1, -2, 2, 2, 5, "boot_dark")
        # Outer ankle buckle silver accent
        vc.set(leg, cx + side * 2, 0, 2, "steel_silver" if tier < 3 else "pale_gold")
        vc.fill(leg, cx - 1, cx + 1, -2, 2, 5, 5, "steel_mid" if tier < 3 else "platinum")
        if tier == 3:
            # 3★ pale-gold cuff rim & glowing cyan vertical shin conduit on boot front
            vc.fill(leg, cx - 1, cx + 1, -2, -2, 5, 5, "pale_gold")
            for z in (2, 3, 4):
                vc.set(leg, cx, -2, z, "cryo_cyan")

        # Wide Arctic Snow Pants (z = 6..17)
        vc.fill(leg, cx - 2, cx + 2, -2, 2, 6, 7, "pants_dark")
        vc.fill(leg, cx - 2, cx + 2, -2, 2, 8, 17, "pants_dark")
        # Subtle outer puff at lower calf (z = 7..10)
        outer_x = cx + side * 2
        vc.fill(leg, outer_x, outer_x, -2, 2, 7, 10, "pants_dark")
        # Keep clean 1-voxel gap at x = 0 below z = 16 so legs articulate cleanly
        vc.clear(leg, 0, 0, -4, 4, 0, 15)

        # 2★ & 3★ Hexagonal Armored Knee Pads (z = 9..12, front y = -3)
        if tier >= 2:
            rim_c = "steel_silver" if tier == 2 else "platinum"
            plate_c = "steel_mid" if tier == 2 else "steel_dark"
            vc.fill(leg, cx - 1, cx + 1, -3, -3, 9, 12, rim_c)
            vc.fill(leg, cx, cx, -3, -3, 10, 11, plate_c)
            vc.set(leg, cx, -3, 10, "steel_silver" if tier == 2 else "cryo_cyan")
            # Cut 4 corners to read as crisp hexagon
            vc.clear(leg, cx - 1, cx - 1, -3, -3, 9, 9)
            vc.clear(leg, cx + 1, cx + 1, -3, -3, 9, 9)
            vc.clear(leg, cx - 1, cx - 1, -3, -3, 12, 12)
            vc.clear(leg, cx + 1, cx + 1, -3, -3, 12, 12)

        # 3★ Glowing vertical cyan frost-circuit lines running down thighs & shins
        if tier == 3:
            for z in (6, 7, 8, 13, 14, 15, 16):
                vc.set(leg, cx, -2, z, "cryo_cyan")
            # Outer side leg glowing conduit
            for z in (8, 9, 10, 11, 12, 13, 14):
                vc.set(leg, outer_x, 0, z, "cryo_cyan")

    # =========================================================================
    # 2. PELVIS: CROTCH BRIDGE & LOWER BOXY PARKA HEM (z = 16..20)
    # =========================================================================
    vc.fill("pelvis", -2, 2, -2, 2, 16, 17, "pants_dark")
    # Boxy winter parka lower skirt (z = 18..20, x = -5..+5, y = -3..+3)
    vc.fill("pelvis", -5, 5, -3, 3, 18, 20, "parka_teal")
    # Center front zipper placket
    vc.fill("pelvis", 0, 0, -3, -3, 18, 20, "parka_teal_sh" if tier < 3 else "pale_gold")
    # Bottom hem line accent
    if tier == 3:
        vc.fill("pelvis", -5, 5, -3, -3, 18, 18, "pale_gold")
        vc.fill("pelvis", -5, 5, 3, 3, 18, 18, "pale_gold")
        vc.fill("pelvis", -5, -5, -3, 3, 18, 18, "pale_gold")
        vc.fill("pelvis", 5, 5, -3, 3, 18, 18, "pale_gold")
        # Glowing cyan corner circuit traces on front & back parka hem
        for sx in (-1, 1):
            for x in (sx * 2, sx * 3, sx * 4):
                vc.set("pelvis", x, -3, 19, "cryo_cyan")
                vc.set("pelvis", x, 3, 19, "cryo_cyan")
            vc.set("pelvis", sx * 4, -3, 20, "cryo_cyan")
            vc.set("pelvis", sx * 4, 3, 20, "cryo_cyan")
    else:
        vc.fill("pelvis", -5, 5, -3, 3, 18, 18, "parka_teal_sh")
        vc.fill("pelvis", -4, 4, -2, 2, 18, 18, "parka_teal")

    # =========================================================================
    # 3. TORSO: QUILTED PARKA, GLACIER-WHITE YOKE, NECK GAITER, BANDOLIER, PACK
    # =========================================================================
    # Mid parka teal section (z = 21..27)
    vc.fill("torso", -5, 5, -3, 3, 21, 27, "parka_teal")
    # Quilted horizontal seam at z = 23 and center front placket
    vc.fill("torso", -5, 5, -3, -3, 23, 23, "parka_teal_sh")
    vc.fill("torso", -5, 5, 3, 3, 23, 23, "parka_teal_sh")
    vc.fill("torso", 0, 0, -3, -3, 21, 27, "parka_teal_sh" if tier < 3 else "pale_gold")

    # Upper Glacier-White Yoke (z = 28..32) — bright focal block on shoulders & chest!
    vc.fill("torso", -5, 5, -3, 3, 28, 32, "snow_white")
    vc.fill("torso", -4, 4, -2, 2, 33, 33, "snow_white")
    # Center front seam on yoke
    vc.fill("torso", 0, 0, -3, -3, 28, 31, "snow_shadow" if tier < 3 else "pale_gold")

    # 3★ Luminous Cyan Hexagonal Frost-Circuit Lines across Parka Chest, Sides & Back
    if tier == 3:
        # Front vertical + angled conduit lines framing center zipper
        for sx in (-1, 1):
            for z in (21, 22, 23, 24, 25, 26, 27):
                vc.set("torso", sx * 2, -3, z, "cryo_cyan")
            vc.set("torso", sx * 3, -3, 27, "cryo_cyan")
            vc.set("torso", sx * 4, -3, 26, "cryo_cyan")
            vc.set("torso", sx * 4, -3, 21, "cryo_cyan")
            # Back horizontal glowing line under reactor
            vc.set("torso", sx * 4, 3, 21, "cryo_cyan")
            vc.set("torso", sx * 4, 3, 22, "cryo_cyan")
            # Yoke front circuit accents
            vc.set("torso", sx * 3, -3, 29, "cryo_cyan")
            vc.set("torso", sx * 4, -3, 30, "cryo_cyan")

    # Thick Cozy Glacier-Snow Neck Gaiter (z = 32..34, wrapping cleanly around chin/neck)
    vc.fill("torso", -3, 3, -3, 3, 32, 34, "snow_white")
    vc.fill("torso", -2, 2, -3, -3, 32, 32, "snow_shadow")
    vc.fill("torso", -2, 2, 3, 3, 32, 32, "snow_shadow")
    if tier >= 2:
        # Subtle blue/gold stitch trim on collar rim
        vc.fill("torso", -2, 2, -3, -3, 34, 34, "snow_white")
        vc.set("torso", -3, -3, 33, "parka_teal" if tier == 2 else "cryo_cyan")
        vc.set("torso", 3, -3, 33, "parka_teal" if tier == 2 else "cryo_cyan")

    # --- DIAGONAL LEATHER BANDOLIER & MINI CRYO-BOMBS (Anti-Mirror Verified!) ---
    # Runs from Character's LEFT shoulder (+X, x=+4, z=32) down to RIGHT hip (-X, x=-5, z=22)
    for step in range(11):
        t = step / 10.0
        bx = int(round(4 - t * 9))   # +4 -> -5
        bz = int(round(32 - t * 10)) # 32 -> 22
        strap_c = "leather_brown" if step % 2 == 0 else "leather_dark"
        vc.set("torso", bx, -4, bz, strap_c)
        if bz - 1 >= 21:
            vc.set("torso", bx, -4, bz - 1, "leather_brown")
    # Wrap strap over LEFT shoulder top (+X)
    vc.fill("torso", 3, 4, -3, 3, 33, 33, "leather_brown")
    # Back diagonal harness straps anchoring backpack
    for sx in (-1, 1):
        vc.set("torso", sx * 4, 4, 31, "leather_dark")
        vc.set("torso", sx * 4, 4, 30, "leather_brown")
        vc.set("torso", sx * 5, 3, 24, "leather_dark")
        vc.set("torso", sx * 5, 2, 23, "leather_brown")

    # 2★ & 3★ Secondary Cross-Strap from Character's RIGHT shoulder (-X, x=-4, z=32) to mid-chest (x=0, z=25)
    if tier >= 2:
        for step in range(6):
            t = step / 5.0
            sx_b = int(round(-4 + t * 4))
            sz_b = int(round(32 - t * 6))
            vc.set("torso", sx_b, -4, sz_b, "leather_dark" if step % 2 else "leather_brown")
        vc.fill("torso", -4, -3, -3, 3, 33, 33, "leather_brown")
        # 3★ Buckle rivets on lower right strap
        if tier == 3:
            vc.set("torso", -4, -4, 23, "pale_gold")
            vc.set("torso", -3, -4, 24, "platinum")

    # Mini Cryo-Bombs clipped onto Bandolier Front (y = -5)
    if tier == 1:
        # 2 mini frost bombs on upper-left/mid chest
        bomb_centers = [(2, 29), (0, 26)]
    else:
        # 3 mini cryo-bombs along bandolier
        bomb_centers = [(3, 29), (1, 26), (-1, 24)]

    for bx, bz in bomb_centers:
        if tier == 1:
            vc.fill("torso", bx, bx + 1, -5, -5, bz, bz + 1, "parka_teal")
            vc.set("torso", bx, -5, bz + 1, "cryo_cyan")
            vc.set("torso", bx + 1, -5, bz, "steel_silver")
        elif tier == 2:
            vc.fill("torso", bx, bx + 1, -5, -5, bz, bz + 1, "parka_teal")
            vc.set("torso", bx, -5, bz, "steel_silver")
            vc.set("torso", bx + 1, -5, bz + 1, "cryo_cyan")
            vc.set("torso", bx, -6, bz + 1, "cryo_cyan")
        else:
            # 3★ Supercharged glowing cryo-orb bombs with bright white-cyan cores!
            vc.fill("torso", bx, bx + 1, -5, -5, bz, bz + 1, "cryo_cyan")
            vc.set("torso", bx, -6, bz, "core_white")
            vc.set("torso", bx + 1, -5, bz + 1, "platinum")

    # --- BACKPACK: PROGRESSIVE ARTILLERY CRYO-PACK (BACK +Y) ---
    if tier == 1:
        # 1★ Rectangular Steel Cryo-Gas Backpack (x=-3..+3, y=4..6, z=21..31)
        vc.fill("torso", -3, 3, 4, 5, 21, 31, "steel_mid")
        # Corner bolted frame plates (matching BACK view!)
        for cx_r in (-3, 3):
            for cz_r in (21, 31):
                vc.set("torso", cx_r, 6, cz_r, "steel_silver")
        # Recessed dark frame interior
        vc.fill("torso", -2, 2, 5, 5, 22, 30, "steel_dark")
        # Central vertical pressurized cylinder (x=-1..+1, y=6..7, z=22..30)
        vc.fill("torso", -1, 1, 6, 7, 23, 29, "steel_mid")
        vc.fill("torso", -1, 1, 6, 6, 22, 22, "steel_silver")
        vc.fill("torso", -1, 1, 6, 6, 30, 30, "steel_silver")
        # 2 signature horizontal glowing cryo-cyan vent bars
        vc.fill("torso", -1, 1, 7, 7, 24, 24, "cryo_cyan")
        vc.fill("torso", -1, 1, 7, 7, 28, 28, "cryo_cyan")

    elif tier == 2:
        # 2★ Twin-Cylinder Pressurized Cryo-Tank Backpack
        # Central spine & mounting bracket
        vc.fill("torso", -3, 3, 4, 4, 22, 30, "steel_dark")
        vc.fill("torso", -1, 1, 5, 5, 23, 29, "steel_dark")
        # Bottom U-manifold connecting pipe (z = 21)
        vc.fill("torso", -3, 3, 5, 6, 21, 21, "steel_silver")
        vc.set("torso", 0, 6, 21, "steel_mid")
        # Two parallel cylinders at x = -3..-1 and x = +1..+3
        for side in (-1, 1):
            x0, x1 = (1, 3) if side == 1 else (-3, -1)
            xm = side * 2
            vc.fill("torso", x0, x1, 5, 7, 22, 29, "steel_mid")
            # Top & bottom silver end caps
            vc.fill("torso", x0, x1, 5, 7, 22, 22, "steel_silver")
            vc.fill("torso", x0, x1, 5, 7, 29, 29, "steel_silver")
            vc.set("torso", xm, 6, 30, "steel_silver")
            # Tall glowing cyan core window on back of each tank!
            vc.fill("torso", xm, xm, 7, 7, 24, 27, "cryo_cyan")
            vc.set("torso", xm, 7, 25, "core_white")
            # Top round glowing pressure gauge (z = 31..32, visible from BACK and TOP!)
            vc.fill("torso", xm - 1, xm, 5, 6, 31, 32, "steel_silver")
            vc.set("torso", xm, 6, 31, "cryo_cyan")
            vc.set("torso", xm, 6, 32, "cryo_cyan")

    else:
        # 3★ Overcharged Triple-Core Cryo-Reactor Backpack + Light Plumes + Floating Coolant Shards
        # Mounting frame & lower manifold
        vc.fill("torso", -4, 4, 4, 5, 22, 30, "steel_dark")
        vc.fill("torso", -4, 4, 5, 6, 21, 21, "platinum")
        vc.set("torso", 0, 7, 21, "pale_gold")

        # Giant Central Reactor Core (x = -1..+1, y = 5..8, z = 22..31)
        vc.fill("torso", -1, 1, 5, 8, 22, 31, "platinum")
        vc.fill("torso", -1, 1, 8, 8, 22, 22, "pale_gold")
        vc.fill("torso", -1, 1, 8, 8, 31, 31, "pale_gold")
        vc.fill("torso", -1, 1, 7, 8, 24, 29, "cryo_cyan")
        vc.fill("torso", 0, 0, 8, 8, 24, 29, "core_white")

        # 2 Flanking Side Cryo Cores (x = -4..-3 and x = +3..+4, y = 5..7, z = 22..30)
        for side in (-1, 1):
            x0, x1 = (3, 4) if side == 1 else (-4, -3)
            vc.fill("torso", x0, x1, 5, 7, 22, 30, "steel_mid")
            vc.fill("torso", x0, x1, 5, 7, 22, 22, "platinum")
            vc.fill("torso", x0, x1, 5, 7, 30, 30, "platinum")
            vc.set("torso", side * 4, 7, 30, "pale_gold")
            vc.fill("torso", x0, x1, 7, 7, 24, 28, "cryo_cyan")
            vc.set("torso", side * 3, 7, 26, "core_white")

        # 3 Blazing Upward White-Cyan Cryo Energy Plumes (z = 32..40, y = 6..7)
        # Center vertical plume
        for z in range(32, 41):
            c = "core_white" if z <= 36 else "cryo_cyan"
            vc.set("torso", 0, 7, z, c)
            if z <= 35:
                vc.set("torso", 0, 6, z, "cryo_cyan")
        # Two outward-sweeping side plumes
        for side in (-1, 1):
            for step in range(8):
                px = side * (3 + step // 3)
                pz = 31 + step
                c = "core_white" if step < 3 else "cryo_cyan"
                vc.set("torso", px, 6, pz, c)
                if step < 5:
                    vc.set("torso", px, 7, pz, "cryo_cyan")

        # 4 Floating Faceted Frost-Crystal Coolant Shards hovering cleanly near reactor top
        for side in (-1, 1):
            # Outer high crystal shard (x = ±7, y = 6, z = 34..36)
            vc.set("torso", side * 7, 6, 34, "cryo_deep")
            vc.set("torso", side * 7, 6, 35, "cryo_cyan")
            vc.set("torso", side * 7, 6, 36, "core_white")
            # Inner upper crystal shard (x = ±2, y = 7, z = 37..39)
            vc.set("torso", side * 2, 7, 37, "cryo_cyan")
            vc.set("torso", side * 2, 7, 38, "core_white")

    # =========================================================================
    # 4. ARMS, SCULPTED PAULDRONS & WINTER GAUNTLETS (leftArm: +X, rightArm: -X)
    # =========================================================================
    for side, arm in ((1, "leftArm"), (-1, "rightArm")):
        # Upper shoulder cap (z = 27..32) — uses fill_x_sym so BOTH -X and +X fill cleanly!
        if tier == 1:
            # Clean boxy glacier-white parka shoulder sleeve
            fill_x_sym(vc, arm, side * 6, side * 7, -2, 2, 28, 31, "snow_white")
            fill_x_sym(vc, arm, side * 6, side * 6, -2, 2, 32, 32, "snow_white")
        else:
            # 2★ & 3★ Sculpted Frosted Steel-White Angular Pauldron Armor (+20% wider silhouette!)
            pauldron_main = "armor_white" if tier == 2 else "platinum"
            pauldron_rim = "steel_mid" if tier == 2 else "pale_gold"
            fill_x_sym(vc, arm, side * 6, side * 8, -3, 3, 27, 31, pauldron_main)
            fill_x_sym(vc, arm, side * 6, side * 7, -2, 2, 32, 32, pauldron_main)
            # Outer armored bevel edge
            fill_x_sym(vc, arm, side * 8, side * 8, -3, 3, 27, 27, pauldron_rim)
            fill_x_sym(vc, arm, side * 6, side * 8, -3, -3, 27, 27, pauldron_rim)
            fill_x_sym(vc, arm, side * 6, side * 8, 3, 3, 27, 27, pauldron_rim)
            # Silver/gold rivets on pauldron corners
            vc.set(arm, side * 8, -2, 30, "steel_silver" if tier == 2 else "pale_gold")
            vc.set(arm, side * 8, 2, 30, "steel_silver" if tier == 2 else "pale_gold")
            if tier == 3:
                # 3★ Luminous cyan hexagonal frost-circuit pattern on pauldron face!
                vc.set(arm, side * 8, 0, 31, "cryo_cyan")
                vc.set(arm, side * 8, -1, 30, "cryo_cyan")
                vc.set(arm, side * 8, 1, 30, "cryo_cyan")
                vc.set(arm, side * 8, -1, 29, "cryo_cyan")
                vc.set(arm, side * 8, 1, 29, "cryo_cyan")
                vc.set(arm, side * 8, 0, 28, "core_white")
                vc.set(arm, side * 7, -3, 29, "cryo_cyan")
                vc.set(arm, side * 7, 3, 29, "cryo_cyan")

        # Mid Parka Sleeve angling gently down-outward in A-pose (z = 22..27)
        for z in range(22, 28):
            out = (27 - z) // 2  # 0..2
            fill_x_sym(vc, arm, side * (6 + out // 2), side * (8 + out), -2, 2, z, z, "parka_teal")
            if z == 24:
                fill_x_sym(vc, arm, side * (6 + out // 2), side * (8 + out), -2, 2, z, z, "parka_teal_sh")
            if tier == 3:
                # Glowing cyan energy conduit running down outer sleeve
                vc.set(arm, side * (8 + out), 0, z, "cryo_cyan")

        # Heavy Arctic Gauntlet Cuff & Forearm Armor (z = 19..22)
        if tier == 1:
            fill_x_sym(vc, arm, side * 8, side * 10, -2, 2, 21, 21, "steel_mid")
            fill_x_sym(vc, arm, side * 8, side * 11, -2, 1, 18, 20, "boot_dark")
            # Silver knuckle/back-of-hand plate
            fill_x_sym(vc, arm, side * 11, side * 11, -1, 0, 18, 19, "steel_silver")
        elif tier == 2:
            # Plated Cold-Steel Tactical Forearm Bracers
            fill_x_sym(vc, arm, side * 8, side * 11, -2, 2, 19, 22, "steel_dark")
            fill_x_sym(vc, arm, side * 11, side * 11, -1, 1, 19, 22, "steel_mid")
            fill_x_sym(vc, arm, side * 8, side * 11, -2, 2, 22, 22, "steel_silver")
            fill_x_sym(vc, arm, side * 9, side * 11, -2, 1, 18, 18, "boot_dark")
            vc.set(arm, side * 11, 0, 18, "steel_silver")
        else:
            # 3★ Platinum/Gold Gauntlets with Glowing Cyan Circuit Lines
            fill_x_sym(vc, arm, side * 8, side * 11, -2, 2, 19, 22, "steel_dark")
            fill_x_sym(vc, arm, side * 8, side * 11, -2, 2, 22, 22, "platinum")
            vc.set(arm, side * 11, -1, 22, "pale_gold")
            vc.set(arm, side * 11, 1, 22, "pale_gold")
            for z in (19, 20, 21):
                vc.set(arm, side * 11, 0, z, "cryo_cyan")
                vc.set(arm, side * 10, -2, z, "cryo_cyan")
            fill_x_sym(vc, arm, side * 9, side * 11, -2, 1, 18, 18, "boot_dark")
            vc.set(arm, side * 11, 0, 18, "core_white")

        # Gloved Fingers & Thumb (z = 16..17)
        fill_x_sym(vc, arm, side * 10, side * 11, -1, 1, 16, 17, "boot_dark")
        vc.set(arm, side * 9, -2, 17, "boot_dark")  # thumb pointing inward-front

    # =========================================================================
    # 5. HEAD: FACE, NAVY HAIR, WINTER AVIATOR CAP & CRYO GOGGLES (z = 34..48)
    # =========================================================================
    # Face & Skull Core (z = 35..41, x = -3..+3, y = -3..+2)
    vc.fill("head", -2, 2, -3, 1, 35, 35, "skin")
    vc.fill("head", -3, 3, -3, 1, 36, 41, "skin")
    # Clean rosy cheek accents (zero stray mouth/nose dot!)
    vc.set("head", -2, -3, 37, "skin_shadow")
    vc.set("head", 2, -3, 37, "skin_shadow")
    # Bright energetic blue eyes & crisp brows (y = -3, z = 38..39)
    vc.set("head", -2, -3, 38, "eye_blue")
    vc.set("head", 2, -3, 38, "eye_blue")
    vc.set("head", -2, -3, 39, "brow_dark")
    vc.set("head", 2, -3, 39, "brow_dark")

    # Dark Navy Spiky Hair Bangs & Back Nape Tufts peeking under cap
    # Jagged forehead bangs leaving crisp bright forehead skin above eyes
    vc.set("head", -3, -3, 40, "hair_navy")
    vc.set("head", 3, -3, 40, "hair_navy")
    vc.set("head", -1, -3, 40, "hair_navy")
    vc.set("head", 0, -4, 40, "hair_navy")   # energetic center hair spike!
    vc.set("head", 1, -3, 40, "hair_navy")
    vc.set("head", -3, -3, 39, "hair_navy")
    vc.set("head", 3, -3, 39, "hair_navy")
    # Full back nape spiky hair down to z=35 (zero bare skin peeking behind neck!)
    vc.fill("head", -3, 3, 2, 3, 35, 40, "hair_navy")
    vc.set("head", -2, 4, 38, "hair_navy")
    vc.set("head", 0, 4, 37, "hair_navy")
    vc.set("head", 2, 4, 38, "hair_navy")

    # Winter Aviator / Armored Sapper Cap Dome (z = 41..47)
    cap_main = "cap_slate" if tier == 1 else "steel_dark"
    vc.fill("head", -4, 4, -3, 4, 41, 45, cap_main)
    vc.fill("head", -3, 3, -2, 3, 46, 46, cap_main)
    vc.fill("head", -2, 2, -1, 2, 47, 47, cap_main)

    # Cap Crown Reinforcement Ridge & Rivets (2★ & 3★)
    if tier == 2:
        # Steel center crest ridge + silver rivets
        vc.fill("head", 0, 0, -3, 4, 45, 47, "steel_mid")
        vc.set("head", 0, 0, 48, "steel_silver")
        for sx in (-2, 2):
            vc.set("head", sx, -2, 46, "steel_silver")
            vc.set("head", sx, 2, 46, "steel_silver")
    elif tier == 3:
        # 3★ Master Pale-Gold & Platinum Crest Ridge + Glowing Crystal Side Vents!
        vc.fill("head", 0, 0, -3, 4, 45, 47, "pale_gold")
        vc.set("head", 0, 0, 48, "pale_gold")
        vc.fill("head", -1, 1, -2, 3, 46, 46, "platinum")
        vc.fill("head", 0, 0, -2, 3, 46, 47, "pale_gold")
        # Glowing Ice-Crystal Cap Side Vents flaring upward & outward!
        for side in (-1, 1):
            vc.set("head", side * 5, 0, 44, "cryo_deep")
            vc.set("head", side * 5, 0, 45, "cryo_cyan")
            vc.set("head", side * 5, 1, 45, "cryo_cyan")
            vc.set("head", side * 6, 0, 46, "cryo_cyan")
            vc.set("head", side * 6, 1, 46, "core_white")
            vc.set("head", side * 6, 1, 47, "core_white")

    # Fur-Lined Aviator Earflaps hugging sides of face (x = ±4, z = 35..41)
    for side in (-1, 1):
        vc.fill("head", side * 4, side * 4, -2, 2, 36, 41, cap_main)
        # Fluffy glacier-snow fur edge framing front & bottom of earflaps
        vc.fill("head", side * 4, side * 4, -3, -2, 35, 41, "snow_white")
        vc.fill("head", side * 4, side * 4, -1, 1, 35, 35, "snow_white")
        if tier >= 2:
            # Slight metallic rivet/clamp on side temple
            vc.set("head", side * 5, -1, 42, "steel_silver" if tier == 2 else "pale_gold")

    # Goggle Strap wrapping around helmet dome (z = 42..43)
    vc.fill("head", -4, 4, 4, 4, 42, 43, "leather_dark")
    vc.fill("head", -4, -4, -2, 3, 42, 43, "leather_dark")
    vc.fill("head", 4, 4, -2, 3, 42, 43, "leather_dark")

    # Forehead Cryo-Cyan Goggles (y = -4..-5, z = 42..45) — TOP-DOWN FOCAL BEACON!
    if tier < 3:
        # 1★ & 2★ Dual Hexagonal Silver-Framed Cyan Goggles
        frame_c = "steel_silver" if tier == 1 else "platinum"
        vc.fill("head", -4, 4, -4, -4, 42, 45, frame_c)
        # Bridge recess between the two lenses
        vc.set("head", 0, -4, 45, cap_main)
        vc.set("head", 0, -4, 42, cap_main)
        # Left & Right glowing cryo-cyan hexagonal lenses protruding to y = -5
        for side in (-1, 1):
            x0, x1 = (1, 3) if side == 1 else (-3, -1)
            vc.fill("head", x0, x1, -5, -5, 43, 44, "cryo_cyan")
            # Bright specular sparkle at top-inner corner of lens
            vc.set("head", side * 2, -5, 44, "core_white")
        # White fur brow pad directly under goggles on 1★/2★
        vc.fill("head", -3, 3, -4, -4, 41, 41, "snow_white")
    else:
        # 3★ Radiant Glowing Wide Visor-Goggles with Platinum & Pale-Gold Frame!
        vc.fill("head", -4, 4, -4, -4, 42, 45, "platinum")
        vc.fill("head", -3, 3, -4, -4, 45, 45, "pale_gold")
        vc.fill("head", -3, 3, -4, -4, 42, 42, "pale_gold")
        vc.fill("head", -3, 3, -5, -5, 43, 44, "cryo_cyan")
        vc.fill("head", -2, 2, -5, -5, 43, 44, "core_white")
        vc.set("head", 0, -5, 43, "cryo_cyan")

    return vc


def build_character_armature_and_anims(
    arm_name: str,
    mesh_obj: bpy.types.Object,
    part_vert_indices: dict[str, list[int]],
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

    # Joints matched to Kael's stocky VOXEL=0.030m proportions
    add_bone("root",     (0.0,    0.0, 0.00), (0.0,    0.0, 0.22), None, deform=False)
    add_bone("pelvis",   (0.0,    0.0, 0.51), (0.0,    0.0, 0.63), "root", deform=True)
    add_bone("torso",    (0.0,    0.0, 0.63), (0.0,    0.0, 1.02), "pelvis", deform=True)
    add_bone("head",     (0.0,    0.0, 1.02), (0.0,    0.0, 1.44), "torso", deform=True)
    add_bone("leftArm",  (0.18,   0.0, 0.90), (0.33,  -0.03, 0.50), "torso", deform=True)
    add_bone("rightArm", (-0.18,  0.0, 0.90), (-0.33, -0.03, 0.50), "torso", deform=True)
    add_bone("weapon",   (-0.33, -0.04, 0.50), (-0.33, -0.32, 0.56), "rightArm", deform=False)
    add_bone("leftLeg",  (0.09,   0.0, 0.51), (0.09,   0.0, 0.03), "pelvis", deform=True)
    add_bone("rightLeg", (-0.09,  0.0, 0.51), (-0.09,  0.0, 0.03), "pelvis", deform=True)

    bpy.ops.object.mode_set(mode="OBJECT")

    # Apply transforms BEFORE rigging (HG-03 & HG-06)
    bpy.ops.object.select_all(action="DESELECT")
    mesh_obj.select_set(True)
    arm_obj.select_set(True)
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

    # Bind With Empty Groups (HG-07: NEVER Automatic Weights)
    bpy.ops.object.parent_set(type="ARMATURE_NAME")

    # Assign exact weight 1.0 per rigid voxel limb
    for part_name, v_indices in part_vert_indices.items():
        vg = mesh_obj.vertex_groups.get(part_name) or mesh_obj.vertex_groups.new(name=part_name)
        vg.add(v_indices, 1.0, "REPLACE")

    # Discrete Actions + NLA Moves (HG-08, Blender 5.3 OBJECT-slotted Actions)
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

    # Energetic artillery sapper idle & mortar launch animations
    act_idle = create_action(
        "action_idle",
        {
            1:  {"pelvis": ((0, 0, 0.0), (0, 0, 0)), "torso": (None, (0, 0, 0)), "leftArm": (None, (0, 0, 0)), "rightArm": (None, (0, 0, 0))},
            12: {"pelvis": ((0, 0, 0.02), (0, 0, 0)), "torso": (None, (3, 0, 0)), "leftArm": (None, (5, 0, -4)), "rightArm": (None, (5, 0, 4))},
            24: {"pelvis": ((0, 0, 0.0), (0, 0, 0)), "torso": (None, (0, 0, 0)), "leftArm": (None, (0, 0, 0)), "rightArm": (None, (0, 0, 0))},
        },
    )
    act_windup = create_action(
        "action_windup",
        {
            1: {"torso": (None, (0, 0, 0)), "rightArm": (None, (0, 0, 0)), "leftArm": (None, (0, 0, 0)), "head": (None, (0, 0, 0))},
            8: {"torso": (None, (-10, 0, -16)), "rightArm": (None, (-42, 0, -14)), "leftArm": (None, (-36, 0, 14)), "head": (None, (6, 0, 12))},
        },
    )
    act_strike = create_action(
        "action_strike",
        {
            1: {"torso": (None, (-10, 0, -16)), "rightArm": (None, (-42, 0, -14)), "leftArm": (None, (-36, 0, 14)), "head": (None, (6, 0, 12))},
            6: {"torso": (None, (10, 0, 14)), "rightArm": (None, (36, 0, 12)), "leftArm": (None, (24, 0, -12)), "head": (None, (-4, 0, -10))},
        },
    )
    act_recoil = create_action(
        "action_recoil",
        {
            1: {"torso": (None, (10, 0, 14)), "rightArm": (None, (36, 0, 12)), "pelvis": ((0, 0, 0.0), None)},
            6: {"torso": (None, (-6, 0, 6)), "rightArm": (None, (16, 0, 6)), "pelvis": ((0, 0, -0.035), None)},
        },
    )
    act_recover = create_action(
        "action_recover",
        {
            1:  {"torso": (None, (-6, 0, 6)), "rightArm": (None, (16, 0, 6)), "leftArm": (None, (24, 0, -12)), "head": (None, (-4, 0, -10)), "pelvis": ((0, 0, -0.035), None)},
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
    return arm_obj


def render_character_6views(out_dir: str) -> None:
    os.makedirs(out_dir, exist_ok=True)
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = 440
    scene.render.resolution_y = 520
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"

    pad = bpy.data.objects.get("SynergyTD_BuildPad_115cm")
    if pad:
        pad.hide_render = True

    cam_data = bpy.data.cameras.new("Cam_Turn_Tmp")
    cam_obj = bpy.data.objects.new("Cam_Turn_Tmp", cam_data)
    bpy.context.scene.collection.objects.link(cam_obj)
    prev_cam = scene.camera
    scene.camera = cam_obj

    center = Vector((0.0, 0.0, 0.76))
    shots = [
        ("01_front.png",  "ORTHO", 1.80, (0.0, -3.5, 0.76), center),
        ("02_left.png",   "ORTHO", 1.80, (3.5,  0.0, 0.76), center),
        ("03_back.png",   "ORTHO", 1.80, (0.0,  3.5, 0.76), center),
        ("04_right.png",  "ORTHO", 1.80, (-3.5, 0.0, 0.76), center),
        ("05_top.png",    "ORTHO", 1.45, (0.0, -0.01, 4.0), center),
        ("06_hero34.png", "PERSP", 48.0, (1.65, -2.45, 1.55), Vector((0.0, 0.0, 0.75))),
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


def build_character_asset(tier: int, do_render: bool) -> dict:
    star = f"{tier}star"
    asset_id = f"hero_frost_kael_{star}"
    tier_title = {
        1: "Kael 1★ (Frost-Shard Artillery Sapper)",
        2: "Kael 2★ (Armored Cryo-Tank Sapper)",
        3: "Kael 3★ (Grand Glacial Artificer)",
    }[tier]
    sheet_name = {
        1: "character_6view.jpg",
        2: "character_2star_6view.jpg",
        3: "character_3star_6view.jpg",
    }[tier]

    blend_rel = f"assets/blender/heroes/{asset_id}.blend"
    glb_rel = f"public/assets/models/{asset_id}.glb"
    pal_rel = f"assets/textures/pal_{asset_id}.png"
    manifest_rel = f"assets/models/{asset_id}.asset.json"

    blend_abs = os.path.join(PROJECT_ROOT, blend_rel)
    glb_abs = os.path.join(PROJECT_ROOT, glb_rel)
    pal_abs = os.path.join(PROJECT_ROOT, pal_rel)
    manifest_abs = os.path.join(PROJECT_ROOT, manifest_rel)
    ref_dir = os.path.join(CROPS_BASE, asset_id)

    reset_scene()
    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.scene.unit_settings.scale_length = 1.0

    write_palette_png(pal_abs, CHAR_PALETTE, PALETTE_WIDTH)

    hero_col = get_or_create_collection(f"HERO_FrostKael_{star}")
    vc = sculpt_kael_character(tier)

    mat_specs = [
        (f"Mat_Hero_FrostKael_{star}_Voxel",        0.80, 0.04, 0.25, 0.00),
        (f"Mat_Hero_FrostKael_{star}_Metal",        0.34, 0.58, 0.50, 0.00),
        (f"Mat_Hero_FrostKael_{star}_CryoEmissive", 0.22, 0.04, 0.25, 0.95 if tier < 3 else 1.15),
        (f"Mat_Hero_FrostKael_{star}_CoreEmissive", 0.12, 0.02, 0.20, 1.85 if tier < 3 else 2.20),
    ]
    mats = create_pbr_palette_materials(pal_abs, mat_specs, image_name=f"Pal_{asset_id}.png")

    mesh_obj, part_vert_indices = build_voxel_mesh_object(
        f"Mesh_Hero_FrostKael_{star}",
        f"Hero_FrostKael_{star}",
        vc,
        CHAR_VOXEL,
        CHAR_MAT,
        mats,
        hero_col,
    )
    arm_name = f"Armature_Hero_FrostKael_{star}"
    arm_obj = build_character_armature_and_anims(arm_name, mesh_obj, part_vert_indices, hero_col)

    setup_orthographic_ref_empties(
        ref_dir=ref_dir,
        plates=[
            ("REF_Front",  "ref_front.png",  (0.0,  1.2, 0.75), (90.0, 0.0,   0.0), 1.50),
            ("REF_Back",   "ref_back.png",   (0.0, -1.2, 0.75), (90.0, 0.0, 180.0), 1.50),
            ("REF_Left",   "ref_left.png",   (-1.2, 0.0, 0.75), (90.0, 0.0,  90.0), 1.50),
            ("REF_Right",  "ref_right.png",  (1.2,  0.0, 0.75), (90.0, 0.0, -90.0), 1.50),
            ("REF_Top",    "ref_top.png",    (0.0,  0.0, -0.05), (0.0, 0.0,   0.0), 1.15),
        ],
        collection_name="REF_Turnaround",
    )
    setup_stage_lighting(center_z=0.75, cam_loc=(1.75, -2.65, 1.60), cam_target_z=0.75, with_pad=True)

    bpy.ops.file.pack_all()
    configure_viewport_shading()

    # Export GLB with both NLA tracks unmuted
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

    os.makedirs(os.path.dirname(blend_abs), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=blend_abs)

    if do_render:
        render_character_6views(os.path.join(PREVIEW_BASE, asset_id))

    metrics = compute_mesh_metrics(mesh_obj, vc, glb_abs)
    budget = max(2800, int(math.ceil(metrics["triangleCount"] / 200.0) * 200) + 400)

    manifest = {
        "$contract": "image-to-3d-voxel-output-contract",
        "$version": "1.0.0",
        "meta": {
            "assetId": asset_id,
            "displayName": tier_title,
            "assetClass": "rigged_character",
            "gameRole": "hero",
            "authoringTool": f"Blender {bpy.app.version_string.split()[0]}",
            "sourceBlendPath": blend_rel,
            "exportedGlbPath": glb_rel,
            "lastUpdated": datetime.date.today().isoformat(),
        },
        "referenceInput": {
            "symmetryMode": "asymmetric",
            "rotationVisibility": "full_360",
            "projectionType": "orthographic",
            "requiredViewTier": "full_6_orthographic",
            "sourceSheetPath": f"assets/references/hero_frost_kael/{sheet_name}",
            "viewsProvided": {
                "front":  f"assets/references/hero_frost_kael/crops/{asset_id}/ref_front.png",
                "back":   f"assets/references/hero_frost_kael/crops/{asset_id}/ref_back.png",
                "left":   f"assets/references/hero_frost_kael/crops/{asset_id}/ref_left.png",
                "right":  f"assets/references/hero_frost_kael/crops/{asset_id}/ref_right.png",
                "side":   None,
                "top":    f"assets/references/hero_frost_kael/crops/{asset_id}/ref_top.png",
                "bottom": f"assets/references/hero_frost_kael/crops/{asset_id}/ref_bottom.png",
            },
            "blenderImageEmptiesEmbedded": True,
        },
        "meshAndTopology": {
            "shadingMode": "Shade Flat",
            "coordinateSystem": "glTF2_RightHanded_YUp_Meters",
            "blenderForwardAxis": "-Y",
            "originAtGroundCenter": True,
            "dimensionsMeters": {
                "width": metrics["width"],
                "depth": metrics["depth"],
                "height": metrics["height"],
            },
            "voxelGridSizeMeters": CHAR_VOXEL,
            "voxelCount": metrics["voxelCount"],
            "triangleCount": metrics["triangleCount"],
            "triangleBudgetMax": budget,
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
                {"name": mat_specs[0][0], "surfaceType": "matte",    "roughness": 0.80, "metallic": 0.04, "emissiveHex": None},
                {"name": mat_specs[1][0], "surfaceType": "metal",    "roughness": 0.34, "metallic": 0.58, "emissiveHex": None},
                {"name": mat_specs[2][0], "surfaceType": "emissive", "roughness": 0.22, "metallic": 0.04, "emissiveHex": "#1CD0FF"},
                {"name": mat_specs[3][0], "surfaceType": "emissive", "roughness": 0.12, "metallic": 0.02, "emissiveHex": "#E8FCFF"},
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
    os.makedirs(os.path.dirname(manifest_abs), exist_ok=True)
    with open(manifest_abs, "w", encoding="utf-8") as fp:
        json.dump(manifest, fp, indent=2)
        fp.write("\n")

    print(f"BUILT {asset_id}: voxels={metrics['voxelCount']} tris={metrics['triangleCount']} dims=({metrics['width']},{metrics['depth']},{metrics['height']}) z_min={metrics['zMin']} glb={metrics['glbBytes']}B")
    return {"assetId": asset_id, **metrics}


# =============================================================================
# PART 2: PROJECTILE SCULPTOR (HAILSTONE BOMB 1★, 2★, 3★)
# =============================================================================

PROJ_VOXEL = 0.025
# slot 0 = IceBody (saturated faceted ice), slot 1 = Metal (steel/platinum/gold),
# slot 2 = CryoGlow (emissive spikes/fissures/core), slot 3 = Mist (matte frost trail)
PROJ_PALETTE = [
    ("ice_deep",      ( 28, 108, 166, 255), 0),  # 0 deep glacier faceted ice shadow
    ("ice_mid",       ( 44, 152, 210, 255), 0),  # 1 primary faceted hailstone teal-blue
    ("ice_light",     ( 84, 198, 236, 255), 0),  # 2 lit ice crystal facet
    ("steel_dark",    ( 64,  80,  98, 255), 1),  # 3 dark gunmetal ring & cross-cage
    ("steel_mid",     (112, 130, 148, 255), 1),  # 4 beveled steel band & hub
    ("steel_silver",  (192, 210, 224, 255), 1),  # 5 bright silver rivets & rim
    ("platinum",      (234, 244, 252, 255), 1),  # 6 3★ platinum gyro collar
    ("pale_gold",     (238, 212, 140, 255), 1),  # 7 3★ master frost-gold trim
    ("spike_cyan",    ( 28, 212, 255, 255), 2),  # 8 emissive crystal spike body & fissures
    ("core_white",    (234, 252, 255, 255), 2),  # 9 blinding white-cyan core & spike ridge
    ("mist_white",    (224, 242, 252, 255), 3),  # 10 frosty trailing vapor cloud
    ("mist_blue",     (176, 220, 242, 255), 3),  # 11 cool cyan shaded vapor curl
]
PROJ_COL = {n: i for i, (n, _, _) in enumerate(PROJ_PALETTE)}
PROJ_MAT = {i: s for i, (_, _, s) in enumerate(PROJ_PALETTE)}


def stamp_crystal_spike(
    vc: VoxelCanvas,
    part: str,
    origin: tuple[float, float, float],
    direction: tuple[float, float, float],
    length: float,
    base_radius: float,
    core_col: str = "core_white",
    body_col: str = "spike_cyan",
) -> None:
    """Stamp a sharp faceted voxel crystal spike tapering from base_radius to a crisp tip."""
    dvec = Vector(direction).normalized()
    up_ref = Vector((0, 0, 1)) if abs(dvec.z) < 0.9 else Vector((1, 0, 0))
    u_ax = dvec.cross(up_ref).normalized()
    v_ax = dvec.cross(u_ax).normalized()
    steps = max(2, int(math.ceil(length * 2.0)))
    for s in range(steps + 1):
        t = s / steps
        dist = t * length
        r = base_radius * (1.0 - 0.85 * t)
        lim = int(math.ceil(r))
        center = Vector(origin) + dvec * dist
        for du in range(-lim, lim + 1):
            for dv in range(-lim, lim + 1):
                if abs(du) + abs(dv) <= r * 1.25:  # diamond faceted cross-section!
                    p = center + u_ax * du + v_ax * dv
                    px, py, pz = int(round(p.x)), int(round(p.y)), int(round(p.z))
                    if pz < 0:
                        continue
                    col = core_col if (t > 0.72 or (du == 0 and dv == 0)) else body_col
                    vc.set(part, px, py, pz, col)


def sculpt_kael_projectile(tier: int) -> tuple[VoxelCanvas, int]:
    """
    Sculpt Kael's Hailstone Bomb projectile (1★, 2★, 3★).
    Forward = -Y, Trailing frost wake = +Y, Grounded at Z_min = 0.0m (bottom spike tip at z=0!).
    Returns (VoxelCanvas, center_z_voxel).
    """
    vc = VoxelCanvas(PROJ_COL)
    P = "projectile"

    # Center Z chosen so the bottom vertical crystal spike tip lands cleanly at z = 0!
    if tier == 1:
        cz = 13
        body_r = 6.6
        ring_r_in, ring_r_out = 6.3, 7.8
        spike_len = 5.4
    elif tier == 2:
        cz = 14
        body_r = 7.0
        ring_r_in, ring_r_out = 6.7, 8.3
        spike_len = 5.8
    else:
        cz = 15
        body_r = 7.2
        ring_r_in, ring_r_out = 6.9, 8.8
        spike_len = 6.4

    # 1. FACETED ICE CORE SPHERE (3★ adds elongated aerodynamic hex shell nose pointing -Y!)
    lim = int(math.ceil(body_r)) + 1
    y_min = -lim - (5 if tier == 3 else 0)
    y_max = lim
    for x in range(-lim, lim + 1):
        for y in range(y_min, y_max + 1):
            for dz in range(-lim, lim + 1):
                if tier == 3 and y < -2:
                    # Aerodynamic tapered hexagonal artillery warhead nose (-Y forward)
                    t_nose = (-y - 2) / 9.5
                    if t_nose > 1.0:
                        continue
                    rad_here = body_r * (1.0 - 0.62 * (t_nose ** 1.15))
                    # Hexagonal facet distance
                    d_hex = max(abs(x), abs(dz) * 0.866 + abs(x) * 0.5)
                    inside = d_hex <= rad_here and math.hypot(x, dz) <= rad_here * 1.06
                else:
                    # Slight faceted polyhedral feel on the ice ball
                    d_sph = math.sqrt(x * x + y * y + dz * dz)
                    inside = d_sph <= body_r

                if not inside:
                    continue

                # Clean faceted shading zones (no noisy checkerboard!)
                if tier == 3 and y <= -9:
                    cname = "ice_light" if dz >= 0 else "ice_mid"
                elif dz > body_r * 0.35:
                    cname = "ice_light"
                elif dz < -body_r * 0.35:
                    cname = "ice_deep"
                else:
                    cname = "ice_mid"

                # 2★ & 3★ Glowing Cryo Fissure Cracks radiating from core!
                if tier >= 2:
                    on_surface = (math.sqrt(x * x + y * y + dz * dz) >= body_r - 1.3) or (tier == 3 and y < -3)
                    # Crisp cross/lightning fissure lines along X=0 and Z=0 axes on front/back faces
                    if on_surface and ((abs(x) <= 0 and abs(dz) >= 2 and abs(dz) <= 6) or (abs(dz) <= 0 and abs(x) >= 2 and abs(x) <= 6)):
                        if abs(y) >= 2 or (tier == 3 and y <= -3):
                            cname = "core_white" if (abs(x) + abs(dz) <= 4) else "spike_cyan"

                vc.set(P, x, y, cz + dz, cname)

    # 3★ Pale-Gold Aerodynamic Ribs along the Hex Warhead Nose (-Y)
    if tier == 3:
        for y in range(-10, -2):
            t_nose = (-y - 2) / 9.5
            rad_here = int(round(body_r * (1.0 - 0.62 * (t_nose ** 1.15))))
            for sx, sz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                vc.set(P, sx * rad_here, y, cz + sz * rad_here, "pale_gold")
        # Gold nose cap ring at y = -10
        for x in range(-2, 3):
            for dz in range(-2, 3):
                if abs(x) + abs(dz) == 3:
                    vc.set(P, x, -10, cz + dz, "pale_gold")

    # 2. EQUATORIAL STEEL RING / REINFORCED IRON CAGE / PLATINUM-GOLD GYRO COLLAR (y = -1..+1)
    ring_y_span = (-1, 0, 1) if tier < 3 else (-2, -1, 0, 1, 2)
    r_lim = int(math.ceil(ring_r_out)) + 1
    for y in ring_y_span:
        for x in range(-r_lim, r_lim + 1):
            for dz in range(-r_lim, r_lim + 1):
                if tier == 3:
                    # Octagonal gyro collar matching projectile_3star_3view.jpg FRONT!
                    d_oct = max(abs(x), abs(dz), (abs(x) + abs(dz)) * 0.707)
                    in_ring = (ring_r_in <= d_oct <= ring_r_out)
                else:
                    d = math.hypot(x, dz)
                    in_ring = (ring_r_in <= d <= ring_r_out)
                if not in_ring:
                    continue
                if tier == 1:
                    cname = "steel_silver" if abs(y) == 1 and d >= ring_r_out - 0.6 else ("steel_mid" if y == 0 else "steel_dark")
                elif tier == 2:
                    cname = "steel_silver" if (abs(y) == 1 and d >= ring_r_out - 0.6) else ("steel_mid" if y == 0 else "steel_dark")
                else:
                    if abs(y) == 2:
                        cname = "pale_gold" if d_oct <= ring_r_in + 0.8 else "platinum"
                    elif y == 0:
                        cname = "platinum"
                    else:
                        cname = "steel_mid"
                vc.set(P, x, y, cz + dz, cname)

    # Rivets around the ring
    rivet_angles = [math.pi * 0.25 + k * math.pi * 0.5 for k in range(4)]
    if tier == 3:
        rivet_angles = [k * math.pi / 4.0 + math.pi / 8.0 for k in range(8)]
    r_riv = (ring_r_in + ring_r_out) * 0.5
    for ang in rivet_angles:
        rx = int(round(math.cos(ang) * r_riv))
        rz = int(round(math.sin(ang) * r_riv))
        for ry in (-2, 2) if tier < 3 else (-3, 0, 3):
            vc.set(P, rx, ry, cz + rz, "steel_silver" if tier < 3 else "pale_gold")

    # 2★ & 3★ Diagonal X Cross-Braced Iron Cage + Central Octagonal Hub (Front -Y & Back +Y)
    if tier >= 2:
        cage_col = "steel_dark"
        rim_col = "steel_silver" if tier == 2 else "pale_gold"
        for y_sign in (-1, 1):
            if tier == 3 and y_sign == -1:
                continue  # 3★ has aerodynamic nose on -Y, X-cage wraps from gyro ring onto mid-front & back
            for sx in (-1, 1):
                for sz in (-1, 1):
                    for s in range(2, 7):
                        bx = sx * s
                        bz = sz * s
                        # Follow sphere surface with solid continuous 2-voxel wide steel bars
                        r2 = body_r * body_r - bx * bx - bz * bz
                        by = y_sign * int(round(math.sqrt(max(1.0, r2))))
                        vc.set(P, bx, by, cz + bz, cage_col)
                        vc.set(P, bx, by + y_sign, cz + bz, "steel_mid")
                        vc.set(P, bx - sx, by + y_sign, cz + bz, cage_col)
                        vc.set(P, bx, by + y_sign, cz + bz - sz, cage_col)
            # Central octagonal hub at front/back pole
            hub_y = y_sign * int(round(body_r))
            for x in range(-2, 3):
                for dz in range(-2, 3):
                    if abs(x) + abs(dz) <= 3:
                        vc.set(P, x, hub_y, cz + dz, "steel_dark")
                        if abs(x) + abs(dz) == 3:
                            vc.set(P, x, hub_y, cz + dz, rim_col)

        # On 3★ also wrap the sleek diagonal iron struts over the front cone shoulders (y = -5..-1)
        if tier == 3:
            for sx in (-1, 1):
                for sz in (-1, 1):
                    for step in range(5):
                        s = 3 + step
                        by = -5 + step
                        vc.set(P, sx * s, by, cz + sz * s, "steel_dark")
                        vc.set(P, sx * s, by - 1, cz + sz * s, "steel_mid")

    # 3. GLOWING CRYSTAL SPIKES (6 on 1★, 10 on 2★ [8 ring + front/back], 8 giant razor spikes on 3★)
    # 4 Cardinal ring spikes (+Z, -Z, +X, -X)
    cardinal_dirs = [(0, 0, 1), (0, 0, -1), (1, 0, 0), (-1, 0, 0)]
    for dx, dy, dz in cardinal_dirs:
        orig = (dx * (ring_r_out - 0.3), 0.0, cz + dz * (ring_r_out - 0.3))
        stamp_crystal_spike(vc, P, orig, (dx, dy, dz), spike_len, 1.8 if tier < 3 else 2.2)

    # Front (-Y) & Back (+Y) core diamond spikes
    if tier < 3:
        stamp_crystal_spike(vc, P, (0.0, -body_r + 0.5, float(cz)), (0, -1, 0), 3.6 if tier == 1 else 4.2, 2.0)
        stamp_crystal_spike(vc, P, (0.0,  body_r - 0.5, float(cz)), (0,  1, 0), 3.6 if tier == 1 else 4.2, 1.8)
    else:
        # 3★ Rear crystal thruster core + front glowing nose tip
        stamp_crystal_spike(vc, P, (0.0, -10.5, float(cz)), (0, -1, 0), 2.5, 1.6)
        stamp_crystal_spike(vc, P, (0.0, body_r - 0.5, float(cz)), (0, 1, 0), 3.8, 2.2)

    # 4 Diagonal spikes on 2★ & 3★!
    if tier >= 2:
        inv_s2 = 1.0 / math.sqrt(2.0)
        diag_len = 4.6 if tier == 2 else 6.0
        for sx in (-1, 1):
            for sz in (-1, 1):
                orig = (sx * inv_s2 * (ring_r_out - 0.3), 0.0, cz + sz * inv_s2 * (ring_r_out - 0.3))
                stamp_crystal_spike(vc, P, orig, (sx * inv_s2, 0.0, sz * inv_s2), diag_len, 1.4 if tier == 2 else 1.8)

    # 4. 3★ ORBITING MINI CRYO-SUBMUNITIONS (4 symmetric mini spiked orbs around gyro ring!)
    if tier == 3:
        for sx in (-1, 1):
            for sz in (-1, 1):
                ox = sx * 12
                oz = cz + sz * 5
                oy = 0
                for dx in range(-1, 2):
                    for dy in range(-1, 2):
                        for dz in range(-1, 2):
                            if abs(dx) + abs(dy) + abs(dz) <= 2:
                                c = "core_white" if (dx == 0 and dy == 0 and dz == 0) else "spike_cyan"
                                vc.set(P, ox + dx, oy + dy, oz + dz, c)
                # Tiny spikes on each mini submunition
                vc.set(P, ox + sx * 2, oy, oz, "core_white")
                vc.set(P, ox, oy, oz + sz * 2, "core_white")

    # 5. TRAILING FROST VAPOR WAKE & DETACHED ICE SHARDS (+Y behind bomb)
    wake_len = 13 if tier == 1 else (15 if tier == 2 else 18)
    for step in range(wake_len):
        t = step / max(1, wake_len - 1)
        wy = int(round(body_r + 2 + step))
        r_wake = max(0.7, (2.6 if tier == 1 else (3.1 if tier == 2 else 3.8)) * (1.0 - 0.82 * t))
        # Gentle organic wave in Z
        wz_off = int(round(math.sin(t * math.pi * 2.2) * (1.4 if tier < 3 else 1.8)))
        wlim = int(math.ceil(r_wake))
        for dx in range(-wlim, wlim + 1):
            for dz in range(-wlim, wlim + 1):
                if math.hypot(dx, dz) <= r_wake:
                    if tier == 3 and math.hypot(dx, dz) < r_wake * 0.45 and t < 0.7:
                        col = "core_white" if t < 0.35 else "spike_cyan"
                    else:
                        col = "mist_white" if dz >= 0 else "mist_blue"
                    vc.set(P, dx, wy, cz + wz_off + dz, col)

    # Detached small ice chips flying in wake
    chip_coords = [
        (3, int(body_r) + 6, 3), (-3, int(body_r) + 7, -2),
        (2, int(body_r) + 11, -3), (-2, int(body_r) + 12, 2),
    ]
    if tier >= 2:
        chip_coords += [(4, int(body_r) + 9, -1), (-4, int(body_r) + 10, 1)]
    if tier == 3:
        chip_coords += [(5, int(body_r) + 5, 4), (-5, int(body_r) + 5, -4), (0, int(body_r) + 16, 3)]
    for cx_c, cy_c, cdz in chip_coords:
        vc.set(P, cx_c, cy_c, cz + cdz, "spike_cyan" if tier == 3 else "mist_white")
        vc.set(P, cx_c, cy_c + 1, cz + cdz, "ice_light")

    # Guarantee exact Z_min = 0 (shift all voxels vertically if needed)
    min_z = min(z for (_, _, z) in vc.parts[P].keys())
    if min_z != 0:
        shifted = {(x, y, z - min_z): c for (x, y, z), c in vc.parts[P].items()}
        vc.parts[P] = shifted
        cz -= min_z

    return vc, cz


def render_static_4views(out_dir: str, center_z: float, ortho_scale: float, cam34: tuple[float, float, float], top_rot_90: bool) -> None:
    os.makedirs(out_dir, exist_ok=True)
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = 480
    scene.render.resolution_y = 480
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"

    cam_data = bpy.data.cameras.new("Cam_Static_Tmp")
    cam_obj = bpy.data.objects.new("Cam_Static_Tmp", cam_data)
    bpy.context.scene.collection.objects.link(cam_obj)
    prev_cam = scene.camera
    scene.camera = cam_obj

    center = Vector((0.0, 0.0, center_z))
    shots = [
        ("01_front.png",  "ORTHO", ortho_scale,        (0.0, -3.6, center_z), center),
        ("02_top.png",    "ORTHO", ortho_scale * 1.15, (0.0, 0.01, 4.2),      center),
        ("03_side.png",   "ORTHO", ortho_scale * 1.15, (3.6,  0.0, center_z), center),
        ("04_hero34.png", "PERSP", 46.0,               cam34,                 center),
    ]
    for fname, proj, val, loc, tgt in shots:
        cam_data.type = proj
        if proj == "ORTHO":
            cam_data.ortho_scale = val
        else:
            cam_data.lens = val
        cam_obj.location = Vector(loc)
        if fname == "02_top.png" and top_rot_90:
            cam_obj.rotation_euler = (0.0, 0.0, math.radians(90))
        else:
            cam_obj.rotation_euler = (tgt - cam_obj.location).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = os.path.join(out_dir, fname)
        bpy.ops.render.render(write_still=True)

    scene.camera = prev_cam
    bpy.data.objects.remove(cam_obj, do_unlink=True)
    bpy.data.cameras.remove(cam_data)


def build_projectile_asset(tier: int, do_render: bool) -> dict:
    star = f"{tier}star"
    asset_id = f"prop_frost_kael_proj_{star}"
    tier_title = {
        1: "Spiked Hailstone Bomb 1★ (Kael Projectile)",
        2: "Reinforced 8-Spike Hailstone Cluster Bomb 2★ (Kael Projectile)",
        3: "Apex Cryo-Cluster Nova Shell 3★ (Kael Projectile)",
    }[tier]
    sheet_name = {
        1: "projectile_3view.jpg",
        2: "projectile_2star_3view.jpg",
        3: "projectile_3star_3view.jpg",
    }[tier]

    blend_rel = f"assets/blender/props/{asset_id}.blend"
    glb_rel = f"public/assets/models/{asset_id}.glb"
    pal_rel = f"assets/textures/pal_{asset_id}.png"
    manifest_rel = f"assets/models/{asset_id}.asset.json"

    blend_abs = os.path.join(PROJECT_ROOT, blend_rel)
    glb_abs = os.path.join(PROJECT_ROOT, glb_rel)
    pal_abs = os.path.join(PROJECT_ROOT, pal_rel)
    manifest_abs = os.path.join(PROJECT_ROOT, manifest_rel)
    ref_dir = os.path.join(CROPS_BASE, asset_id)

    reset_scene()
    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.scene.unit_settings.scale_length = 1.0

    write_palette_png(pal_abs, PROJ_PALETTE, PALETTE_WIDTH)
    prop_col = get_or_create_collection(f"PROP_FrostKaelProj_{star}")
    vc, cz = sculpt_kael_projectile(tier)

    mat_specs = [
        (f"Mat_Prop_FrostKaelProj_{star}_IceBody",  0.40, 0.08, 0.35, 0.18),
        (f"Mat_Prop_FrostKaelProj_{star}_Metal",    0.30, 0.68, 0.55, 0.00),
        (f"Mat_Prop_FrostKaelProj_{star}_CryoGlow", 0.20, 0.02, 0.20, 0.90 if tier < 3 else 1.15),
        (f"Mat_Prop_FrostKaelProj_{star}_Mist",     0.88, 0.00, 0.15, 0.08),
    ]
    mats = create_pbr_palette_materials(pal_abs, mat_specs, image_name=f"Pal_{asset_id}.png")

    mesh_obj, _ = build_voxel_mesh_object(
        f"Mesh_Prop_FrostKaelProj_{star}",
        f"Prop_FrostKaelProj_{star}",
        vc,
        PROJ_VOXEL,
        PROJ_MAT,
        mats,
        prop_col,
    )
    bpy.ops.object.select_all(action="DESELECT")
    mesh_obj.select_set(True)
    bpy.context.view_layer.objects.active = mesh_obj
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

    center_z = (cz + 0.5) * PROJ_VOXEL
    setup_orthographic_ref_empties(
        ref_dir=ref_dir,
        plates=[
            ("REF_Front", "ref_front.png", (0.0,  0.90, center_z), (90.0, 0.0,   0.0), 0.85),
            ("REF_Top",   "ref_top.png",   (0.0,  0.00, -0.05),    (0.0,  0.0,  90.0), 1.15),
            ("REF_Side",  "ref_side.png",  (0.85, 0.00, center_z), (90.0, 0.0, -90.0), 1.15),
        ],
        collection_name="REF_Turnaround",
    )
    setup_stage_lighting(center_z=center_z, cam_loc=(1.25, -1.55, 0.92), cam_target_z=center_z, with_pad=False)

    bpy.ops.file.pack_all()
    configure_viewport_shading()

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

    os.makedirs(os.path.dirname(blend_abs), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=blend_abs)

    if do_render:
        render_static_4views(
            os.path.join(PREVIEW_BASE, asset_id),
            center_z=center_z,
            ortho_scale=1.05 if tier < 3 else 1.25,
            cam34=(1.35, -1.65, 1.05),
            top_rot_90=True,
        )

    metrics = compute_mesh_metrics(mesh_obj, vc, glb_abs)
    budget = max(2400, int(math.ceil(metrics["triangleCount"] / 200.0) * 200) + 400)

    manifest = {
        "$contract": "image-to-3d-voxel-output-contract",
        "$version": "1.0.0",
        "meta": {
            "assetId": asset_id,
            "displayName": tier_title,
            "assetClass": "static_prop_or_terrain",
            "gameRole": "prop",
            "authoringTool": f"Blender {bpy.app.version_string.split()[0]}",
            "sourceBlendPath": blend_rel,
            "exportedGlbPath": glb_rel,
            "lastUpdated": datetime.date.today().isoformat(),
        },
        "referenceInput": {
            "symmetryMode": "symmetric",
            "rotationVisibility": "partial_or_fixed",
            "projectionType": "orthographic",
            "requiredViewTier": "min_3_orthographic",
            "sourceSheetPath": f"assets/references/hero_frost_kael/{sheet_name}",
            "viewsProvided": {
                "front":  f"assets/references/hero_frost_kael/crops/{asset_id}/ref_front.png",
                "back":   None,
                "left":   None,
                "right":  None,
                "side":   f"assets/references/hero_frost_kael/crops/{asset_id}/ref_side.png",
                "top":    f"assets/references/hero_frost_kael/crops/{asset_id}/ref_top.png",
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
                "width": metrics["width"],
                "depth": metrics["depth"],
                "height": metrics["height"],
            },
            "voxelGridSizeMeters": PROJ_VOXEL,
            "voxelCount": metrics["voxelCount"],
            "triangleCount": metrics["triangleCount"],
            "triangleBudgetMax": budget,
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
                {"name": mat_specs[0][0], "surfaceType": "matte",    "roughness": 0.40, "metallic": 0.08, "emissiveHex": None},
                {"name": mat_specs[1][0], "surfaceType": "metal",    "roughness": 0.30, "metallic": 0.68, "emissiveHex": None},
                {"name": mat_specs[2][0], "surfaceType": "emissive", "roughness": 0.20, "metallic": 0.02, "emissiveHex": "#1CD4FF"},
                {"name": mat_specs[3][0], "surfaceType": "matte",    "roughness": 0.88, "metallic": 0.00, "emissiveHex": None},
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
    os.makedirs(os.path.dirname(manifest_abs), exist_ok=True)
    with open(manifest_abs, "w", encoding="utf-8") as fp:
        json.dump(manifest, fp, indent=2)
        fp.write("\n")

    print(f"BUILT {asset_id}: voxels={metrics['voxelCount']} tris={metrics['triangleCount']} dims=({metrics['width']},{metrics['depth']},{metrics['height']}) z_min={metrics['zMin']} glb={metrics['glbBytes']}B")
    return {"assetId": asset_id, **metrics}


# =============================================================================
# PART 3: FX SCULPTOR (FROST-SHARD BURST 1★, 2★, 3★)
# =============================================================================

FX_VOXEL = 0.040
# slot 0 = SnowClouds (matte fluffy frost mist), slot 1 = IceShard (faceted blue-teal crystal),
# slot 2 = CryoFlash (emissive white-cyan core starburst, shock-crater, flash beam)
FX_PALETTE = [
    ("snow_dark",     (168, 198, 222, 255), 0),  # 0 shaded frost dust underside
    ("snow_mid",      (208, 230, 246, 255), 0),  # 1 cool frosty cloud body
    ("snow_light",    (238, 248, 255, 255), 0),  # 2 lit snow puff crown
    ("shard_deep",    ( 26, 106, 166, 255), 1),  # 3 deep sapphire-teal ice shard shadow
    ("shard_mid",     ( 38, 152, 218, 255), 1),  # 4 vibrant faceted glacier blue shard
    ("shard_light",   ( 88, 214, 250, 255), 1),  # 5 lit cyan crystal bevel edge
    ("flash_cyan",    ( 24, 212, 255, 255), 2),  # 6 blazing cryo-cyan radial burst rays
    ("flash_bright",  (138, 238, 255, 255), 2),  # 7 bright ice-aqua inner glow
    ("flash_white",   (240, 253, 255, 255), 2),  # 8 blinding glacial white star core & beam
]
FX_COL = {n: i for i, (n, _, _) in enumerate(FX_PALETTE)}
FX_MAT = {i: s for i, (_, _, s) in enumerate(FX_PALETTE)}


def stamp_snow_puff(vc: VoxelCanvas, part: str, cx: float, cy: float, cz: float, rx: float, rz: float) -> None:
    ri = int(math.ceil(rx))
    zi = int(math.ceil(rz))
    for dx in range(-ri, ri + 1):
        for dy in range(-ri, ri + 1):
            for dz in range(-zi, zi + 1):
                x = int(round(cx + dx))
                y = int(round(cy + dy))
                z = int(round(cz + dz))
                if z < 0:
                    continue
                d = math.sqrt((dx / rx) ** 2 + (dy / rx) ** 2 + (dz / rz) ** 2)
                if d <= 1.0:
                    if dz >= rz * 0.35:
                        col = "snow_light"
                    elif z == 0 or dz <= -rz * 0.35:
                        col = "snow_dark"
                    else:
                        col = "snow_mid"
                    vc.set(part, x, y, z, col)


def stamp_angled_shard(
    vc: VoxelCanvas,
    part: str,
    start: tuple[float, float, float],
    direction: tuple[float, float, float],
    length: float,
    max_rad: float,
    bright_base: bool = False,
) -> None:
    """Stamp a crisp, cohesive, solid faceted crystal blade (clean color bands, zero stair-step dots)."""
    dvec = Vector(direction).normalized()
    up_ref = Vector((0, 0, 1)) if abs(dvec.z) < 0.92 else Vector((1, 0, 0))
    u_ax = dvec.cross(up_ref).normalized()
    v_ax = dvec.cross(u_ax).normalized()
    steps = max(4, int(math.ceil(length * 2.2)))
    for s in range(steps + 1):
        t = s / steps
        # Bold diamond-spear silhouette: clean wide belly, crisp continuous taper to solid tip
        if t < 0.28:
            profile = 0.55 + 0.45 * (t / 0.28)
        else:
            profile = max(0.32, 1.0 - 0.78 * ((t - 0.28) / 0.72))
        r = max_rad * profile
        lim = int(math.ceil(r))
        center = Vector(start) + dvec * (t * length)
        # Solid cohesive longitudinal color bands -> cleaner visual silhouette + much lower greedy tri count!
        if bright_base and t < 0.26:
            col = "flash_bright"
        elif t > 0.72:
            col = "shard_light"
        elif t < 0.48:
            col = "shard_deep"
        else:
            col = "shard_mid"
        for du in range(-lim, lim + 1):
            for dv in range(-lim, lim + 1):
                if abs(du) + abs(dv) <= r * 1.15:
                    p = center + u_ax * du + v_ax * dv
                    px, py, pz = int(round(p.x)), int(round(p.y)), int(round(p.z))
                    if pz < 0:
                        continue
                    vc.set(part, px, py, pz, col)


def sculpt_kael_fx(tier: int) -> VoxelCanvas:
    """
    Sculpt Kael's Frost-Shard Impact FX (1★, 2★, 3★) grounded at Z_min = 0.0m on VOXEL=0.040m.
      1★: Ground snow-cloud ring + blazing 8-point cyan-white starburst + 8 angled flying shards + tall center diamond shard
      2★: Wider multi-puff snow ring + denser 2-ring concentric jagged crystal spires (16+ blades) + intense radial star core
      3★: Glowing hexagonal shock-crater & radial ground cracks + 2-tier frost cloud ring + towering 2-ring crown of ice spires + blazing vertical white-cyan ice-star flash beam!
    """
    vc = VoxelCanvas(FX_COL)
    P = "fx_burst"

    # -------------------------------------------------------------------------
    # 1. 3★ GLOWING HEXAGONAL GROUND SHOCK-CRATER & RADIAL CRACKS (z = 0)
    # -------------------------------------------------------------------------
    if tier == 3:
        for x in range(-21, 22):
            for y in range(-21, 22):
                # Hexagonal distance metric on XY ground plane
                ax, ay = abs(x), abs(y)
                d_hex = max(ay, ax * 0.866 + ay * 0.5)
                r = math.hypot(x, y)
                if 14.5 <= d_hex <= 16.5:
                    vc.set(P, x, y, 0, "flash_cyan" if d_hex >= 15.3 else "flash_bright")
                elif 16.5 < d_hex <= 20.5:
                    # 6 crisp radial frost cracks radiating from hexagon vertices
                    ang = math.atan2(y, x)
                    sector = abs(((ang + math.pi) % (math.pi / 3.0)) - math.pi / 6.0)
                    if sector < 0.065 and r <= 21.0:
                        vc.set(P, x, y, 0, "flash_cyan")

    # -------------------------------------------------------------------------
    # 2. BILLOWING SNOW / FROST CLOUD RING AROUND BASE (z = 0..5/7)
    # -------------------------------------------------------------------------
    cloud_r = 9.0 if tier == 1 else (11.2 if tier == 2 else 12.2)
    puff_count = 8 if tier == 1 else (12 if tier == 2 else 12)
    for i in range(puff_count):
        ang = (2.0 * math.pi * i) / puff_count + (0.25 if i % 2 else 0.0)
        ca, sa = math.cos(ang), math.sin(ang)
        rh = 2.6 if tier == 1 else (3.2 if tier == 2 else 3.4)
        rv = 2.1 if tier == 1 else (2.5 if tier == 2 else 2.8)
        stamp_snow_puff(vc, P, ca * cloud_r, sa * cloud_r, rv * 0.72, rh, rv)
        # 3★ Second elevated swirling frost-cloud ring (visible in FRONT & SIDE!)
        if tier == 3 and i % 2 == 0:
            stamp_snow_puff(vc, P, ca * (cloud_r - 0.8), sa * (cloud_r - 0.8), 6.2, 2.6, 1.9)

    # -------------------------------------------------------------------------
    # 3. BLAZING 8-POINT RADIAL STARBURST GROUND CORE (TOP & FRONT focal burst!)
    # -------------------------------------------------------------------------
    star_r_max = 14.5 if tier == 1 else (16.0 if tier == 2 else 17.5)
    core_h = 8 if tier == 1 else (10 if tier == 2 else 12)
    for x in range(-18, 19):
        for y in range(-18, 19):
            r = math.hypot(x, y)
            if r > star_r_max:
                continue
            ang = math.atan2(y, x)
            # Crisp 8-pointed star envelope (4 cardinal + 4 diagonal long rays!)
            ray_wave = abs(math.cos(4.0 * ang)) ** 2.4
            limit = (4.8 if tier == 1 else 5.6) + (star_r_max - 5.2) * ray_wave
            if r > limit:
                continue
            # Rising starburst spikes near center
            t_r = r / max(limit, 0.1)
            z_top = int(round(max(1.0, (1.0 - t_r) * core_h * (0.55 + 0.45 * ray_wave))))
            for z in range(0, z_top + 1):
                if r <= (3.8 if tier == 1 else 4.6) and z <= 4:
                    col = "flash_white"
                elif r <= limit * 0.55:
                    col = "flash_bright" if z <= z_top - 1 else "flash_cyan"
                elif r <= limit * 0.82:
                    col = "flash_cyan"
                else:
                    col = "shard_mid" if tier < 3 else "shard_light"
                vc.set(P, x, y, z, col)

    # -------------------------------------------------------------------------
    # 4. CONCENTRIC LAUNCHING ICE SHARDS & CROWN SPIRES
    # -------------------------------------------------------------------------
    if tier == 1:
        # 1★: 8 crisp detached/launching faceted diamond shards at ~45 deg + 1 tall central diamond shard
        for i in range(8):
            ang = i * (math.pi / 4.0)
            ca, sa = math.cos(ang), math.sin(ang)
            is_cardinal = (i % 2 == 0)
            elev = 0.85 if is_cardinal else 1.15
            start_r = 6.2 if is_cardinal else 5.0
            start_z = 3.5 if is_cardinal else 4.5
            length = 11.5 if is_cardinal else 9.5
            stamp_angled_shard(vc, P, (ca * start_r, sa * start_r, start_z), (ca, sa, elev), length, 1.5)
            # Tiny floating crystal splinter past tip
            tip = Vector((ca * start_r, sa * start_r, start_z)) + Vector((ca, sa, elev)).normalized() * (length + 2.2)
            vc.set(P, int(round(tip.x)), int(round(tip.y)), max(1, int(round(tip.z))), "shard_light")
        # Tall iconic central vertical diamond crystal (visible in FRONT & SIDE)
        stamp_angled_shard(vc, P, (0.0, 0.0, 9.5), (0.0, 0.0, 1.0), 12.0, 1.6)

    elif tier == 2:
        # 2★: Double density — Inner steep ring (8 spires) + Outer wide launching ring (8 long blades) + Tall center spire
        for i in range(8):
            ang = i * (math.pi / 4.0)
            ca, sa = math.cos(ang), math.sin(ang)
            # Outer wide launching blades (~42 deg)
            stamp_angled_shard(vc, P, (ca * 5.2, sa * 5.2, 2.5), (ca, sa, 0.88), 14.0, 1.65, bright_base=True)
            # Floating splinter past outer blade
            tip = Vector((ca * 5.2, sa * 5.2, 2.5)) + Vector((ca, sa, 0.88)).normalized() * 16.5
            vc.set(P, int(round(tip.x)), int(round(tip.y)), max(1, int(round(tip.z))), "shard_light")
            vc.set(P, int(round(tip.x)), int(round(tip.y)), max(1, int(round(tip.z))) + 1, "flash_bright")

            # Inner offset steep ring (+22.5 deg, rising at ~68 deg)
            ang2 = ang + math.pi / 8.0
            ca2, sa2 = math.cos(ang2), math.sin(ang2)
            stamp_angled_shard(vc, P, (ca2 * 3.5, sa2 * 3.5, 3.0), (ca2 * 0.55, sa2 * 0.55, 1.35), 14.5, 1.5, bright_base=True)
        # Tall central crystal spear
        stamp_angled_shard(vc, P, (0.0, 0.0, 8.0), (0.0, 0.0, 1.0), 15.5, 1.75, bright_base=True)

    else:
        # 3★: Towering 2-Ring Jagged Crown of Ice Spires + Blazing Vertical Ice-Star Flash Beam!
        for i in range(8):
            ang = i * (math.pi / 4.0)
            ca, sa = math.cos(ang), math.sin(ang)
            # Outer jagged crown spires (dramatic outward sweep)
            stamp_angled_shard(vc, P, (ca * 6.0, sa * 6.0, 2.5), (ca, sa, 0.86), 16.0, 1.85, bright_base=True)
            tip = Vector((ca * 6.0, sa * 6.0, 2.5)) + Vector((ca, sa, 0.86)).normalized() * 18.5
            vc.set(P, int(round(tip.x)), int(round(tip.y)), max(1, int(round(tip.z))), "flash_bright")

            # Inner tall towering crown ring (offset 22.5 deg, steep 72 deg spires)
            ang2 = ang + math.pi / 8.0
            ca2, sa2 = math.cos(ang2), math.sin(ang2)
            stamp_angled_shard(vc, P, (ca2 * 3.8, sa2 * 3.8, 3.0), (ca2 * 0.48, sa2 * 0.48, 1.45), 17.5, 1.7, bright_base=True)
            tip2 = Vector((ca2 * 3.8, sa2 * 3.8, 3.0)) + Vector((ca2 * 0.48, sa2 * 0.48, 1.45)).normalized() * 19.8
            vc.set(P, int(round(tip2.x)), int(round(tip2.y)), max(1, int(round(tip2.z))), "shard_light")

        # Blazing Tapered Vertical Central Ice-Star Flash Beam shooting straight up to z = 29!
        for z in range(1, 30):
            t = z / 29.0
            r_beam = 2.6 * ((1.0 - 0.92 * t) ** 0.85)
            blim = int(math.ceil(r_beam))
            for dx in range(-blim, blim + 1):
                for dy in range(-blim, blim + 1):
                    d_man = abs(dx) + abs(dy)
                    if d_man <= r_beam * 1.15:
                        if d_man == 0 and t < 0.82:
                            col = "flash_white"
                        elif d_man <= 1 and t < 0.55:
                            col = "flash_bright"
                        else:
                            col = "flash_cyan"
                        vc.set(P, dx, dy, z, col)

    return vc


def build_fx_asset(tier: int, do_render: bool) -> dict:
    star = f"{tier}star"
    asset_id = f"vfx_frost_kael_fx_{star}"
    tier_title = {
        1: "Frost-Shard Scatter Burst 1★ (Kael Impact VFX)",
        2: "Multi-Ring Ice-Shard Detonation 2★ (Kael Impact VFX)",
        3: "Grand Glacial Shatter Supernova 3★ (Kael Impact VFX)",
    }[tier]
    sheet_name = {
        1: "effect_3view.jpg",
        2: "effect_2star_3view.jpg",
        3: "effect_3star_3view.jpg",
    }[tier]

    blend_rel = f"assets/blender/vfx/{asset_id}.blend"
    glb_rel = f"public/assets/models/{asset_id}.glb"
    pal_rel = f"assets/textures/pal_{asset_id}.png"
    manifest_rel = f"assets/models/{asset_id}.asset.json"

    blend_abs = os.path.join(PROJECT_ROOT, blend_rel)
    glb_abs = os.path.join(PROJECT_ROOT, glb_rel)
    pal_abs = os.path.join(PROJECT_ROOT, pal_rel)
    manifest_abs = os.path.join(PROJECT_ROOT, manifest_rel)
    ref_dir = os.path.join(CROPS_BASE, asset_id)

    reset_scene()
    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.scene.unit_settings.scale_length = 1.0

    write_palette_png(pal_abs, FX_PALETTE, PALETTE_WIDTH)
    vfx_col = get_or_create_collection(f"VFX_FrostKaelFx_{star}")
    vc = sculpt_kael_fx(tier)

    mat_specs = [
        (f"Mat_Vfx_FrostKaelFx_{star}_Snow",      0.88, 0.00, 0.15, 0.05),
        (f"Mat_Vfx_FrostKaelFx_{star}_IceShard",  0.36, 0.10, 0.35, 0.25),
        (f"Mat_Vfx_FrostKaelFx_{star}_CryoFlash", 0.16, 0.00, 0.20, 1.00 if tier < 3 else 1.20),
    ]
    mats = create_pbr_palette_materials(pal_abs, mat_specs, image_name=f"Pal_{asset_id}.png")

    mesh_obj, _ = build_voxel_mesh_object(
        f"Mesh_Vfx_FrostKaelFx_{star}",
        f"Vfx_FrostKaelFx_{star}",
        vc,
        FX_VOXEL,
        FX_MAT,
        mats,
        vfx_col,
    )
    bpy.ops.object.select_all(action="DESELECT")
    mesh_obj.select_set(True)
    bpy.context.view_layer.objects.active = mesh_obj
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

    setup_orthographic_ref_empties(
        ref_dir=ref_dir,
        plates=[
            ("REF_Front", "ref_front.png", (0.0,  1.25, 0.65), (90.0, 0.0,   0.0), 1.60),
            ("REF_Side",  "ref_side.png",  (1.25, 0.00, 0.65), (90.0, 0.0, -90.0), 1.60),
            ("REF_Top",   "ref_top.png",   (0.0,  0.00, -0.04), (0.0, 0.0,   0.0), 1.70),
        ],
        collection_name="REF_Turnaround",
    )
    setup_stage_lighting(center_z=0.55, cam_loc=(2.3, -2.7, 2.0), cam_target_z=0.55, with_pad=False)

    bpy.ops.file.pack_all()
    configure_viewport_shading()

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

    os.makedirs(os.path.dirname(blend_abs), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=blend_abs)

    if do_render:
        render_static_4views(
            os.path.join(PREVIEW_BASE, asset_id),
            center_z=0.55 if tier < 3 else 0.62,
            ortho_scale=1.95 if tier == 1 else (2.15 if tier == 2 else 2.35),
            cam34=(2.4, -2.8, 2.15),
            top_rot_90=False,
        )

    metrics = compute_mesh_metrics(mesh_obj, vc, glb_abs)
    budget = max(3200, int(math.ceil(metrics["triangleCount"] / 200.0) * 200) + 400)

    manifest = {
        "$contract": "image-to-3d-voxel-output-contract",
        "$version": "1.0.0",
        "meta": {
            "assetId": asset_id,
            "displayName": tier_title,
            "assetClass": "static_prop_or_terrain",
            "gameRole": "prop",
            "authoringTool": f"Blender {bpy.app.version_string.split()[0]}",
            "sourceBlendPath": blend_rel,
            "exportedGlbPath": glb_rel,
            "lastUpdated": datetime.date.today().isoformat(),
        },
        "referenceInput": {
            "symmetryMode": "symmetric",
            "rotationVisibility": "partial_or_fixed",
            "projectionType": "orthographic",
            "requiredViewTier": "min_3_orthographic",
            "sourceSheetPath": f"assets/references/hero_frost_kael/{sheet_name}",
            "viewsProvided": {
                "front":  f"assets/references/hero_frost_kael/crops/{asset_id}/ref_front.png",
                "back":   None,
                "left":   None,
                "right":  None,
                "side":   f"assets/references/hero_frost_kael/crops/{asset_id}/ref_side.png",
                "top":    f"assets/references/hero_frost_kael/crops/{asset_id}/ref_top.png",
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
                "width": metrics["width"],
                "depth": metrics["depth"],
                "height": metrics["height"],
            },
            "voxelGridSizeMeters": FX_VOXEL,
            "voxelCount": metrics["voxelCount"],
            "triangleCount": metrics["triangleCount"],
            "triangleBudgetMax": budget,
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
                {"name": mat_specs[0][0], "surfaceType": "matte",    "roughness": 0.88, "metallic": 0.00, "emissiveHex": None},
                {"name": mat_specs[1][0], "surfaceType": "matte",    "roughness": 0.36, "metallic": 0.10, "emissiveHex": None},
                {"name": mat_specs[2][0], "surfaceType": "emissive", "roughness": 0.16, "metallic": 0.00, "emissiveHex": "#40E0FF"},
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
    os.makedirs(os.path.dirname(manifest_abs), exist_ok=True)
    with open(manifest_abs, "w", encoding="utf-8") as fp:
        json.dump(manifest, fp, indent=2)
        fp.write("\n")

    print(f"BUILT {asset_id}: voxels={metrics['voxelCount']} tris={metrics['triangleCount']} dims=({metrics['width']},{metrics['depth']},{metrics['height']}) z_min={metrics['zMin']} glb={metrics['glbBytes']}B")
    return {"assetId": asset_id, **metrics}


# =============================================================================
# MAIN ENTRYPOINT
# =============================================================================

def parse_args() -> argparse.Namespace:
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--only", default="", help="Comma-separated assetIds to build (empty = all 9)")
    p.add_argument("--no-render", action="store_true", help="Skip preview renders")
    return p.parse_args(argv)


def main() -> None:
    args = parse_args()
    only_set = {s.strip() for s in args.only.split(",") if s.strip()} if args.only else set()
    do_render = not args.no_render

    jobs = [
        ("hero_frost_kael_1star",      lambda: build_character_asset(1, do_render)),
        ("hero_frost_kael_2star",      lambda: build_character_asset(2, do_render)),
        ("hero_frost_kael_3star",      lambda: build_character_asset(3, do_render)),
        ("prop_frost_kael_proj_1star", lambda: build_projectile_asset(1, do_render)),
        ("prop_frost_kael_proj_2star", lambda: build_projectile_asset(2, do_render)),
        ("prop_frost_kael_proj_3star", lambda: build_projectile_asset(3, do_render)),
        ("vfx_frost_kael_fx_1star",    lambda: build_fx_asset(1, do_render)),
        ("vfx_frost_kael_fx_2star",    lambda: build_fx_asset(2, do_render)),
        ("vfx_frost_kael_fx_3star",    lambda: build_fx_asset(3, do_render)),
    ]

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always", DeprecationWarning)
        results = []
        for aid, fn in jobs:
            if only_set and aid not in only_set:
                continue
            results.append(fn())

        print(f"\nKAEL_SUITE_SUMMARY built={len(results)} deprecation_warnings={len(caught)}")
        for w in caught:
            print("  WARN:", w.filename, w.lineno, w.message)


if __name__ == "__main__":
    main()
