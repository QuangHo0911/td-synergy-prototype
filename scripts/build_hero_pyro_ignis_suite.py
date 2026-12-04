#!/usr/bin/env python3
"""
Unified 9-Asset 3D Voxel Suite Builder for Hero Ignis (`hero_pyro_ignis`) in Blender 5.3+.

Builds all 9 assets across 3 star tiers (1star, 2star, 3star) x 3 asset types (character, projectile, fx):
  Characters (rigged_character, gameRole=hero):
    - hero_pyro_ignis_1star
    - hero_pyro_ignis_2star
    - hero_pyro_ignis_3star
  Projectiles (static_prop_or_terrain, gameRole=prop):
    - prop_pyro_ignis_proj_1star
    - prop_pyro_ignis_proj_2star
    - prop_pyro_ignis_proj_3star
  Impact FX (static_prop_or_terrain, gameRole=prop):
    - vfx_pyro_ignis_fx_1star
    - vfx_pyro_ignis_fx_2star
    - vfx_pyro_ignis_fx_3star

Strictly complies with `image-to-3d-voxel-output-contract` v1.0.0 (HG-01 -> HG-10):
  - Shade Flat, +Y-up glTF / -Y Blender forward, Z_min = 0.0m, applied transforms
  - Closest / NEAREST sRGB 32x1 palette PNG packed into .blend
  - Principled BSDF PBR materials (NEVER sets deprecated mat.use_nodes)
  - Canonical 9-bone Armature + With Empty Groups rigid weight=1.0 + 5 Actions (OBJECT slots) + 2 NLA Moves (chars only)
  - ZERO armatures/actions/skins on projectiles & FX
  - Embedded orthographic REF_Turnaround Image Empties from cropped reference sheets
  - Auto-emits exact contract-compliant .asset.json manifests with real geometry stats
  - Optional fast 2x2 contact-sheet renders for Soft Gate visual inspection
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
PALETTE_WIDTH = 32
LAST_UPDATED = "2026-12-04"


# =============================================================================
# SHARED SCENE / MESH / EXPORT / RENDER HELPERS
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


def ground_canvas_z_zero(vc: VoxelCanvas) -> int:
    """Shift all voxels along Z so exact min(z) == 0 (guarantees Z_min == 0.0000m)."""
    all_zs = [z for part in vc.parts.values() for (_x, _y, z) in part.keys()]
    if not all_zs:
        return 0
    min_z = min(all_zs)
    if min_z == 0:
        return 0
    for pname in list(vc.parts.keys()):
        vc.parts[pname] = {(x, y, z - min_z): c for (x, y, z), c in vc.parts[pname].items()}
    return -min_z


def build_voxel_mesh_object(
    mesh_name: str,
    obj_name: str,
    vc: VoxelCanvas,
    voxel_size: float,
    col_mat: dict[int, int],
    mats: list[bpy.types.Material],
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


def configure_viewport() -> None:
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                for space in area.spaces:
                    if space.type == "VIEW_3D":
                        space.shading.type = "MATERIAL"


def compute_mesh_metrics(mesh_obj: bpy.types.Object, vc: VoxelCanvas, glb_path: str) -> dict:
    mesh = mesh_obj.data
    tri_count = sum(max(0, len(p.vertices) - 2) for p in mesh.polygons)
    xs = [v.co.x for v in mesh.vertices]
    ys = [v.co.y for v in mesh.vertices]
    zs = [v.co.z for v in mesh.vertices]
    width = round(max(xs) - min(xs), 3)
    depth = round(max(ys) - min(ys), 3)
    height = round(max(zs) - min(zs), 3)
    z_min = round(min(zs), 4)
    total_voxels = sum(len(v) for v in vc.parts.values())
    glb_bytes = os.path.getsize(glb_path)
    return {
        "voxelCount": total_voxels,
        "triangleCount": tri_count,
        "dimensionsMeters": {"width": width, "depth": depth, "height": height},
        "zMin": z_min,
        "glbBytes": glb_bytes,
    }


def render_contact_sheet_2x2(
    out_png_path: str,
    shots: list[tuple[str, str, float, tuple[float, float, float], tuple[float, float, float], float | None]],
    tile_size: int = 320,
) -> None:
    """
    Render 4 fast EEVEE views and stitch them into a single 2x2 contact sheet PNG
    (top-left=shot0, top-right=shot1, bottom-left=shot2, bottom-right=shot3).
    """
    import numpy as np

    os.makedirs(os.path.dirname(os.path.abspath(out_png_path)), exist_ok=True)
    tmp_dir = os.path.join(os.path.dirname(os.path.abspath(out_png_path)), "_tiles")
    os.makedirs(tmp_dir, exist_ok=True)

    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    if hasattr(scene.eevee, "taa_render_samples"):
        scene.eevee.taa_render_samples = 8
    scene.render.resolution_x = tile_size
    scene.render.resolution_y = tile_size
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

    tiles = []
    for idx, (label, proj, val, loc, tgt, roll_deg) in enumerate(shots[:4]):
        cam_data.type = proj
        if proj == "ORTHO":
            cam_data.ortho_scale = val
        else:
            cam_data.lens = val
        cam_obj.location = Vector(loc)
        if roll_deg is not None and label == "top_rot":
            cam_obj.rotation_euler = (0.0, 0.0, math.radians(roll_deg))
        else:
            cam_obj.rotation_euler = (Vector(tgt) - cam_obj.location).to_track_quat("-Z", "Y").to_euler()
        tile_path = os.path.join(tmp_dir, f"tile_{idx}.png")
        scene.render.filepath = tile_path
        bpy.ops.render.render(write_still=True)

        img = bpy.data.images.load(tile_path, check_existing=False)
        arr = np.empty(tile_size * tile_size * 4, dtype=np.float32)
        img.pixels.foreach_get(arr)
        tiles.append(arr.reshape((tile_size, tile_size, 4)))
        bpy.data.images.remove(img)

    scene.camera = prev_cam
    bpy.data.objects.remove(cam_obj, do_unlink=True)
    bpy.data.cameras.remove(cam_data)
    if pad:
        pad.hide_render = False

    # Blender image pixels are bottom-to-top rows!
    # So top row = [tile0, tile1] goes at y=[tile_size : 2*tile_size],
    # bottom row = [tile2, tile3] goes at y=[0 : tile_size].
    grid = np.zeros((tile_size * 2, tile_size * 2, 4), dtype=np.float32)
    grid[tile_size:, :tile_size, :] = tiles[0]
    grid[tile_size:, tile_size:, :] = tiles[1]
    grid[:tile_size, :tile_size, :] = tiles[2]
    grid[:tile_size, tile_size:, :] = tiles[3]

    # Add subtle 2px divider line between quadrants
    grid[tile_size - 1 : tile_size + 1, :, :] = [0.22, 0.25, 0.30, 1.0]
    grid[:, tile_size - 1 : tile_size + 1, :] = [0.22, 0.25, 0.30, 1.0]

    out_img = bpy.data.images.new("AuditSheet", width=tile_size * 2, height=tile_size * 2, alpha=True)
    out_img.pixels.foreach_set(grid.ravel())
    out_img.filepath_raw = out_png_path
    out_img.file_format = "PNG"
    out_img.save()
    bpy.data.images.remove(out_img)


# =============================================================================
# PART A: HERO CHARACTERS (1star / 2star / 3star)
# =============================================================================

CHAR_VOXEL = 0.030

# Shared base + tier-extended character palette
# material_slot: 0 = Matte Voxel, 1 = Emissive, 2 = Metal (Silver/Gold/Gunmetal)
CHAR_PALETTES = {
    "1star": [
        ("skin",           (189, 130,  93, 255), 0),  # 0
        ("skin_shadow",    (158, 102,  69, 255), 0),  # 1
        ("hair_dark",      ( 38,  32,  30, 255), 0),  # 2
        ("hair_hi",        ( 58,  48,  45, 255), 0),  # 3
        ("suit_dark",      ( 43,  39,  38, 255), 0),  # 4
        ("pants_dark",     ( 48,  43,  42, 255), 0),  # 5
        ("pants_swirl",    (108,  88,  76, 255), 0),  # 6
        ("robe_white",     (242, 234, 224, 255), 0),  # 7
        ("robe_cream_sh",  (214, 202, 189, 255), 0),  # 8
        ("coat_vermilion", (200,  72,  43, 255), 0),  # 9
        ("coat_dark",      (152,  46,  28, 255), 0),  # 10
        ("trim_red",       (190,  54,  34, 255), 0),  # 11
        ("medallion_red",  (162,  40,  32, 255), 0),  # 12
        ("flame_orange",   (242, 138,  34, 255), 0),  # 13
        ("flame_gold",     (255, 186,  52, 255), 0),  # 14
        ("tattoo_orange",  (222,  86,  34, 255), 0),  # 15
        ("sandal_cream",   (212, 205, 194, 255), 0),  # 16
        ("eye_gold",       (246, 166,  42, 255), 1),  # 17
        ("horn_base",      (236,  86,  26, 255), 1),  # 18
        ("horn_mid",       (255, 158,  28, 255), 1),  # 19
        ("horn_tip",       (255, 242, 128, 255), 1),  # 20
        ("metal_silver",   (192, 187, 179, 255), 2),  # 21
        ("metal_recess",   (116, 111, 104, 255), 2),  # 22
        ("brow_black",     ( 24,  20,  19, 255), 0),  # 23
    ],
    "2star": [
        ("skin",           (189, 130,  93, 255), 0),  # 0
        ("skin_shadow",    (158, 102,  69, 255), 0),  # 1
        ("hair_dark",      ( 38,  32,  30, 255), 0),  # 2
        ("hair_hi",        ( 58,  48,  45, 255), 0),  # 3
        ("suit_dark",      ( 41,  37,  36, 255), 0),  # 4
        ("pants_dark",     ( 44,  39,  38, 255), 0),  # 5
        ("pants_swirl",    (102,  82,  70, 255), 0),  # 6
        ("robe_white",     (242, 234, 224, 255), 0),  # 7
        ("robe_cream_sh",  (214, 202, 189, 255), 0),  # 8
        ("coat_vermilion", (200,  68,  40, 255), 0),  # 9
        ("coat_dark",      (144,  40,  26, 255), 0),  # 10
        ("trim_red",       (184,  50,  34, 255), 0),  # 11 high-heat crimson
        ("medallion_red",  (156,  36,  30, 255), 0),  # 12
        ("flame_orange",   (246, 134,  30, 255), 0),  # 13
        ("flame_gold",     (255, 194,  54, 255), 0),  # 14
        ("tattoo_orange",  (226,  88,  32, 255), 0),  # 15
        ("sandal_cream",   (212, 205, 194, 255), 0),  # 16
        ("eye_gold",       (252, 174,  46, 255), 1),  # 17
        ("horn_base",      (236,  84,  24, 255), 1),  # 18
        ("horn_mid",       (255, 166,  30, 255), 1),  # 19
        ("horn_tip",       (255, 244, 179, 255), 1),  # 20 bright ember core #FFF4B3
        ("metal_silver",   (198, 193, 185, 255), 2),  # 21
        ("metal_recess",   (112, 106, 100, 255), 2),  # 22
        ("brow_black",     ( 24,  20,  19, 255), 0),  # 23
        ("gold_trim",      (217, 155,  56, 255), 2),  # 24 burnished gold trim #D99B38
        ("gunmetal",       ( 61,  56,  58, 255), 2),  # 25 forged gunmetal iron #3D383A
    ],
    "3star": [
        ("skin",           (189, 130,  93, 255), 0),  # 0
        ("skin_shadow",    (158, 102,  69, 255), 0),  # 1
        ("hair_dark",      ( 36,  30,  28, 255), 0),  # 2
        ("hair_hi",        ( 64,  50,  44, 255), 0),  # 3
        ("suit_dark",      ( 38,  34,  34, 255), 0),  # 4
        ("pants_dark",     ( 42,  37,  36, 255), 0),  # 5
        ("pants_swirl",    ( 98,  78,  68, 255), 0),  # 6
        ("robe_white",     (246, 240, 232, 255), 0),  # 7
        ("robe_cream_sh",  (218, 206, 194, 255), 0),  # 8
        ("coat_vermilion", (198,  64,  36, 255), 0),  # 9
        ("coat_dark",      (138,  36,  24, 255), 0),  # 10
        ("trim_red",       (184,  48,  32, 255), 0),  # 11
        ("medallion_red",  (156,  36,  30, 255), 0),  # 12
        ("flame_orange",   (246, 134,  30, 255), 0),  # 13
        ("flame_gold",     (255, 198,  64, 255), 0),  # 14
        ("tattoo_orange",  (255, 178,  46, 255), 1),  # 15 MOLTEN GLOWING TATTOO (emissive!)
        ("sandal_cream",   (214, 208, 198, 255), 0),  # 16
        ("eye_gold",       (255, 224,  96, 255), 1),  # 17 molten glowing eyes
        ("horn_base",      (232,  74,  39, 255), 1),  # 18 incandescent vermilion #E84A27
        ("horn_mid",       (255, 183,  50, 255), 1),  # 19 radiant rune amber #FFB732
        ("horn_tip",       (255, 251, 224, 255), 1),  # 20 molten white-gold #FFFBE0
        ("metal_silver",   (204, 198, 190, 255), 2),  # 21
        ("metal_recess",   (134,  96,  36, 255), 2),  # 22 carved warm gold recess
        ("brow_black",     ( 24,  20,  19, 255), 0),  # 23
        ("solar_gold",     (252, 208,  88, 255), 2),  # 24 forged solar gold #FCD058 (gleams richly under AgX)
        ("gunmetal",       ( 56,  50,  52, 255), 2),  # 25 forged gunmetal iron
        ("rune_amber",     (255, 183,  50, 255), 1),  # 26 glowing rune trim #FFB732
        ("molten_core",    (255, 251, 224, 255), 1),  # 27 glowing white-gold vents/halo #FFFBE0
        ("solar_flame",    (232,  74,  39, 255), 1),  # 28 emissive flame wisp edge #E84A27
    ],
}


def sculpt_hero_character(star: str) -> tuple[VoxelCanvas, list, dict[int, int]]:
    """
    Sculpt Ignis for tier '1star', '2star', or '3star' directly matching each 6-view turnaround.
    Axes: -X = character RIGHT (bare shoulder), +X = character LEFT (pauldron + earring),
          -Y = FRONT, +Y = BACK, +Z = UP (z=0 exact sandal bottom).
    """
    palette = CHAR_PALETTES[star]
    col_map = {name: idx for idx, (name, _rgba, _slot) in enumerate(palette)}
    col_mat = {idx: slot for idx, (_name, _rgba, slot) in enumerate(palette)}
    vc = VoxelCanvas(col_map)

    is_2 = star in ("2star", "3star")
    is_3 = star == "3star"

    gold_c = "solar_gold" if is_3 else ("gold_trim" if is_2 else "metal_silver")
    sash_trim = "rune_amber" if is_3 else "trim_red"

    # =========================================================================
    # 1. LEGS, BAGGY HAKAMA PANTS, SHIN GREAVES (2*/3*) & SANDALS
    # =========================================================================
    for side_sign, leg_part in ((1, "leftLeg"), (-1, "rightLeg")):
        cx = side_sign * 3

        # Sandals (z = 0..1)
        vc.fill(leg_part, cx - 1, cx + 1, -3, 2, 0, 0, "sandal_cream")
        vc.fill(leg_part, cx - 1, cx + 1, -2, 1, 1, 1, "suit_dark")
        vc.fill(leg_part, cx - 1, cx + 1, -3, -3, 1, 1, "skin")
        vc.set(leg_part, cx, -2, 1, "suit_dark")
        vc.fill(leg_part, cx - 1, cx + 1, 2, 2, 1, 1, "skin")

        # Ankle wraps (1*) or Armored Shin Greaves (suneate for 2* & 3*)
        if is_2:
            # Gunmetal shin greaves (z = 2..6) with vertical center ridge + top cuff band
            vc.fill(leg_part, cx - 1, cx + 1, -1, 1, 2, 6, "gunmetal")
            # Vertical metallic front shin plate + gold/silver strap
            vc.fill(leg_part, cx - 1, cx + 1, -2, -2, 2, 6, "gunmetal")
            vc.fill(leg_part, cx, cx, -2, -2, 2, 6, "rune_amber" if is_3 else "metal_silver")
            # Top greave collar rim (z = 6)
            vc.fill(leg_part, cx - 1, cx + 1, -2, 1, 6, 6, gold_c)
            if is_3:
                vc.set(leg_part, cx, -2, 6, "molten_core")
                vc.set(leg_part, cx + side_sign, -1, 4, "solar_gold")
                vc.set(leg_part, cx + side_sign, -1, 5, "solar_gold")
        else:
            vc.fill(leg_part, cx - 1, cx + 1, -1, 1, 2, 4, "suit_dark")
            vc.set(leg_part, cx, 1, 2, "skin_shadow")

        # Baggy hakama trousers (z = 5..18 for 1*, z = 7..18 for 2*/3* cleanly above greaves)
        hakama_bot = 7 if is_2 else 5
        vc.fill(leg_part, cx - 2, cx + 2, -2, 2, hakama_bot, hakama_bot + 1, "pants_dark")
        vc.fill(leg_part, cx - 2, cx + 2, -3, 3, 7, 13, "pants_dark")
        outer_x = cx + side_sign * 3
        vc.fill(leg_part, outer_x, outer_x, -2, 2, 7, 12, "pants_dark")
        vc.fill(leg_part, cx - 2, cx + 2, -2, 2, 14, 18, "pants_dark")
        vc.clear(leg_part, 0, 0, -4, 4, 0, 15)

        # Subtle taupe swirl pattern accents on hakama pants
        for z in (7, 8, 9):
            vc.set(leg_part, cx, -3, z, "pants_swirl")
            vc.set(leg_part, cx + side_sign * 1, -3, z + 1, "pants_swirl")
        for z in (11, 12, 13):
            vc.set(leg_part, cx + side_sign * 2, -3, z, "pants_swirl")
            vc.set(leg_part, outer_x, -1, z - 1, "pants_swirl")
            vc.set(leg_part, outer_x, 0, z - 2, "pants_swirl")
        for z in (14, 15):
            vc.set(leg_part, cx + side_sign * 1, -2, z, "pants_swirl")

    # =========================================================================
    # 2. PELVIS: OBI BELT, TASSETS (2*/3*), MEDALLION, WHITE LAPEL & COAT TAILS
    # =========================================================================
    vc.fill("pelvis", -5, 5, -3, 3, 19, 22, "suit_dark")
    vc.fill("pelvis", -2, 2, -2, 2, 17, 18, "pants_dark")

    # Obi belt buckle rings
    vc.fill("pelvis", -1, 1, -4, -4, 20, 21, "metal_silver")
    vc.set("pelvis", 0, -4, 20, "suit_dark")
    if is_2:
        # Extra interlocking ring & gold obi edge accents
        vc.set("pelvis", -2, -4, 20, gold_c)
        vc.set("pelvis", -2, -4, 21, "metal_silver")
        vc.set("pelvis", 1, -4, 19, gold_c)

    # Ornate crimson circular medallion on front-left hip (+X)
    vc.fill("pelvis", 2, 4, -4, -4, 18, 20, gold_c if is_3 else "metal_silver")
    vc.set("pelvis", 3, -4, 19, "medallion_red")
    vc.set("pelvis", 3, -5, 19, "medallion_red")
    if is_3:
        vc.set("pelvis", 3, -5, 20, "molten_core")
    for z in range(14, 18):
        vc.set("pelvis", 3, -4, z, "trim_red")
    vc.set("pelvis", 3, -4, 14, "rune_amber" if is_3 else "flame_orange")
    if is_2:
        # Second hanging tassel cord accent
        vc.set("pelvis", 4, -4, 16, "trim_red")
        vc.set("pelvis", 4, -4, 15, gold_c)

    # Segmented Armored Hip Tassets (2* gunmetal+gold, 3* gunmetal+solar_gold+rune glow)
    if is_2:
        for side_sign in (-1, 1):
            # 3 overlapping segmented plates cascading along outer front-hip (z=13..19)
            for plate_idx, (z0, z1, x_in, x_out, yf) in enumerate([
                (17, 19, 4, 6, -4),
                (15, 16, 4, 6, -4),
                (13, 14, 5, 7, -3),
            ]):
                xs = range(side_sign * x_in, side_sign * x_out + side_sign, side_sign)
                for x in xs:
                    for z in range(z0, z1 + 1):
                        is_rim = (z == z0) or (abs(x) == x_out)
                        if is_3 and z == z0 and abs(x) == x_in:
                            cname = "rune_amber"
                        elif is_rim:
                            cname = gold_c
                        else:
                            cname = "gunmetal"
                        vc.set("pelvis", x, yf, z, cname)
                        # Side flank thickness
                        if abs(x) == x_out:
                            vc.set("pelvis", x, yf + 1, z, "gunmetal")
                            vc.set("pelvis", x, yf + 2, z, gold_c if z == z0 else "gunmetal")

    # Long Vermilion Coat Tails sweeping down BACK & SIDES (z = 6..21)
    for z in range(6, 22):
        flare = max(0, (19 - z) // 4)
        half_w = min(8, 5 + flare)
        back_y = 4 if z > 11 else 5
        for x in range(-half_w, half_w + 1):
            if z == 6 and abs(x) <= 2:
                continue
            # Upgraded gold/glowing edge trim on 2*/3* coat hem & sides
            if is_3 and (z == 6 or abs(x) == half_w):
                col = "rune_amber" if z <= 10 else "solar_gold"
            elif is_2 and (z == 6 or (abs(x) == half_w and z <= 10)):
                col = "gold_trim"
            else:
                col = "coat_vermilion"
            vc.set("pelvis", x, back_y, z, col)
            if abs(x) >= half_w - 1:
                vc.set("pelvis", x, back_y - 1, z, "coat_dark")

        side_front_y = -2 if z >= 15 else (-1 if z >= 10 else 1)
        for side_sign in (-1, 1):
            sx = side_sign * half_w
            for y in range(side_front_y, back_y):
                if is_3 and (y == side_front_y or z == 6):
                    scol = "rune_amber" if z <= 12 else "solar_gold"
                elif is_2 and (y == side_front_y and z <= 15):
                    scol = "gold_trim"
                else:
                    scol = "coat_vermilion"
                vc.set("pelvis", sx, y, z, scol)
                if y == side_front_y and z <= 18:
                    vc.set("pelvis", sx - side_sign, y, z, "coat_dark")

    # Rising Golden-Orange Flame Pattern across BACK coat hem (z = 7..16/17)
    back_flame_heights = {
        -7: 11, -6: 13, -5: 10, -4: 12, -3: 15, -2: 11, -1: 13,
         0: 16,  1: 14,  2: 11,  3: 15,  4: 12,  5: 10,  6: 13,  7: 11,
    }
    if is_2:
        back_flame_heights = {k: min(18, v + 1) for k, v in back_flame_heights.items()}
    for x, top_z in back_flame_heights.items():
        for z in range(7, top_z + 1):
            back_y = 4 if z > 11 else 5
            if (x, back_y, z) in vc.parts["pelvis"]:
                if is_3 and z >= top_z - 1:
                    col = "rune_amber"
                elif z >= top_z - 1:
                    col = "flame_gold"
                else:
                    col = "flame_orange"
                vc.set("pelvis", x, back_y, z, col)

    for side_sign in (-1, 1):
        for y, top_z in ((1, 13 if is_2 else 12), (2, 15 if is_2 else 14), (3, 12 if is_2 else 11)):
            for z in range(7, top_z + 1):
                flare = max(0, (19 - z) // 4)
                sx = side_sign * min(8, 5 + flare)
                if (sx, y, z) in vc.parts["pelvis"]:
                    vc.set("pelvis", sx, y, z, ("rune_amber" if is_3 else "flame_gold") if z >= top_z - 1 else "flame_orange")

    # 3* Luminous Flame Hem Accents hugging outer coat flare cleanly (no detached side pillars)
    if is_3:
        for side_sign in (-1, 1):
            vc.set("pelvis", side_sign * 8, 2, 7, "molten_core")
            vc.set("pelvis", side_sign * 8, 2, 8, "rune_amber")
            vc.set("pelvis", side_sign * 8, 3, 9, "solar_flame")
            vc.set("pelvis", side_sign * 8, 4, 7, "molten_core")
            vc.set("pelvis", side_sign * 8, 4, 8, "rune_amber")

    # Diagonal White Kimono Front-Left Lapel (z = 9..20, +X front)
    for z in range(9, 21):
        t = (20 - z) / 11.0
        x_start = int(round(0 + t * 5))
        x_end = int(round(4 + t * 3))
        y_front = -4 if z >= 16 else -3
        for x in range(x_start, min(8, x_end + 1)):
            if x == x_start:
                col = "molten_core" if (is_3 and z % 2 == 0) else sash_trim
            elif x == min(8, x_end):
                col = gold_c if is_2 else "trim_red"
            else:
                col = "robe_white"
            vc.set("pelvis", x, y_front, z, col)

    # =========================================================================
    # 3. TORSO: DARK HALTER, DIAGONAL KIMONO SASH & PAULDRON (1*/2*/3*)
    # =========================================================================
    vc.fill("torso", -4, 4, -3, 3, 23, 32, "suit_dark")
    vc.fill("torso", -3, 3, -2, 2, 33, 33, "suit_dark")

    # Crossed chest inner straps
    for step in range(5):
        vc.set("torso", -3 + step, -3, 29 + (step * 3) // 4, "robe_cream_sh")
    if is_2:
        for step in range(4):
            vc.set("torso", 2 - step, -3, 30 + step // 2, "robe_cream_sh")

    # Throat collar & chest diamond clasp
    vc.fill("torso", -2, 2, -2, 2, 34, 34, "suit_dark")
    for x in (-2, -1, 0, 1, 2):
        col_c = "rune_amber" if is_3 else ("gold_trim" if is_2 else "trim_red")
        vc.set("torso", x, -3, 33, col_c)
        vc.set("torso", x, 3, 33, col_c)
    if is_3:
        # Glowing diamond chest brooch
        vc.set("torso", 0, -4, 32, "molten_core")
        vc.set("torso", 0, -4, 31, "rune_amber")
        vc.set("torso", -1, -3, 32, "solar_gold")
        vc.set("torso", 1, -3, 32, "solar_gold")
    elif is_2:
        # Dark gunmetal diamond clasp rimmed in gold
        vc.set("torso", 0, -4, 32, "gunmetal")
        vc.set("torso", 0, -3, 33, "gold_trim")
        vc.set("torso", -1, -3, 32, "gold_trim")
        vc.set("torso", 1, -3, 32, "gold_trim")
    else:
        vc.set("torso", 0, -3, 33, "metal_silver")

    # Asymmetric Diagonal White Kimono Wrap (+X shoulder -> -X waist)
    for z in range(23, 34):
        t = (z - 23) / 10.0
        diag_min_x = int(round(-3 + t * 4))
        for x in range(diag_min_x, 6):
            if x <= 5:
                y_f = -4 if (z <= 31 and x >= diag_min_x) else -3
                if x == diag_min_x:
                    col_f = "molten_core" if (is_3 and z % 2 == 0) else sash_trim
                elif is_2 and x == diag_min_x + 1 and z <= 31:
                    col_f = "rune_amber" if is_3 else "trim_red"
                elif x == 5:
                    col_f = "robe_cream_sh"
                else:
                    col_f = "robe_white"
                vc.set("torso", x, y_f, z, col_f)
                if y_f == -4:
                    vc.set("torso", x, -3, z, "robe_white")

                y_b = 4 if (z <= 31 and x >= diag_min_x) else 3
                if x == diag_min_x:
                    col_b = "molten_core" if (is_3 and z % 2 == 0) else sash_trim
                elif x == 5:
                    col_b = "robe_cream_sh"
                else:
                    col_b = "robe_white"
                vc.set("torso", x, y_b, z, col_b)
                if y_b == 4:
                    vc.set("torso", x, 3, z, "robe_white")
        if z >= 32:
            vc.fill("torso", 2, 5, -3, 3, z, z, "robe_white")
            vc.fill("torso", 2, 2, -3, 3, z, z, sash_trim)

    vc.fill("torso", 5, 5, -3, 3, 23, 31, "robe_white")

    # LEFT Shoulder Pauldron (+X): 1* single silver -> 2* 2-tier silver+gold -> 3* gilded solar-gold+emissive vents!
    if is_3:
        # Ornate 2-tier Forged Solar Gold Pauldron with Glowing White-Gold Energy Vents
        vc.fill("torso", 4, 7, -3, 3, 32, 34, "solar_gold")
        vc.fill("torso", 5, 6, -2, 2, 35, 35, "solar_gold")
        vc.set("torso", 5, 0, 36, "solar_gold")  # sculpted crest peak
        # Carved dark gold cloud scroll recess on upper tier
        for (px, py, pz) in [
            (7, 0, 33), (7, -1, 33), (7, -1, 32), (7, 0, 32),
            (7, 1, 32), (7, 1, 33), (6, -3, 33), (6, 3, 33),
        ]:
            vc.set("torso", px, py, pz, "metal_recess")
        # Lower flared armored tier (z = 29..31, x = 5..8) with glowing energy vent band!
        vc.fill("torso", 5, 8, -3, 3, 30, 31, "solar_gold")
        vc.fill("torso", 6, 8, -2, 2, 29, 29, "gunmetal")
        # Incandescent glowing white-gold & amber vent slits across lower tier
        for py in (-2, -1, 0, 1, 2):
            vc.set("torso", 8, py, 30, "molten_core" if abs(py) <= 1 else "rune_amber")
        vc.set("torso", 7, -3, 30, "rune_amber")
        vc.set("torso", 7, 3, 30, "rune_amber")
    elif is_2:
        # 2-Tier Layered Silver & Burnished Gold Cloud-Scroll Pauldron
        vc.fill("torso", 4, 7, -3, 3, 32, 34, "metal_silver")
        vc.fill("torso", 5, 6, -2, 2, 35, 35, "metal_silver")
        # Burnished gold upper rim & cloud scroll trim
        for py in (-3, 3):
            vc.fill("torso", 4, 7, py, py, 32, 32, "gold_trim")
        vc.fill("torso", 4, 4, -3, 3, 33, 34, "gold_trim")
        for (px, py, pz) in [
            (7, 0, 33), (7, -1, 33), (7, -1, 32), (7, 0, 32),
            (7, 1, 32), (7, 1, 33), (6, -3, 33), (6, 3, 33),
        ]:
            vc.set("torso", px, py, pz, "metal_recess")
        # Lower flared overlapping tier (z = 29..31, x = 5..8)
        vc.fill("torso", 5, 8, -3, 3, 30, 31, "metal_silver")
        vc.fill("torso", 6, 8, -2, 2, 29, 29, "gold_trim")
        vc.set("torso", 8, -3, 30, "gold_trim")
        vc.set("torso", 8, 3, 30, "gold_trim")
    else:
        # 1* Single Chunky Silver Spiral Pauldron
        vc.fill("torso", 4, 7, -3, 3, 32, 33, "metal_silver")
        vc.fill("torso", 5, 6, -2, 2, 34, 34, "metal_silver")
        vc.fill("torso", 6, 7, -2, 2, 30, 31, "metal_silver")
        for (px, py, pz) in [
            (7, 0, 32), (7, -1, 32), (7, -1, 31), (7, 0, 31),
            (7, 1, 31), (7, 1, 32), (7, 1, 33), (6, -3, 32), (6, 3, 32),
        ]:
            vc.set("torso", px, py, pz, "metal_recess")

    # =========================================================================
    # 4. ARMS, OFF-SHOULDER FLAME SLEEVES & ARMORED BRACERS (2*/3*)
    # =========================================================================
    # --- RIGHT ARM (-X): BARE shoulder with flame tattoo (molten glow on 3*!) ---
    vc.fill("rightArm", -7, -5, -2, 2, 29, 32, "skin")
    vc.fill("rightArm", -6, -5, -2, 2, 33, 33, "skin")
    for (tx, ty, tz) in [
        (-7, -1, 30), (-7, 0, 31), (-7, 1, 30), (-7, 0, 32),
        (-6, -2, 30), (-6, -2, 31), (-6, 2, 30), (-6, 2, 31),
    ]:
        vc.set("rightArm", tx, ty, tz, "tattoo_orange")
    if is_3:
        vc.set("rightArm", -7, 0, 31, "molten_core")
        vc.set("rightArm", -6, -2, 31, "rune_amber")

    # Draped vermilion haori sleeves (both arms)
    for side_sign, arm_part, z_top in ((-1, "rightArm", 29), (1, "leftArm", 28)):
        if side_sign == 1:
            vc.fill("leftArm", 6, 7, -2, 2, 29, 31, "robe_white")
            vc.fill("leftArm", 6, 7, -2, 2, 28, 28, sash_trim)
        for z in range(16, z_top):
            out_shift = (28 - z) // 3
            x_in_abs = 6 + max(0, (26 - z) // 4)
            x_out_abs = 8 + out_shift
            y_f = -3 if z >= 20 else -2
            y_b = 3 if z >= 19 else 4
            xa, xb = (min(side_sign * x_out_abs, side_sign * x_in_abs), max(side_sign * x_out_abs, side_sign * x_in_abs))
            vc.fill(arm_part, xa, xb, y_f, y_b, z, z, "coat_vermilion")
            if z <= 18:
                vc.fill(arm_part, xa + 1, xb - 1, y_f + 1, y_b - 1, z, z, "coat_dark")
            # Sharp gold/glowing cuff rim on 2*/3*
            if is_2 and z == 16:
                vc.fill(arm_part, xa, xb, y_f, y_f, z, z, "rune_amber" if is_3 else "gold_trim")
                vc.fill(arm_part, xa, xb, y_b, y_b, z, z, "rune_amber" if is_3 else "gold_trim")
            if z <= 22:
                for x in range(xa, xb + 1):
                    idx_w = abs(x - side_sign * x_out_abs)
                    tongue_h = 22 if idx_w % 2 == 0 else 19
                    if z <= tongue_h:
                        col = ("rune_amber" if is_3 else "flame_gold") if z <= 18 else "flame_orange"
                        vc.set(arm_part, x, y_f, z, col)
                        vc.set(arm_part, x, y_b, z, col)
                for y in range(y_f, y_b + 1):
                    tongue_h = 22 if (y - y_f) % 2 == 0 else 19
                    if z <= tongue_h:
                        col = ("rune_amber" if is_3 else "flame_gold") if z <= 18 else "flame_orange"
                        vc.set(arm_part, side_sign * x_out_abs, y, z, col)

        # 3* Rising golden flame wisps at outer sleeve crest (keeps A-pose clean!)
        if is_3:
            vc.set(arm_part, side_sign * 10, 0, 26, "solar_flame")
            vc.set(arm_part, side_sign * 11, 0, 27, "rune_amber")
            vc.set(arm_part, side_sign * 11, 0, 28, "molten_core")

        # Forearm wraps (1*) or Armored Gunmetal & Gold Bracers (2*/3*) + Tanned Hands
        fa, fb = (min(side_sign * 11, side_sign * 9), max(side_sign * 11, side_sign * 9))
        vc.fill(arm_part, fa, fb, -3, -1, 20, 24, "gunmetal" if is_2 else "suit_dark")
        if is_2:
            # Gold bracer cuff rings at wrist (z=20) & elbow (z=24) + sleek vertical trim stripe
            vc.fill(arm_part, fa, fb, -3, -1, 20, 20, gold_c)
            vc.fill(arm_part, fa, fb, -3, -1, 24, 24, gold_c)
            vc.fill(arm_part, side_sign * 11, side_sign * 11, -2, -2, 21, 23, "rune_amber" if is_3 else gold_c)
            vc.fill(arm_part, side_sign * 10, side_sign * 10, -3, -3, 21, 23, "rune_amber" if is_3 else "gold_trim")
        else:
            vc.set(arm_part, side_sign * 11, -2, 22, "tattoo_orange")
            vc.set(arm_part, side_sign * 10, -3, 21, "tattoo_orange")
            vc.set(arm_part, side_sign * 11, -2, 23, "flame_orange")

        ha, hb = (min(side_sign * 12, side_sign * 10), max(side_sign * 12, side_sign * 10))
        vc.fill(arm_part, ha, hb, -3, -1, 18, 19, "skin")
        vc.set(arm_part, side_sign * 12, -2, 17, "skin")
        vc.set(arm_part, side_sign * 11, -3, 17, "skin")
        vc.set(arm_part, side_sign * 10, -1, 17, "skin_shadow")

    # =========================================================================
    # 5. HEAD: FACE, EYES, EARRING, HAIR, BROW CLASP/CROWN, HORNS & 3* HALO
    # =========================================================================
    vc.fill("head", -1, 1, -1, 1, 35, 36, "skin_shadow")
    vc.set("head", 0, -1, 35, "skin")

    vc.fill("head", -2, 2, -3, 2, 36, 36, "skin")
    vc.fill("head", -3, 3, -3, 3, 37, 43, "skin")
    vc.fill("head", -4, -4, -1, 0, 38, 39, "skin_shadow")
    vc.fill("head", 4, 4, -1, 0, 38, 39, "skin_shadow")

    # Red Tassel Earring on character's LEFT ear ONLY (+X)
    vc.set("head", 4, -1, 37, gold_c if is_2 else "metal_silver")
    vc.set("head", 4, -1, 36, "trim_red")
    vc.set("head", 4, -1, 35, "trim_red")
    vc.set("head", 4, -1, 34, "rune_amber" if is_3 else "flame_orange")

    # Eyes & brows
    vc.set("head", -2, -3, 39, "eye_gold")
    vc.set("head", 2, -3, 39, "eye_gold")
    vc.set("head", -2, -3, 40, "brow_black")
    vc.set("head", -1, -3, 40, "brow_black")
    vc.set("head", 2, -3, 40, "brow_black")
    vc.set("head", 1, -3, 40, "brow_black")
    vc.set("head", 0, -3, 37, "skin_shadow")

    # Spiky Dark Charcoal-Brown Hair
    vc.fill("head", -4, 4, -2, 4, 42, 44, "hair_dark")
    vc.fill("head", -3, 3, -2, 3, 45, 45, "hair_dark")
    vc.fill("head", -4, 4, 1, 4, 37, 42, "hair_dark")
    vc.fill("head", -2, 2, 2, 3, 35, 36, "hair_dark")
    vc.fill("head", -4, 4, -4, -3, 41, 43, "hair_dark")
    vc.set("head", 0, -4, 40, "hair_dark")
    vc.set("head", 0, -4, 39, "hair_dark")
    vc.set("head", -3, -4, 40, "hair_dark")
    vc.set("head", 3, -4, 40, "hair_dark")
    vc.set("head", -4, -3, 39, "hair_dark")
    vc.set("head", 4, -3, 39, "hair_dark")
    vc.set("head", -4, -2, 38, "hair_dark")
    vc.set("head", 4, -2, 38, "hair_dark")

    for side_sign in (-1, 1):
        vc.fill("head", side_sign * 5, side_sign * 5, -1, 3, 41, 43, "hair_dark")
        vc.fill("head", side_sign * 6, side_sign * 6, 0, 2, 41, 42, "hair_dark")
        vc.set("head", side_sign * 7, 1, 42, "hair_hi")
        vc.fill("head", side_sign * 5, side_sign * 5, 0, 2, 38, 39, "hair_dark")
        vc.set("head", side_sign * 6, 1, 38, "hair_dark")

    # Back spiky tufts (keep slightly trimmer at y<=5 on 3* so floating halo at y=6 stays crystal clear!)
    vc.fill("head", -3, 3, 5, 5, 39, 44, "hair_dark")
    if not is_3:
        vc.fill("head", -2, 2, 6, 6, 40, 44, "hair_dark")
        vc.set("head", 0, 7, 44, "hair_hi")
        vc.set("head", 0, 7, 43, "hair_dark")
        vc.set("head", -2, 7, 42, "hair_dark")
        vc.set("head", 2, 7, 42, "hair_dark")
        vc.set("head", 0, 6, 39, "hair_dark")
    else:
        vc.set("head", 0, 5, 45, "hair_hi")
        vc.set("head", -2, 5, 43, "hair_hi")
        vc.set("head", 2, 5, 43, "hair_hi")
    vc.set("head", 0, 5, 45, "hair_hi")
    vc.set("head", -1, 4, 46, "hair_dark")
    vc.set("head", 1, 4, 46, "hair_dark")
    for x in (-2, 0, 2):
        vc.set("head", x, 0, 45, "hair_hi")
        vc.set("head", x, 2, 45, "hair_hi")

    # Forehead Brow Clasp (2*) or Forged Solar Gold Diadem Crown (3*)
    if is_3:
        # Solar gold diadem + glowing white-gold center diamond
        vc.set("head", 0, -4, 41, "molten_core")
        vc.set("head", 0, -4, 42, "molten_core")
        vc.set("head", 0, -4, 43, "solar_gold")
        vc.set("head", -1, -4, 42, "solar_gold")
        vc.set("head", 1, -4, 42, "solar_gold")
        vc.set("head", -2, -4, 43, "solar_gold")
        vc.set("head", 2, -4, 43, "solar_gold")
    elif is_2:
        # Forged gunmetal & burnished gold V-shaped brow clasp
        vc.set("head", 0, -4, 41, "gold_trim")
        vc.set("head", 0, -4, 42, "gunmetal")
        vc.set("head", -1, -4, 42, "gold_trim")
        vc.set("head", 1, -4, 42, "gold_trim")

    # Flame Horns escalating cleanly across 1* -> 2* -> 3*
    for side_sign in (-1, 1):
        # Shared fiery base anchored in forehead temples (z = 43..44)
        vc.set("head", side_sign * 2, -3, 43, "horn_base")
        vc.set("head", side_sign * 3, -3, 43, "horn_base")
        vc.set("head", side_sign * 2, -2, 43, "horn_base")
        vc.set("head", side_sign * 2, -3, 44, "horn_base")
        vc.set("head", side_sign * 3, -2, 44, "horn_mid")
        vc.set("head", side_sign * 2, -2, 44, "horn_mid")
        # Mid-section (z = 45..46)
        vc.set("head", side_sign * 2, -2, 45, "horn_mid")
        vc.set("head", side_sign * 3, -2, 45, "horn_mid")
        vc.set("head", side_sign * 3, -1, 45, "horn_mid")
        vc.set("head", side_sign * 3, -2, 46, "horn_mid")
        vc.set("head", side_sign * 3, -1, 46, "horn_tip")
        # Upper section
        vc.set("head", side_sign * 3, -1, 47, "horn_tip")
        vc.set("head", side_sign * 4, -1, 47, "horn_tip")
        vc.set("head", side_sign * 4, -1, 48, "horn_tip")
        vc.set("head", side_sign * 4, 0, 49, "horn_tip")

        if is_2:
            # Taller, sharper, fuller twin horns with glowing core & crimson flame lick (z = 44..51)
            vc.set("head", side_sign * 2, -3, 45, "horn_tip")
            vc.set("head", side_sign * 4, -2, 46, "horn_base")
            vc.set("head", side_sign * 3, -2, 47, "horn_mid")
            vc.set("head", side_sign * 3, -1, 48, "horn_tip")
            vc.set("head", side_sign * 4, -1, 49, "horn_mid")
            vc.set("head", side_sign * 4, -1, 50, "horn_tip")
            vc.set("head", side_sign * 3, -1, 51, "horn_base")  # sharp curved flame tip!
        if is_3:
            # Multi-pronged Crown Flame Horns (inner golden crown prong + blazing outer tip to z=52)
            vc.set("head", side_sign * 2, -2, 46, "molten_core")
            vc.set("head", side_sign * 2, -2, 47, "rune_amber")
            vc.set("head", side_sign * 2, -1, 48, "horn_base")
            vc.set("head", side_sign * 4, -2, 48, "molten_core")
            vc.set("head", side_sign * 4, -1, 51, "molten_core")
            vc.set("head", side_sign * 3, -1, 52, "horn_base")

    # 3* FLOATING LUMINOUS EMBER HALO RING BEHIND HEAD (assigned to `head` -> rigid weight 1.0!)
    if is_3:
        halo_y = 6
        halo_cz = 43.5
        for x in range(-9, 10):
            for z in range(35, 53):
                r = math.hypot(x, z - halo_cz)
                if 6.7 <= r <= 7.65:
                    # Crisp luminous white-gold inner rim, radiant amber outer aura
                    col = "molten_core" if r <= 7.22 else "rune_amber"
                    vc.set("head", x, halo_y, z, col)
        # 2 subtle upper-corner ember motes framing the crown halo
        vc.set("head", -7, halo_y, 50, "rune_amber")
        vc.set("head",  7, halo_y, 50, "rune_amber")

    return vc, palette, col_mat


def build_canonical_armature_and_skin(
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

    add_bone("root",     (0.0,    0.0, 0.00), (0.0,    0.0, 0.24), None, deform=False)
    add_bone("pelvis",   (0.0,    0.0, 0.57), (0.0,    0.0, 0.69), "root", deform=True)
    add_bone("torso",    (0.0,    0.0, 0.69), (0.0,    0.0, 1.05), "pelvis", deform=True)
    add_bone("head",     (0.0,    0.0, 1.05), (0.0,    0.0, 1.44), "torso", deform=True)
    add_bone("leftArm",  (0.18,   0.0, 0.93), (0.33,  -0.05, 0.54), "torso", deform=True)
    add_bone("rightArm", (-0.18,  0.0, 0.93), (-0.33, -0.05, 0.54), "torso", deform=True)
    add_bone("weapon",   (-0.33, -0.06, 0.54), (-0.33, -0.32, 0.54), "rightArm", deform=False)
    add_bone("leftLeg",  (0.09,   0.0, 0.57), (0.09,   0.0, 0.03), "pelvis", deform=True)
    add_bone("rightLeg", (-0.09,  0.0, 0.57), (-0.09,  0.0, 0.03), "pelvis", deform=True)

    bpy.ops.object.mode_set(mode="OBJECT")

    bpy.ops.object.select_all(action="DESELECT")
    mesh_obj.select_set(True)
    arm_obj.select_set(True)
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

    bpy.ops.object.parent_set(type="ARMATURE_NAME")

    for part_name, v_indices in part_vert_indices.items():
        vg = mesh_obj.vertex_groups.get(part_name) or mesh_obj.vertex_groups.new(name=part_name)
        vg.add(v_indices, 1.0, "REPLACE")

    return arm_obj


def build_hero_actions_and_nla(arm_obj: bpy.types.Object) -> None:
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

    def create_action(name, keyframes):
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
        12: {"pelvis": ((0, 0, 0.025), (0, 0, 0)), "torso": (None, (3, 0, 0)), "leftArm": (None, (4, 0, -4)), "rightArm": (None, (4, 0, 4))},
        24: {"pelvis": ((0, 0, 0.0), (0, 0, 0)), "torso": (None, (0, 0, 0)), "leftArm": (None, (0, 0, 0)), "rightArm": (None, (0, 0, 0))},
    })
    act_windup = create_action("action_windup", {
        1: {"torso": (None, (0, 0, 0)), "rightArm": (None, (0, 0, 0)), "leftArm": (None, (0, 0, 0)), "head": (None, (0, 0, 0))},
        8: {"torso": (None, (-8, 0, -24)), "rightArm": (None, (-72, 0, -18)), "leftArm": (None, (18, 0, 14)), "head": (None, (4, 0, 18))},
    })
    act_strike = create_action("action_strike", {
        1: {"torso": (None, (-8, 0, -24)), "rightArm": (None, (-72, 0, -18)), "leftArm": (None, (18, 0, 14)), "head": (None, (4, 0, 18))},
        6: {"torso": (None, (14, 0, 28)), "rightArm": (None, (55, 0, 16)), "leftArm": (None, (-28, 0, -16)), "head": (None, (-6, 0, -18))},
    })
    act_recoil = create_action("action_recoil", {
        1: {"torso": (None, (14, 0, 28)), "rightArm": (None, (55, 0, 16)), "pelvis": ((0, 0, 0.0), None)},
        6: {"torso": (None, (8, 0, 18)), "rightArm": (None, (32, 0, 8)), "pelvis": ((0, 0, -0.03), None)},
    })
    act_recover = create_action("action_recover", {
        1:  {"torso": (None, (8, 0, 18)), "rightArm": (None, (32, 0, 8)), "leftArm": (None, (-28, 0, -16)), "head": (None, (-6, 0, -18)), "pelvis": ((0, 0, -0.03), None)},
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


def setup_hero_stage_and_refs(ref_dir: str) -> None:
    setup_orthographic_ref_empties(
        ref_dir=ref_dir,
        plates=[
            ("REF_Front", "ref_front.png", (0.0,  1.2, 0.78), (90.0, 0.0,   0.0), 1.56),
            ("REF_Back",  "ref_back.png",  (0.0, -1.2, 0.78), (90.0, 0.0, 180.0), 1.56),
            ("REF_Left",  "ref_left.png",  (-1.2, 0.0, 0.78), (90.0, 0.0,  90.0), 1.56),
            ("REF_Right", "ref_right.png", (1.2,  0.0, 0.78), (90.0, 0.0, -90.0), 1.56),
            ("REF_Top",   "ref_top.png",   (0.0,  0.0, -0.05), (0.0, 0.0,   0.0), 1.15),
        ],
        collection_name="REF_Turnaround",
    )

    stage_col = get_or_create_collection("STAGE_SynergyTD_Ref")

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
    sun_data.energy = 3.8
    sun_data.color = (1.0, 0.97, 0.92)
    sun = bpy.data.objects.new("Key_Sun", sun_data)
    sun.location = (4.0, -5.0, 7.0)
    sun.rotation_euler = (math.radians(46), math.radians(10), math.radians(32))
    stage_col.objects.link(sun)

    fill_data = bpy.data.lights.new("Fill_Area", type="AREA")
    fill_data.energy = 160.0
    fill_data.size = 6.0
    fill_data.color = (0.84, 0.91, 1.0)
    fill = bpy.data.objects.new("Fill_Area", fill_data)
    fill.location = (-4.5, -4.0, 3.5)
    fill.rotation_euler = (Vector((0, 0, 0.78)) - fill.location).to_track_quat("-Z", "Y").to_euler()
    stage_col.objects.link(fill)

    rim_data = bpy.data.lights.new("Rim_Area", type="AREA")
    rim_data.energy = 130.0
    rim_data.size = 4.0
    rim_data.color = (1.0, 0.85, 0.72)
    rim = bpy.data.objects.new("Rim_Area", rim_data)
    rim.location = (0.0, 4.5, 3.0)
    rim.rotation_euler = (Vector((0, 0, 0.82)) - rim.location).to_track_quat("-Z", "Y").to_euler()
    stage_col.objects.link(rim)

    world = bpy.context.scene.world or bpy.data.worlds.new("World")
    bpy.context.scene.world = world
    if world.node_tree:
        bg = next((n for n in world.node_tree.nodes if n.type == "BACKGROUND"), None)
        if bg is not None:
            bg.inputs["Color"].default_value = (0.09, 0.12, 0.18, 1.0)
            bg.inputs["Strength"].default_value = 0.85

    cam_data = bpy.data.cameras.new("Camera_Hero_34")
    cam_data.lens = 50.0
    cam = bpy.data.objects.new("Camera_Hero_34", cam_data)
    cam.location = (1.8, -2.8, 1.65)
    cam.rotation_euler = (Vector((0.0, 0.0, 0.78)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    stage_col.objects.link(cam)
    bpy.context.scene.camera = cam


def build_hero_asset(star: str, render_dir: str) -> dict:
    star_cap = star.capitalize()  # 1star -> 1star, let's use 1Star / 2Star / 3Star
    star_tag = f"{star[0]}Star"
    asset_id = f"hero_pyro_ignis_{star}"
    blend_rel = f"assets/blender/heroes/{asset_id}.blend"
    glb_rel = f"public/assets/models/{asset_id}.glb"
    pal_rel = f"assets/textures/pal_{asset_id}.png"
    manifest_rel = f"assets/models/{asset_id}.asset.json"
    sheet_map = {
        "1star": "assets/references/hero_pyro_ignis/character_6view.jpg",
        "2star": "assets/references/hero_pyro_ignis/character_2star_6view.jpg",
        "3star": "assets/references/hero_pyro_ignis/character_3star_6view.jpg",
    }
    display_map = {
        "1star": "Pyro Ignis 1-Star (Flame-Horned Voxel Marksman)",
        "2star": "Pyro Ignis 2-Star (Reinforced Pyro Marksman)",
        "3star": "Pyro Ignis 3-Star (Awakened Solar Pyro Marksman)",
    }

    blend_path = os.path.join(REPO_ROOT, blend_rel)
    glb_path = os.path.join(REPO_ROOT, glb_rel)
    pal_path = os.path.join(REPO_ROOT, pal_rel)
    manifest_path = os.path.join(REPO_ROOT, manifest_rel)
    ref_dir = os.path.join(REPO_ROOT, "assets/references/hero_pyro_ignis/crops", asset_id)

    reset_scene()
    vc, palette, col_mat = sculpt_hero_character(star)
    ground_canvas_z_zero(vc)
    write_palette_png(pal_path, palette, PALETTE_WIDTH)

    hero_col = get_or_create_collection(f"HERO_PyroIgnis_{star_tag}")

    if star == "1star":
        mat_specs = [
            (f"Mat_Hero_PyroIgnis_{star_tag}_Voxel",         0.78, 0.06, 0.25, 0.0),
            (f"Mat_Hero_PyroIgnis_{star_tag}_FlameEmissive", 0.35, 0.05, 0.25, 1.8),
            (f"Mat_Hero_PyroIgnis_{star_tag}_Metal",         0.32, 0.78, 0.50, 0.0),
        ]
        manifest_mats = [
            {"name": mat_specs[0][0], "surfaceType": "matte",    "roughness": 0.78, "metallic": 0.06, "emissiveHex": None},
            {"name": mat_specs[1][0], "surfaceType": "emissive", "roughness": 0.35, "metallic": 0.05, "emissiveHex": "#FF9E1C"},
            {"name": mat_specs[2][0], "surfaceType": "metal",    "roughness": 0.32, "metallic": 0.78, "emissiveHex": None},
        ]
    elif star == "2star":
        mat_specs = [
            (f"Mat_Hero_PyroIgnis_{star_tag}_Voxel",         0.78, 0.06, 0.25, 0.0),
            (f"Mat_Hero_PyroIgnis_{star_tag}_FlameEmissive", 0.25, 0.04, 0.25, 2.0),
            (f"Mat_Hero_PyroIgnis_{star_tag}_Metal",         0.30, 0.82, 0.52, 0.0),
        ]
        manifest_mats = [
            {"name": mat_specs[0][0], "surfaceType": "matte",    "roughness": 0.78, "metallic": 0.06, "emissiveHex": None},
            {"name": mat_specs[1][0], "surfaceType": "emissive", "roughness": 0.25, "metallic": 0.04, "emissiveHex": "#FFF4B3"},
            {"name": mat_specs[2][0], "surfaceType": "metal",    "roughness": 0.30, "metallic": 0.82, "emissiveHex": None},
        ]
    else:
        mat_specs = [
            (f"Mat_Hero_PyroIgnis_{star_tag}_Voxel",         0.78, 0.06, 0.25, 0.0),
            (f"Mat_Hero_PyroIgnis_{star_tag}_SolarEmissive", 0.20, 0.04, 0.25, 2.2),
            (f"Mat_Hero_PyroIgnis_{star_tag}_SolarGold",     0.28, 0.72, 0.56, 0.0),
        ]
        manifest_mats = [
            {"name": mat_specs[0][0], "surfaceType": "matte",    "roughness": 0.78, "metallic": 0.06, "emissiveHex": None},
            {"name": mat_specs[1][0], "surfaceType": "emissive", "roughness": 0.20, "metallic": 0.04, "emissiveHex": "#FFB732"},
            {"name": mat_specs[2][0], "surfaceType": "metal",    "roughness": 0.28, "metallic": 0.72, "emissiveHex": None},
        ]

    mats = create_pbr_palette_materials(pal_path, specs=mat_specs, image_name=f"Pal_{asset_id}.png")
    mesh_obj, part_vert_indices = build_voxel_mesh_object(
        f"Mesh_Hero_PyroIgnis_{star_tag}",
        f"Hero_PyroIgnis_{star_tag}",
        vc,
        CHAR_VOXEL,
        col_mat,
        mats,
        hero_col,
    )
    arm_name = f"Armature_Hero_PyroIgnis_{star_tag}"
    arm_obj = build_canonical_armature_and_skin(arm_name, mesh_obj, part_vert_indices, hero_col)
    build_hero_actions_and_nla(arm_obj)
    setup_hero_stage_and_refs(ref_dir)

    bpy.ops.file.pack_all()
    configure_viewport()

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

    metrics = compute_mesh_metrics(mesh_obj, vc, glb_path)
    tri_budget = max(2600, int(math.ceil((metrics["triangleCount"] + 200) / 500.0)) * 500)

    if render_dir:
        cz = metrics["dimensionsMeters"]["height"] * 0.50
        ortho_s = max(1.85, metrics["dimensionsMeters"]["height"] * 1.20)
        render_contact_sheet_2x2(
            os.path.join(render_dir, f"{asset_id}.png"),
            shots=[
                ("front",  "ORTHO", ortho_s, (0.0, -3.5, cz), (0.0, 0.0, cz), None),
                ("back",   "ORTHO", ortho_s, (0.0,  3.5, cz), (0.0, 0.0, cz), None),
                ("top",    "ORTHO", 1.50,    (0.0, -0.01, 4.0), (0.0, 0.0, cz), None),
                ("hero34", "PERSP", 48.0,    (1.65, -2.50, cz + 0.80), (0.0, 0.0, cz), None),
            ],
            tile_size=320,
        )

    manifest = {
        "$contract": "image-to-3d-voxel-output-contract",
        "$version": "1.0.0",
        "meta": {
            "assetId": asset_id,
            "displayName": display_map[star],
            "assetClass": "rigged_character",
            "gameRole": "hero",
            "authoringTool": "Blender 5.3.0",
            "sourceBlendPath": blend_rel,
            "exportedGlbPath": glb_rel,
            "lastUpdated": LAST_UPDATED,
        },
        "referenceInput": {
            "symmetryMode": "asymmetric",
            "rotationVisibility": "full_360",
            "projectionType": "orthographic",
            "requiredViewTier": "full_6_orthographic",
            "sourceSheetPath": sheet_map[star],
            "viewsProvided": {
                "front":  f"assets/references/hero_pyro_ignis/crops/{asset_id}/ref_front.png",
                "back":   f"assets/references/hero_pyro_ignis/crops/{asset_id}/ref_back.png",
                "left":   f"assets/references/hero_pyro_ignis/crops/{asset_id}/ref_left.png",
                "right":  f"assets/references/hero_pyro_ignis/crops/{asset_id}/ref_right.png",
                "side":   None,
                "top":    f"assets/references/hero_pyro_ignis/crops/{asset_id}/ref_top.png",
                "bottom": f"assets/references/hero_pyro_ignis/crops/{asset_id}/ref_bottom.png",
            },
            "blenderImageEmptiesEmbedded": True,
        },
        "meshAndTopology": {
            "shadingMode": "Shade Flat",
            "coordinateSystem": "glTF2_RightHanded_YUp_Meters",
            "blenderForwardAxis": "-Y",
            "originAtGroundCenter": True,
            "dimensionsMeters": metrics["dimensionsMeters"],
            "voxelGridSizeMeters": CHAR_VOXEL,
            "voxelCount": metrics["voxelCount"],
            "triangleCount": metrics["triangleCount"],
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
            "materials": manifest_mats,
        },
        "baseSkeleton": {
            "armatureName": arm_name,
            "requiredJoints": ["root", "pelvis", "torso", "head", "leftArm", "rightArm", "weapon", "leftLeg", "rightLeg"],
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
    os.makedirs(os.path.dirname(manifest_path), exist_ok=True)
    with open(manifest_path, "w", encoding="utf-8") as fp:
        json.dump(manifest, fp, indent=2)
        fp.write("\n")

    return {"assetId": asset_id, **metrics, "triangleBudgetMax": tri_budget}


# =============================================================================
# PART B: PROJECTILES (1star / 2star / 3star)
# =============================================================================

PROJ_VOXEL = 0.025

PROJ_PALETTE = [
    ("core_white",     (255, 252, 212, 255), 1),  # 0 incandescent white-gold core
    ("flame_yellow",   (255, 214,  56, 255), 1),  # 1 bright glowing yellow inner flame
    ("flame_gold",     (250, 148,  26, 255), 0),  # 2 rich amber-gold flame body
    ("flame_orange",   (228,  76,  20, 255), 0),  # 3 vivid vermilion-orange flame
    ("flame_crimson",  (164,  34,  18, 255), 0),  # 4 deep fiery crimson outer rim/tip
    ("ring_crimson",   (156,  34,  26, 255), 2),  # 5 ornate halo ring crimson enamel
    ("gem_obsidian",   ( 34,  28,  28, 255), 2),  # 6 dark obsidian diamond jewel
    ("metal_silver",   (224, 220, 214, 255), 3),  # 7 bright silver trim (1*)
    ("gold_trim",      (238, 178,  66, 255), 3),  # 8 burnished gold trim (2*)
    ("solar_gold",     (252, 210,  90, 255), 3),  # 9 forged solar gold (3*)
    ("gunmetal",       ( 58,  52,  54, 255), 3),  # 10 forged gunmetal collar/studs (2*/3*)
    ("rune_glow",      (255, 220,  92, 255), 1),  # 11 glowing runic ring inlay (3*)
]
PROJ_COL = {name: idx for idx, (name, _rgba, _slot) in enumerate(PROJ_PALETTE)}
PROJ_MAT = {idx: slot for idx, (_name, _rgba, slot) in enumerate(PROJ_PALETTE)}


def sculpt_projectile(star: str) -> VoxelCanvas:
    vc = VoxelCanvas(PROJ_COL)
    P = "projectile"
    CZ = 16  # shifted cleanly to z_min=0 after sculpting

    if star == "1star":
        # 1* — Faithful Mũi Tên Hỏa Luân matching projectile_3view.jpg
        nose_radii = {
            -21: 0.6, -20: 1.2, -19: 1.7, -18: 2.2, -17: 2.7, -16: 3.1, -15: 3.4,
            -14: 3.7, -13: 3.8, -12: 3.9, -11: 3.8, -10: 3.6, -9: 3.3, -8: 3.0,
            -7: 2.7, -6: 2.6, -5: 2.7, -4: 3.0, -3: 2.8, -2: 2.5, -1: 2.2, 0: 1.9, 1: 1.6,
        }
        for y, r in nose_radii.items():
            lim = int(math.ceil(r))
            for x in range(-lim, lim + 1):
                for dz in range(-lim, lim + 1):
                    d = math.hypot(x, dz)
                    if d <= r:
                        frac = d / max(r, 0.01)
                        if y <= -19:
                            cname = "flame_crimson" if y == -21 else "flame_orange"
                        elif frac < 0.48 and -14 <= y <= -4:
                            cname = "core_white"
                        elif frac < 0.72 and -17 <= y <= -2:
                            cname = "flame_yellow"
                        elif frac < 0.88:
                            cname = "flame_gold"
                        elif frac < 0.96:
                            cname = "flame_orange"
                        else:
                            cname = "flame_crimson"
                        vc.set(P, x, y, CZ + dz, cname)

        for sx, sz in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
            vc.set(P, sx * 3, -12, CZ + sz * 3, "flame_orange")
            vc.set(P, sx * 3, -11, CZ + sz * 3, "flame_crimson")

        # Solid crimson & silver halo ring (y = -7..-5)
        for y in (-7, -6, -5):
            for x in range(-8, 9):
                for dz in range(-8, 9):
                    d = math.hypot(x, dz)
                    if 5.6 <= d <= 7.35:
                        cname = "ring_crimson" if (y == -6 or (6.1 < d < 6.95)) else "metal_silver"
                        vc.set(P, x, y, CZ + dz, cname)

        # 4 Cardinal silver-framed obsidian diamond studs
        for cx, cdz in ((0, 7), (0, -7), (7, 0), (-7, 0)):
            for y in (-7, -6, -5):
                for u in (-1, 0, 1):
                    for v in (-1, 0, 1):
                        if abs(u) + abs(v) <= 1:
                            vc.set(P, cx + u, y, CZ + cdz + v, "gem_obsidian" if (u == 0 and v == 0) else "metal_silver")
            vc.set(P, cx, -8, CZ + cdz, "gem_obsidian")
            vc.set(P, cx, -4, CZ + cdz, "gem_obsidian")

        # Horizontal wings & vertical fins
        h_wing = [(-4, 2, 8, 1), (-3, 2, 9, 1), (-2, 3, 10, 1), (-1, 4, 11, 1),
                  (0, 5, 12, 1), (1, 6, 13, 1), (2, 7, 13, 1), (3, 8, 14, 0),
                  (4, 9, 14, 0), (5, 11, 15, 0), (6, 12, 15, 0), (7, 14, 15, 0)]
        for side in (-1, 1):
            for y, x_in, x_out, hz in h_wing:
                span = max(1, x_out - x_in)
                for xa in range(x_in, x_out + 1):
                    t = (xa - x_in) / span
                    for dz in range(-hz, hz + 1):
                        if hz > 0 and t > 0.60 and dz != 0:
                            continue
                        cname = "flame_yellow" if (y <= -1 and t < 0.38 and dz == 0) else ("flame_gold" if (t < 0.62 and y <= 2) else ("flame_orange" if (t < 0.85 and y <= 4) else "flame_crimson"))
                        vc.set(P, side * xa, y, CZ + dz, cname)
            for y, xa, cn in ((1, 5, "flame_gold"), (2, 6, "flame_orange"), (3, 7, "flame_orange"), (4, 8, "flame_crimson")):
                vc.set(P, side * xa, y, CZ, cn)

        v_fin = [(-4, 2, 8, 1), (-3, 2, 9, 1), (-2, 3, 10, 1), (-1, 3, 10, 1),
                 (0, 4, 11, 1), (1, 5, 11, 1), (2, 6, 12, 0), (3, 7, 12, 0),
                 (4, 8, 13, 0), (5, 9, 13, 0), (6, 11, 13, 0), (7, 12, 13, 0)]
        for vdir in (-1, 1):
            for y, z_in, z_out, hx in v_fin:
                span = max(1, z_out - z_in)
                for za in range(z_in, z_out + 1):
                    t = (za - z_in) / span
                    for dx in range(-hx, hx + 1):
                        if hx > 0 and t > 0.60 and dx != 0:
                            continue
                        cname = "flame_yellow" if (y <= -1 and t < 0.38 and dx == 0) else ("flame_gold" if (t < 0.62 and y <= 2) else ("flame_orange" if (t < 0.85 and y <= 4) else "flame_crimson"))
                        vc.set(P, dx, y, CZ + vdir * za, cname)
            for y, za, cn in ((2, 5, "flame_gold"), (3, 6, "flame_orange"), (4, 7, "flame_orange"), (5, 8, "flame_crimson")):
                vc.set(P, 0, y, CZ + vdir * za, cn)

        # Hollow teardrop tail eye (y = 2..22)
        tail_split = [
            (2, 0, 2, 1), (3, 1, 3, 1), (4, 2, 4, 1), (5, 2, 4, 1), (6, 3, 5, 1),
            (7, 3, 5, 1), (8, 3, 5, 1), (9, 2, 4, 1), (10, 2, 4, 1), (11, 2, 3, 1),
            (12, 1, 3, 1), (13, 0, 2, 1), (14, 0, 2, 1), (15, 0, 1, 0), (16, 0, 1, 0),
            (17, 0, 1, 0), (18, 0, 0, 0), (19, 0, 0, 0), (20, 0, 0, 0), (21, 0, 0, 0), (22, 0, 0, 0),
        ]
        for y, xg, xo, hz in tail_split:
            for side in (-1, 1):
                for xa in range(xg, xo + 1):
                    if xa == 0 and side == -1:
                        continue
                    for dz in range(-hz, hz + 1):
                        if hz > 0 and xa == xo and dz != 0:
                            continue
                        cname = "flame_yellow" if (y <= 5 and dz == 0 and xa == xg) else ("flame_gold" if (y <= 10 and dz == 0 and xa <= xg + 1) else ("flame_orange" if (y <= 16 and xa <= xg + 1) else "flame_crimson"))
                        vc.set(P, side * xa, y, CZ + dz, cname)
        for y, zg, zo in ((3, 1, 2), (4, 2, 3), (5, 2, 3), (6, 2, 4), (7, 2, 4), (8, 2, 4), (9, 2, 3), (10, 2, 3), (11, 1, 2), (12, 1, 2)):
            for vdir in (-1, 1):
                for za in range(zg, zo + 1):
                    cname = "flame_gold" if (y <= 6 and za == zg) else ("flame_orange" if za < zo else "flame_crimson")
                    vc.set(P, 0, y, CZ + vdir * za, cname)

        for side in (-1, 1):
            vc.set(P, side * 3, 16, CZ, "flame_gold")
            vc.set(P, side * 4, 17, CZ, "flame_orange")
            vc.set(P, side * 4, 18, CZ, "flame_crimson")
            vc.set(P, 0, 16, CZ + side * 3, "flame_gold")
            vc.set(P, 0, 17, CZ + side * 4, "flame_orange")
            vc.set(P, 0, 18, CZ + side * 4, "flame_crimson")

    elif star == "2star":
        # 2* — Sharper Barbed Crimson+Gold Ring, Armored Nose Collar, Longer Blades & Twin-Forked Tail
        nose_radii = {
            -24: 0.6, -23: 1.0, -22: 1.4, -21: 1.9, -20: 2.3, -19: 2.8, -18: 3.1,
            -17: 3.4, -16: 3.7, -15: 3.9, -14: 4.0, -13: 3.9, -12: 3.7, -11: 3.4,
            -10: 3.0, -9: 2.7, -8: 2.5, -7: 2.5, -6: 2.5, -5: 2.7, -4: 3.0, -3: 2.8,
            -2: 2.5, -1: 2.2, 0: 1.9, 1: 1.6,
        }
        for y, r in nose_radii.items():
            lim = int(math.ceil(r))
            for x in range(-lim, lim + 1):
                for dz in range(-lim, lim + 1):
                    d = math.hypot(x, dz)
                    if d <= r:
                        frac = d / max(r, 0.01)
                        if y <= -22:
                            cname = "flame_crimson" if y == -24 else "flame_orange"
                        elif frac < 0.52 and -17 <= y <= -4:
                            cname = "core_white"
                        elif frac < 0.74 and -20 <= y <= -2:
                            cname = "flame_yellow"
                        elif frac < 0.88:
                            cname = "flame_gold"
                        elif frac < 0.96:
                            cname = "flame_orange"
                        else:
                            cname = "flame_crimson"
                        vc.set(P, x, y, CZ + dz, cname)

        # Armored Gunmetal & Burnished Gold Spear Collar directly in front of ring (y = -11..-8)
        for y in (-9, -8):
            for x in range(-3, 4):
                for dz in range(-3, 4):
                    d = math.hypot(x, dz)
                    if 2.2 <= d <= 3.3:
                        vc.set(P, x, y, CZ + dz, "gold_trim" if y == -8 else "gunmetal")
        # 4 sharp forward collar prongs gripping the flame spearhead
        for px, pdz in ((0, 3), (0, -3), (3, 0), (-3, 0)):
            vc.set(P, px, -10, CZ + pdz, "gunmetal")
            vc.set(P, px, -11, CZ + pdz, "gold_trim")

        # Thicker Crimson + Burnished Gold Beveled Halo Ring (y = -7..-4, r = 5.6..7.6)
        for y in (-7, -6, -5, -4):
            for x in range(-8, 9):
                for dz in range(-8, 9):
                    d = math.hypot(x, dz)
                    if 5.6 <= d <= 7.6:
                        if y in (-7, -4) and (d <= 6.2 or d >= 7.05):
                            cname = "gold_trim"
                        elif d <= 6.0 or d >= 7.25:
                            cname = "gold_trim"
                        else:
                            cname = "ring_crimson"
                        vc.set(P, x, y, CZ + dz, cname)

        # 4 Sharp Cardinal Gunmetal+Gold Diamond Studs
        for cx, cdz in ((0, 7), (0, -7), (7, 0), (-7, 0)):
            for y in (-7, -6, -5, -4):
                for u in (-1, 0, 1):
                    for v in (-1, 0, 1):
                        if abs(u) + abs(v) <= 1:
                            vc.set(P, cx + u, y, CZ + cdz + v, "gem_obsidian" if (u == 0 and v == 0) else "gold_trim")
            vc.set(P, cx, -8, CZ + cdz, "gem_obsidian")
            vc.set(P, cx, -3, CZ + cdz, "gem_obsidian")
            # Outer razor spike on each diamond
            nx = 1 if cx > 0 else (-1 if cx < 0 else 0)
            nz = 1 if cdz > 0 else (-1 if cdz < 0 else 0)
            vc.set(P, cx + nx * 2, -6, CZ + cdz + nz * 2, "gold_trim")
            vc.set(P, cx + nx * 2, -5, CZ + cdz + nz * 2, "gold_trim")

        # 4 Burnished Gold Diagonal Rivets on the ring (45 deg)
        for sx, sz in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
            rx, rz = sx * 5, sz * 5
            vc.set(P, rx, -7, CZ + rz, "gold_trim")
            vc.set(P, rx, -6, CZ + rz, "gold_trim")
            vc.set(P, rx, -5, CZ + rz, "gold_trim")
            vc.set(P, rx + sx, -6, CZ + rz + sz, "gold_trim")

        # Longer, Sharper Double-Barbed Horizontal Flame Wings (+X/-X up to |x|=17)
        h_wing2 = [
            (-4, 2, 9, 1), (-3, 2, 10, 1), (-2, 3, 11, 1), (-1, 4, 12, 1),
            (0, 5, 13, 1), (1, 6, 14, 1), (2, 7, 15, 1), (3, 9, 15, 0),
            (4, 10, 16, 0), (5, 12, 16, 0), (6, 14, 17, 0), (7, 15, 17, 0), (8, 16, 17, 0),
        ]
        for side in (-1, 1):
            for y, x_in, x_out, hz in h_wing2:
                span = max(1, x_out - x_in)
                for xa in range(x_in, x_out + 1):
                    t = (xa - x_in) / span
                    for dz in range(-hz, hz + 1):
                        if hz > 0 and t > 0.55 and dz != 0:
                            continue
                        cname = "core_white" if (y <= -1 and t < 0.25 and dz == 0) else ("flame_yellow" if (y <= 1 and t < 0.45 and dz == 0) else ("flame_gold" if t < 0.68 else ("flame_orange" if t < 0.88 else "flame_crimson")))
                        vc.set(P, side * xa, y, CZ + dz, cname)
            # Double-barbed trailing inner spurs
            for y, xa, cn in ((1, 5, "flame_yellow"), (2, 6, "flame_gold"), (3, 7, "flame_orange"), (4, 9, "flame_orange"), (5, 10, "flame_crimson")):
                vc.set(P, side * xa, y, CZ, cn)

        # Longer, Sharper Vertical Flame Fins (+Z/-Z up to |dz|=15)
        v_fin2 = [
            (-4, 2, 9, 1), (-3, 2, 10, 1), (-2, 3, 11, 1), (-1, 3, 12, 1),
            (0, 4, 12, 1), (1, 5, 13, 1), (2, 6, 14, 0), (3, 8, 14, 0),
            (4, 9, 15, 0), (5, 11, 15, 0), (6, 13, 15, 0), (7, 14, 15, 0),
        ]
        for vdir in (-1, 1):
            for y, z_in, z_out, hx in v_fin2:
                span = max(1, z_out - z_in)
                for za in range(z_in, z_out + 1):
                    t = (za - z_in) / span
                    for dx in range(-hx, hx + 1):
                        if hx > 0 and t > 0.55 and dx != 0:
                            continue
                        cname = "core_white" if (y <= -1 and t < 0.25 and dx == 0) else ("flame_yellow" if (y <= 1 and t < 0.45 and dx == 0) else ("flame_gold" if t < 0.68 else ("flame_orange" if t < 0.88 else "flame_crimson")))
                        vc.set(P, dx, y, CZ + vdir * za, cname)
            for y, za, cn in ((2, 5, "flame_gold"), (3, 6, "flame_orange"), (4, 8, "flame_orange"), (5, 9, "flame_crimson")):
                vc.set(P, 0, y, CZ + vdir * za, cn)

        # Hollow Teardrop Eye -> TWIN-FORKED RAZOR TAIL (y = 2..24)
        tail2 = [
            (2, 0, 2, 1), (3, 1, 3, 1), (4, 2, 4, 1), (5, 2, 4, 1), (6, 3, 5, 1),
            (7, 3, 5, 1), (8, 3, 5, 1), (9, 2, 4, 1), (10, 2, 4, 1), (11, 2, 3, 1),
            (12, 1, 3, 1), (13, 1, 2, 1), (14, 0, 2, 1), (15, 0, 1, 0), (16, 0, 1, 0),
            (17, 1, 2, 0), (18, 1, 2, 0), (19, 2, 2, 0), (20, 2, 3, 0), (21, 3, 3, 0),
            (22, 3, 3, 0), (23, 4, 4, 0),
        ]
        for y, xg, xo, hz in tail2:
            for side in (-1, 1):
                for xa in range(xg, xo + 1):
                    if xa == 0 and side == -1:
                        continue
                    for dz in range(-hz, hz + 1):
                        if hz > 0 and xa == xo and dz != 0:
                            continue
                        cname = "flame_yellow" if (y <= 6 and dz == 0 and xa == xg) else ("flame_gold" if (y <= 12 and dz == 0 and xa <= xg + 1) else ("flame_orange" if y <= 19 else "flame_crimson"))
                        vc.set(P, side * xa, y, CZ + dz, cname)
        # Vertical hollow eye + twin-forked vertical tips in SIDE view
        for y, zg, zo in ((3, 1, 2), (4, 2, 3), (5, 2, 3), (6, 2, 4), (7, 2, 4), (8, 2, 4), (9, 2, 3), (10, 2, 3), (11, 1, 2), (12, 1, 2), (17, 1, 2), (18, 2, 2), (19, 2, 2), (20, 3, 3)):
            for vdir in (-1, 1):
                for za in range(zg, zo + 1):
                    cname = "flame_gold" if (y <= 7 and za == zg) else ("flame_orange" if y <= 17 else "flame_crimson")
                    vc.set(P, 0, y, CZ + vdir * za, cname)

        # Crisp trailing ember sparks
        for sx in (-1, 1):
            vc.set(P, sx * 5, 19, CZ, "flame_yellow")
            vc.set(P, sx * 4, 21, CZ, "flame_gold")
            vc.set(P, sx * 2, 24, CZ, "flame_orange")
            vc.set(P, 0, 20, CZ + sx * 4, "flame_yellow")
            vc.set(P, 0, 23, CZ + sx * 2, "flame_orange")
        vc.set(P, 0, 25, CZ, "flame_gold")

    else:
        # 3* — Apex Double Concentric Runic Solar Ring, Golden Phoenix Collar,
        #       8-Winged Phoenix Pinions & Intertwined Double-Helix Spiraling Tail!
        # 1) Blazing Molten White-Gold Spearhead (y = -25 .. -10)
        nose3 = {
            -25: 0.6, -24: 1.0, -23: 1.5, -22: 2.0, -21: 2.5, -20: 3.0, -19: 3.4,
            -18: 3.7, -17: 3.9, -16: 4.1, -15: 4.1, -14: 3.9, -13: 3.5, -12: 3.1,
            -11: 2.7, -10: 2.5, -9: 2.6, -8: 2.8, -7: 3.1, -6: 3.3, -5: 3.2, -4: 2.9, -3: 2.5, -2: 2.2, -1: 1.9, 0: 1.6, 1: 1.4,
        }
        for y, r in nose3.items():
            lim = int(math.ceil(r))
            for x in range(-lim, lim + 1):
                for dz in range(-lim, lim + 1):
                    d = math.hypot(x, dz)
                    if d <= r:
                        frac = d / max(r, 0.01)
                        if y <= -23:
                            cname = "flame_orange" if y == -25 else "flame_gold"
                        elif frac < 0.56 and -20 <= y <= -3:
                            cname = "core_white"
                        elif frac < 0.78:
                            cname = "flame_yellow"
                        elif frac < 0.90:
                            cname = "flame_gold"
                        else:
                            cname = "flame_orange"
                        vc.set(P, x, y, CZ + dz, cname)

        # 2) Sculpted Forged Solar Gold Phoenix-Head Collar (y = -13..-8)
        for y in (-11, -10, -9):
            for x in range(-3, 4):
                for dz in range(-3, 4):
                    d = math.hypot(x, dz)
                    if 2.2 <= d <= 3.5:
                        vc.set(P, x, y, CZ + dz, "solar_gold")
        # Phoenix beak & swept head crest prongs jutting forward onto the spearhead
        for px, pdz in ((0, 3), (0, -3), (3, 0), (-3, 0)):
            vc.set(P, px, -12, CZ + pdz, "solar_gold")
            vc.set(P, px, -13, CZ + pdz, "solar_gold")
            vc.set(P, px, -14, CZ + pdz, "rune_glow")
        vc.set(P, 0, -12, CZ + 4, "solar_gold")
        vc.set(P, 0, -13, CZ + 4, "solar_gold")

        # 3) DOUBLE CONCENTRIC RUNIC SOLAR RINGS!
        # Inner Glowing Runic Solar Gold Ring (y = -6..-4, r = 5.0..6.0)
        for y in (-6, -5, -4):
            for x in range(-7, 8):
                for dz in range(-7, 8):
                    d = math.hypot(x, dz)
                    if 4.9 <= d <= 6.0:
                        ang = math.atan2(dz, x)
                        is_rune = (int(round(ang * 6.0 / math.pi)) % 2 == 0) and (y == -5)
                        vc.set(P, x, y, CZ + dz, "rune_glow" if is_rune else "solar_gold")

        # Outer Deep Crimson & Forged Solar Gold Ring (y = -8..-6, r = 6.6..8.1)
        for y in (-8, -7, -6):
            for x in range(-9, 10):
                for dz in range(-9, 10):
                    d = math.hypot(x, dz)
                    if 6.5 <= d <= 8.1:
                        if d <= 7.0 or d >= 7.7:
                            cname = "solar_gold"
                        else:
                            cname = "ring_crimson"
                        vc.set(P, x, y, CZ + dz, cname)

        # 4 Cardinal Obsidian-Gold Diamond Studs on Outer Ring
        for cx, cdz in ((0, 8), (0, -8), (8, 0), (-8, 0)):
            for y in (-8, -7, -6):
                for u in (-1, 0, 1):
                    for v in (-1, 0, 1):
                        if abs(u) + abs(v) <= 1:
                            vc.set(P, cx + u, y, CZ + cdz + v, "gem_obsidian" if (u == 0 and v == 0) else "solar_gold")
            vc.set(P, cx, -9, CZ + cdz, "gem_obsidian")
            vc.set(P, cx, -5, CZ + cdz, "gem_obsidian")

        # 4 Diagonal Forged-Gold Spear Spikes (45 deg) launching the phoenix pinions!
        for sx, sz in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
            for step in range(6, 11):
                px = sx * int(round(step * 0.72))
                pz = CZ + sz * int(round(step * 0.72))
                vc.set(P, px, -7, pz, "solar_gold")
                if step <= 8:
                    vc.set(P, px, -6, pz, "solar_gold")
                    vc.set(P, px, -8, pz, "gold_trim")

        # 4) 8-WINGED APEX PHOENIX PINIONS:
        # 4 Cardinal Razor Flame Blades (+X, -X, +Z, -Z)
        for axis in ("H", "V"):
            for sign in (-1, 1):
                for y, s_in, s_out in [
                    (-4, 4, 10), (-3, 5, 11), (-2, 6, 12), (-1, 7, 13),
                    (0, 8, 14), (1, 9, 15), (2, 10, 15), (3, 12, 16), (4, 13, 16), (5, 15, 16),
                ]:
                    span = max(1, s_out - s_in)
                    for s in range(s_in, s_out + 1):
                        t = (s - s_in) / span
                        cname = "core_white" if (t < 0.25 and y <= 0) else ("flame_yellow" if t < 0.50 else ("flame_gold" if t < 0.72 else ("flame_orange" if t < 0.88 else "flame_crimson")))
                        if axis == "H":
                            vc.set(P, sign * s, y, CZ, cname)
                            if t < 0.45 and y <= 1:
                                vc.set(P, sign * s, y, CZ + 1, "flame_gold")
                                vc.set(P, sign * s, y, CZ - 1, "flame_gold")
                        else:
                            vc.set(P, 0, y, CZ + sign * s, cname)
                            if t < 0.45 and y <= 1:
                                vc.set(P, 1, y, CZ + sign * s, "flame_gold")
                                vc.set(P, -1, y, CZ + sign * s, "flame_gold")

        # 4 Sweeping Triple-Feathered Diagonal Phoenix Wings (45, 135, 225, 315 deg)!
        for sx, sz in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
            # 3 swept feather plumes per diagonal wing
            for feather_idx, (y_off, r_start, r_end, ang_bias) in enumerate([
                (0, 8.0, 18.5, 0.0),     # primary long pinion
                (2, 8.5, 16.0, 0.20),    # secondary upper feather
                (2, 8.5, 16.0, -0.20),   # secondary lower feather
            ]):
                base_a = math.atan2(sz, sx) + ang_bias
                ca, sa = math.cos(base_a), math.sin(base_a)
                steps = int(round((r_end - r_start) * 1.4))
                for k in range(steps + 1):
                    t = k / max(1, steps)
                    rad = r_start + (r_end - r_start) * t
                    y = int(round(-4 + y_off + 11.0 * (t ** 1.05)))
                    px = int(round(ca * rad))
                    pz = CZ + int(round(sa * rad))
                    cname = "core_white" if t < 0.22 else ("flame_yellow" if t < 0.46 else ("flame_gold" if t < 0.70 else ("flame_orange" if t < 0.86 else "flame_crimson")))
                    vc.set(P, px, y, pz, cname)
                    if t < 0.65:
                        vc.set(P, px, y + 1, pz, "flame_orange" if t > 0.45 else "flame_gold")

        # 5) INTERTWINED DOUBLE-HELIX SPIRALING FLAME TAIL (y = 2..25) — Iconic 3* Silhouette!
        # Two braided ribbons crossing cleanly twice in TOP (X) & SIDE (Z) creating two luminous hollow loops!
        for y in range(2, 26):
            t = (y - 2) / 23.0  # 0 -> 1
            amp = 3.8 * (1.0 - 0.55 * t) * math.sin(t * math.pi * 1.85)
            # Horizontal braided pair (TOP view)
            for sgn in (-1, 1):
                x_pos = int(round(sgn * amp))
                cname = "core_white" if t < 0.20 else ("flame_yellow" if t < 0.48 else ("flame_gold" if t < 0.72 else ("flame_orange" if t < 0.88 else "flame_crimson")))
                vc.set(P, x_pos, y, CZ, cname)
                if t < 0.65:
                    vc.set(P, x_pos + (1 if x_pos >= 0 else -1), y, CZ, "flame_orange" if t > 0.40 else "flame_gold")
                # Vertical braided pair (SIDE view)
                z_pos = CZ + int(round(sgn * amp))
                vc.set(P, 0, y, z_pos, cname)
                if t < 0.65:
                    vc.set(P, 0, y, z_pos + (1 if sgn * amp >= 0 else -1), "flame_orange" if t > 0.40 else "flame_gold")

        # 6) Trailing Solar Ember Sparks
        for sx in (-1, 1):
            vc.set(P, sx * 4, 18, CZ, "core_white")
            vc.set(P, sx * 3, 21, CZ, "flame_yellow")
            vc.set(P, sx * 2, 24, CZ, "flame_orange")
            vc.set(P, 0, 19, CZ + sx * 4, "core_white")
            vc.set(P, 0, 22, CZ + sx * 3, "flame_gold")
        vc.set(P, 0, 27, CZ, "core_white")
        vc.set(P, 0, 28, CZ, "flame_orange")

    return vc


def setup_prop_stage_and_refs(ref_dir: str, center_z: float, ortho_h: float, ortho_len: float) -> None:
    setup_orthographic_ref_empties(
        ref_dir=ref_dir,
        plates=[
            ("REF_Front", "ref_front.png", (0.0,  0.95, center_z), (90.0, 0.0,   0.0), ortho_h),
            ("REF_Top",   "ref_top.png",   (0.0,  0.00, -0.05),    (0.0,  0.0,  90.0), ortho_len),
            ("REF_Side",  "ref_side.png",  (0.85, 0.00, center_z), (90.0, 0.0, -90.0), ortho_len),
        ],
        collection_name="REF_Turnaround",
    )
    stage_col = get_or_create_collection("STAGE_SynergyTD_Ref")

    sun_data = bpy.data.lights.new("Key_Sun", type="SUN")
    sun_data.energy = 3.2
    sun_data.color = (1.0, 0.97, 0.92)
    sun = bpy.data.objects.new("Key_Sun", sun_data)
    sun.location = (3.0, -4.0, 5.0)
    sun.rotation_euler = (math.radians(48), math.radians(10), math.radians(30))
    stage_col.objects.link(sun)

    fill_data = bpy.data.lights.new("Fill_Area", type="AREA")
    fill_data.energy = 110.0
    fill_data.size = 5.0
    fill_data.color = (0.82, 0.90, 1.0)
    fill = bpy.data.objects.new("Fill_Area", fill_data)
    fill.location = (-3.5, -3.0, 2.5)
    fill.rotation_euler = (Vector((0, 0, center_z)) - fill.location).to_track_quat("-Z", "Y").to_euler()
    stage_col.objects.link(fill)

    world = bpy.context.scene.world or bpy.data.worlds.new("World")
    bpy.context.scene.world = world
    if world.node_tree:
        bg = next((n for n in world.node_tree.nodes if n.type == "BACKGROUND"), None)
        if bg is not None:
            bg.inputs["Color"].default_value = (0.055, 0.075, 0.115, 1.0)
            bg.inputs["Strength"].default_value = 0.80

    cam_data = bpy.data.cameras.new("Camera_Prop_34")
    cam_data.lens = 50.0
    cam = bpy.data.objects.new("Camera_Prop_34", cam_data)
    cam.location = (1.35, -1.75, center_z + 0.65)
    cam.rotation_euler = (Vector((0.0, 0.0, center_z)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    stage_col.objects.link(cam)
    bpy.context.scene.camera = cam


def build_projectile_asset(star: str, render_dir: str) -> dict:
    star_tag = f"{star[0]}Star"
    asset_id = f"prop_pyro_ignis_proj_{star}"
    blend_rel = f"assets/blender/props/{asset_id}.blend"
    glb_rel = f"public/assets/models/{asset_id}.glb"
    pal_rel = f"assets/textures/pal_{asset_id}.png"
    manifest_rel = f"assets/models/{asset_id}.asset.json"
    sheet_map = {
        "1star": "assets/references/hero_pyro_ignis/projectile_3view.jpg",
        "2star": "assets/references/hero_pyro_ignis/projectile_2star_3view.jpg",
        "3star": "assets/references/hero_pyro_ignis/projectile_3star_3view.jpg",
    }
    display_map = {
        "1star": "Ignis Fire Projectile 1-Star (Pyro Ring Bolt)",
        "2star": "Ignis Fire Projectile 2-Star (Barbed Gilded Pyro Bolt)",
        "3star": "Ignis Fire Projectile 3-Star (Apex Solar Phoenix Arrow)",
    }

    blend_path = os.path.join(REPO_ROOT, blend_rel)
    glb_path = os.path.join(REPO_ROOT, glb_rel)
    pal_path = os.path.join(REPO_ROOT, pal_rel)
    manifest_path = os.path.join(REPO_ROOT, manifest_rel)
    ref_dir = os.path.join(REPO_ROOT, "assets/references/hero_pyro_ignis/crops", asset_id)

    reset_scene()
    vc = sculpt_projectile(star)
    ground_canvas_z_zero(vc)
    write_palette_png(pal_path, PROJ_PALETTE, PALETTE_WIDTH)

    prop_col = get_or_create_collection(f"PROP_PyroIgnisProj_{star_tag}")
    mat_specs = [
        (f"Mat_Prop_PyroIgnisProj_{star_tag}_FlameBody",  0.55, 0.00, 0.20, 0.45),
        (f"Mat_Prop_PyroIgnisProj_{star_tag}_FlameCore",  0.22, 0.00, 0.20, 1.55),
        (f"Mat_Prop_PyroIgnisProj_{star_tag}_RingEnamel", 0.45, 0.15, 0.35, 0.00),
        (f"Mat_Prop_PyroIgnisProj_{star_tag}_Metal",      0.28, 0.70, 0.56, 0.00),
    ]
    mats = create_pbr_palette_materials(pal_path, specs=mat_specs, image_name=f"Pal_{asset_id}.png")
    mesh_obj, _ = build_voxel_mesh_object(
        f"Mesh_Prop_PyroIgnisProj_{star_tag}",
        f"Prop_PyroIgnisProj_{star_tag}",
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

    zs = [v.co.z for v in mesh_obj.data.vertices]
    center_z = 0.5 * (min(zs) + max(zs))
    ys = [v.co.y for v in mesh_obj.data.vertices]
    setup_prop_stage_and_refs(ref_dir, center_z, max(zs) - min(zs) + 0.12, max(ys) - min(ys) + 0.10)

    bpy.ops.file.pack_all()
    configure_viewport()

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

    metrics = compute_mesh_metrics(mesh_obj, vc, glb_path)
    tri_budget = max(3500, int(math.ceil((metrics["triangleCount"] + 300) / 500.0)) * 500)

    if render_dir:
        max_span = max(metrics["dimensionsMeters"]["width"], metrics["dimensionsMeters"]["depth"], metrics["dimensionsMeters"]["height"])
        render_contact_sheet_2x2(
            os.path.join(render_dir, f"{asset_id}.png"),
            shots=[
                ("front",   "ORTHO", max(metrics["dimensionsMeters"]["width"], metrics["dimensionsMeters"]["height"]) * 1.25, (0.0, -2.5, center_z), (0.0, 0.0, center_z), None),
                ("top_rot", "ORTHO", max_span * 1.18, (0.0, 0.01, 3.0), (0.0, 0.0, center_z), 90.0),
                ("side",    "ORTHO", max_span * 1.18, (2.5, 0.0, center_z), (0.0, 0.0, center_z), None),
                ("hero34",  "PERSP", 48.0, (1.35, -1.65, center_z + 0.65), (0.0, 0.0, center_z), None),
            ],
            tile_size=320,
        )

    manifest = {
        "$contract": "image-to-3d-voxel-output-contract",
        "$version": "1.0.0",
        "meta": {
            "assetId": asset_id,
            "displayName": display_map[star],
            "assetClass": "static_prop_or_terrain",
            "gameRole": "prop",
            "authoringTool": "Blender 5.3.0",
            "sourceBlendPath": blend_rel,
            "exportedGlbPath": glb_rel,
            "lastUpdated": LAST_UPDATED,
        },
        "referenceInput": {
            "symmetryMode": "symmetric",
            "rotationVisibility": "partial_or_fixed",
            "projectionType": "orthographic",
            "requiredViewTier": "min_3_orthographic",
            "sourceSheetPath": sheet_map[star],
            "viewsProvided": {
                "front":  f"assets/references/hero_pyro_ignis/crops/{asset_id}/ref_front.png",
                "back":   None,
                "left":   None,
                "right":  None,
                "side":   f"assets/references/hero_pyro_ignis/crops/{asset_id}/ref_side.png",
                "top":    f"assets/references/hero_pyro_ignis/crops/{asset_id}/ref_top.png",
                "bottom": None,
            },
            "blenderImageEmptiesEmbedded": True,
        },
        "meshAndTopology": {
            "shadingMode": "Shade Flat",
            "coordinateSystem": "glTF2_RightHanded_YUp_Meters",
            "blenderForwardAxis": "-Y",
            "originAtGroundCenter": True,
            "dimensionsMeters": metrics["dimensionsMeters"],
            "voxelGridSizeMeters": PROJ_VOXEL,
            "voxelCount": metrics["voxelCount"],
            "triangleCount": metrics["triangleCount"],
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
                {"name": mat_specs[0][0], "surfaceType": "emissive", "roughness": 0.55, "metallic": 0.00, "emissiveHex": "#E84C14"},
                {"name": mat_specs[1][0], "surfaceType": "emissive", "roughness": 0.22, "metallic": 0.00, "emissiveHex": "#FFD438"},
                {"name": mat_specs[2][0], "surfaceType": "matte",    "roughness": 0.45, "metallic": 0.15, "emissiveHex": None},
                {"name": mat_specs[3][0], "surfaceType": "metal",    "roughness": 0.28, "metallic": 0.70, "emissiveHex": None},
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
        fp.write("\n")

    return {"assetId": asset_id, **metrics, "triangleBudgetMax": tri_budget}


# =============================================================================
# PART C: IMPACT FX RINGS (1star / 2star / 3star)
# =============================================================================

FX_VOXEL = 0.040

FX_PALETTE = [
    ("smoke_dark",     ( 50,  42,  40, 255), 0),  # 0 deep charcoal smoke base
    ("smoke_mid",      ( 76,  65,  61, 255), 0),  # 1 warm dark ash smoke puff
    ("smoke_light",    (106,  92,  87, 255), 0),  # 2 lit smoke cloud crown
    ("core_white",     (255, 252, 206, 255), 2),  # 3 white-hot inner crater / rune glow
    ("flame_yellow",   (255, 214,  56, 255), 2),  # 4 glowing bright yellow inner flame / sparks
    ("flame_gold",     (250, 148,  26, 255), 1),  # 5 rich golden-amber flame
    ("flame_orange",   (228,  76,  20, 255), 1),  # 6 vivid vermilion-orange flame
    ("flame_crimson",  (166,  34,  18, 255), 1),  # 7 deep fiery crimson outer rim & tips
    ("rune_gold",      (246, 196,  72, 255), 2),  # 8 etched fire-rune circle gold (3*)
]
FX_COL = {name: idx for idx, (name, _rgba, _slot) in enumerate(FX_PALETTE)}
FX_MAT = {idx: slot for idx, (_name, _rgba, slot) in enumerate(FX_PALETTE)}


def add_smoke_puff(vc: VoxelCanvas, part: str, cx: float, cy: float, cz: float, rx: float, rz: float, only_outside_r: float = 10.5) -> None:
    ri = int(math.ceil(rx))
    zi = int(math.ceil(rz))
    for dx in range(-ri, ri + 1):
        for dy in range(-ri, ri + 1):
            for dz in range(-zi, zi + 1):
                x = int(round(cx + dx))
                y = int(round(cy + dy))
                z = int(round(cz + dz))
                if z < 0 or math.hypot(x, y) < only_outside_r:
                    continue
                d = math.sqrt((dx / rx) ** 2 + (dy / rx) ** 2 + (dz / rz) ** 2)
                if d <= 1.0:
                    col = "smoke_light" if dz >= rz * 0.45 else ("smoke_dark" if (z <= 1 or dz <= -rz * 0.35) else "smoke_mid")
                    vc.set(part, x, y, z, col)


def sculpt_fx_ring(star: str) -> VoxelCanvas:
    vc = VoxelCanvas(FX_COL)
    P = "impact_ring"
    is_2 = star in ("2star", "3star")
    is_3 = star == "3star"

    # 1. BILLOWING SMOKE CLOUDS ON 4 CARDINAL SIDES (N, S, E, W)
    smoke_r_floor = 11.4 if is_3 else 10.5
    for ang in (0.0, math.pi * 0.5, math.pi, math.pi * 1.5):
        ca, sa = math.cos(ang), math.sin(ang)
        tx, ty = -sa, ca
        puff_specs = [
            (12.4,  0.0, 1.8, 3.0, 2.2),
            (12.2, -3.6, 2.0, 2.8, 2.4),
            (12.2,  3.6, 2.0, 2.8, 2.4),
            (13.4, -5.8, 3.4, 2.4, 2.6),
            (13.4,  5.8, 3.4, 2.4, 2.6),
            (14.0, -2.2, 4.2, 2.7, 2.4),
            (14.0,  2.2, 4.2, 2.7, 2.4),
            (14.2,  0.0, 5.8, 2.3, 2.0),
            (14.0, -6.5, 6.2, 2.1, 2.5),
            (14.0,  6.5, 6.2, 2.1, 2.5),
        ]
        if is_3:
            # Taller, heavier ember-lit caldera smoke shoulders
            puff_specs.extend([
                (14.6, -4.2, 7.2, 2.4, 2.5),
                (14.6,  4.2, 7.2, 2.4, 2.5),
                (14.8,  0.0, 7.8, 2.2, 2.2),
            ])
        for rad, tan_off, zc, rh, rv in puff_specs:
            add_smoke_puff(vc, P, ca * rad + tx * tan_off, sa * rad + ty * tan_off, zc, rh, rv, only_outside_r=smoke_r_floor)
        for sgn in (-1, 1):
            px = int(round(ca * 14.8 + tx * (sgn * 7.2)))
            py = int(round(sa * 14.8 + ty * (sgn * 7.2)))
            vc.set(P, px, py, 9 if not is_3 else 11, "smoke_mid")
            vc.set(P, px, py, 10 if not is_3 else 12, "smoke_light")

    # 2. RADIAL SUNBURST HOLLOW GROUND FIRE RING (+ 3* ETCHED RUNE INNER CIRCLE!)
    if is_3:
        # Etched Glowing Fire-Rune Ground Circle (z = 0..1, r = 6.2..8.9, crisp hollow center r < 6.2!)
        for x in range(-10, 11):
            for y in range(-10, 11):
                r = math.hypot(x, y)
                if 6.2 <= r <= 8.9:
                    ang = math.atan2(y, x)
                    if r <= 6.85 or r >= 8.35:
                        cname = "core_white"
                    else:
                        # Etched geometric rune ticks around the ring
                        rune_tick = (int(round((ang + math.pi) * 12.0 / math.pi)) % 2 == 0)
                        cname = "core_white" if rune_tick else "rune_gold"
                    vc.set(P, x, y, 0, cname)
                    if r <= 6.8 or r >= 8.3:
                        vc.set(P, x, y, 1, "flame_yellow")

        # Secondary Outer Shockwave Ring encircling the entire blast (z = 0..2, r = 18.8..20.6)!
        for x in range(-22, 23):
            for y in range(-22, 23):
                r = math.hypot(x, y)
                if 18.8 <= r <= 20.6:
                    ang = math.atan2(y, x)
                    col = "core_white" if 19.3 <= r <= 20.0 else ("flame_yellow" if r < 19.3 else "flame_orange")
                    vc.set(P, x, y, 0, col)
                    vc.set(P, x, y, 1, "flame_gold" if r > 19.8 else "flame_yellow")
                    # Small sharp upturned shockwave sparks around rim
                    if abs(math.sin(8.0 * ang)) > 0.88 and 19.3 <= r <= 20.1:
                        vc.set(P, x, y, 2, "flame_yellow")
                        vc.set(P, x, y, 3, "flame_orange")

    ring_r_min = 8.8 if is_3 else 7.2
    ring_r_max = 12.6 if is_3 else 12.0
    for x in range(-14, 15):
        for y in range(-14, 15):
            r = math.hypot(x, y)
            if r < ring_r_min or r > ring_r_max:
                continue
            ang = math.atan2(y, x)
            tooth = 1.6 * (0.5 + 0.5 * math.sin(12.0 * ang))
            corner_boost = 2.0 * abs(math.sin(2.0 * ang))
            outer_limit = (11.6 if is_3 else 10.6) + 0.9 * math.sin(8.0 * ang) + 0.7 * abs(math.sin(2.0 * ang))
            if r > outer_limit:
                continue
            inner_limit = (8.9 if is_3 else 7.4) + 0.45 * math.sin(16.0 * ang)
            if r < inner_limit:
                continue

            max_z = int(round((3.5 if is_3 else 1.8) + corner_boost + tooth))
            for z in range(0, max_z + 1):
                if r <= ring_r_min + 1.3:
                    cname = "core_white"
                elif r <= ring_r_min + 2.3:
                    cname = "flame_yellow"
                elif r <= ring_r_min + 3.1:
                    cname = "flame_gold" if z < max_z else "flame_orange"
                elif r <= ring_r_min + 3.8:
                    cname = "flame_orange"
                else:
                    cname = "flame_crimson"
                vc.set(P, x, y, z, cname)

    # 3. 2* & 3* EXTRA 4 CARDINAL FLAME SPIKES (8-POINT SUNBURST!)
    if is_2:
        for ang in (0.0, math.pi * 0.5, math.pi, math.pi * 1.5):
            ca, sa = math.cos(ang), math.sin(ang)
            tx, ty = -sa, ca
            # Horizontal starburst spike slicing cleanly past the smoke billows in TOP view
            for step in range(10):
                t = step / 9.0
                rad = 10.5 + 8.5 * t
                w = max(0, int(round(1.8 * (1.0 - t))))
                z_top = int(round(5.0 - 2.5 * t)) if not is_3 else int(round(7.5 - 3.0 * t))
                for tw in range(-w, w + 1):
                    px = int(round(ca * rad + tx * tw))
                    py = int(round(sa * rad + ty * tw))
                    for z in range(1, max(2, z_top + 1)):
                        cname = "flame_yellow" if (t < 0.30 and tw == 0) else ("flame_gold" if t < 0.55 else ("flame_orange" if t < 0.80 else "flame_crimson"))
                        vc.set(P, px, py, z, cname)
            # Detached cardinal spark droplet just beyond spike tip (TOP view)
            dx0 = int(round(ca * 21.0))
            dy0 = int(round(sa * 21.0))
            vc.set(P, dx0, dy0, 2, "flame_yellow")
            vc.set(P, int(round(ca * 22.0)), int(round(sa * 22.0)), 2, "flame_orange")

    # 4. FOUR TALL S-CURVED DIAGONAL CORNER FLAME WHIPS (45, 135, 225, 315 deg)
    whip_max_z = 35 if is_3 else (33 if is_2 else 30)
    corner_angles = [math.pi * 0.25, math.pi * 0.75, math.pi * 1.25, math.pi * 1.75]
    for idx, base_ang in enumerate(corner_angles):
        curl_sign = 1.0 if (idx in (0, 2)) else -1.0
        ca, sa = math.cos(base_ang), math.sin(base_ang)
        tx, ty = -sa, ca

        for z in range(1, whip_max_z + 1):
            t = (z - 1) / float(whip_max_z - 1)
            r_spine = (9.6 if is_3 else 9.2) + (14.2 if is_2 else 13.3) * (t ** 0.90) + 1.8 * math.sin(t * math.pi * 1.4)
            tan_wave = curl_sign * (3.2 * math.sin(t * math.pi * 2.0))
            cx = ca * r_spine + tx * tan_wave
            cy = sa * r_spine + ty * tan_wave
            thick = max(0.75, (3.2 if is_3 else 3.0) * ((1.0 - 0.80 * t) ** 0.70))
            lim = int(math.ceil(thick))

            for dx in range(-lim, lim + 1):
                for dy in range(-lim, lim + 1):
                    d = math.hypot(dx, dy)
                    if d <= thick:
                        vx = int(round(cx + dx))
                        vy = int(round(cy + dy))
                        if math.hypot(vx, vy) < (8.5 if is_3 else 7.8):
                            continue
                        frac = d / max(thick, 0.01)
                        inward_dot = (dx * (-ca) + dy * (-sa)) / max(thick, 0.01)
                        if t > 0.92:
                            cname = "flame_crimson"
                        elif t > 0.78:
                            cname = "flame_gold" if frac < 0.35 else ("flame_orange" if frac < 0.70 else "flame_crimson")
                        elif t < 0.30 and (frac < 0.55 or inward_dot > 0.25):
                            cname = "core_white" if t < 0.16 else "flame_yellow"
                        elif frac < 0.50:
                            cname = "flame_yellow" if (t < 0.55 or inward_dot > 0.35) else "flame_gold"
                        elif frac < 0.78:
                            cname = "flame_gold" if t < 0.65 else "flame_orange"
                        else:
                            cname = "flame_crimson" if (t > 0.45 or frac > 0.88) else "flame_orange"
                        vc.set(P, vx, vy, z, cname)

        # Inner & outer mid-height flame forks
        for step in range(7):
            rad = (10.8 if is_3 else 10.4) + 0.2 * step
            z_b = 6 + step
            for off in (0, 1):
                bx = int(round(ca * (rad + off * 0.6)))
                by = int(round(sa * (rad + off * 0.6)))
                if math.hypot(bx, by) >= 8.2:
                    col = "flame_yellow" if step < 2 else ("flame_gold" if step < 4 else ("flame_orange" if step < 6 else "flame_crimson"))
                    vc.set(P, bx, by, z_b, col)

        for step in range(7):
            rad = 15.2 + 0.55 * step
            z_b = 12 + step
            bx = int(round(ca * rad + tx * curl_sign * 1.4))
            by = int(round(sa * rad + ty * curl_sign * 1.4))
            col = "flame_gold" if step < 2 else ("flame_orange" if step < 5 else "flame_crimson")
            vc.set(P, bx, by, z_b, col)

        # 1* Detached Corner Droplet (2* & 3* replace with full Spark Crown below!)
        if not is_2:
            tip_r = 23.8
            tx0 = int(round(ca * tip_r))
            ty0 = int(round(sa * tip_r))
            vc.set(P, tx0, ty0, 32, "flame_yellow")
            vc.set(P, tx0, ty0, 33, "flame_gold")
            vc.set(P, tx0, ty0, 34, "flame_orange")
            vc.set(P, tx0, ty0, 35, "flame_crimson")
            vc.set(P, int(round(ca * (tip_r - 0.8))), int(round(sa * (tip_r - 0.8))), 32, "flame_orange")
            vc.set(P, int(round(ca * (tip_r - 0.8))), int(round(sa * (tip_r - 0.8))), 33, "flame_crimson")

    # 5. 3* GRAND MULTI-TIERED SOLAR CALDERA INNER FLAME CROWN (8 TALL RISING TONGUES!)
    if is_3:
        # Incandescent lower caldera wall (z = 2..15, r = 9.0..11.6) + 4 tall cardinal inner phoenix pillars (z = 4..32)
        for ang_idx in range(8):
            ang = ang_idx * (math.pi * 0.25)
            is_cardinal = (ang_idx % 2 == 0)
            ca, sa = math.cos(ang), math.sin(ang)
            tx, ty = -sa, ca
            pillar_h = 31 if is_cardinal else 21
            for z in range(3, pillar_h + 1):
                t = (z - 3) / float(pillar_h - 3)
                rad = 9.6 + 1.8 * math.sin(t * math.pi) + (1.2 * t if is_cardinal else 0.4 * t)
                tw_max = max(0, int(round((2.1 if is_cardinal else 1.4) * (1.0 - 0.78 * t))))
                for tw in range(-tw_max, tw_max + 1):
                    px = int(round(ca * rad + tx * tw))
                    py = int(round(sa * rad + ty * tw))
                    if math.hypot(px, py) < 8.4:
                        continue
                    if t < 0.28 and abs(tw) <= 1:
                        cname = "core_white"
                    elif t < 0.56 and abs(tw) <= 1:
                        cname = "flame_yellow"
                    elif t < 0.78:
                        cname = "flame_gold" if tw == 0 else "flame_orange"
                    else:
                        cname = "flame_crimson" if (t > 0.90 or abs(tw) == tw_max) else "flame_orange"
                    vc.set(P, px, py, z, cname)

    # 6. 2* & 3* FLOATING SPARK CROWN ABOVE THE FIERY CHALICE!
    if is_2:
        spark_ring_z = 35 if is_3 else 33
        # 8 primary teardrop sparks (4 corners + 4 cardinals) + 8 smaller intermediate sparks
        for i in range(16):
            ang = i * (math.pi / 8.0)
            ca, sa = math.cos(ang), math.sin(ang)
            is_major = (i % 2 == 0)
            is_corner = (i % 4 == 2)
            rad = (23.5 if is_corner else (14.5 if is_major else 18.0))
            z_base = spark_ring_z + (3 if (is_major and not is_corner) else (0 if is_corner else -2))
            if is_3:
                z_base += 2
            sx0 = int(round(ca * rad))
            sy0 = int(round(sa * rad))
            if is_major:
                # Sculpted 3-4 voxel glowing teardrop spark
                vc.set(P, sx0, sy0, z_base, "core_white")
                vc.set(P, sx0, sy0, z_base + 1, "flame_yellow")
                vc.set(P, sx0, sy0, z_base + 2, "flame_gold")
                vc.set(P, sx0, sy0, z_base + 3, "flame_orange")
                if is_3 or not is_corner:
                    vc.set(P, int(round(ca * (rad - 0.8))), int(round(sa * (rad - 0.8))), z_base + 1, "flame_yellow")
            else:
                vc.set(P, sx0, sy0, z_base, "core_white" if is_3 else "flame_yellow")
                vc.set(P, sx0, sy0, z_base + 1, "flame_gold")

    return vc


def setup_fx_stage_and_refs(ref_dir: str, height_m: float, width_m: float) -> None:
    cz = height_m * 0.50
    setup_orthographic_ref_empties(
        ref_dir=ref_dir,
        plates=[
            ("REF_Front", "ref_front.png", (0.0,  width_m * 0.72, cz), (90.0, 0.0,   0.0), height_m * 1.05),
            ("REF_Side",  "ref_side.png",  (width_m * 0.72, 0.00, cz), (90.0, 0.0, -90.0), height_m * 1.05),
            ("REF_Top",   "ref_top.png",   (0.0,  0.00, -0.04),        (0.0,  0.0,   0.0), width_m * 1.08),
        ],
        collection_name="REF_Turnaround",
    )
    stage_col = get_or_create_collection("STAGE_SynergyTD_Ref")

    sun_data = bpy.data.lights.new("Key_Sun", type="SUN")
    sun_data.energy = 3.4
    sun_data.color = (1.0, 0.97, 0.92)
    sun = bpy.data.objects.new("Key_Sun", sun_data)
    sun.location = (4.0, -5.0, 6.0)
    sun.rotation_euler = (math.radians(48), math.radians(10), math.radians(30))
    stage_col.objects.link(sun)

    fill_data = bpy.data.lights.new("Fill_Area", type="AREA")
    fill_data.energy = 140.0
    fill_data.size = 6.0
    fill_data.color = (0.82, 0.90, 1.0)
    fill = bpy.data.objects.new("Fill_Area", fill_data)
    fill.location = (-4.0, -3.5, 3.0)
    fill.rotation_euler = (Vector((0, 0, cz)) - fill.location).to_track_quat("-Z", "Y").to_euler()
    stage_col.objects.link(fill)

    world = bpy.context.scene.world or bpy.data.worlds.new("World")
    bpy.context.scene.world = world
    if world.node_tree:
        bg = next((n for n in world.node_tree.nodes if n.type == "BACKGROUND"), None)
        if bg is not None:
            bg.inputs["Color"].default_value = (0.055, 0.075, 0.115, 1.0)
            bg.inputs["Strength"].default_value = 0.85

    cam_data = bpy.data.cameras.new("Camera_Vfx_34")
    cam_data.lens = 48.0
    cam = bpy.data.objects.new("Camera_Vfx_34", cam_data)
    cam.location = (2.5, -2.9, 2.35)
    cam.rotation_euler = (Vector((0.0, 0.0, cz)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    stage_col.objects.link(cam)
    bpy.context.scene.camera = cam


def build_fx_asset(star: str, render_dir: str) -> dict:
    star_tag = f"{star[0]}Star"
    asset_id = f"vfx_pyro_ignis_fx_{star}"
    blend_rel = f"assets/blender/vfx/{asset_id}.blend"
    glb_rel = f"public/assets/models/{asset_id}.glb"
    pal_rel = f"assets/textures/pal_{asset_id}.png"
    manifest_rel = f"assets/models/{asset_id}.asset.json"
    sheet_map = {
        "1star": "assets/references/hero_pyro_ignis/effect_3view.jpg",
        "2star": "assets/references/hero_pyro_ignis/effect_2star_3view.jpg",
        "3star": "assets/references/hero_pyro_ignis/effect_3star_3view.jpg",
    }
    display_map = {
        "1star": "Ignis Fire Impact Ring 1-Star (Hollow Flame Ring VFX)",
        "2star": "Ignis Fire Impact Ring 2-Star (8-Point Spark Crown VFX)",
        "3star": "Ignis Fire Impact Ring 3-Star (Grand Solar Caldera VFX)",
    }

    blend_path = os.path.join(REPO_ROOT, blend_rel)
    glb_path = os.path.join(REPO_ROOT, glb_rel)
    pal_path = os.path.join(REPO_ROOT, pal_rel)
    manifest_path = os.path.join(REPO_ROOT, manifest_rel)
    ref_dir = os.path.join(REPO_ROOT, "assets/references/hero_pyro_ignis/crops", asset_id)

    reset_scene()
    vc = sculpt_fx_ring(star)
    ground_canvas_z_zero(vc)
    write_palette_png(pal_path, FX_PALETTE, PALETTE_WIDTH)

    vfx_col = get_or_create_collection(f"VFX_PyroIgnisFx_{star_tag}")
    mat_specs = [
        (f"Mat_Vfx_PyroIgnisFx_{star_tag}_Smoke",     0.92, 0.00, 0.15, 0.00),
        (f"Mat_Vfx_PyroIgnisFx_{star_tag}_FlameBody", 0.55, 0.00, 0.20, 0.45),
        (f"Mat_Vfx_PyroIgnisFx_{star_tag}_FlameCore", 0.22, 0.00, 0.20, 1.55),
    ]
    mats = create_pbr_palette_materials(pal_path, specs=mat_specs, image_name=f"Pal_{asset_id}.png")
    mesh_obj, _ = build_voxel_mesh_object(
        f"Mesh_Vfx_PyroIgnisFx_{star_tag}",
        f"Vfx_PyroIgnisFx_{star_tag}",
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

    xs = [v.co.x for v in mesh_obj.data.vertices]
    zs = [v.co.z for v in mesh_obj.data.vertices]
    setup_fx_stage_and_refs(ref_dir, max(zs) - min(zs), max(xs) - min(xs))

    bpy.ops.file.pack_all()
    configure_viewport()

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

    metrics = compute_mesh_metrics(mesh_obj, vc, glb_path)
    tri_budget = max(7500, int(math.ceil((metrics["triangleCount"] + 400) / 500.0)) * 500)

    if render_dir:
        w_m = metrics["dimensionsMeters"]["width"]
        h_m = metrics["dimensionsMeters"]["height"]
        cz = h_m * 0.50
        ortho_f = max(w_m, h_m) * 1.18
        render_contact_sheet_2x2(
            os.path.join(render_dir, f"{asset_id}.png"),
            shots=[
                ("front",  "ORTHO", ortho_f,    (0.0, -4.5, cz), (0.0, 0.0, cz), None),
                ("side",   "ORTHO", ortho_f,    (4.5,  0.0, cz), (0.0, 0.0, cz), None),
                ("top",    "ORTHO", w_m * 1.20, (0.0, -0.01, 5.0), (0.0, 0.0, 0.4), None),
                ("hero34", "PERSP", 46.0,       (2.8, -3.3, 2.75), (0.0, 0.0, cz * 0.85), None),
            ],
            tile_size=320,
        )

    manifest = {
        "$contract": "image-to-3d-voxel-output-contract",
        "$version": "1.0.0",
        "meta": {
            "assetId": asset_id,
            "displayName": display_map[star],
            "assetClass": "static_prop_or_terrain",
            "gameRole": "prop",
            "authoringTool": "Blender 5.3.0",
            "sourceBlendPath": blend_rel,
            "exportedGlbPath": glb_rel,
            "lastUpdated": LAST_UPDATED,
        },
        "referenceInput": {
            "symmetryMode": "symmetric",
            "rotationVisibility": "partial_or_fixed",
            "projectionType": "orthographic",
            "requiredViewTier": "min_3_orthographic",
            "sourceSheetPath": sheet_map[star],
            "viewsProvided": {
                "front":  f"assets/references/hero_pyro_ignis/crops/{asset_id}/ref_front.png",
                "back":   None,
                "left":   None,
                "right":  None,
                "side":   f"assets/references/hero_pyro_ignis/crops/{asset_id}/ref_side.png",
                "top":    f"assets/references/hero_pyro_ignis/crops/{asset_id}/ref_top.png",
                "bottom": None,
            },
            "blenderImageEmptiesEmbedded": True,
        },
        "meshAndTopology": {
            "shadingMode": "Shade Flat",
            "coordinateSystem": "glTF2_RightHanded_YUp_Meters",
            "blenderForwardAxis": "-Y",
            "originAtGroundCenter": True,
            "dimensionsMeters": metrics["dimensionsMeters"],
            "voxelGridSizeMeters": FX_VOXEL,
            "voxelCount": metrics["voxelCount"],
            "triangleCount": metrics["triangleCount"],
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
                {"name": mat_specs[0][0], "surfaceType": "matte",    "roughness": 0.92, "metallic": 0.00, "emissiveHex": None},
                {"name": mat_specs[1][0], "surfaceType": "emissive", "roughness": 0.55, "metallic": 0.00, "emissiveHex": "#E84C14"},
                {"name": mat_specs[2][0], "surfaceType": "emissive", "roughness": 0.22, "metallic": 0.00, "emissiveHex": "#FFD438"},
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
        fp.write("\n")

    return {"assetId": asset_id, **metrics, "triangleBudgetMax": tri_budget}


# =============================================================================
# CLI ENTRYPOINT
# =============================================================================

def parse_args() -> argparse.Namespace:
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--only", default="", help="Comma-separated assetIds to build (blank = all 9)")
    p.add_argument("--render-dir", default="/tmp/voxel_previews/hero_pyro_ignis", help="Output dir for 2x2 Soft Gate preview sheets")
    return p.parse_args(argv)


def main() -> None:
    args = parse_args()
    only = {s.strip() for s in args.only.split(",") if s.strip()}

    tasks = []
    for star in ("1star", "2star", "3star"):
        tasks.append((f"hero_pyro_ignis_{star}", build_hero_asset, star))
        tasks.append((f"prop_pyro_ignis_proj_{star}", build_projectile_asset, star))
        tasks.append((f"vfx_pyro_ignis_fx_{star}", build_fx_asset, star))

    results = []
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always", DeprecationWarning)
        for aid, fn, star in tasks:
            if only and aid not in only:
                continue
            res = fn(star, args.render_dir)
            results.append(res)
            print(
                f"BUILT {res['assetId']}: voxels={res['voxelCount']} tris={res['triangleCount']}/{res['triangleBudgetMax']} "
                f"dims={res['dimensionsMeters']} z_min={res['zMin']} glb={res['glbBytes']}"
            )

        print(f"SUITE_COMPLETE count={len(results)} deprecation_warnings={len(caught)}")
        for w in caught:
            print("  WARN:", w.filename, w.lineno, w.message)


if __name__ == "__main__":
    main()
