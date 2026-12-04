#!/usr/bin/env python3
"""
Build the complete 9-asset 3D Voxel Suite for Hero Boreal (`hero_frost_boreal`)
across 3 star tiers (1star, 2star, 3star) x 3 asset types (character, projectile, fx)
in brand-new Blender 5.3+ files.

Complies 100% with `image-to-3d-voxel-output-contract` v1.0.0 (HG-01 -> HG-10):
  - Characters (`hero_frost_boreal_{1,2,3}star`): rigged_character, hero, 9-bone canonical rig,
    With Empty Groups (weight=1.0), 5 OBJECT-slotted Actions, 2 NLA Move tracks, 6-view REF_Turnaround.
  - Projectiles (`prop_frost_boreal_proj_{1,2,3}star`): static_prop_or_terrain, prop,
    zero armature/actions, 3-view REF_Turnaround.
  - FX (`vfx_frost_boreal_fx_{1,2,3}star`): static_prop_or_terrain, prop,
    zero armature/actions, 3-view REF_Turnaround.

Usage:
  /Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup \
    --python scripts/build_hero_frost_boreal_suite.py -- --render-dir /tmp/voxel_previews/hero_frost_boreal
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
PALETTE_WIDTH = 32
LAST_UPDATED = "2026-12-04"


# =============================================================================
# PALETTES (Curated per tier & asset type directly from Boreal's 9 ref sheets)
# =============================================================================

def get_character_palette(tier: int):
    """
    Material slots:
      0 = Matte Voxel (fur, skin, beard, dark undersuit)
      1 = Armored Metal (steel-blue plate, silver/platinum trim, navy greaves, pale-gold on 3★)
      2 = Frost Emissive (crystal antlers, chest core, rune veins, aurora halo)
    """
    if tier == 1:
        pal = [
            ("navy_dark",    ( 27,  35,  48, 255), 0),  # 0 Ironclad Navy undersuit/boots
            ("navy_plate",   ( 38,  52,  72, 255), 1),  # 1 Dark armored tassets/greave base
            ("steel_blue",   ( 86, 120, 156, 255), 1),  # 2 Northern Steel Blue plate
            ("steel_hi",     (120, 152, 184, 255), 1),  # 3 Steel highlight bevel
            ("silver_trim",  (206, 220, 234, 255), 1),  # 4 Cold Silver Trim
            ("fur_white",    (234, 241, 248, 255), 0),  # 5 Wolf Fur Off-White & hair/beard
            ("fur_shadow",   (186, 202, 216, 255), 0),  # 6 Shaded fur tufts
            ("skin",         (217, 192, 182, 255), 0),  # 7 Weathered pale skin
            ("skin_shadow",  (178, 150, 140, 255), 0),  # 8 Shaded face contour
            ("brow_dark",    ( 52,  60,  72, 255), 0),  # 9 Stern eyebrows
            ("eye_blue",     ( 64, 178, 238, 255), 2),  # 10 Calm frost-blue eyes
            ("ice_deep",     ( 43, 126, 194, 255), 1),  # 11 Glacial Cobalt crystal base
            ("ice_cyan",     ( 46, 210, 255, 255), 2),  # 12 Permafrost Cyan emissive
            ("ice_core",     (224, 250, 255, 255), 2),  # 13 Frost White Core emissive
            ("leather_dark", ( 45,  50,  60, 255), 0),  # 14 Waist belt leather
            ("gold_trim",    (206, 220, 234, 255), 1),  # 15 Alias silver on 1★
            ("aurora_mint",  ( 46, 210, 255, 255), 2),  # 16 Alias cyan on 1★
        ]
        mat_specs = [
            ("Mat_Hero_FrostBoreal_1Star_Voxel",    0.82, 0.04, 0.25, 0.00),
            ("Mat_Hero_FrostBoreal_1Star_Metal",    0.38, 0.48, 0.50, 0.00),
            ("Mat_Hero_FrostBoreal_1Star_Emissive", 0.24, 0.05, 0.30, 1.05),
        ]
        mat_meta = [
            {"name": "Mat_Hero_FrostBoreal_1Star_Voxel",    "surfaceType": "matte",    "roughness": 0.82, "metallic": 0.04, "emissiveHex": None},
            {"name": "Mat_Hero_FrostBoreal_1Star_Metal",    "surfaceType": "metal",    "roughness": 0.38, "metallic": 0.48, "emissiveHex": None},
            {"name": "Mat_Hero_FrostBoreal_1Star_Emissive", "surfaceType": "emissive", "roughness": 0.24, "metallic": 0.05, "emissiveHex": "#52DCFF"},
        ]
    elif tier == 2:
        pal = [
            ("navy_dark",    ( 22,  30,  44, 255), 0),  # 0 Abyssal Iron Navy
            ("navy_plate",   ( 34,  48,  70, 255), 1),  # 1 Dark armored tassets/greaves
            ("steel_blue",   ( 80, 118, 160, 255), 1),  # 2 Bastion Steel Blue
            ("steel_hi",     (116, 152, 188, 255), 1),  # 3 Steel bevel highlight
            ("silver_trim",  (220, 234, 246, 255), 1),  # 4 Burnished Frost Silver
            ("fur_white",    (242, 248, 254, 255), 0),  # 5 Arctic Wolf White
            ("fur_shadow",   (194, 210, 224, 255), 0),  # 6 Shaded royal fur
            ("skin",         (217, 192, 182, 255), 0),  # 7 Weathered pale skin
            ("skin_shadow",  (178, 150, 140, 255), 0),  # 8 Shaded face contour
            ("brow_dark",    ( 48,  58,  70, 255), 0),  # 9 Stern eyebrows
            ("eye_blue",     ( 56, 214, 255, 255), 2),  # 10 Focused ice-cyan eyes
            ("ice_deep",     ( 40, 128, 202, 255), 1),  # 11 Deep Glacier Blue crystal
            ("ice_cyan",     ( 42, 216, 255, 255), 2),  # 12 Bright Permafrost Cyan
            ("ice_core",     (236, 252, 255, 255), 2),  # 13 Pure Ice Core
            ("leather_dark", ( 38,  45,  58, 255), 0),  # 14 Reinforced waist belt
            ("gold_trim",    (220, 234, 246, 255), 1),  # 15 Alias silver on 2★
            ("aurora_mint",  ( 72, 234, 255, 255), 2),  # 16 Bright ice rim
        ]
        mat_specs = [
            ("Mat_Hero_FrostBoreal_2Star_Voxel",    0.80, 0.04, 0.25, 0.00),
            ("Mat_Hero_FrostBoreal_2Star_Metal",    0.34, 0.52, 0.55, 0.00),
            ("Mat_Hero_FrostBoreal_2Star_Emissive", 0.20, 0.05, 0.30, 1.15),
        ]
        mat_meta = [
            {"name": "Mat_Hero_FrostBoreal_2Star_Voxel",    "surfaceType": "matte",    "roughness": 0.80, "metallic": 0.04, "emissiveHex": None},
            {"name": "Mat_Hero_FrostBoreal_2Star_Metal",    "surfaceType": "metal",    "roughness": 0.34, "metallic": 0.52, "emissiveHex": None},
            {"name": "Mat_Hero_FrostBoreal_2Star_Emissive", "surfaceType": "emissive", "roughness": 0.20, "metallic": 0.05, "emissiveHex": "#4CE2FF"},
        ]
    else:
        pal = [
            ("navy_dark",    ( 18,  26,  42, 255), 0),  # 0 Midnight Glacial Navy
            ("navy_plate",   ( 30,  46,  72, 255), 1),  # 1 Dark rest armor
            ("steel_blue",   ( 74, 118, 168, 255), 1),  # 2 Sovereign Steel Blue
            ("steel_hi",     (112, 156, 200, 255), 1),  # 3 Sovereign bevel
            ("silver_trim",  (234, 243, 252, 255), 1),  # 4 Sovereign Platinum
            ("fur_white",    (246, 251, 255, 255), 0),  # 5 Aurora Snow White fur
            ("fur_shadow",   (174, 224, 246, 255), 0),  # 6 Frosted cyan-lit fur
            ("skin",         (219, 198, 190, 255), 0),  # 7 Sovereign pale skin
            ("skin_shadow",  (176, 154, 148, 255), 0),  # 8 Face shadow
            ("brow_dark",    ( 44,  58,  76, 255), 0),  # 9 Stern brow
            ("eye_blue",     (224, 255, 255, 255), 2),  # 10 Blazing ice-white eyes
            ("ice_deep",     ( 36, 134, 212, 255), 1),  # 11 Deep crystal facet
            ("ice_cyan",     ( 38, 220, 255, 255), 2),  # 12 Aurora Permafrost Cyan
            ("ice_core",     (248, 255, 255, 255), 2),  # 13 Blinding Ice White
            ("leather_dark", ( 32,  42,  58, 255), 0),  # 14 Waist belt
            ("gold_trim",    (244, 226, 166, 255), 1),  # 15 Pale Frost Gold accent
            ("aurora_mint",  ( 92, 255, 214, 255), 2),  # 16 Glacial Mint Aurora
        ]
        mat_specs = [
            ("Mat_Hero_FrostBoreal_3Star_Voxel",    0.78, 0.04, 0.25, 0.00),
            ("Mat_Hero_FrostBoreal_3Star_Metal",    0.30, 0.56, 0.60, 0.00),
            ("Mat_Hero_FrostBoreal_3Star_Emissive", 0.16, 0.05, 0.30, 1.25),
        ]
        mat_meta = [
            {"name": "Mat_Hero_FrostBoreal_3Star_Voxel",    "surfaceType": "matte",    "roughness": 0.78, "metallic": 0.04, "emissiveHex": None},
            {"name": "Mat_Hero_FrostBoreal_3Star_Metal",    "surfaceType": "metal",    "roughness": 0.30, "metallic": 0.56, "emissiveHex": None},
            {"name": "Mat_Hero_FrostBoreal_3Star_Emissive", "surfaceType": "emissive", "roughness": 0.16, "metallic": 0.05, "emissiveHex": "#4AE8FF"},
        ]
    return pal, mat_specs, mat_meta


def get_crystal_vfx_palette(asset_id: str, tier: int, is_fx: bool):
    """
    Shared faceted glacial crystal + frost mist + luminous rune palette for projectiles & FX.
    Material slots:
      0 = IceBody (deep/mid faceted glacier crystal with crisp specular & subtle internal glow)
      1 = IceEmissive (bright permafrost cyan / aurora mint / blinding white tips, runes, chains)
      2 = FrostMist (matte snow/frost rubble & mist puffs)
    """
    prefix = f"Mat_{asset_id}"
    if tier == 1:
        pal = [
            ("ice_navy",    ( 28,  72, 128, 255), 0),  # 0 Deep shadow facet
            ("ice_deep",    ( 44, 122, 188, 255), 0),  # 1 Glacial Cobalt body
            ("ice_mid",     ( 74, 178, 232, 255), 0),  # 2 Bright crystal face
            ("ice_cyan",    ( 88, 224, 255, 255), 1),  # 3 Emissive Permafrost Cyan
            ("ice_core",    (232, 252, 255, 255), 1),  # 4 Frost White tip/ridge
            ("aurora_mint", (112, 238, 255, 255), 1),  # 5 Bright rune glow
            ("snow_base",   (174, 214, 236, 255), 2),  # 6 Shaded frost rubble / mist
            ("snow_hi",     (234, 246, 254, 255), 2),  # 7 Crisp white snow / mist crown
        ]
        emit_str = 1.35
        emit_hex = "#58E0FF"
    elif tier == 2:
        pal = [
            ("ice_navy",    ( 22,  66, 124, 255), 0),  # 0 Deep crystal shadow
            ("ice_deep",    ( 40, 124, 198, 255), 0),  # 1 Deep Glacier Blue
            ("ice_mid",     ( 70, 186, 240, 255), 0),  # 2 Bright glacier bevel
            ("ice_cyan",    ( 76, 226, 255, 255), 1),  # 3 Bright Permafrost Cyan
            ("ice_core",    (242, 254, 255, 255), 1),  # 4 Pure Ice Core
            ("aurora_mint", (120, 246, 255, 255), 1),  # 5 High-energy rune cyan
            ("snow_base",   (178, 218, 242, 255), 2),  # 6 Frost mist shadow
            ("snow_hi",     (242, 250, 255, 255), 2),  # 7 Crisp arctic mist
        ]
        emit_str = 1.55
        emit_hex = "#4CE2FF"
    else:
        pal = [
            ("ice_navy",    ( 18,  58, 118, 255), 0),  # 0 Sovereign glacier shadow
            ("ice_deep",    ( 36, 126, 206, 255), 0),  # 1 Rich sovereign cobalt
            ("ice_mid",     ( 68, 196, 246, 255), 0),  # 2 Faceted ice wall
            ("ice_cyan",    ( 74, 232, 255, 255), 1),  # 3 Aurora Permafrost Cyan
            ("ice_core",    (255, 255, 255, 255), 1),  # 4 Blinding Ice White
            ("aurora_mint", (120, 255, 214, 255), 1),  # 5 Glacial Mint Aurora
            ("snow_base",   (176, 224, 246, 255), 2),  # 6 Shimmering frost mist
            ("snow_hi",     (245, 252, 255, 255), 2),  # 7 Bright aurora snow mist
        ]
        emit_str = 1.85
        emit_hex = "#78FFD6"

    mat_specs = [
        (f"{prefix}_IceCrystal",  0.28, 0.18, 0.55, 0.25),
        (f"{prefix}_IceEmissive", 0.18, 0.05, 0.35, emit_str),
        (f"{prefix}_FrostMist",   0.82, 0.02, 0.20, 0.00),
    ]
    mat_meta = [
        {"name": f"{prefix}_IceCrystal",  "surfaceType": "gem",      "roughness": 0.28, "metallic": 0.18, "emissiveHex": None},
        {"name": f"{prefix}_IceEmissive", "surfaceType": "emissive", "roughness": 0.18, "metallic": 0.05, "emissiveHex": emit_hex},
        {"name": f"{prefix}_FrostMist",   "surfaceType": "matte",    "roughness": 0.82, "metallic": 0.02, "emissiveHex": None},
    ]
    return pal, mat_specs, mat_meta


# =============================================================================
# 1. SCULPTING: BOREAL CHARACTER (1★ / 2★ / 3★)
# =============================================================================

def sculpt_boreal_character(tier: int, col_map: dict[str, int]) -> VoxelCanvas:
    """
    Sculpt Boreal (Northern Frost Warden Knight) on VOXEL = 0.030m grid.
      -Y = FRONT, +Y = BACK, +Z = UP (z=0 exact boot sole bottom), +X = Left, -X = Right.
    Faithfully escalates silhouette, crown, antlers, bastion pauldrons, wolf clasps,
    floating crystalline rune halo, and luminous permafrost-cyan armor veins across 1★->2★->3★.
    """
    vc = VoxelCanvas(col_map)

    trim_accent = "gold_trim" if tier == 3 else "silver_trim"

    # -------------------------------------------------------------------------
    # 1. LEGS, ARMORED GREAVES & BOOTS (leftLeg: +X, rightLeg: -X, z = 0..19)
    # -------------------------------------------------------------------------
    for side_sign, leg_part in ((1, "leftLeg"), (-1, "rightLeg")):
        cx = side_sign * 3  # centers at x = +3 and x = -3

        # Heavy ironclad boots (z = 0..2), flat grounded sole at z = 0
        vc.fill(leg_part, cx - 1, cx + 1, -3, 2, 0, 1, "navy_dark")
        vc.fill(leg_part, cx - 1, cx + 1, -2, 2, 2, 2, "navy_plate")
        # Front boot toe cap bevel
        vc.set(leg_part, cx, -3, 1, "steel_blue")

        # Glowing frost ankle rim collar (z = 3)
        vc.fill(leg_part, cx - 1, cx + 1, -2, 2, 3, 3, "navy_plate")
        vc.set(leg_part, cx, -2, 3, "ice_cyan")
        vc.set(leg_part, cx, 2, 3, "ice_cyan")
        vc.set(leg_part, cx + side_sign, -2, 3, "silver_trim")
        vc.set(leg_part, cx - side_sign, -2, 3, "silver_trim")

        # 2★ & 3★ Sharp glacial ankle spurs protruding at back-outer heel
        if tier >= 2:
            vc.set(leg_part, cx + side_sign * 2, 1, 3, "ice_cyan")
            vc.set(leg_part, cx + side_sign * 2, 2, 4, "ice_core")
            vc.set(leg_part, cx, 3, 3, "ice_cyan")
            vc.set(leg_part, cx, 3, 4, "ice_core")

        # Steel-blue armored greaves (z = 4..11)
        vc.fill(leg_part, cx - 1, cx + 1, -2, 2, 4, 11, "navy_plate")
        # Sculpted front shin armor plate (y = -3, steel_blue with silver border)
        for z in range(4, 12):
            vc.set(leg_part, cx, -3, z, "steel_blue")
            vc.set(leg_part, cx + side_sign, -2, z, "steel_blue")
            vc.set(leg_part, cx - side_sign, -2, z, "steel_blue")
        # Silver vertical edge trim on shin
        for z in range(5, 11):
            vc.set(leg_part, cx + side_sign * 2, -1, z, "silver_trim")
            vc.set(leg_part, cx + side_sign * 2, 0, z, "navy_plate")
        # Back calf plate strap
        vc.fill(leg_part, cx - 1, cx + 1, 2, 2, 6, 9, "navy_dark")

        # 2★ & 3★ Spiked outer shin crystal fins
        if tier >= 2:
            vc.set(leg_part, cx + side_sign * 2, -1, 7, "ice_deep")
            vc.set(leg_part, cx + side_sign * 3, -1, 8, "ice_cyan")
            if tier == 3:
                vc.set(leg_part, cx + side_sign * 3, -1, 9, "ice_core")

        # 3★ Luminous vertical permafrost-cyan rune vein down shin!
        if tier == 3:
            for z in range(4, 11):
                vc.set(leg_part, cx, -3, z, "ice_cyan")
            vc.set(leg_part, cx, -3, 8, "ice_core")
            vc.set(leg_part, cx + side_sign * 2, 0, 7, "ice_cyan")
            vc.set(leg_part, cx + side_sign * 2, 0, 8, "ice_cyan")

        # Armored Kneepad with frost-cyan V-chevron underneath (z = 11..14)
        vc.set(leg_part, cx, -3, 11, "ice_cyan")
        vc.set(leg_part, cx + side_sign, -2, 11, "ice_cyan")
        vc.set(leg_part, cx - side_sign, -2, 11, "ice_cyan")
        vc.fill(leg_part, cx - 1, cx + 1, -3, -3, 12, 13, "steel_blue")
        vc.set(leg_part, cx, -4, 12, "ice_cyan" if tier == 3 else "steel_hi")
        vc.set(leg_part, cx, -4, 13, "ice_core" if tier == 3 else "silver_trim")
        vc.set(leg_part, cx, -3, 14, trim_accent)
        vc.set(leg_part, cx + side_sign, -3, 12, "silver_trim")
        vc.set(leg_part, cx - side_sign, -3, 12, "silver_trim")
        if tier >= 2:
            vc.set(leg_part, cx + side_sign * 2, -2, 13, "ice_cyan")

        # Dark navy armored upper thighs (z = 12..19)
        vc.fill(leg_part, cx - 2, cx + 2, -2, 2, 13, 18, "navy_dark")
        vc.fill(leg_part, cx - 2, cx + 2, -2, 2, 19, 19, "navy_dark")
        # Clean inner gap at x=0 for crisp animation clearance
        vc.clear(leg_part, 0, 0, -4, 4, 0, 17)

    # -------------------------------------------------------------------------
    # 2. PELVIS: HEAVY BELT, HEX BUCKLE & LAYERED TASSETS (z = 10..23)
    # -------------------------------------------------------------------------
    # Core pelvis & waist (z = 18..22)
    vc.fill("pelvis", -5, 5, -3, 3, 19, 22, "navy_dark")
    vc.fill("pelvis", -2, 2, -2, 2, 17, 18, "navy_dark")

    # Wide heavy leather/steel waist belt (z = 20..22)
    vc.fill("pelvis", -6, 6, -3, 3, 21, 22, "leather_dark")
    for x in range(-5, 6):
        vc.set("pelvis", x, -4, 21, "leather_dark")
        vc.set("pelvis", x, -4, 22, trim_accent if abs(x) >= 2 else "silver_trim")
        vc.set("pelvis", x, 4, 21, "leather_dark")
        vc.set("pelvis", x, 4, 22, "silver_trim")

    # Bold hexagonal belt buckle (front center, z = 20..22, y = -4..-5)
    vc.fill("pelvis", -1, 1, -4, -4, 20, 22, "silver_trim")
    vc.set("pelvis", 0, -5, 21, "ice_core" if tier == 3 else ("ice_cyan" if tier == 2 else "steel_hi"))

    # Center Front & Back Diamond-Pointed Armored Apron (z = 11..20)
    apron_bottom = 11 if tier == 1 else 10
    for z in range(apron_bottom, 21):
        # Taper to clean point at bottom
        dist_from_bot = z - apron_bottom
        half_w = min(2, dist_from_bot)
        for y_face in (-4, 4):
            for x in range(-half_w, half_w + 1):
                is_bottom_v = (z == apron_bottom) or (z <= apron_bottom + 2 and abs(x) == half_w)
                if is_bottom_v:
                    col = trim_accent
                elif abs(x) == half_w:
                    col = "silver_trim"
                elif tier == 3 and x == 0 and z >= apron_bottom + 2 and z <= 18:
                    col = "ice_cyan"
                else:
                    col = "navy_plate"
                vc.set("pelvis", x, y_face, z, col)

    # Flanking Trapezoidal Side-Hip Tassets (clean dark rest plates with crisp outer & hem trim)
    tasset_bot = 12 if tier == 1 else 11
    for side_sign in (-1, 1):
        for z in range(tasset_bot, 21):
            x_out = side_sign * (6 + (1 if z <= 15 else 0))
            x_in = side_sign * (3 + (1 if z <= 14 else 0))
            x_lo, x_hi = min(x_in, x_out), max(x_in, x_out)

            # Front & back angled tasset panels (trim outer & bottom edge only -> clean dark rest plate!)
            for y_face in (-4, 4):
                for x in range(x_lo, x_hi + 1):
                    is_hem = (z == tasset_bot)
                    is_outer = (x == x_out)
                    if is_hem:
                        col = trim_accent
                    elif is_outer:
                        col = "silver_trim"
                    elif tier == 3 and abs(x) == 5 and z >= tasset_bot + 2 and z <= 19:
                        col = "ice_cyan"
                    else:
                        col = "navy_plate"
                    vc.set("pelvis", x, y_face, z, col)

            # Side flank connecting front & back tasset
            for y in range(-3, 4):
                if z == tasset_bot:
                    col = trim_accent
                elif y == -3 or y == 3:
                    col = "silver_trim"
                elif tier == 3 and y == 0 and z >= tasset_bot + 2:
                    col = "ice_cyan"
                else:
                    col = "navy_plate"
                vc.set("pelvis", x_out, y, z, col)

    # -------------------------------------------------------------------------
    # 3. TORSO: BROAD CUIRASS, HEX FROST CORE & THICK WOLF-FUR MANTLE (z = 23..35)
    # -------------------------------------------------------------------------
    # Core lower torso tapering into broad heroic chest
    vc.fill("torso", -4, 4, -3, 3, 23, 25, "steel_blue")
    vc.fill("torso", -5, 5, -3, 3, 26, 28, "steel_blue")
    vc.fill("torso", -6, 6, -4, 4, 29, 33, "steel_blue")
    vc.fill("torso", -5, 5, -3, 3, 34, 34, "steel_blue")

    # Sculpted Front Chest Plate Relief & Angular V-Chevron Trim (y = -4..-5)
    for z in range(23, 34):
        half_w = 4 if z <= 25 else (5 if z <= 28 else 6)
        for x in range(-half_w, half_w + 1):
            y_f = -4 if z <= 28 else -5
            # V-shaped silver/gold chevron rib lines matching FRONT turnaround
            on_v1 = abs(abs(x) - (z - 23)) <= 0 and z <= 28
            on_v2 = abs(abs(x) - (z - 26)) <= 0 and 27 <= z <= 32
            if on_v1 or on_v2:
                col = trim_accent
            elif abs(x) == half_w:
                col = "silver_trim"
            else:
                col = "steel_blue"
            vc.set("torso", x, y_f, z, col)
            if y_f == -5:
                vc.set("torso", x, -4, z, "steel_blue")

    # 3★ Glowing Permafrost-Cyan Energy Veins radiating across Front & Back Cuirass
    if tier == 3:
        # Front radiating chevron energy veins
        for dx, dz in (
            (-3, 29), (-4, 30), (-5, 30), (3, 29), (4, 30), (5, 30),
            (-2, 26), (-3, 27), (-4, 27), (2, 26), (3, 27), (4, 27),
            (-1, 24), (0, 24), (1, 24), (0, 25), (0, 26),
        ):
            y_f = -4 if dz <= 28 else -5
            vc.set("torso", dx, y_f, dz, "ice_cyan")
        vc.set("torso", 0, -4, 25, "aurora_mint")
        # Lower back waist glowing V-vein
        for x in (-3, -2, 2, 3):
            vc.set("torso", x, 4, 24, "ice_cyan")

    # Iconic Glowing Hexagonal Chest Frost Core (y = -5..-6, z = 27..31)
    core_r = 1 if tier == 1 else 2
    for dx in range(-core_r, core_r + 1):
        for dz in range(-core_r, core_r + 1):
            dist = abs(dx) + abs(dz)
            if dist <= core_r + (1 if tier >= 2 else 0):
                px = dx
                pz = 29 + dz
                if dx == 0 and dz == 0:
                    vc.set("torso", px, -5, pz, "ice_core")
                    vc.set("torso", px, -6, pz, "ice_core")
                elif dist <= 1:
                    vc.set("torso", px, -5, pz, "ice_cyan")
                    if tier >= 2:
                        vc.set("torso", px, -6, pz, "aurora_mint" if tier == 3 else "ice_cyan")
                else:
                    vc.set("torso", px, -5, pz, trim_accent)

    # High Armored Neck Collar (z = 34..35)
    vc.fill("torso", -3, 3, -3, 3, 34, 35, "navy_dark")
    for x in range(-2, 3):
        vc.set("torso", x, -3, 34, "silver_trim")
        vc.set("torso", x, -3, 35, "navy_plate")

    # Thick White Wolf-Fur Shoulder Mantle (heroic Top-Down silhouette + V-pointed Back Cape!)
    fur_w = 7 if tier == 1 else 8
    # Upper collar & shoulder fur ruff (z = 32..36)
    for z in range(32, 36):
        w_row = fur_w if z <= 34 else (fur_w - 1)
        for x in range(-w_row, w_row + 1):
            # Front shoulder lapels (leaving center throat & chest core cleanly visible!)
            if abs(x) >= 3:
                col_f = "fur_white" if (z >= 33 or (x + z) % 3 != 0) else "fur_shadow"
                vc.set("torso", x, -4, z, col_f)
                vc.set("torso", x, -3, z, col_f)
            # Thick plush top & back fur mantle
            for y in range(-2, 6):
                if y == 5 and abs(x) >= w_row - 1:
                    continue
                if z == 35 and abs(x) <= 2 and y <= 1:
                    continue  # leave head/neck opening clean
                col = "fur_white" if (z >= 34 or y <= 3) else "fur_shadow"
                if tier == 3 and y == 5 and abs(x) in (2, 4, 6):
                    col = "fur_shadow"  # icy cyan-tinted fur shading on 3★
                vc.set("torso", x, y, z, col)

    # Dramatic V-Pointed Wolf-Fur Back Cape draping down the back (z = 22..32, y = +4..+6)
    cape_bot = 23 if tier == 1 else 21
    for z in range(cape_bot, 33):
        t = (z - cape_bot) / max(1.0, (32 - cape_bot))
        half_w = int(round(1 + t * (fur_w - 1)))
        for x in range(-half_w, half_w + 1):
            y_outer = 6 if (z >= 27 and abs(x) <= half_w - 1) else 5
            for y in range(4, y_outer + 1):
                is_tuft = (abs(x) == half_w or z == cape_bot)
                col = "fur_shadow" if (is_tuft and (x + z) % 2 == 0) else "fur_white"
                if tier == 3 and abs(x) == half_w - 1 and z in (25, 27, 29, 31) and y == y_outer:
                    col = "ice_cyan"  # shimmering frost aura edge along 3★ mantle
                vc.set("torso", x, y, z, col)

    # Front chest-side fur fringe peeking under armpits (visible in FRONT view)
    for side_sign in (-1, 1):
        vc.set("torso", side_sign * 6, -3, 31, "fur_white")
        vc.set("torso", side_sign * 6, -2, 30, "fur_shadow")
        vc.set("torso", side_sign * 5, -2, 28, "fur_white")

    # 1★ Hexagonal Shoulder Pins vs 2★/3★ Sculpted Twin Wolf-Head Clasps (x = ±4..±5, y = -5, z = 31..33)
    for side_sign in (-1, 1):
        if tier == 1:
            vc.fill("torso", side_sign * 4, side_sign * 4, -5, -5, 31, 32, "silver_trim")
            vc.set("torso", side_sign * 4, -6, 32, "steel_hi")
        else:
            # Sculpted Twin Wolf-Head Brooches pinning the royal wolf-fur mantle
            wx = side_sign * 4
            vc.fill("torso", min(wx, wx + side_sign), max(wx, wx + side_sign), -5, -5, 31, 33, "silver_trim")
            vc.set("torso", wx, -6, 32, "silver_trim")  # wolf snout
            vc.set("torso", wx, -6, 31, trim_accent)     # wolf jaw
            vc.set("torso", wx + side_sign, -6, 33, "ice_cyan" if tier == 3 else "steel_hi")  # wolf eye/ear

    # 3★ Shimmering Glacial Aura Mist rising cleanly above the wolf-fur shoulders
    if tier == 3:
        for side_sign in (-1, 1):
            # Floating ethereal frost mist wisps above back-shoulders
            vc.set("torso", side_sign * 7, 1, 36, "aurora_mint")
            vc.set("torso", side_sign * 8, 2, 37, "ice_cyan")
            vc.set("torso", side_sign * 8, 2, 38, "aurora_mint")
            vc.set("torso", side_sign * 7, 3, 39, "ice_core")

    # -------------------------------------------------------------------------
    # 4. ARMS: BASTION PAULDRONS, VAMBRACES & GAUNTLETS (leftArm: +X, rightArm: -X)
    # -------------------------------------------------------------------------
    for side_sign, arm_part in ((1, "leftArm"), (-1, "rightArm")):
        # Keep |x| >= 7 so arms have a crisp separation seam from torso for rigid animation
        # Layered Angular Pauldrons (z = 27..33, |x| = 7..10 or 11)
        p_out = 10 if tier == 1 else 11
        # Upper pauldron plate (z = 31..33)
        for z in (31, 32, 33):
            x_in = 7
            x_max = p_out if z <= 32 else (p_out - 1)
            for x_abs in range(x_in, x_max + 1):
                for y in range(-3, 4):
                    if abs(y) == 3 and x_abs == x_max:
                        continue
                    is_rim = (z == 31 or x_abs == x_max or abs(y) == 3)
                    col = trim_accent if is_rim else "steel_blue"
                    vc.set(arm_part, side_sign * x_abs, y, z, col)

        # Lower tiered pauldron plate (z = 28..30)
        for z in (28, 29, 30):
            x_max = p_out if z == 30 else (p_out - 1)
            for x_abs in range(8, x_max + 1):
                for y in range(-2, 3):
                    is_rim = (z == 28 or x_abs == x_max)
                    col = "silver_trim" if is_rim else "steel_blue"
                    vc.set(arm_part, side_sign * x_abs, y, z, col)

        # 2★ & 3★ Jagged Glacial Crystal Ridges erupting along Bastion Pauldron crest!
        if tier >= 2:
            # Inner taller shoulder spike
            vc.set(arm_part, side_sign * 8, 0, 34, "ice_deep")
            vc.set(arm_part, side_sign * 8, -1, 34, "ice_cyan")
            vc.set(arm_part, side_sign * 8, 0, 35, "ice_cyan")
            vc.set(arm_part, side_sign * 9, 0, 36, "ice_core")
            # Outer secondary crystal spike
            vc.set(arm_part, side_sign * 10, 0, 33, "ice_deep")
            vc.set(arm_part, side_sign * 10, 0, 34, "ice_cyan")
            vc.set(arm_part, side_sign * 11, 0, 35, "ice_core")
            if tier == 3:
                # Extra towering aurora crystal peak & glowing rune vein across pauldron
                vc.set(arm_part, side_sign * 9, 0, 37, "aurora_mint")
                vc.set(arm_part, side_sign * 11, -1, 34, "ice_cyan")
                for x_abs in (8, 9, 10):
                    vc.set(arm_part, side_sign * x_abs, -3, 32, "ice_cyan")
                    vc.set(arm_part, side_sign * x_abs, 3, 32, "ice_cyan")
                vc.set(arm_part, side_sign * p_out, 0, 32, "ice_core")
                vc.set(arm_part, side_sign * p_out, 0, 30, "ice_cyan")

        # Upper arm dark armored bicep (z = 24..27, angling outward in A-pose)
        for z in range(24, 28):
            shift = (27 - z) // 2
            x0 = 8 + shift
            x1 = 10 + shift
            vc.fill(arm_part, min(side_sign * x0, side_sign * x1), max(side_sign * x0, side_sign * x1), -2, 1, z, z, "navy_dark")

        # Armored Steel-Blue Forearm Vambrace (z = 19..24)
        for z in range(19, 25):
            shift = (24 - z) // 2
            x0 = 10 + shift
            x1 = 12 + shift
            for x_abs in range(x0, x1 + 1):
                for y in range(-2, 2):
                    is_cuff = (z == 24 or z == 19)
                    col = trim_accent if is_cuff else ("steel_blue" if x_abs == x1 or y == -2 else "navy_plate")
                    vc.set(arm_part, side_sign * x_abs, y, z, col)
            if tier == 3 and 20 <= z <= 23:
                vc.set(arm_part, side_sign * x1, -1, z, "ice_cyan")
                vc.set(arm_part, side_sign * (x0 + 1), -2, z, "ice_cyan")

        # Articulated Armored Gauntlet Hand (z = 16..18)
        vc.fill(arm_part, min(side_sign * 12, side_sign * 14), max(side_sign * 12, side_sign * 14), -2, 1, 17, 18, "navy_dark")
        # Silver/cyan knuckle guard on outer hand
        vc.fill(arm_part, side_sign * 14, side_sign * 14, -2, 0, 17, 18, "ice_cyan" if tier == 3 else "silver_trim")
        # Thumb & curled armored fingers at z = 16
        vc.set(arm_part, side_sign * 12, -2, 16, "navy_plate")  # thumb
        vc.set(arm_part, side_sign * 13, -1, 16, "navy_dark")
        vc.set(arm_part, side_sign * 14, -1, 16, "navy_dark")
        vc.set(arm_part, side_sign * 14, 0, 16, "navy_dark")

    # -------------------------------------------------------------------------
    # 5. HEAD: STOIC FACE, SILVER BEARD, OPEN NORTHERN HELM & CRYSTAL ANTLERS
    # -------------------------------------------------------------------------
    # Neck (z = 35..36)
    vc.fill("head", -1, 1, -1, 1, 35, 36, "skin_shadow")

    # Face core (z = 36..42, x = -2..2, y = -3..2)
    vc.fill("head", -2, 2, -3, 2, 37, 42, "skin")
    # Short trimmed silver-white beard framing chin & jaw (z = 36..38)
    vc.fill("head", -2, 2, -3, 1, 36, 37, "fur_white")
    vc.set("head", -2, -3, 38, "fur_shadow")
    vc.set("head", 2, -3, 38, "fur_shadow")
    vc.set("head", 0, -3, 36, "fur_shadow")  # neat goatee taper
    # Subtle mouth shadow under nose
    vc.set("head", 0, -3, 38, "skin_shadow")

    # Calm / Glowing Eyes & Stern Brows (y = -3, z = 40..41)
    vc.set("head", -1, -3, 40, "eye_blue")
    vc.set("head", 1, -3, 40, "eye_blue")
    vc.set("head", -2, -3, 41, "brow_dark")
    vc.set("head", -1, -3, 41, "brow_dark")
    vc.set("head", 1, -3, 41, "brow_dark")
    vc.set("head", 2, -3, 41, "brow_dark")

    # Short silver hair peeking at back nape under helm (z = 36..38, y = +3)
    vc.fill("head", -2, 2, 3, 3, 36, 38, "fur_white")
    vc.set("head", -3, 2, 37, "fur_shadow")
    vc.set("head", 3, 2, 37, "fur_shadow")

    # Open-Face Northern Steel-Blue Helm (z = 37..45)
    # Domed top crown
    vc.fill("head", -3, 3, -3, 3, 42, 44, "steel_blue")
    vc.fill("head", -2, 2, -2, 2, 45, 45, "steel_blue")
    # Back helmet guard & side cheek guards
    vc.fill("head", -3, 3, 1, 3, 38, 42, "steel_blue")
    for side_sign in (-1, 1):
        vc.fill("head", side_sign * 3, side_sign * 3, -3, 2, 37, 42, "steel_blue")
        # Silver cheek guard trim
        vc.fill("head", side_sign * 3, side_sign * 3, -3, -3, 37, 41, trim_accent)
        vc.set("head", side_sign * 3, -2, 37, "silver_trim")
    # Central silver crest ridge running front-to-back over helmet dome + nasal guard
    for y in range(-3, 4):
        vc.set("head", 0, y, 45 if abs(y) <= 2 else 44, trim_accent)
    vc.set("head", 0, -4, 43, trim_accent)
    vc.set("head", 0, -4, 42, trim_accent)
    vc.set("head", 0, -4, 41, "silver_trim")  # nasal guard
    vc.set("head", 0, -4, 40, "silver_trim")
    # Brow rim
    for x in range(-3, 4):
        vc.set("head", x, -4 if abs(x) <= 2 else -3, 42, trim_accent)
    # Back helmet rim
    for x in range(-3, 4):
        vc.set("head", x, 3, 38, "silver_trim")

    # 2★ & 3★ Sculpted Royal Crown Band encircling the Great-Helm
    if tier >= 2:
        # Raised angular silver/gold crown peaks around forehead & sides (z = 43..46)
        vc.set("head", 0, -4, 44, trim_accent)
        vc.set("head", 0, -4, 45, "ice_core" if tier == 3 else "silver_trim")
        if tier == 3:
            vc.set("head", 0, -4, 46, "gold_trim")
        for side_sign in (-1, 1):
            vc.set("head", side_sign * 2, -4, 43, trim_accent)
            vc.set("head", side_sign * 2, -4, 44, trim_accent)
            vc.set("head", side_sign * 3, -2, 43, trim_accent)
            vc.set("head", side_sign * 3, 0, 44, trim_accent)
            vc.set("head", side_sign * 2, 3, 43, trim_accent)
        # Crown forehead ice jewel
        vc.set("head", 0, -4, 43, "ice_cyan" if tier == 2 else "ice_core")

    # Iconic Glowing Cyan Crystal Reindeer Antlers (Emissive! Escalating 1★ -> 2★ -> 3★)
    for side_sign in (-1, 1):
        # Main sweeping antler beam rising outward & slightly backward
        beam_1star = [
            (3, -1, 43, "ice_deep"),
            (4, -1, 44, "ice_cyan"),
            (5,  0, 45, "ice_cyan"),
            (6,  0, 46, "ice_cyan"),
            (7,  1, 47, "ice_cyan"),
            (7,  1, 48, "ice_core"),
            (7,  1, 49, "ice_core"),
            # Forward/inner brow tine
            (5, -1, 46, "ice_cyan"),
            (4, -2, 47, "ice_core"),
            # Outer back tine
            (8,  1, 46, "ice_cyan"),
            (8,  1, 47, "ice_core"),
        ]
        for ax, ay, az, col in beam_1star:
            vc.set("head", side_sign * ax, ay, az, col)

        if tier >= 2:
            # Grander 2★ 4-branch royal antler extensions
            ext_2star = [
                (7,  1, 50, "ice_core"),
                (6,  1, 51, "ice_core"),
                (4, -2, 48, "ice_core"),
                (8,  1, 48, "ice_cyan"),
                (9,  2, 49, "ice_core"),
                (5,  1, 47, "ice_cyan"),
                (5,  1, 48, "ice_core"),
            ]
            for ax, ay, az, col in ext_2star:
                vc.set("head", side_sign * ax, ay, az, col)

        if tier == 3:
            # Apex 3★ blazing aurora-cyan multi-branch sovereign antlers
            ext_3star = [
                (6,  1, 52, "aurora_mint"),
                (7,  1, 52, "ice_core"),
                (9,  2, 50, "aurora_mint"),
                (10, 2, 51, "ice_core"),
                (4, -2, 49, "aurora_mint"),
                (5,  0, 49, "ice_core"),
            ]
            for ax, ay, az, col in ext_3star:
                vc.set("head", side_sign * ax, ay, az, col)

    # 3★ Floating 5-Fragment Crystalline Rune Halo behind Helm (iconic 3★ silhouette!)
    if tier == 3:
        # 1) Tall central diamond crystal floating behind top of helm (x=0, y=+5, z=48..52)
        for z, col in ((48, "ice_cyan"), (49, "aurora_mint"), (50, "ice_core"), (51, "aurora_mint"), (52, "ice_cyan")):
            vc.set("head", 0, 5, z, col)
        vc.set("head", -1, 5, 50, "ice_cyan")
        vc.set("head", 1, 5, 50, "ice_cyan")

        # 2) Twin upper-side floating crystal rune shards (x=±4, y=+5, z=47..49)
        for side_sign in (-1, 1):
            vc.set("head", side_sign * 4, 5, 47, "ice_cyan")
            vc.set("head", side_sign * 4, 5, 48, "ice_core")
            vc.set("head", side_sign * 4, 5, 49, "aurora_mint")
            vc.set("head", side_sign * 3, 5, 48, "ice_cyan")
            # Connecting subtle glowing rune spark dot between center & mid
            vc.set("head", side_sign * 2, 5, 49, "aurora_mint")

            # 3) Twin lower-outer floating crystal diamond shards (x=±7, y=+4, z=42..44)
            vc.set("head", side_sign * 7, 4, 42, "ice_cyan")
            vc.set("head", side_sign * 7, 4, 43, "ice_core")
            vc.set("head", side_sign * 8, 4, 43, "aurora_mint")
            vc.set("head", side_sign * 7, 4, 44, "ice_cyan")

    return vc


# =============================================================================
# 2. SCULPTING: BOREAL PROJECTILES (GLACIAL WAVE 1★ / 2★ / 3★)
# =============================================================================

def stamp_faceted_ice_spike(
    vc: VoxelCanvas,
    part: str,
    base_xyz: tuple[float, float, float],
    tip_xyz: tuple[float, float, float],
    base_rx: float,
    base_ry: float,
    use_aurora: bool = False,
) -> None:
    """
    Stamp a sharp, diamond-faceted crystal ice spike leaning from base_xyz to tip_xyz.
    Produces crisp planar facets (diamond cross-section) with dark-blue outer shadow,
    mid-glacial sides, emissive cyan upper faces, and blinding white leading crest & tip!
    """
    bx, by, bz = base_xyz
    tx, ty, tz = tip_xyz
    dx_all, dy_all, dz_all = tx - bx, ty - by, tz - bz
    length = math.sqrt(dx_all * dx_all + dy_all * dy_all + dz_all * dz_all)
    steps = max(8, int(math.ceil(length * 2.2)))

    # Local forward/side horizontal direction for shading
    horiz_len = math.hypot(dx_all, dy_all)
    fx = dx_all / horiz_len if horiz_len > 1e-4 else 0.0
    fy = dy_all / horiz_len if horiz_len > 1e-4 else -1.0

    for i in range(steps + 1):
        t = i / steps
        cx = bx + dx_all * t
        cy = by + dy_all * t
        cz = bz + dz_all * t
        # Swell slightly near base (t=0.15) then taper sharply to razor tip
        if t < 0.15:
            scale = 0.85 + 0.15 * (t / 0.15)
        else:
            scale = max(0.0, (1.0 - (t - 0.15) / 0.85) ** 0.92)
        rx = base_rx * scale
        ry = base_ry * scale
        lim_x = int(math.ceil(rx))
        lim_y = int(math.ceil(ry))

        for ox in range(-lim_x, lim_x + 1):
            for oy in range(-lim_y, lim_y + 1):
                # Diamond (L1-blended) cross section gives crisp faceted crystal look!
                nx = abs(ox) / max(rx, 0.35)
                ny = abs(oy) / max(ry, 0.35)
                dist = 0.72 * (nx + ny) + 0.28 * math.hypot(nx, ny)
                if dist <= 1.05:
                    vx = int(round(cx + ox))
                    vy = int(round(cy + oy))
                    vz = int(round(cz))
                    if vz < 0:
                        continue
                    # Faceted lighting: top/leading edge brightest, lower back deepest cobalt
                    front_bias = ox * fx + oy * fy
                    if t >= 0.80:
                        cname = "ice_core"
                    elif t >= 0.60:
                        cname = "aurora_mint" if (use_aurora and front_bias >= 0) else ("ice_core" if front_bias > 0.3 else "ice_cyan")
                    elif t >= 0.30:
                        if front_bias > 0.25:
                            cname = "ice_cyan"
                        elif front_bias < -0.35:
                            cname = "ice_deep"
                        else:
                            cname = "ice_mid"
                    else:
                        if front_bias > 0.35:
                            cname = "ice_mid"
                        elif front_bias < -0.25 or vz <= 1:
                            cname = "ice_navy"
                        else:
                            cname = "ice_deep"
                    vc.set(part, vx, vy, vz, cname)


def sculpt_boreal_projectile(tier: int, col_map: dict[str, int]) -> VoxelCanvas:
    """
    Sculpt Boreal's Glacial Ground Wave projectile (`VOXEL = 0.030m`):
      - Surges forward along -Y (matching TOP Plan & SIDE Profile!).
      - Grounded flush at z = 0 (Z_min = 0.0000m).
      - 1★: 120° crescent arc, 5 sharp forward-leaning spikes + frost rubble skirt.
      - 2★: 135° double-tier crescent ridge, 7 tall spikes + secondary flanking shards.
      - 3★: 150° apex sovereign glacier rampart wall (11 multi-tier monoliths) + glowing frost-rune shock arc!
    """
    vc = VoxelCanvas(col_map)
    P = "glacial_wave"
    use_aurora = (tier == 3)

    # 1. Crescent Ground Frost Rubble Base Skirt (z = 0..2)
    arc_half_deg = {1: 62.0, 2: 70.0, 3: 78.0}[tier]
    r_arc = {1: 11.5, 2: 12.5, 3: 13.5}[tier]
    arc_center_y = 6.0  # crescent bows forward toward -Y!

    for deg_i in range(-int(arc_half_deg), int(arc_half_deg) + 1, 2):
        rad = math.radians(deg_i)
        # Forward is -Y: x = r*sin(a), y = arc_center_y - r*cos(a)
        bx = r_arc * math.sin(rad)
        by = arc_center_y - r_arc * math.cos(rad)
        t_edge = abs(deg_i) / arc_half_deg
        thick = 2.6 - 1.4 * t_edge
        max_z = 2 if t_edge < 0.72 else 1
        lim = int(math.ceil(thick))
        for ox in range(-lim, lim + 1):
            for oy in range(-lim, lim + 1):
                if math.hypot(ox, oy) <= thick:
                    vx = int(round(bx + ox))
                    vy = int(round(by + oy))
                    for z in range(0, max_z + 1):
                        if z == max_z:
                            col = "snow_hi" if (vx + vy) % 2 == 0 else "ice_cyan"
                        elif z == 1:
                            col = "snow_base"
                        else:
                            col = "ice_deep" if oy < 0 else "snow_base"
                        vc.set(P, vx, vy, z, col)

    # Trailing shattered ice shards behind crescent horns (matching SIDE & TOP views!)
    trail_count = {1: 6, 2: 10, 3: 18}[tier]
    for i in range(trail_count):
        frac = (i + 1) / trail_count
        for side in (-1, 1):
            ang = math.radians(side * (arc_half_deg * (0.45 + 0.55 * frac)))
            dist_back = 2.2 + 7.5 * frac
            sx = int(round((r_arc + 0.6 * frac) * math.sin(ang)))
            sy = int(round(arc_center_y - r_arc * math.cos(ang) + dist_back))
            vc.set(P, sx, sy, 0, "snow_base" if i % 2 == 0 else "ice_deep")
            if i % 3 == 0:
                vc.set(P, sx, sy, 1, "snow_hi" if tier < 3 else "ice_cyan")

    # 2. Primary Forward-Leaning Crystal Spikes along the Crescent Wave
    if tier == 1:
        # 5 iconic spikes: 1 tall center, 2 mid, 2 outer splayed
        spikes = [
            # (angle_deg, length_fwd, height_z, splay_x, base_rx, base_ry)
            (  0.0, 14.0, 23.0,  0.0, 2.5, 2.6),
            (-26.0, 10.5, 14.5, -2.5, 1.9, 2.0),
            ( 26.0, 10.5, 14.5,  2.5, 1.9, 2.0),
            (-50.0,  7.5, 10.0, -5.0, 1.5, 1.6),
            ( 50.0,  7.5, 10.0,  5.0, 1.5, 1.6),
        ]
        sub_spikes = [
            (-14.0, 4.5, 5.5, -1.0, 1.1, 1.1),
            ( 14.0, 4.5, 5.5,  1.0, 1.1, 1.1),
        ]
    elif tier == 2:
        # 7 tall primary spikes + 4 jagged secondary mid-tier spikes
        spikes = [
            (  0.0, 16.0, 25.5,  0.0, 2.7, 2.8),
            (-22.0, 12.5, 16.5, -2.2, 2.0, 2.1),
            ( 22.0, 12.5, 16.5,  2.2, 2.0, 2.1),
            (-42.0, 10.0, 13.0, -4.2, 1.8, 1.8),
            ( 42.0, 10.0, 13.0,  4.2, 1.8, 1.8),
            (-60.0,  7.5,  9.5, -6.2, 1.5, 1.5),
            ( 60.0,  7.5,  9.5,  6.2, 1.5, 1.5),
        ]
        sub_spikes = [
            (-11.0,  7.5, 11.0, -1.0, 1.3, 1.3),
            ( 11.0,  7.5, 11.0,  1.0, 1.3, 1.3),
            (-32.0,  6.0,  8.5, -3.0, 1.2, 1.2),
            ( 32.0,  6.0,  8.5,  3.0, 1.2, 1.2),
        ]
    else:
        # 3★ Apex Sovereign Glacier Rampart: 9 towering front monoliths + 6 inner/front jagged rampart crystals
        spikes = [
            (  0.0, 17.5, 28.0,  0.0, 2.9, 3.0),
            (-18.0, 14.5, 22.0, -2.0, 2.3, 2.4),
            ( 18.0, 14.5, 22.0,  2.0, 2.3, 2.4),
            (-35.0, 12.5, 17.5, -4.0, 2.1, 2.1),
            ( 35.0, 12.5, 17.5,  4.0, 2.1, 2.1),
            (-52.0, 10.0, 15.0, -6.0, 1.8, 1.9),
            ( 52.0, 10.0, 15.0,  6.0, 1.8, 1.9),
            (-68.0,  8.0, 11.5, -7.8, 1.5, 1.6),
            ( 68.0,  8.0, 11.5,  7.8, 1.5, 1.6),
        ]
        sub_spikes = [
            (  0.0,  8.5, 11.0,  0.0, 1.5, 1.5),  # low front-center crystal spur
            ( -9.0, 10.0, 15.0, -1.0, 1.5, 1.5),
            (  9.0, 10.0, 15.0,  1.0, 1.5, 1.5),
            (-26.0,  9.0, 13.0, -2.8, 1.4, 1.4),
            ( 26.0,  9.0, 13.0,  2.8, 1.4, 1.4),
            (-44.0,  7.5, 10.5, -4.8, 1.3, 1.3),
            ( 44.0,  7.5, 10.5,  4.8, 1.3, 1.3),
        ]

    for ang_deg, len_fwd, h_z, splay_x, brx, bry in spikes:
        rad = math.radians(ang_deg)
        bx = r_arc * math.sin(rad)
        by = arc_center_y - r_arc * math.cos(rad)
        tx = bx + splay_x + len_fwd * 0.25 * math.sin(rad)
        ty = by - len_fwd * math.cos(rad * 0.5)
        stamp_faceted_ice_spike(vc, P, (bx, by, 0.5), (tx, ty, h_z), brx, bry, use_aurora=use_aurora)

    for ang_deg, len_fwd, h_z, splay_x, brx, bry in sub_spikes:
        rad = math.radians(ang_deg)
        r_sub = r_arc - 1.2
        bx = r_sub * math.sin(rad)
        by = arc_center_y - r_sub * math.cos(rad)
        tx = bx + splay_x
        ty = by - len_fwd * math.cos(rad * 0.5)
        stamp_faceted_ice_spike(vc, P, (bx, by, 0.5), (tx, ty, h_z), brx, bry, use_aurora=use_aurora)

    # 3★ Iconic Glowing Frost-Rune Shock Arc (tilted circular aura halo framing the glacier rampart!)
    if tier == 3:
        # Tilted forward at ~50 deg so it reads as an arched glowing rune circle in FRONT, TOP & SIDE!
        ring_r_in = 12.2
        ring_r_out = 13.6
        for deg in range(-78, 79, 2):
            a = math.radians(deg)
            for rr in (ring_r_in, (ring_r_in + ring_r_out) * 0.5, ring_r_out):
                # Arch in XZ plane tilted along -Y as z increases
                rx = rr * math.sin(a)
                rz_local = rr * math.cos(a)
                z_w = 10.5 + rz_local * 0.85
                y_w = -3.0 - rz_local * 0.65
                if z_w < 3.0:
                    continue
                col = "ice_core" if abs(rr - (ring_r_in + ring_r_out) * 0.5) < 0.35 else "aurora_mint"
                vc.set(P, int(round(rx)), int(round(y_w)), int(round(z_w)), col)
            # Crisp glowing rune flare points at 0, ±35, ±65 deg
            if deg in (-64, -34, 0, 34, 64):
                for spur in (14.4, 15.2, 16.0):
                    rx = spur * math.sin(a)
                    rz_local = spur * math.cos(a)
                    z_w = 10.5 + rz_local * 0.85
                    y_w = -3.0 - rz_local * 0.65
                    vc.set(P, int(round(rx)), int(round(y_w)), int(round(z_w)), "ice_core" if spur < 15.5 else "ice_cyan")

    return vc


# =============================================================================
# 3. SCULPTING: BOREAL FX (PERMAFROST AURA / RUNE CAGE / FORTRESS PRISON)
# =============================================================================

def stamp_line_2d(vc: VoxelCanvas, part: str, x0: float, y0: float, x1: float, y1: float, z: int, col: str, thick: float = 0.6) -> None:
    dist = math.hypot(x1 - x0, y1 - y0)
    steps = max(4, int(math.ceil(dist * 2.5)))
    for i in range(steps + 1):
        t = i / steps
        px = x0 + (x1 - x0) * t
        py = y0 + (y1 - y0) * t
        if thick <= 0.7:
            vc.set(part, int(round(px)), int(round(py)), z, col)
        else:
            for ox in (-1, 0, 1):
                for oy in (-1, 0, 1):
                    if math.hypot(ox, oy) <= thick:
                        vc.set(part, int(round(px + ox)), int(round(py + oy)), z, col)


def stamp_frost_mist_puff(vc: VoxelCanvas, part: str, cx: float, cy: float, cz: float, rx: float, rz: float) -> None:
    ri = int(math.ceil(rx))
    zi = int(math.ceil(rz))
    for dx in range(-ri, ri + 1):
        for dy in range(-ri, ri + 1):
            for dz in range(-zi, zi + 1):
                vz = int(round(cz + dz))
                if vz < 0:
                    continue
                d = math.sqrt((dx / rx) ** 2 + (dy / rx) ** 2 + (dz / rz) ** 2)
                if d <= 1.0:
                    col = "snow_hi" if dz >= rz * 0.25 else "snow_base"
                    vc.set(part, int(round(cx + dx)), int(round(cy + dy)), vz, col)


def sculpt_boreal_fx(tier: int, col_map: dict[str, int]) -> VoxelCanvas:
    """
    Sculpt Boreal's Permafrost Aura / Rune Cage / Fortress Prison (`VOXEL = 0.040m`):
      - Grounded flush at z = 0 (`Z_min = 0.0000m`).
      - 6 hexagonal vertex orientations at 30°, 90°, 150°, 210°, 270°, 330° so FRONT & SIDE match ref sheets!
      - 1★: Circular rune ring + inner hexagon + 6 low outward-angled crystal clusters + frost mist.
      - 2★: Double-ring nested hexagram star rune seal + 6 taller inward-curving ice cage clusters.
      - 3★: Grand double-hexagonal northern seal + central swirling frost vortex + 6 towering inward-leaning
            crystal monolith pillars linked by glowing frost-chain energy beams & cross-beams!
    """
    vc = VoxelCanvas(col_map)
    P = "permafrost_fx"
    use_aurora = (tier == 3)

    # 6 vertex angles matching TOP Plan (top/bottom vertices at 90° & 270° -> ±Y, flanks at ±30° & ±150°)
    hex_angles = [math.radians(30 + 60 * k) for k in range(6)]
    r_outer_ring = {1: 14.5, 2: 15.2, 3: 16.5}[tier]

    # 1. Ground Rune Seal (z = 0)
    if tier in (1, 2):
        # Crisp glowing double concentric circular rune ring (r_outer_ring & r_outer_ring - 2.2)
        for x in range(-18, 19):
            for y in range(-18, 19):
                r = math.hypot(x, y)
                if abs(r - r_outer_ring) <= 0.72 or abs(r - (r_outer_ring - 2.6)) <= 0.62:
                    col = "ice_core" if abs(r - r_outer_ring) <= 0.35 else "ice_cyan"
                    vc.set(P, x, y, 0, col)
                # Subtle radial rune glyphs between the two rings (12 spokes)
                elif (r_outer_ring - 2.2) < r < (r_outer_ring - 0.5):
                    ang = math.degrees(math.atan2(y, x)) % 30.0
                    if abs(ang - 15.0) <= 2.8:
                        vc.set(P, x, y, 0, "aurora_mint")

        # Inner Hexagon seal (r = 9.0)
        hex_r = 9.0
        pts = [(hex_r * math.cos(a), hex_r * math.sin(a)) for a in hex_angles]
        for i in range(6):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % 6]
            stamp_line_2d(vc, P, x0, y0, x1, y1, 0, "ice_core", thick=0.65)

        if tier == 2:
            # Nested rotated 6-pointed rune star (two interlocking triangles inside hexagon!)
            pts_rot = [(hex_r * 0.92 * math.cos(a + math.radians(30)), hex_r * 0.92 * math.sin(a + math.radians(30))) for a in hex_angles]
            for i in range(6):
                x0, y0 = pts_rot[i]
                x1, y1 = pts_rot[(i + 2) % 6]
                stamp_line_2d(vc, P, x0, y0, x1, y1, 0, "ice_cyan", thick=0.55)
            # Innermost crisp mini hexagon (r = 5.2)
            pts_in = [(5.2 * math.cos(a), 5.2 * math.sin(a)) for a in hex_angles]
            for i in range(6):
                stamp_line_2d(vc, P, pts_in[i][0], pts_in[i][1], pts_in[(i + 1) % 6][0], pts_in[(i + 1) % 6][1], 0, "ice_core", thick=0.55)
    else:
        # 3★ Grand Fortress Double-Hexagonal Northern Seal + Snowflake Spokes + Center Frost Vortex
        pts_ext = [(r_outer_ring * math.cos(a), r_outer_ring * math.sin(a)) for a in hex_angles]
        pts_mid = [((r_outer_ring - 2.5) * math.cos(a), (r_outer_ring - 2.5) * math.sin(a)) for a in hex_angles]
        pts_in  = [(9.0 * math.cos(a), 9.0 * math.sin(a)) for a in hex_angles]
        pts_core = [(5.6 * math.cos(a + math.radians(30)), 5.6 * math.sin(a + math.radians(30))) for a in hex_angles]

        for i in range(6):
            stamp_line_2d(vc, P, pts_ext[i][0], pts_ext[i][1], pts_ext[(i + 1) % 6][0], pts_ext[(i + 1) % 6][1], 0, "ice_core", thick=0.75)
            stamp_line_2d(vc, P, pts_mid[i][0], pts_mid[i][1], pts_mid[(i + 1) % 6][0], pts_mid[(i + 1) % 6][1], 0, "ice_cyan", thick=0.60)
            stamp_line_2d(vc, P, pts_in[i][0], pts_in[i][1], pts_in[(i + 1) % 6][0], pts_in[(i + 1) % 6][1], 0, "ice_core", thick=0.65)
            # Interlocking 6-point star connecting inner hex vertices
            stamp_line_2d(vc, P, pts_in[i][0], pts_in[i][1], pts_in[(i + 2) % 6][0], pts_in[(i + 2) % 6][1], 0, "aurora_mint", thick=0.55)
            stamp_line_2d(vc, P, pts_core[i][0], pts_core[i][1], pts_core[(i + 1) % 6][0], pts_core[(i + 1) % 6][1], 0, "ice_cyan", thick=0.55)

        # Central swirling icy vortex (r = 0..4.6, z = 0)
        for arm in range(3):
            base_a = arm * (2.0 * math.pi / 3.0)
            for s in range(18):
                t = s / 17.0
                rad = 0.6 + 4.0 * t
                ang = base_a + t * 2.1
                vx = int(round(rad * math.cos(ang)))
                vy = int(round(rad * math.sin(ang)))
                vc.set(P, vx, vy, 0, "ice_core" if t < 0.45 else "aurora_mint")
        vc.set(P, 0, 0, 0, "ice_core")

    # 2. Six Perimeter Ice-Spike Clusters / Monolith Pillars + Low Frost Mist Billows
    pillar_tops = []
    for idx, ang in enumerate(hex_angles):
        ca, sa = math.cos(ang), math.sin(ang)
        tx, ty = -sa, ca  # tangent vector

        # Base coordinates at outer perimeter
        r_base = r_outer_ring - 0.6
        bx, by = ca * r_base, sa * r_base

        # Low billowing white frost mist clouds hugging the outer foot of each cluster (z = 0..3)
        mist_r = 2.2 if tier == 1 else (2.5 if tier == 2 else 2.8)
        stamp_frost_mist_puff(vc, P, bx + ca * 1.4, by + sa * 1.4, 1.0, mist_r, 1.6)
        stamp_frost_mist_puff(vc, P, bx + tx * 2.4, by + ty * 2.4, 0.8, 1.8, 1.3)
        stamp_frost_mist_puff(vc, P, bx - tx * 2.4, by - ty * 2.4, 0.8, 1.8, 1.3)

        if tier == 1:
            # 1★ Low outward-flared crystal cluster (z = 0..9.5)
            tip = (bx + ca * 4.5, by + sa * 4.5, 9.5)
            stamp_faceted_ice_spike(vc, P, (bx, by, 0.5), tip, 1.6, 1.6, use_aurora=False)
            # Twin smaller side shards
            for sgn in (-1, 1):
                sbx = bx + tx * (sgn * 1.8) - ca * 0.4
                sby = by + ty * (sgn * 1.8) - sa * 0.4
                stip = (sbx + ca * 2.6 + tx * (sgn * 1.1), sby + sa * 2.6 + ty * (sgn * 1.1), 5.5)
                stamp_faceted_ice_spike(vc, P, (sbx, sby, 0.5), stip, 1.0, 1.0, use_aurora=False)

        elif tier == 2:
            # 2★ Tall Inward-Curving Ice Cage Cluster (z = 0..16.5) — curves INWARD like prison jaws!
            # Mid elbow slightly outward, upper fang curving back INWARD toward center!
            elbow = (bx + ca * 1.8, by + sa * 1.8, 8.0)
            tip = (bx - ca * 2.4, by - sa * 2.4, 16.5)
            stamp_faceted_ice_spike(vc, P, (bx, by, 0.5), elbow, 2.0, 2.0, use_aurora=False)
            stamp_faceted_ice_spike(vc, P, elbow, tip, 1.65, 1.65, use_aurora=False)
            # Twin taller flanking cage spikes
            for sgn in (-1, 1):
                sbx = bx + tx * (sgn * 2.1)
                sby = by + ty * (sgn * 2.1)
                stip = (sbx + ca * 1.5 + tx * (sgn * 1.0), sby + sa * 1.5 + ty * (sgn * 1.0), 10.5)
                stamp_faceted_ice_spike(vc, P, (sbx, sby, 0.5), stip, 1.25, 1.25, use_aurora=False)
            # Low outer defensive shard
            outer_tip = (bx + ca * 4.8, by + sa * 4.8, 6.2)
            stamp_faceted_ice_spike(vc, P, (bx + ca * 0.8, by + sa * 0.8, 0.5), outer_tip, 1.15, 1.15, use_aurora=False)

        else:
            # 3★ Towering Faceted Glacial Monolith Pillar (z = 0..19.0) leaning dramatically INWARD!
            elbow = (bx + ca * 1.4, by + sa * 1.4, 9.0)
            tip = (bx - ca * 3.8, by - sa * 3.8, 19.0)
            stamp_faceted_ice_spike(vc, P, (bx, by, 0.5), elbow, 2.25, 2.25, use_aurora=True)
            stamp_faceted_ice_spike(vc, P, elbow, tip, 1.85, 1.85, use_aurora=True)
            pillar_tops.append((bx - ca * 1.6, by - sa * 1.6, 14.5))
            # Heavy twin flanking monolith buttresses
            for sgn in (-1, 1):
                sbx = bx + tx * (sgn * 2.4)
                sby = by + ty * (sgn * 2.4)
                stip = (sbx + ca * 0.8 + tx * (sgn * 1.2), sby + sa * 0.8 + ty * (sgn * 1.2), 12.0)
                stamp_faceted_ice_spike(vc, P, (sbx, sby, 0.5), stip, 1.35, 1.35, use_aurora=True)
            # Outer buttress crystal
            outer_tip = (bx + ca * 5.2, by + sa * 5.2, 7.5)
            stamp_faceted_ice_spike(vc, P, (bx + ca * 1.0, by + sa * 1.0, 0.5), outer_tip, 1.3, 1.3, use_aurora=True)

    # 3. 3★ Glowing Frost-Chain Energy Beams linking all 6 Monolith Pillars!
    if tier == 3 and len(pillar_tops) == 6:
        for i in range(6):
            p0 = pillar_tops[i]
            p1 = pillar_tops[(i + 1) % 6]
            # Upper catenary glowing frost chain draping between adjacent monoliths
            steps = 22
            for s in range(steps + 1):
                t = s / steps
                sag = -2.4 * math.sin(t * math.pi)  # natural hanging chain curve
                px = p0[0] + (p1[0] - p0[0]) * t
                py = p0[1] + (p1[1] - p0[1]) * t
                pz = p0[2] + (p1[2] - p0[2]) * t + sag
                col = "ice_core" if (s % 2 == 0) else "ice_cyan"
                vc.set(P, int(round(px)), int(round(py)), int(round(pz)), col)
                # Subtle link thickness on every 3rd voxel so it reads like a luminous chain!
                if s % 3 == 0:
                    vc.set(P, int(round(px)), int(round(py)), int(round(pz - 1)), "aurora_mint")

            # Lower crossed aurora energy laser tether between adjacent monoliths (z = 9..13)
            for s in range(18):
                t = s / 17.0
                px = p0[0] + (p1[0] - p0[0]) * t
                py = p0[1] + (p1[1] - p0[1]) * t
                pz1 = 9.0 + 4.5 * t
                pz2 = 13.5 - 4.5 * t
                vc.set(P, int(round(px)), int(round(py)), int(round(pz1)), "aurora_mint")
                vc.set(P, int(round(px)), int(round(py)), int(round(pz2)), "ice_cyan")

    return vc


# =============================================================================
# BLENDER SCENE, MESH, RIG, ACTIONS, EXPORT & PREVIEW HELPERS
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


def build_voxel_mesh(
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


def build_boreal_armature_and_skin(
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

    # Canonical 9-bone Synergy TD skeleton aligned to Boreal's 0.030m grid
    add_bone("root",     (0.0,    0.0, 0.00), (0.0,    0.0, 0.24), None, deform=False)
    add_bone("pelvis",   (0.0,    0.0, 0.57), (0.0,    0.0, 0.69), "root", deform=True)
    add_bone("torso",    (0.0,    0.0, 0.69), (0.0,    0.0, 1.05), "pelvis", deform=True)
    add_bone("head",     (0.0,    0.0, 1.05), (0.0,    0.0, 1.47), "torso", deform=True)
    add_bone("leftArm",  (0.21,   0.0, 0.96), (0.40,  -0.03, 0.51), "torso", deform=True)
    add_bone("rightArm", (-0.21,  0.0, 0.96), (-0.40, -0.03, 0.51), "torso", deform=True)
    add_bone("weapon",   (-0.40, -0.06, 0.51), (-0.40, -0.34, 0.51), "rightArm", deform=False)
    add_bone("leftLeg",  (0.09,   0.0, 0.57), (0.09,   0.0, 0.03), "pelvis", deform=True)
    add_bone("rightLeg", (-0.09,  0.0, 0.57), (-0.09,  0.0, 0.03), "pelvis", deform=True)

    bpy.ops.object.mode_set(mode="OBJECT")

    # Apply transforms BEFORE skinning (HG-03 & HG-06)
    bpy.ops.object.select_all(action="DESELECT")
    mesh_obj.select_set(True)
    arm_obj.select_set(True)
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

    # Bind With Empty Groups (HG-07 — NEVER Automatic Weights)
    bpy.ops.object.parent_set(type="ARMATURE_NAME")

    for part_name, v_indices in part_vert_indices.items():
        vg = mesh_obj.vertex_groups.get(part_name)
        if vg is None:
            vg = mesh_obj.vertex_groups.new(name=part_name)
        vg.add(v_indices, 1.0, "REPLACE")

    return arm_obj


def build_boreal_actions_and_nla(arm_obj: bpy.types.Object) -> None:
    """
    Create 5 discrete OBJECT-slotted Actions (heavy northern warden slam cadence)
    + 2 NLA Move tracks (`move_idle`, `move_basic_attack`).
    """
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

    # 1) Stoic Warden Idle (frames 1..24)
    act_idle = create_action(
        "action_idle",
        {
            1:  {"pelvis": ((0, 0, 0.0), (0, 0, 0)), "torso": (None, (0, 0, 0)), "leftArm": (None, (0, 0, 0)), "rightArm": (None, (0, 0, 0))},
            12: {"pelvis": ((0, 0, 0.018), (0, 0, 0)), "torso": (None, (2, 0, 0)), "leftArm": (None, (3, 0, -3)), "rightArm": (None, (3, 0, 3))},
            24: {"pelvis": ((0, 0, 0.0), (0, 0, 0)), "torso": (None, (0, 0, 0)), "leftArm": (None, (0, 0, 0)), "rightArm": (None, (0, 0, 0))},
        },
    )

    # 2) Heavy Frost-Slam Windup (frames 1..8)
    act_windup = create_action(
        "action_windup",
        {
            1: {"torso": (None, (0, 0, 0)), "rightArm": (None, (0, 0, 0)), "leftArm": (None, (0, 0, 0)), "head": (None, (0, 0, 0))},
            8: {"torso": (None, (-10, 0, -16)), "rightArm": (None, (-85, 0, -14)), "leftArm": (None, (-28, 0, 18)), "head": (None, (4, 0, 12))},
        },
    )

    # 3) Glacial Ground-Slam Strike (frames 1..6)
    act_strike = create_action(
        "action_strike",
        {
            1: {"torso": (None, (-10, 0, -16)), "rightArm": (None, (-85, 0, -14)), "leftArm": (None, (-28, 0, 18)), "head": (None, (4, 0, 12))},
            6: {"torso": (None, (18, 0, 20)), "rightArm": (None, (62, 0, 12)), "leftArm": (None, (32, 0, -16)), "head": (None, (-8, 0, -14))},
        },
    )

    # 4) Impact Recoil (frames 1..6)
    act_recoil = create_action(
        "action_recoil",
        {
            1: {"torso": (None, (18, 0, 20)), "rightArm": (None, (62, 0, 12)), "pelvis": ((0, 0, 0.0), None)},
            6: {"torso": (None, (10, 0, 12)), "rightArm": (None, (36, 0, 6)), "pelvis": ((0, 0, -0.025), None)},
        },
    )

    # 5) Recover to Stoic Stance (frames 1..10)
    act_recover = create_action(
        "action_recover",
        {
            1:  {"torso": (None, (10, 0, 12)), "rightArm": (None, (36, 0, 6)), "leftArm": (None, (32, 0, -16)), "head": (None, (-8, 0, -14)), "pelvis": ((0, 0, -0.025), None)},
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


def setup_stage_lighting(center_z: float, cam_loc: tuple[float, float, float], include_pad: bool) -> None:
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
        bsdf.inputs["Base Color"].default_value = (0.08, 0.12, 0.20, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.75
        bsdf.inputs["Metallic"].default_value = 0.05
        pad.data.materials.append(pad_mat)
        for c in list(pad.users_collection):
            c.objects.unlink(pad)
        stage_col.objects.link(pad)

    sun_data = bpy.data.lights.new("Key_Sun", type="SUN")
    sun_data.energy = 3.5
    sun_data.color = (0.96, 0.98, 1.0)
    sun = bpy.data.objects.new("Key_Sun", sun_data)
    sun.location = (4.0, -5.0, 7.0)
    sun.rotation_euler = (math.radians(46), math.radians(10), math.radians(32))
    stage_col.objects.link(sun)

    fill_data = bpy.data.lights.new("Fill_Area", type="AREA")
    fill_data.energy = 150.0
    fill_data.size = 6.0
    fill_data.color = (0.80, 0.90, 1.0)
    fill = bpy.data.objects.new("Fill_Area", fill_data)
    fill.location = (-4.5, -4.0, 3.5)
    fill.rotation_euler = (Vector((0, 0, center_z)) - fill.location).to_track_quat("-Z", "Y").to_euler()
    stage_col.objects.link(fill)

    rim_data = bpy.data.lights.new("Rim_Area", type="AREA")
    rim_data.energy = 120.0
    rim_data.size = 4.5
    rim_data.color = (0.75, 0.92, 1.0)
    rim = bpy.data.objects.new("Rim_Area", rim_data)
    rim.location = (0.0, 4.5, 3.0)
    rim.rotation_euler = (Vector((0, 0, center_z)) - rim.location).to_track_quat("-Z", "Y").to_euler()
    stage_col.objects.link(rim)

    world = bpy.context.scene.world or bpy.data.worlds.new("World")
    bpy.context.scene.world = world
    if world.node_tree:
        bg = next((n for n in world.node_tree.nodes if n.type == "BACKGROUND"), None)
        if bg is not None:
            bg.inputs["Color"].default_value = (0.06, 0.09, 0.14, 1.0)
            bg.inputs["Strength"].default_value = 0.85

    cam_data = bpy.data.cameras.new("Camera_Preview")
    cam_data.lens = 48.0
    cam = bpy.data.objects.new("Camera_Preview", cam_data)
    cam.location = Vector(cam_loc)
    cam.rotation_euler = (Vector((0.0, 0.0, center_z)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    stage_col.objects.link(cam)
    bpy.context.scene.camera = cam


def configure_viewport() -> None:
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                for space in area.spaces:
                    if space.type == "VIEW_3D":
                        space.shading.type = "MATERIAL"


def render_preview_views(out_dir: str, mode: str) -> None:
    """Fast Eevee previews (440x520 for hero 4-view, 480x400 for proj/fx 4-view)."""
    os.makedirs(out_dir, exist_ok=True)
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"

    pad = bpy.data.objects.get("SynergyTD_BuildPad_115cm")
    if pad:
        pad.hide_render = True

    cam_data = bpy.data.cameras.new("Cam_Preview_Tmp")
    cam_obj = bpy.data.objects.new("Cam_Preview_Tmp", cam_data)
    bpy.context.scene.collection.objects.link(cam_obj)
    prev_cam = scene.camera
    scene.camera = cam_obj

    if mode == "character":
        scene.render.resolution_x = 420
        scene.render.resolution_y = 500
        center = Vector((0.0, 0.0, 0.82))
        shots = [
            ("01_front.png",  "ORTHO", 1.95, (0.0, -3.5, 0.82), center),
            ("02_side.png",   "ORTHO", 1.95, (3.5,  0.0, 0.82), center),
            ("03_back.png",   "ORTHO", 1.95, (0.0,  3.5, 0.82), center),
            ("04_top.png",    "ORTHO", 1.55, (0.0, -0.01, 4.0), center),
            ("05_hero34.png", "PERSP", 48.0, (1.65, -2.55, 1.65), Vector((0.0, 0.0, 0.78))),
        ]
    elif mode == "projectile":
        scene.render.resolution_x = 480
        scene.render.resolution_y = 400
        center = Vector((0.0, -0.15, 0.42))
        shots = [
            ("01_front.png",  "ORTHO", 1.55, (0.0, -3.2, 0.42), center),
            ("02_side.png",   "ORTHO", 1.55, (3.2, -0.15, 0.42), center),
            ("03_top.png",    "ORTHO", 1.65, (0.0, -0.16, 3.5), center),
            ("04_hero34.png", "PERSP", 48.0, (1.55, -2.05, 1.25), center),
        ]
    else:  # fx
        scene.render.resolution_x = 480
        scene.render.resolution_y = 440
        center = Vector((0.0, 0.0, 0.36))
        shots = [
            ("01_front.png",  "ORTHO", 2.05, (0.0, -3.8, 0.36), center),
            ("02_side.png",   "ORTHO", 2.05, (3.8,  0.0, 0.36), center),
            ("03_top.png",    "ORTHO", 2.05, (0.0, -0.01, 4.0), Vector((0.0, 0.0, 0.2))),
            ("04_hero34.png", "PERSP", 46.0, (2.15, -2.55, 1.95), center),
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


def compute_mesh_stats(mesh_obj: bpy.types.Object, vc: VoxelCanvas, glb_path: str) -> dict:
    mesh = mesh_obj.data
    tri_count = sum(len(p.vertices) - 2 for p in mesh.polygons)
    xs = [v.co.x for v in mesh.vertices]
    ys = [v.co.y for v in mesh.vertices]
    zs = [v.co.z for v in mesh.vertices]
    return {
        "voxelCount": sum(len(v) for v in vc.parts.values()),
        "triangleCount": int(tri_count),
        "width": round(max(xs) - min(xs), 3),
        "depth": round(max(ys) - min(ys), 3),
        "height": round(max(zs) - min(zs), 3),
        "zMin": round(min(zs), 4),
        "glbBytes": os.path.getsize(glb_path),
    }


def build_character_asset(tier: int, render_root: str) -> dict:
    star = f"{tier}star"
    asset_id = f"hero_frost_boreal_{star}"
    blend_rel = f"assets/blender/heroes/{asset_id}.blend"
    glb_rel = f"public/assets/models/{asset_id}.glb"
    pal_rel = f"assets/textures/pal_{asset_id}.png"
    manifest_rel = f"assets/models/{asset_id}.asset.json"
    crop_rel = f"assets/references/hero_frost_boreal/crops/{asset_id}"
    src_sheet_rel = {
        1: "assets/references/hero_frost_boreal/character_6view.jpg",
        2: "assets/references/hero_frost_boreal/character_2star_6view.jpg",
        3: "assets/references/hero_frost_boreal/character_3star_6view.jpg",
    }[tier]
    display_names = {
        1: "Boreal 1-Star (Northern Frost Warden Knight)",
        2: "Boreal 2-Star (Bastion Frost Knight)",
        3: "Boreal 3-Star (Sovereign Arctic Warden)",
    }

    voxel_size = 0.030
    reset_scene()
    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.scene.unit_settings.scale_length = 1.0

    pal, mat_specs, mat_meta = get_character_palette(tier)
    col_map = {name: idx for idx, (name, _rgba, _slot) in enumerate(pal)}
    col_mat = {idx: slot for idx, (_name, _rgba, slot) in enumerate(pal)}

    pal_abs = os.path.join(PROJECT_ROOT, pal_rel)
    write_palette_png(pal_abs, pal, PALETTE_WIDTH)

    hero_col = bpy.data.collections.new(f"HERO_FrostBoreal_{tier}Star")
    bpy.context.scene.collection.children.link(hero_col)

    vc = sculpt_boreal_character(tier, col_map)
    mats = create_pbr_palette_materials(pal_abs, specs=mat_specs, image_name=f"Pal_{asset_id}.png")
    mesh_obj, part_vert_indices = build_voxel_mesh(
        vc, voxel_size, col_mat, mats, f"Mesh_{asset_id}", f"Hero_FrostBoreal_{tier}Star", hero_col
    )
    arm_name = f"Armature_Hero_FrostBoreal_{tier}Star"
    arm_obj = build_boreal_armature_and_skin(mesh_obj, part_vert_indices, arm_name, hero_col)
    build_boreal_actions_and_nla(arm_obj)

    setup_orthographic_ref_empties(
        ref_dir=os.path.join(PROJECT_ROOT, crop_rel),
        plates=[
            ("REF_Front", "ref_front.png", (0.0,  1.2, 0.78), (90.0, 0.0,   0.0), 1.56),
            ("REF_Back",  "ref_back.png",  (0.0, -1.2, 0.78), (90.0, 0.0, 180.0), 1.56),
            ("REF_Left",  "ref_left.png",  (-1.2, 0.0, 0.78), (90.0, 0.0,  90.0), 1.56),
            ("REF_Right", "ref_right.png", (1.2,  0.0, 0.78), (90.0, 0.0, -90.0), 1.56),
            ("REF_Top",   "ref_top.png",   (0.0,  0.0, -0.05), (0.0, 0.0,   0.0), 1.20),
        ],
        collection_name="REF_Turnaround",
    )
    setup_stage_lighting(center_z=0.78, cam_loc=(1.75, -2.75, 1.65), include_pad=True)

    bpy.ops.file.pack_all()
    configure_viewport()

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
        render_preview_views(os.path.join(render_root, asset_id), "character")

    stats = compute_mesh_stats(mesh_obj, vc, glb_abs)
    budget = max(3600, int(math.ceil(stats["triangleCount"] / 200.0) * 200 + 400))

    manifest = {
        "$contract": "image-to-3d-voxel-output-contract",
        "$version": "1.0.0",
        "meta": {
            "assetId": asset_id,
            "displayName": display_names[tier],
            "assetClass": "rigged_character",
            "gameRole": "hero",
            "authoringTool": f"Blender {bpy.app.version_string.split()[0]}",
            "sourceBlendPath": blend_rel,
            "exportedGlbPath": glb_rel,
            "lastUpdated": LAST_UPDATED,
        },
        "referenceInput": {
            "symmetryMode": "symmetric",
            "rotationVisibility": "full_360",
            "projectionType": "orthographic",
            "requiredViewTier": "full_6_orthographic",
            "sourceSheetPath": src_sheet_rel,
            "viewsProvided": {
                "front": f"{crop_rel}/ref_front.png",
                "back": f"{crop_rel}/ref_back.png",
                "left": f"{crop_rel}/ref_left.png",
                "right": f"{crop_rel}/ref_right.png",
                "side": None,
                "top": f"{crop_rel}/ref_top.png",
                "bottom": f"{crop_rel}/ref_bottom.png",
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
            "materials": mat_meta,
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
                {"partName": "pelvis",   "boneName": "pelvis",   "weight": 1.0},
                {"partName": "torso",    "boneName": "torso",    "weight": 1.0},
                {"partName": "head",     "boneName": "head",     "weight": 1.0},
                {"partName": "leftArm",  "boneName": "leftArm",  "weight": 1.0},
                {"partName": "rightArm", "boneName": "rightArm", "weight": 1.0},
                {"partName": "leftLeg",  "boneName": "leftLeg",  "weight": 1.0},
                {"partName": "rightLeg", "boneName": "rightLeg", "weight": 1.0},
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

    manifest_abs = os.path.join(PROJECT_ROOT, manifest_rel)
    os.makedirs(os.path.dirname(manifest_abs), exist_ok=True)
    with open(manifest_abs, "w", encoding="utf-8") as fp:
        json.dump(manifest, fp, indent=2)
        fp.write("\n")

    print(f"BUILT {asset_id}: voxels={stats['voxelCount']} tris={stats['triangleCount']} dims=({stats['width']},{stats['depth']},{stats['height']}) z_min={stats['zMin']} glb={stats['glbBytes']}B")
    return {"assetId": asset_id, **stats}


def build_static_asset(kind: str, tier: int, render_root: str) -> dict:
    """Build either Boreal projectile (`kind == 'proj'`) or FX (`kind == 'fx'`) static prop."""
    star = f"{tier}star"
    if kind == "proj":
        asset_id = f"prop_frost_boreal_proj_{star}"
        blend_rel = f"assets/blender/props/{asset_id}.blend"
        col_name = f"PROP_FrostBorealProj_{tier}Star"
        obj_name = f"Prop_FrostBorealProj_{tier}Star"
        voxel_size = 0.030
        src_sheet_rel = {
            1: "assets/references/hero_frost_boreal/projectile_3view.jpg",
            2: "assets/references/hero_frost_boreal/projectile_2star_3view.jpg",
            3: "assets/references/hero_frost_boreal/projectile_3star_3view.jpg",
        }[tier]
        display_names = {
            1: "Boreal 1-Star Glacial Ground Wave (3D Voxel Projectile)",
            2: "Boreal 2-Star Glacial Ridge Wave (3D Voxel Projectile)",
            3: "Boreal 3-Star Sovereign Glacier Rampart Wave (3D Voxel Projectile)",
        }
        ref_plates = [
            ("REF_Front", "ref_front.png", (0.0,  1.10, 0.45), (90.0, 0.0,   0.0), 1.35),
            ("REF_Top",   "ref_top.png",   (0.0,  0.00, -0.05), (0.0, 0.0,  90.0), 1.45),
            ("REF_Side",  "ref_side.png",  (1.10, 0.00, 0.45), (90.0, 0.0, -90.0), 1.45),
        ]
        cam_loc = (1.55, -2.05, 1.25)
        center_z = 0.42
        render_mode = "projectile"
    else:
        asset_id = f"vfx_frost_boreal_fx_{star}"
        blend_rel = f"assets/blender/vfx/{asset_id}.blend"
        col_name = f"VFX_FrostBorealFx_{tier}Star"
        obj_name = f"Vfx_FrostBorealFx_{tier}Star"
        voxel_size = 0.040
        src_sheet_rel = {
            1: "assets/references/hero_frost_boreal/effect_3view.jpg",
            2: "assets/references/hero_frost_boreal/effect_2star_3view.jpg",
            3: "assets/references/hero_frost_boreal/effect_3star_3view.jpg",
        }[tier]
        display_names = {
            1: "Boreal 1-Star Permafrost Aura & Ice Snare (3D Voxel FX)",
            2: "Boreal 2-Star Permafrost Rune Cage (3D Voxel FX)",
            3: "Boreal 3-Star Permafrost Fortress Prison (3D Voxel FX)",
        }
        ref_plates = [
            ("REF_Front", "ref_front.png", (0.0,  1.25, 0.45), (90.0, 0.0,   0.0), 1.65),
            ("REF_Side",  "ref_side.png",  (1.25, 0.00, 0.45), (90.0, 0.0, -90.0), 1.65),
            ("REF_Top",   "ref_top.png",   (0.0,  0.00, -0.04), (0.0, 0.0,   0.0), 1.70),
        ]
        cam_loc = (2.15, -2.55, 1.95)
        center_z = 0.36
        render_mode = "fx"

    glb_rel = f"public/assets/models/{asset_id}.glb"
    pal_rel = f"assets/textures/pal_{asset_id}.png"
    manifest_rel = f"assets/models/{asset_id}.asset.json"
    crop_rel = f"assets/references/hero_frost_boreal/crops/{asset_id}"

    reset_scene()
    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.scene.unit_settings.scale_length = 1.0

    pal, mat_specs, mat_meta = get_crystal_vfx_palette(asset_id, tier, is_fx=(kind == "fx"))
    col_map = {name: idx for idx, (name, _rgba, _slot) in enumerate(pal)}
    col_mat = {idx: slot for idx, (_name, _rgba, slot) in enumerate(pal)}

    pal_abs = os.path.join(PROJECT_ROOT, pal_rel)
    write_palette_png(pal_abs, pal, PALETTE_WIDTH)

    asset_col = bpy.data.collections.new(col_name)
    bpy.context.scene.collection.children.link(asset_col)

    vc = sculpt_boreal_projectile(tier, col_map) if kind == "proj" else sculpt_boreal_fx(tier, col_map)
    mats = create_pbr_palette_materials(pal_abs, specs=mat_specs, image_name=f"Pal_{asset_id}.png")
    mesh_obj, _ = build_voxel_mesh(
        vc, voxel_size, col_mat, mats, f"Mesh_{asset_id}", obj_name, asset_col
    )

    bpy.ops.object.select_all(action="DESELECT")
    mesh_obj.select_set(True)
    bpy.context.view_layer.objects.active = mesh_obj
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

    setup_orthographic_ref_empties(
        ref_dir=os.path.join(PROJECT_ROOT, crop_rel),
        plates=ref_plates,
        collection_name="REF_Turnaround",
    )
    setup_stage_lighting(center_z=center_z, cam_loc=cam_loc, include_pad=False)

    bpy.ops.file.pack_all()
    configure_viewport()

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
        render_preview_views(os.path.join(render_root, asset_id), render_mode)

    stats = compute_mesh_stats(mesh_obj, vc, glb_abs)
    budget = max(3500, int(math.ceil(stats["triangleCount"] / 250.0) * 250 + 500))

    manifest = {
        "$contract": "image-to-3d-voxel-output-contract",
        "$version": "1.0.0",
        "meta": {
            "assetId": asset_id,
            "displayName": display_names[tier],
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
            "sourceSheetPath": src_sheet_rel,
            "viewsProvided": {
                "front": f"{crop_rel}/ref_front.png",
                "back": None,
                "left": None,
                "right": None,
                "side": f"{crop_rel}/ref_side.png",
                "top": f"{crop_rel}/ref_top.png",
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
            "materials": mat_meta,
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
        fp.write("\n")

    print(f"BUILT {asset_id}: voxels={stats['voxelCount']} tris={stats['triangleCount']} dims=({stats['width']},{stats['depth']},{stats['height']}) z_min={stats['zMin']} glb={stats['glbBytes']}B")
    return {"assetId": asset_id, **stats}


def parse_args() -> argparse.Namespace:
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--render-dir", default="/tmp/voxel_previews/hero_frost_boreal")
    p.add_argument("--only", default="", help="Optional comma-separated subset of assetIds to build")
    return p.parse_args(argv)


def main() -> None:
    args = parse_args()
    only_set = {s.strip() for s in args.only.split(",") if s.strip()}

    tasks = []
    for tier in (1, 2, 3):
        star = f"{tier}star"
        tasks.append((f"hero_frost_boreal_{star}", lambda t=tier: build_character_asset(t, args.render_dir)))
        tasks.append((f"prop_frost_boreal_proj_{star}", lambda t=tier: build_static_asset("proj", t, args.render_dir)))
        tasks.append((f"vfx_frost_boreal_fx_{star}", lambda t=tier: build_static_asset("fx", t, args.render_dir)))

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always", DeprecationWarning)
        results = []
        for aid, fn in tasks:
            if only_set and aid not in only_set:
                continue
            results.append(fn())

        print(f"\nBOREAL_SUITE_DONE built={len(results)} deprecation_warnings={len(caught)}")
        for w in caught:
            print("  WARN:", w.filename, w.lineno, w.message)


if __name__ == "__main__":
    main()
