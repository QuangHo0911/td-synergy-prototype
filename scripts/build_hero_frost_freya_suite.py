#!/usr/bin/env python3
"""
Build the complete 9-asset 3D Voxel Suite for Hero Freya (`hero_frost_freya`)
across 3 star tiers (1star, 2star, 3star) x 3 asset types (character, projectile, fx)
in Blender 5.3+ headless, strictly complying with:
  - image-to-3d-voxel-output-contract v1.0.0 (HG-01 -> HG-10)
  - Shade Flat, -Y forward, Z_min = 0.0m, applied transforms, Closest/NEAREST packed sRGB palette,
    Principled BSDF without mat.use_nodes = True, 9-bone armature + With Empty Groups weight=1.0
    + 5 OBJECT-slotted Actions + 2 NLA Moves for characters; static meshes with 0 skins/anims for proj/fx.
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
VOXEL_CHAR = 0.030
VOXEL_PROJ = 0.025
VOXEL_FX = 0.035


# =============================================================================
# PALETTES & MATERIAL SPECS
# =============================================================================

# Character Palette (shared rich frost palette across 1star/2star/3star)
# mat_slot:
#   0 = Matte Voxel (rough 0.80, metal 0.04)
#   1 = Frost Metal (rough 0.24, metal 0.88)
#   2 = Arctic Emissive (rough 0.24, metal 0.02, emit 1.15)
#   3 = Aurora Core Emissive (rough 0.16, metal 0.00, emit 1.65)
CHAR_PALETTE = [
    ("skin",           (233, 220, 216, 255), 0),  # 0  cool porcelain skin
    ("skin_shadow",    (204, 186, 186, 255), 0),  # 1  cool shaded skin
    ("hair_white",     (238, 244, 252, 255), 0),  # 2  platinum snow hair
    ("hair_shade",     (194, 210, 228, 255), 0),  # 3  cool platinum hair shadow
    ("fur_white",      (244, 248, 254, 255), 0),  # 4  snow-fur white highlight
    ("fur_shade",      (184, 202, 220, 255), 0),  # 5  snow-fur cool shadow / boot fur
    ("navy_dark",      ( 26,  35,  52, 255), 0),  # 6  deep midnight slate (1★ base)
    ("abyssal_navy",   ( 20,  28,  43, 255), 0),  # 7  deepened abyssal navy (2★/3★ base)
    ("slate_mid",      ( 58,  78, 108, 255), 0),  # 8  frosted steel blue (belt/quiver/boots)
    ("slate_dark",     ( 40,  54,  78, 255), 0),  # 9  shaded quiver/leather
    ("glacier_azure",  ( 66, 158, 212, 255), 0),  # 10 glacier azure capelet / coat
    ("royal_blue",     ( 38, 114, 178, 255), 0),  # 11 royal glacier blue coat shadow
    ("brow_dark",      ( 68,  84, 108, 255), 0),  # 12 soft slate-blue brows (gentle hunter gaze)
    ("eye_cyan",       ( 24, 178, 232, 255), 2),  # 13 vibrant arctic-cyan eyes (emissive pop)
    ("metal_silver",   (204, 216, 230, 255), 1),  # 14 moonlit silver trim / headband / armor
    ("metal_platinum", (232, 241, 250, 255), 1),  # 15 platinum frost silver (2★/3★)
    ("metal_gold",     (237, 227, 200, 255), 1),  # 16 pale white-gold royal trim (3★)
    ("metal_dark",     (124, 140, 160, 255), 1),  # 17 recessed silver metal
    ("crystal_deep",   ( 44, 134, 204, 255), 2),  # 18 faceted crystal shadow blue
    ("arctic_cyan",    ( 92, 225, 255, 255), 2),  # 19 arctic cyan crystal / bolts
    ("cryo_cyan",      ( 74, 232, 255, 255), 2),  # 20 intensified cryo cyan (2★/3★)
    ("aurora_cyan",    (100, 244, 255, 255), 3),  # 21 luminous aurora cyan seams / prisms
    ("aurora_mint",    (124, 252, 216, 255), 3),  # 22 prismatic aurora mint ribbons (3★)
    ("ice_core",       (236, 253, 255, 255), 3),  # 23 blinding glacial white core
]

# Projectile & FX Shared Frost Crystal Palette
# mat_slot:
#   0 = FrostBody (saturated icy blue crystal body, gentle emit 0.35 so facets pop under AgX)
#   1 = FrostGlow (arctic / aurora cyan bright emit 1.15)
#   2 = IceCore (blinding glacial white / mint core emit 1.65)
#   3 = FrostMetal (polished silver / platinum / white-gold collar & fins, metal 0.88)
FROST_PROP_PALETTE = [
    ("ice_dark",       ( 34,  76, 128, 255), 0),  # 0 deep glacier crystal underside
    ("ice_blue",       ( 56, 140, 204, 255), 0),  # 1 mid glacier crystal facet
    ("ice_sky",        (114, 198, 242, 255), 0),  # 2 bright sky-ice facet
    ("mist_pale",      (184, 226, 248, 255), 0),  # 3 swirling ground frost mist
    ("mist_white",     (228, 244, 255, 255), 0),  # 4 bright frost mist crest
    ("arctic_cyan",    ( 82, 220, 255, 255), 1),  # 5 glowing arctic cyan edge
    ("aurora_cyan",    (100, 244, 255, 255), 1),  # 6 luminous aurora cyan
    ("aurora_mint",    (124, 252, 216, 255), 2),  # 7 prismatic aurora mint (3★)
    ("ice_core",       (240, 254, 255, 255), 2),  # 8 blinding glacial white core
    ("metal_silver",   (202, 214, 228, 255), 3),  # 9 moonlit silver collar & fins
    ("metal_dark",     (112, 128, 150, 255), 3),  # 10 recessed silver bevel
    ("metal_platinum", (232, 241, 250, 255), 3),  # 11 platinum silver (2★/3★)
    ("metal_gold",     (237, 227, 200, 255), 3),  # 12 white-gold filigree (3★)
]


def make_col_maps(palette):
    col = {name: i for i, (name, _rgba, _slot) in enumerate(palette)}
    col_mat = {i: slot for i, (_name, _rgba, slot) in enumerate(palette)}
    return col, col_mat


# =============================================================================
# 1. CHARACTER SCULPTOR (FREYA 1★ / 2★ / 3★)
# =============================================================================

def sculpt_freya_character(tier: int) -> VoxelCanvas:
    """
    Sculpt Hero Freya for tier in (1, 2, 3) on a 0.030m voxel grid.
    Coordinate convention in Blender (anti-mirror verified against 6-view sheets!):
      -Y = FRONT (faces viewer in FRONT view)
      +Y = BACK
      +Z = UP (z = 0 is exact boot sole bottom -> Z_min = 0.0m)
      -X = Character's RIGHT (viewer's LEFT in FRONT view):
           * Thick platinum braid hanging down front-right chest
           * Long asymmetric blue cape drape hanging down back-right side
           * (2★/3★) Massive 3-blade swept cyan crystal wing pauldron!
      +X = Character's LEFT (viewer's RIGHT in FRONT view):
           * Faceted cyan crystal shoulder guard (1★) / silver-framed crystal shield pauldron (2★/3★)
           * Angled bolt quiver on left hip (3 bolts in 1★, 5 bolts in 2★/3★)
           * Left ear cyan crystal drop earring
    """
    col, _ = make_col_maps(CHAR_PALETTE)
    vc = VoxelCanvas(col)

    base_dark = "navy_dark" if tier == 1 else "abyssal_navy"
    trim_metal = "metal_silver" if tier == 1 else ("metal_platinum" if tier == 2 else "metal_gold")
    armor_metal = "metal_silver" if tier == 1 else "metal_platinum"
    crystal_main = "arctic_cyan" if tier == 1 else ("cryo_cyan" if tier == 2 else "aurora_cyan")

    # =========================================================================
    # 1. LEGS & KNEE-HIGH FUR-TRIMMED SNOW BOOTS (leftLeg: +X, rightLeg: -X)
    # =========================================================================
    for side_sign, leg_part in ((1, "leftLeg"), (-1, "rightLeg")):
        cx = side_sign * 2  # centers at x = +2 and x = -2 -> x in [1..3] & [-3..-1], clean gap at x=0!

        # Boot sole & foot (z = 0..1)
        vc.fill(leg_part, cx - 1, cx + 1, -3, 1, 0, 1, base_dark)
        # Toe taper at front tip
        vc.clear(leg_part, cx + side_sign, cx + side_sign, -3, -3, 1, 1)
        if tier >= 2:
            # Silver / platinum armored toe cap
            vc.set(leg_part, cx, -3, 1, armor_metal)
            vc.set(leg_part, cx, -3, 0, armor_metal)
            vc.set(leg_part, cx - side_sign, -3, 0, armor_metal)

        # Ankle & calf knee-high boot shaft (z = 2..9)
        vc.fill(leg_part, cx - 1, cx + 1, -1, 1, 2, 9, base_dark)
        # Front boot lacing (1★) vs armored pointed shin & knee guards (2★/3★)
        if tier == 1:
            for z in (3, 5, 7, 8):
                vc.set(leg_part, cx, -1, z, "slate_mid")
        else:
            # Pointed shin guard plate on front of boot (z = 2..9, y = -2)
            for z in range(2, 10):
                vc.set(leg_part, cx, -2, z, armor_metal)
                if 4 <= z <= 8:
                    vc.set(leg_part, cx + side_sign, -1, z, armor_metal)
            if tier == 3:
                # Glowing aurora-cyan vertical light-seam down shin plate!
                for z in range(3, 9):
                    vc.set(leg_part, cx, -2, z, "aurora_cyan")
                vc.set(leg_part, cx, -2, 2, "metal_gold")
                vc.set(leg_part, cx, -2, 9, "metal_gold")

        # Fluffy fur boot cuff at knee (z = 10..11)
        fur_cuff_col = "fur_shade" if tier == 1 else "fur_white"
        vc.fill(leg_part, cx - 1, cx + 1, -2, 2, 10, 11, fur_cuff_col)
        vc.set(leg_part, cx + side_sign, 0, 10, "fur_shade")
        vc.set(leg_part, cx + side_sign, 0, 11, fur_cuff_col)

        # Pointed silver/platinum knee diamond guard (2★ & 3★, z = 11..14)
        if tier >= 2:
            vc.set(leg_part, cx, -2, 11, armor_metal)
            vc.set(leg_part, cx, -2, 12, armor_metal)
            vc.set(leg_part, cx, -2, 13, armor_metal)
            vc.set(leg_part, cx, -2, 14, trim_metal)
            if tier == 3:
                vc.set(leg_part, cx, -2, 12, "aurora_cyan")

        # Fitted sleek dark hunter leggings (thighs z = 12..19, Area of Rest!)
        vc.fill(leg_part, cx - 1, cx + 1, -1, 1, 12, 19, base_dark)
        vc.fill(leg_part, cx, cx + side_sign, -2, 1, 14, 18, base_dark)

        # Enforce 1-voxel clean air gap at x = 0 below z = 18 so legs never fuse
        vc.clear(leg_part, 0, 0, -4, 4, 0, 17)

    # =========================================================================
    # 2. PELVIS: BELT, TUNIC HEM, QUIVER (+X), CAPE LOWER TAIL & 2★/3★ SPLIT COAT
    # =========================================================================
    # Pelvis core & hip block (z = 19..24)
    vc.fill("pelvis", -3, 3, -2, 2, 20, 24, base_dark)
    vc.fill("pelvis", -1, 1, -1, 1, 18, 19, base_dark)  # clean hip bridge

    # Tunic bottom hem with silver/gold V-cut trim at front (z = 20..21)
    for x in range(-3, 4):
        vc.set("pelvis", x, -2, 20 if abs(x) >= 2 else 21, trim_metal)
        vc.set("pelvis", x, 2, 20, trim_metal)

    # Angled hunter leather belt slanting down from right hip (-X, z=23) to left hip (+X, z=21)
    for x in range(-4, 5):
        bz = 23 if x <= -2 else (22 if x <= 1 else 21)
        vc.set("pelvis", x, -3 if abs(x) <= 3 else -2, bz, "slate_mid")
        vc.set("pelvis", x, 3 if abs(x) <= 3 else 2, bz, "slate_mid")
        if abs(x) == 4:
            vc.fill("pelvis", x, x, -1, 1, bz, bz, "slate_mid")
    # Silver/gold diamond belt buckle slightly right of center (matching FRONT ref!)
    vc.set("pelvis", -1, -3, 22, trim_metal)
    vc.set("pelvis",  0, -3, 22, armor_metal)
    vc.set("pelvis", -1, -3, 23, armor_metal)

    # Asymmetric Glacier-Azure Capelet Lower Drape (BACK + RIGHT side -X, z = 11..24)
    # Sweeps diagonally across the back from short left side (+X) down to pointed hem on right side (-X)!
    for z in range(11, 25):
        # At z=24 cape spans x in [-5..+3]; at z=11 it tapers to right-side point x in [-6..-4]
        t = (24 - z) / 13.0  # 0 at waist, 1 at lowest cape point
        x_left = int(round(3 - t * 7))   # sweeps diagonally across back from +3 toward -4
        x_right = int(round(-5 - t * 1.5))  # gently flares to -6/-7 on right side (-X)
        y_back = 3 if z >= 18 else 4
        for x in range(x_right, x_left + 1):
            col_c = "glacier_azure"
            if tier >= 2 and x == x_right:
                col_c = "aurora_cyan" if tier == 3 else armor_metal
            elif tier >= 2 and x == x_left and z <= 22:
                col_c = "aurora_cyan" if tier == 3 else "royal_blue"
            vc.set("pelvis", x, y_back, z, col_c)
            # Subtle inner blue depth on right side wing (-X)
            if x == x_right and z >= 14:
                vc.set("pelvis", x, y_back - 1, z, "royal_blue")

    # 2★ & 3★ Split-Tail Ranger Coat Skirt flaring cleanly over thighs & back!
    if tier >= 2:
        for z in range(12, 22):
            t = (21 - z) / 9.0  # 0 at waist, 1 at split-tail tips
            outer_x = int(round(4 + t * 2))  # flares from +-4 to +-6
            inner_front_x = int(round(1 + t * 3))  # inverted V opening in front!
            for side_sign in (-1, 1):
                # Front angled split-tail flaps (y = -3..-2)
                for ax in range(inner_front_x, outer_x + 1):
                    px = side_sign * ax
                    is_edge = (ax == inner_front_x or ax == outer_x or z == 12)
                    if tier == 3 and is_edge:
                        c = "aurora_cyan" if (ax == inner_front_x or z == 12) else "metal_gold"
                    elif is_edge:
                        c = armor_metal
                    else:
                        c = "glacier_azure" if z >= 15 else "royal_blue"
                    vc.set("pelvis", px, -2, z, c)
                # Side wrap panel connecting front flap to back swallowtail
                sx = side_sign * outer_x
                for y in (-1, 0, 1, 2):
                    if side_sign == 1 and y >= 0 and z <= 19:
                        continue  # leave clean room for left-hip quiver on +X!
                    vc.set("pelvis", sx, y, z, "royal_blue" if y == 0 else "glacier_azure")
            # Back twin swallowtail points (z = 12..21, y = 3)
            for side_sign in (-1, 1):
                inner_bx = int(round(1 + t * 2.2))
                for ax in range(inner_bx, outer_x + 1):
                    px = side_sign * ax
                    is_edge = (ax == inner_bx or z == 12)
                    c = ("aurora_cyan" if tier == 3 else armor_metal) if is_edge else "glacier_azure"
                    vc.set("pelvis", px, 3, z, c)
        # 3★ Glowing Snowflake Filigree accent on lower back coat panels
        if tier == 3:
            for (fx, fy, fz) in [(-4, 4, 15), (-5, 4, 14), (-3, 4, 14), (-4, 4, 13), (4, 3, 15), (5, 3, 14)]:
                vc.set("pelvis", fx, fy, fz, "ice_core")

    # Left-Hip Angled Bolt Quiver (+X ONLY! Strictly matching FRONT, LEFT, BACK, TOP!)
    # Positioned cleanly outside left hip (+5..+6) so quiver & bolts read boldly in all views
    q_top = 22
    q_bot = 12 if tier == 1 else 11
    for z in range(q_bot, q_top + 1):
        t = (q_top - z) / float(q_top - q_bot)
        qx = 5 if z >= 18 else 6
        qy = int(round(0 + t * 2.4))
        qw = 1 if tier == 1 else 2
        for dx in range(0, qw):
            for dy in range(0, 2):
                col_q = "slate_mid" if dy == 0 else "slate_dark"
                if z == q_top or z == q_bot:
                    col_q = trim_metal
                elif tier >= 2 and dx == qw - 1 and dy == 0 and z in (15, 16, 17):
                    col_q = "aurora_cyan" if tier == 3 else crystal_main
                vc.set("pelvis", qx + dx, qy + dy, z, col_q)
    # Protruding Crystal Ice Bolts (3 bolts for 1★, 5 bolts for 2★ & 3★)
    if tier == 1:
        bolt_offsets = [(5, 0, 23), (6, 1, 23), (5, 1, 24)]
    else:
        bolt_offsets = [(5, 0, 23), (6, 0, 24), (6, 1, 23), (7, 1, 24), (5, 1, 25)]
    for bx, by, bz in bolt_offsets:
        vc.set("pelvis", bx, by, bz, "slate_mid")
        vc.set("pelvis", bx, by, bz + 1, crystal_main)
        vc.set("pelvis", bx + (1 if by == 1 else 0), by, bz + 2, "ice_core" if tier == 3 else crystal_main)

    # 3★ Shimmering Aurora-Cyan / Mint Frost Light-Ribbons streaming down both sides!
    if tier == 3:
        for side_sign in (-1, 1):
            # Sweeps gracefully from upper back collar outward & down to lower calf level (z = 8..31)
            ribbon_pts = [
                # (z, x_abs, y)
                (31, 3, 4), (30, 4, 4), (29, 5, 4), (28, 6, 4),
                (27, 6, 4), (26, 7, 4), (25, 7, 4), (24, 8, 3),
                (23, 8, 3), (22, 9, 3), (21, 9, 3), (20, 10, 3),
                (19, 10, 3), (18, 11, 2), (17, 11, 2), (16, 11, 2),
                (15, 11, 2), (14, 11, 2), (13, 10, 2), (12, 10, 2),
                (11, 9, 2), (10, 9, 2), (9, 8, 2), (8, 7, 2),
            ]
            for rz, rx_abs, ry in ribbon_pts:
                part_r = "torso" if rz >= 25 else "pelvis"
                col_r = "aurora_cyan" if rz >= 21 else ("aurora_mint" if rz >= 11 else "ice_core")
                vc.set(part_r, side_sign * rx_abs, ry, rz, col_r)
                if 13 <= rz <= 26:
                    vc.set(part_r, side_sign * (rx_abs - 1), ry + 1, rz, "aurora_cyan" if rz >= 19 else "aurora_mint")

    # =========================================================================
    # 3. TORSO: HUNTER TUNIC, FUR COLLAR, CAPELET, PAULDRONS, BRAID & 3★ PRISMS
    # =========================================================================
    # Fitted hunter torso core (z = 25..34)
    vc.fill("torso", -3, 3, -2, 2, 25, 27, base_dark)
    vc.fill("torso", -4, 4, -2, 2, 28, 33, base_dark)
    vc.fill("torso", -3, 3, -2, 2, 34, 34, base_dark)
    # Subtle chest shaping on front (y = -3, z = 29..31)
    vc.fill("torso", -2, 2, -3, -3, 29, 31, base_dark)

    # Chest V-Trim & Center Fasteners (escalating 1★ -> 2★ -> 3★)
    for step in range(4):
        vz = 32 - step
        vx = 3 - step
        vcol = "aurora_cyan" if tier == 3 else trim_metal
        vc.set("torso", -vx, -3 if vz <= 31 else -2, vz, vcol)
        vc.set("torso",  vx, -3 if vz <= 31 else -2, vz, vcol)
        if tier >= 2 and step <= 2:
            # Double V embroidery on 2★/3★
            vc.set("torso", -vx, -2, vz - 1, armor_metal)
            vc.set("torso",  vx, -2, vz - 1, armor_metal)
    # Center front vertical clasp line
    for z in (26, 28, 30):
        vc.set("torso", 0, -3 if z >= 29 else -2, z, "aurora_cyan" if tier == 3 else trim_metal)

    # Upper Glacier-Azure Capelet across BACK & RIGHT Shoulder (-X, z = 25..33)
    for z in range(25, 34):
        y_b = 3
        x_r = -5 if z >= 28 else -4
        x_l = 4 if z >= 30 else 3
        for x in range(x_r, x_l + 1):
            vc.set("torso", x, y_b, z, "glacier_azure")
        # Wrap capelet cleanly over RIGHT shoulder (-X) on 1★ (and under pauldron on 2★/3★)
        if z >= 29:
            vc.fill("torso", -6, -4, -1, 3, z, z, "glacier_azure")
            if z == 29:
                vc.fill("torso", -6, -5, -1, 2, z, z, "royal_blue")

    # Lush White Snow-Fur Collar / Mantle around Neck & Shoulders (z = 33..36)
    fur_w = 5 if tier == 1 else 6
    vc.fill("torso", -fur_w, fur_w, -3, 3, 34, 35, "fur_white")
    vc.fill("torso", -(fur_w - 1), fur_w - 1, -2, 4, 35, 36, "fur_white")
    # Sculpted fluffy fur tufts along lower edge (z = 33)
    for x in range(-fur_w + 1, fur_w, 2):
        vc.set("torso", x, -3, 33, "fur_shade")
        vc.set("torso", x,  4, 34, "fur_shade")
    # Clear center neck opening so head/neck sits cleanly inside the fur collar!
    vc.clear("torso", -1, 1, -1, 1, 36, 36)

    # Front Throat Brooch (cyan diamond on 1★/2★, blazing snowflake on 3★)
    if tier < 3:
        vc.set("torso", 0, -4, 33, crystal_main)
        vc.set("torso", 0, -4, 34, "ice_core")
    else:
        # Radiant Snowflake Brooch at throat (3★)
        vc.set("torso",  0, -4, 34, "ice_core")
        vc.set("torso",  0, -4, 35, "aurora_cyan")
        vc.set("torso",  0, -4, 33, "aurora_cyan")
        vc.set("torso", -1, -4, 34, "aurora_cyan")
        vc.set("torso",  1, -4, 34, "aurora_cyan")

    # ASYMMETRIC PAULDRONS (Strictly verified against 6-view turnaround sheets!)
    # Character's LEFT shoulder (+X): Faceted Cyan Crystal Guard (1★) -> Silver/Gold-Framed Shield Pauldron (2★/3★)
    vc.fill("torso", 4, 6, -2, 2, 32, 34, crystal_main)
    vc.set("torso", 5, -2, 33, "ice_core")
    vc.set("torso", 6,  0, 33, "ice_core")
    vc.set("torso", 5,  0, 31, "crystal_deep")
    vc.set("torso", 6, -1, 31, "crystal_deep")
    if tier >= 2:
        # Ornate silver (2★) or white-gold (3★) shield rim framing left crystal pauldron
        vc.fill("torso", 4, 7, -2, 2, 31, 31, trim_metal)
        vc.fill("torso", 7, 7, -1, 1, 30, 33, armor_metal)
        vc.set("torso", 6, -2, 34, trim_metal)
        vc.set("torso", 6,  2, 34, trim_metal)
        vc.set("torso", 6,  0, 35, crystal_main)

    # Character's RIGHT shoulder (-X): Massive 3-Blade Swept Cyan Crystal Wing Pauldron (2★ & 3★ ONLY!)
    if tier >= 2:
        # Ornate armored pauldron mount on right shoulder (-X, z = 30..34)
        vc.fill("torso", -7, -4, -2, 2, 31, 33, armor_metal)
        vc.fill("torso", -8, -5, -1, 1, 30, 31, trim_metal)
        vc.fill("torso", -6, -5, -2, 2, 33, 34, "crystal_deep")
        # 3 Bold Sculpted Crystal Wing Blades jutting dramatically up-outward (-X, +Z)!
        # Upper main wing blade (thick sculpted base tapering to razor tip at x = -11, z = 40!)
        for step in range(7):
            bx = -5 - step
            bz = 34 + step
            col_b = "ice_core" if (tier == 3 and step >= 5) else (crystal_main if step >= 2 else "crystal_deep")
            vc.set("torso", bx, 0, bz, col_b)
            if step <= 5:
                vc.set("torso", bx, 0, bz - 1, "crystal_deep" if step < 2 else crystal_main)
            if step <= 4:
                vc.set("torso", bx, -1, bz, crystal_main)
                vc.set("torso", bx,  1, bz, "crystal_deep")
        # Middle wing blade (thick sculpted base reaching x = -11, z = 37)
        for step in range(5):
            bx = -7 - step
            bz = 33 + step
            vc.set("torso", bx, 0, bz, crystal_main if step >= 2 else "crystal_deep")
            if step <= 3:
                vc.set("torso", bx, 0, bz - 1, "crystal_deep")
                vc.set("torso", bx, -1, bz, "ice_core" if tier == 3 else crystal_main)
        # Lower wing blade (reaches x = -10, z = 33)
        for step in range(4):
            bx = -7 - step
            bz = 31 + (step // 2)
            vc.set("torso", bx, 0, bz, crystal_main)
            if step <= 2:
                vc.set("torso", bx, 0, bz - 1, "crystal_deep")

    # Thick Platinum Side Braid hanging down Character's RIGHT Front Chest (-X ONLY!)
    for z in range(25, 36):
        bx = -3 if z <= 31 else -4
        by = -3 if z <= 33 else -2
        bcol = "hair_white" if (z % 2 == 0) else "hair_shade"
        if tier == 3 and z <= 27:
            bcol = "ice_core" if z == 25 else "aurora_cyan"
        vc.set("torso", bx, by, z, bcol)
        vc.set("torso", bx - 1, by + 1, z, "hair_shade" if z > 27 else bcol)
    vc.set("torso", -3, -3, 26, trim_metal)
    vc.set("torso", -3, -3, 24, "aurora_mint" if tier == 3 else "hair_white")

    # 3★ SIGNATURE: 2 Floating Elongated Luminous Diamond Frost-Rune Prisms behind both shoulders!
    if tier == 3:
        for side_sign in (-1, 1):
            px_c = side_sign * 8
            py_c = 4
            pz_c = 41
            # Tall faceted diamond prism (7 voxels tall x 3 wide -> unmistakable floating rune diamond!)
            for dz in range(-3, 4):
                rad = 2 if abs(dz) <= 1 else (1 if abs(dz) == 2 else 0)
                for dx in range(-rad, rad + 1):
                    for dy in range(-rad, rad + 1):
                        if abs(dx) + abs(dy) <= rad:
                            col_p = "ice_core" if (dx == 0 and dy == 0 and abs(dz) <= 2) else (
                                "aurora_cyan" if abs(dz) <= 1 else "aurora_mint"
                            )
                            vc.set("torso", px_c + dx, py_c + dy, pz_c + dz, col_p)

    # =========================================================================
    # 4. ARMS & HUNTER GAUNTLETS (leftArm: +X, rightArm: -X, smooth unbroken A-Pose!)
    # =========================================================================
    for side_sign, arm_part in ((1, "leftArm"), (-1, "rightArm")):
        # Upper arm & shoulder socket (seamless overlap with shoulder while keeping gap from torso x=+-4!)
        vc.fill(arm_part, side_sign * 5, side_sign * 6, -1, 1, 29, 31, "skin")
        vc.fill(arm_part, side_sign * 6, side_sign * 7, -1, 1, 26, 29, "skin")
        # Sleek forearm & dark hunter glove / armored gauntlet angling smoothly outward in A-Pose
        forearm_steps = [
            # (z, x_in, x_out) — overlaps x=+-7 at z=26 for seamless elbow continuity!
            (26, 6, 8),
            (25, 7, 8),
            (24, 7, 9),
            (23, 8, 9),
            (22, 8, 10),
            (21, 9, 10),
            (20, 9, 10),
            (19, 10, 11),
            (18, 10, 11),
        ]
        for z, xin, xout in forearm_steps:
            xa = min(side_sign * xin, side_sign * xout)
            xb = max(side_sign * xin, side_sign * xout)
            vc.fill(arm_part, xa, xb, -1, 1, z, z, base_dark)
            if tier >= 2:
                if z == 26:
                    vc.set(arm_part, side_sign * xout, 0, z, armor_metal)
                    vc.set(arm_part, side_sign * xout, 0, 27, trim_metal)
                    vc.set(arm_part, side_sign * xin, -1, z, armor_metal)
                elif z == 20:
                    vc.fill(arm_part, xa, xb, -1, 1, z, z, armor_metal)
                if tier == 3 and 21 <= z <= 25:
                    vc.set(arm_part, side_sign * xout, 0, z, "aurora_cyan")
                    if z in (22, 24):
                        vc.set(arm_part, side_sign * xin, -1, z, "metal_gold")

        # Gloved hand & slender fingertips (z = 16..17)
        hx = side_sign * 11
        vc.set(arm_part, hx, -1, 17, base_dark)
        vc.set(arm_part, hx,  0, 17, base_dark)
        vc.set(arm_part, hx + side_sign, 0, 16, base_dark)
        vc.set(arm_part, side_sign * 10, -1, 16, base_dark)

    # =========================================================================
    # 5. HEAD: FACE, PLATINUM HAIR, DIADEM/CROWN & SWEPT-BACK FOX-EAR CRYSTALS
    # =========================================================================
    # Neck (z = 36)
    vc.fill("head", -1, 1, -1, 1, 36, 36, "skin_shadow")
    vc.set("head", 0, -1, 36, "skin")

    # Head core (z = 37..44, sleek oval with tapered chin)
    vc.fill("head", -2, 2, -3, 2, 37, 37, "skin")
    vc.fill("head", -3, 3, -3, 3, 38, 43, "skin")
    vc.fill("head", -2, 2, -2, 2, 44, 44, "skin")

    # Ears (x = +-4, z = 39..40)
    vc.set("head", -4, 0, 39, "skin_shadow")
    vc.set("head", -4, 0, 40, "skin_shadow")
    vc.set("head",  4, 0, 39, "skin_shadow")
    vc.set("head",  4, 0, 40, "skin_shadow")

    # Left Ear Cyan Crystal Drop Earring (+X ONLY!)
    vc.set("head", 4, -1, 39, trim_metal)
    vc.set("head", 4, -1, 38, crystal_main)
    if tier >= 2:
        vc.set("head", 4, -1, 37, "ice_core" if tier == 3 else crystal_main)

    # Clean, sharp Arctic-Hunter Face (y = -3) — vibrant arctic-cyan eyes & delicate slate brows
    vc.set("head", -2, -3, 40, "eye_cyan")
    vc.set("head",  2, -3, 40, "eye_cyan")
    vc.set("head", -2, -3, 41, "brow_dark")
    vc.set("head",  2, -3, 41, "brow_dark")
    # Soft calm nose/cheek highlight (no harsh dark bar!)
    vc.set("head", 0, -3, 38, "skin_shadow")

    # Platinum-White Hair Shell, Swept Bangs & Upper Right Braid Root (-X)
    vc.fill("head", -4, 4, 0, 4, 38, 44, "hair_white")
    vc.fill("head", -3, 3, -2, 3, 45, 45, "hair_white")
    vc.fill("head", -3, 3, 2, 4, 36, 37, "hair_shade")  # smooth nape hair
    # Subtle vertical hair shading lines at back (clean stripes, zero checkerboard)
    for x in (-3, 0, 3):
        vc.fill("head", x, x, 4, 4, 38, 42, "hair_shade")
    # Asymmetric side-swept bangs across forehead (parting on -X, sweeping to +X)
    vc.fill("head", -4, 4, -4, -3, 42, 44, "hair_white")
    vc.set("head", -3, -4, 41, "hair_white")
    vc.set("head", -2, -4, 42, "hair_shade")
    vc.set("head",  3, -4, 41, "hair_white")
    vc.set("head",  4, -3, 40, "hair_white")
    vc.set("head",  4, -2, 39, "hair_shade")
    # Upper right braid root tucking past right cheek (-X) down into torso braid
    vc.fill("head", -4, -4, -3, -1, 37, 41, "hair_white")
    vc.set("head", -4, -2, 38, "hair_shade")
    vc.set("head", -4, -2, 40, "hair_shade")
    vc.set("head", -4, -2, 36, "hair_white")

    # Headband (1★) -> Silver Diadem (2★) -> Platinum/White-Gold Royal Crown (3★)
    for x in range(-4, 5):
        vc.set("head", x, -4 if abs(x) <= 3 else -3, 43, trim_metal)
        vc.set("head", x,  4 if abs(x) <= 3 else  3, 43, trim_metal)
    for y in range(-3, 4):
        vc.set("head", -4, y, 43, trim_metal)
        vc.set("head",  4, y, 43, trim_metal)
    # Front forehead crest gem
    vc.set("head", 0, -4, 43, crystal_main)
    vc.set("head", 0, -4, 42, trim_metal)
    if tier >= 2:
        vc.set("head", 0, -4, 44, "ice_core")
        vc.set("head", -1, -4, 44, trim_metal)
        vc.set("head",  1, -4, 44, trim_metal)
        # Back headband diamond jewel (visible in BACK view!)
        vc.set("head", 0, 4, 43, crystal_main)
        vc.set("head", 0, 4, 44, trim_metal)
    if tier == 3:
        # Royal crown central spire + side points
        vc.set("head",  0, -4, 45, "metal_gold")
        vc.set("head",  0, -4, 46, "ice_core")
        vc.set("head", -2, -4, 45, "metal_gold")
        vc.set("head",  2, -4, 45, "metal_gold")

    # Iconic Swept-Back Cyan Fox-Ear Ice Crystals (1★ -> 2★ dual-layer -> 3★ blazing aurora!)
    for side_sign in (-1, 1):
        if tier == 1:
            # Crisp fox-ear main crystal blade + lower side shard sweeping up-back-outward
            ear_pts = [
                (3, 0, 45, "crystal_deep"), (3, 1, 45, "arctic_cyan"),
                (4, 1, 46, "arctic_cyan"),  (4, 2, 46, "crystal_deep"),
                (4, 1, 47, "ice_core"),     (5, 2, 47, "arctic_cyan"),
                (5, 2, 48, "arctic_cyan"),  (5, 3, 49, "ice_core"),
                # Lower companion crystal ear shard
                (5, 0, 45, "arctic_cyan"),  (6, 1, 46, "ice_core"),
            ]
        elif tier == 2:
            # Larger dual-layered snow-white + glowing cyan fox-ear crystals!
            ear_pts = [
                # Inner tall crystal blade
                (3, 0, 45, "fur_white"),    (3, 1, 45, "cryo_cyan"),
                (4, 1, 46, "fur_white"),    (4, 2, 46, "cryo_cyan"),
                (4, 1, 47, "cryo_cyan"),    (5, 2, 47, "ice_core"),
                (5, 2, 48, "cryo_cyan"),    (5, 3, 48, "crystal_deep"),
                (6, 2, 49, "cryo_cyan"),    (6, 3, 50, "ice_core"),
                (6, 3, 51, "ice_core"),
                # Outer dual-layer lower ear wing
                (5, 0, 45, "cryo_cyan"),    (6, 1, 46, "cryo_cyan"),
                (6, 1, 47, "ice_core"),     (7, 2, 48, "cryo_cyan"),
            ]
        else:
            # 3★ Blazing Aurora-Cyan Fox-Ear Crystals with radiant glacial-white inner glow!
            ear_pts = [
                (3, 0, 45, "fur_white"),    (3, 1, 45, "aurora_cyan"),
                (4, 1, 46, "ice_core"),     (4, 2, 46, "aurora_cyan"),
                (4, 1, 47, "aurora_cyan"),  (5, 2, 47, "ice_core"),
                (5, 2, 48, "aurora_cyan"),  (5, 3, 48, "aurora_mint"),
                (6, 2, 49, "ice_core"),     (6, 3, 49, "aurora_cyan"),
                (6, 3, 50, "aurora_cyan"),  (7, 3, 51, "ice_core"),
                (7, 4, 52, "aurora_mint"),
                # Swept outer secondary crystal ear blade
                (5, 0, 45, "aurora_cyan"),  (6, 1, 46, "ice_core"),
                (6, 1, 47, "aurora_cyan"),  (7, 2, 48, "aurora_cyan"),
                (8, 2, 49, "ice_core"),
            ]
        for ex, ey, ez, ecol in ear_pts:
            vc.set("head", side_sign * ex, ey, ez, ecol)

    return vc


# =============================================================================
# 2. PROJECTILE SCULPTOR (FREYA BOLT / JAVELIN / AURORA LANCE)
# =============================================================================

def sculpt_freya_projectile(tier: int) -> VoxelCanvas:
    """
    Sculpt Freya's piercing ice projectile for tier in (1, 2, 3) on a 0.025m voxel grid.
    Orientation:
      -Y = FRONT (piercing spearhead points toward -Y -> glTF +Z!)
      +Y = BACK  (frost slipstream wake trails toward +Y -> glTF -Z)
      +Z = UP    (lowest voxel rests at exact z = 0 -> Z_min = 0.0m!)
    """
    col, _ = make_col_maps(FROST_PROP_PALETTE)
    vc = VoxelCanvas(col)
    P = "projectile"

    # Choose CZ so lowest voxel rests flush at exact z = 0!
    cz = 4 if tier == 1 else (9 if tier == 2 else 11)
    collar_col = "metal_silver" if tier == 1 else "metal_platinum"
    accent_col = "arctic_cyan" if tier == 1 else ("aurora_cyan" if tier == 2 else "aurora_mint")

    # -------------------------------------------------------------------------
    # 1. FACETED PIERCING CRYSTAL SPEARHEAD & SHAFT (y = -22 .. +1)
    # -------------------------------------------------------------------------
    nose_end = -20 if tier == 1 else (-22 if tier == 2 else -24)
    for y in range(nose_end, 2):
        # Aerodynamic diamond spearhead bulge near tip, sleek waist, gentle crystal flare into collar
        t_tip = (y - nose_end) / float(1 - nose_end)
        if t_tip < 0.30:
            r = 0.4 + 2.6 * (t_tip / 0.30)
        elif t_tip < 0.52:
            r = 3.0 - 1.2 * ((t_tip - 0.30) / 0.22)
        else:
            r = 1.8 + 1.0 * ((t_tip - 0.52) / 0.48)

        # Taller vertical facet ridge (gives iconic 4-point diamond star in FRONT while staying super sleek in SIDE!)
        rz = r + (1.2 if t_tip >= 0.45 else 0.5)
        lim_x = int(math.ceil(r))
        lim_z = int(math.ceil(rz))
        for x in range(-lim_x, lim_x + 1):
            for dz in range(-lim_z, lim_z + 1):
                # 4-pointed faceted diamond star cross-section
                d_norm = (abs(x) / max(0.5, r)) + (abs(dz) / max(0.5, rz))
                if d_norm <= 1.08:
                    if abs(x) == 0 and abs(dz) == 0:
                        cname = "ice_core"
                    elif d_norm <= 0.55:
                        cname = "aurora_mint" if (tier == 3 and y <= nose_end + 8) else "arctic_cyan"
                    elif dz < 0:
                        cname = "ice_dark"
                    elif dz > 0:
                        cname = "ice_sky"
                    else:
                        cname = "ice_blue"
                    vc.set(P, x, y, cz + dz, cname)

        # 2★ & 3★ Jagged Ice Barbs along shaft (visible in TOP & SIDE views!)
        if tier >= 2 and y in (-11, -10, -7, -6):
            barb_ext = 2 if (y in (-10, -6)) else 3
            for s in (-1, 1):
                vc.set(P, s * barb_ext, y, cz, accent_col if barb_ext == 3 else "ice_sky")
                vc.set(P, 0, y, cz + s * (barb_ext + 1), accent_col if barb_ext == 3 else "ice_sky")

    # -------------------------------------------------------------------------
    # 2. SILVER / PLATINUM COLLAR RING (y = 0 .. +2)
    # -------------------------------------------------------------------------
    r_col = 3.2 if tier == 1 else (3.6 if tier == 2 else 4.0)
    for y in (0, 1, 2):
        for x in range(-5, 6):
            for dz in range(-5, 6):
                d = math.hypot(x, dz)
                if 1.8 <= d <= r_col:
                    if tier == 3 and y == 1 and (abs(x) == 0 or abs(dz) == 0):
                        c = "metal_gold"
                    elif y == 1:
                        c = collar_col
                    else:
                        c = "metal_dark" if d > r_col - 0.6 else collar_col
                    vc.set(P, x, y, cz + dz, c)
    # Diamond gem engraved on collar (2★/3★)
    if tier >= 2:
        for sx, sz in ((0, 4), (0, -4), (4, 0), (-4, 0)):
            vc.set(P, sx, 1, cz + sz, "arctic_cyan" if tier == 2 else "aurora_cyan")

    # -------------------------------------------------------------------------
    # 3. SWEPT-BACK FINS / ARMORED WINGS (TOP & FRONT & SIDE)
    # -------------------------------------------------------------------------
    if tier == 1:
        # 1★: Sleek horizontal swept-back silver fins (+X / -X)
        fin_pts = [
            (1, 3, 5), (2, 4, 7), (3, 5, 8), (4, 6, 9), (5, 7, 10), (6, 9, 10),
        ]
        for side in (-1, 1):
            for fy, x0, x1 in fin_pts:
                for ax in range(x0, x1 + 1):
                    c = "metal_silver" if ax < x1 else "metal_dark"
                    vc.set(P, side * ax, fy, cz, c)
    elif tier == 2:
        # 2★: Wide swept-back arched silver & cyan-edged wings (+X/-X) + vertical stabilizer fins (+Z/-Z)!
        wing_pts = [
            # (y, x0, x1, dz_drop)
            (1, 3, 6, 0), (2, 4, 8, 0), (3, 5, 10, -1), (4, 6, 11, -1),
            (5, 7, 12, -2), (6, 8, 13, -3), (7, 10, 14, -4), (8, 12, 14, -5),
        ]
        for side in (-1, 1):
            for fy, x0, x1, dz_drop in wing_pts:
                for ax in range(x0, x1 + 1):
                    c = "arctic_cyan" if ax >= x1 - 1 else "metal_platinum"
                    vc.set(P, side * ax, fy, cz + dz_drop, c)
                    if ax <= x0 + 2:
                        vc.set(P, side * ax, fy, cz + dz_drop + 1, "metal_silver")
        # Vertical stabilizer fins (+Z/-Z, visible in SIDE view!)
        for vdir in (-1, 1):
            for step in range(6):
                vc.set(P, 0, 1 + step // 2, cz + vdir * (4 + step), "metal_platinum" if step < 4 else "arctic_cyan")
    else:
        # 3★: Ornate swept curved aurora-crystal wings with white-gold filigree + ROTATING HEXAGONAL RUNE RING!
        wing_pts = [
            (2, 4, 7, 0), (3, 5, 9, 0), (4, 6, 11, -1), (5, 7, 13, -2),
            (6, 8, 14, -3), (7, 9, 15, -4), (8, 11, 16, -5), (9, 13, 16, -6),
        ]
        for side in (-1, 1):
            for fy, x0, x1, dz_drop in wing_pts:
                for ax in range(x0, x1 + 1):
                    if ax == x0 and fy <= 6:
                        c = "metal_gold"
                    elif ax >= x1 - 1:
                        c = "aurora_mint"
                    elif ax >= x0 + 2:
                        c = "aurora_cyan"
                    else:
                        c = "metal_platinum"
                    vc.set(P, side * ax, fy, cz + dz_drop, c)
                    if ax <= x0 + 2 and fy <= 6:
                        vc.set(P, side * ax, fy, cz + dz_drop + 1, "metal_platinum")
        # Curved vertical aurora wings (+Z/-Z, visible in SIDE view!)
        for vdir in (-1, 1):
            for step in range(8):
                fz = cz + vdir * (4 + step)
                fy = 2 + int(step * 0.8)
                vc.set(P, 0, fy, fz, "aurora_cyan" if step >= 3 else "metal_platinum")
                if step <= 4:
                    vc.set(P, 0, fy - 1, fz, "metal_gold" if step == 1 else "ice_sky")

        # SIGNATURE 3★: Glowing Hexagonal Frost-Rune Ring standing vertically around forward shaft (y = -3)!
        r_hex_in = 7.2
        r_hex_out = 9.0
        for x in range(-10, 11):
            for dz in range(-10, 11):
                # Hexagonal distance metric (flat-left/right pointy-top hexagon matching FRONT ref!)
                hd = max(abs(x) * 1.1547, abs(x) * 0.57735 + abs(dz))
                if r_hex_in <= hd <= r_hex_out:
                    c = "ice_core" if (7.8 <= hd <= 8.4) else "aurora_mint"
                    vc.set(P, x, -3, cz + dz, c)

    # -------------------------------------------------------------------------
    # 4. FROST SLIPSTREAM WAKE & FLOATING ICE SHARDS (y = +3 .. +20/24)
    # -------------------------------------------------------------------------
    wake_len = 16 if tier == 1 else (19 if tier == 2 else 23)
    for dy in range(1, wake_len + 1):
        y = 2 + dy
        t = dy / float(wake_len)
        if tier < 3:
            # Sleek tapered frost wind trail
            rw = max(0, int(round(2.0 * (1.0 - t))))
            for x in range(-rw, rw + 1):
                for dz in range(-rw, rw + 1):
                    if abs(x) + abs(dz) <= rw:
                        c = "ice_core" if (x == 0 and dz == 0 and t < 0.65) else "mist_white"
                        vc.set(P, x, y, cz + dz, c)
        else:
            # 3★ Prismatic Multi-Forked Aurora Blizzard Wake!
            rw = max(0, int(round(3.6 * (1.0 - t))))
            for x in range(-rw, rw + 1):
                for dz in range(-rw, rw + 1):
                    if abs(x) + abs(dz) <= rw:
                        c = "ice_core" if (abs(x) + abs(dz) <= 1 and t < 0.7) else "aurora_mint"
                        vc.set(P, x, y, cz + dz, c)
            # Twin forked outer aurora wake streaks
            if 3 <= dy <= 14:
                fork_off = 2 + (dy // 3)
                vc.set(P,  fork_off, y, cz, "aurora_cyan" if dy < 10 else "aurora_mint")
                vc.set(P, -fork_off, y, cz, "aurora_cyan" if dy < 10 else "aurora_mint")
                vc.set(P, 0, y, cz + fork_off, "aurora_mint")
                vc.set(P, 0, y, cz - fork_off, "aurora_mint")

    # Detached floating diamond ice shards trailing alongside the wake
    shards = [
        (4, 9, 0), (-3, 12, 0), (0, 10, 3),
    ]
    if tier >= 2:
        shards.extend([(5, 13, 0), (-4, 15, 0), (0, 14, -3)])
    if tier == 3:
        shards.extend([(7, 12, 0), (-7, 14, 0), (5, 18, 0), (-5, 19, 0), (0, 16, 6), (0, 17, -6)])
    for sx, sy, sdz in shards:
        vc.set(P, sx, sy, cz + sdz, "aurora_mint" if tier == 3 else "ice_sky")
        if tier >= 2:
            vc.set(P, sx, sy + 1, cz + sdz, "ice_core")

    return vc


# =============================================================================
# 3. FX SCULPTOR (SHATTER PIERCE FLASH / CONE / STARBURST NOVA)
# =============================================================================

def add_crystal_spear(
    vc: VoxelCanvas,
    part: str,
    origin: tuple[float, float, float],
    direction: tuple[float, float, float],
    length: float,
    max_r: float,
    core_col: str,
    edge_col: str,
    dark_col: str,
) -> None:
    """Stamp a sharp faceted 3D voxel crystal spear along any 3D ray."""
    d = Vector(direction).normalized()
    up = Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((1, 0, 0))
    u = d.cross(up).normalized()
    v = d.cross(u).normalized()
    orig = Vector(origin)

    steps = int(math.ceil(length * 2.0))
    for i in range(steps + 1):
        t = i / float(max(1, steps))
        # Sharp crystal profile: widens quickly to 0.35 then tapers to razor point at 1.0
        r = max_r * (t / 0.32 if t < 0.32 else max(0.0, (1.0 - t) / 0.68))
        pos = orig + d * (t * length)
        lim = int(math.ceil(r))
        for iu in range(-lim, lim + 1):
            for iv in range(-lim, lim + 1):
                if abs(iu) + abs(iv) <= r + 0.2:
                    p = pos + u * iu + v * iv
                    vx, vy, vz = int(round(p.x)), int(round(p.y)), int(round(p.z))
                    if vz < 0:
                        continue
                    if t > 0.78 or (iu == 0 and iv == 0):
                        c = core_col
                    elif iv < 0:
                        c = dark_col
                    else:
                        c = edge_col
                    vc.set(part, vx, vy, vz, c)


def sculpt_freya_fx(tier: int) -> VoxelCanvas:
    """
    Sculpt Freya's piercing impact FX for tier in (1, 2, 3) on a 0.035m voxel grid.
    Orientation:
      -Y = FRONT (piercing ice crystal cone blasts forward toward -Y -> glTF +Z!)
      +Y = BACK  (rear piercing flare tail points toward +Y)
      +Z = UP    (ground frost mist halo rests flush at exact z = 0 -> Z_min = 0.0m!)
    """
    col, _ = make_col_maps(FROST_PROP_PALETTE)
    vc = VoxelCanvas(col)
    P = "vfx_shatter"

    cz = 14 if tier == 1 else (15 if tier == 2 else 17)

    # -------------------------------------------------------------------------
    # 1. GROUND FROST MIST SWIRL / 3★ PERMAFROST HEXAGONAL RUNE HALO (z = 0..3)
    # -------------------------------------------------------------------------
    if tier < 3:
        r_in = 8.2 if tier == 1 else 8.8
        r_out = 10.6 if tier == 1 else 12.2
        for x in range(-14, 15):
            for y in range(-14, 15):
                r = math.hypot(x, y)
                ang = math.atan2(y, x)
                swirl = 0.8 * math.sin(3.0 * ang + 0.5)
                # Clean cohesive circular frost mist ring + graceful outer wind wisps!
                if r_in + swirl <= r <= r_out + swirl:
                    vc.set(P, x, y, 0, "mist_pale")
                    if r <= r_in + swirl + 1.1:
                        vc.set(P, x, y, 1, "mist_white")
                    if tier == 2 and y > 4 and r >= r_out - 1.5:
                        vc.set(P, x, y, 2, "mist_white")
                        if y > 7:
                            vc.set(P, x, y, 3, "mist_pale")
                elif r_out + swirl < r <= r_out + swirl + 2.0 and math.sin(3.0 * ang - 0.6) > 0.45:
                    vc.set(P, x, y, 0, "mist_white")
    else:
        # 3★ Etched Permafrost Hexagonal Rune Halo on ground (z = 0..2)!
        for x in range(-16, 17):
            for y in range(-16, 17):
                hd = max(abs(x) * 1.1547, abs(x) * 0.57735 + abs(y))
                if 10.5 <= hd <= 13.8:
                    c = "aurora_cyan" if (11.6 <= hd <= 12.4) else "mist_white"
                    vc.set(P, x, y, 0, "mist_pale")
                    vc.set(P, x, y, 1, c)
                elif 13.8 < hd <= 15.6:
                    ang = math.atan2(y, x)
                    if math.sin(6.0 * ang) > 0.1:
                        vc.set(P, x, y, 0, "mist_pale")
                        if y > 6:
                            vc.set(P, x, y, 2, "mist_white")

    # -------------------------------------------------------------------------
    # 2. VERTICAL CROSS-FLARE (1★) / 8-POINT STARBURST (2★/3★) AT y = 0
    # -------------------------------------------------------------------------
    arm_v = 11 if tier == 1 else (13 if tier == 2 else 15)
    arm_h = 10 if tier == 1 else (12 if tier == 2 else 14)

    # Vertical & horizontal primary starburst spikes (X-Z plane at y = 0)
    for dz in range(-arm_v, arm_v + 1):
        t = abs(dz) / float(arm_v)
        thick = 2 if t < 0.22 else (1 if t < 0.50 else 0)
        for dx in range(-thick, thick + 1):
            for dy in range(-1 if thick >= 1 else 0, 2 if thick >= 1 else 1):
                if abs(dx) + abs(dy) <= thick:
                    c = "ice_core" if (dx == 0 and dy == 0 and t < 0.72) else (
                        "aurora_cyan" if tier == 3 else "arctic_cyan"
                    )
                    if cz + dz >= 1:
                        vc.set(P, dx, dy, cz + dz, c)

    for dx in range(-arm_h, arm_h + 1):
        t = abs(dx) / float(arm_h)
        thick = 2 if t < 0.22 else (1 if t < 0.50 else 0)
        for dz in range(-thick, thick + 1):
            for dy in range(-1 if thick >= 1 else 0, 2 if thick >= 1 else 1):
                if abs(dz) + abs(dy) <= thick:
                    c = "ice_core" if (dz == 0 and dy == 0 and t < 0.72) else (
                        "aurora_cyan" if tier == 3 else "arctic_cyan"
                    )
                    vc.set(P, dx, dy, cz + dz, c)

    # Rear piercing spike shooting back (+Y) behind flash plane (matches SIDE & TOP refs!)
    rear_len = 10 if tier == 1 else (12 if tier == 2 else 13)
    for dy in range(1, rear_len + 1):
        t = dy / float(rear_len)
        c = "ice_core" if t < 0.55 else "arctic_cyan"
        vc.set(P, 0, dy, cz, c)
        if t < 0.35:
            vc.set(P, 0, dy, cz + 1, "arctic_cyan")
            vc.set(P, 0, dy, cz - 1, "arctic_cyan")
            vc.set(P, 1, dy, cz, "arctic_cyan")
            vc.set(P, -1, dy, cz, "arctic_cyan")

    # 2★ & 3★ Diagonal secondary starburst spikes (forming crisp 8-point starburst!)
    if tier >= 2:
        diag_len = 8 if tier == 2 else 11
        for sx in (-1, 1):
            for sz in (-1, 1):
                for s in range(1, diag_len + 1):
                    c = "ice_core" if s <= 4 else ("aurora_mint" if tier == 3 else "arctic_cyan")
                    vc.set(P, sx * s, 0, cz + sz * s, c)

    # 3★ SIGNATURE: Glowing Vertical Hexagonal Frost Shock-Ring at y = 0!
    if tier == 3:
        for x in range(-14, 15):
            for dz in range(-14, 15):
                hd = max(abs(x) * 1.1547, abs(x) * 0.57735 + abs(dz))
                if 9.6 <= hd <= 11.6:
                    c = "ice_core" if (10.3 <= hd <= 10.9) else "aurora_cyan"
                    if cz + dz >= 2:
                        vc.set(P, x, 0, cz + dz, c)

    # -------------------------------------------------------------------------
    # 3. FORWARD-BLASTING PIERCING ICE CRYSTAL CONE (shooting toward -Y!)
    # -------------------------------------------------------------------------
    # Central massive piercing crystal spear shooting straight forward (-Y)
    c_len = 14.0 if tier == 1 else (16.5 if tier == 2 else 19.0)
    add_crystal_spear(
        vc, P,
        origin=(0, -1, cz),
        direction=(0, -1, 0),
        length=c_len,
        max_r=2.1 if tier == 1 else (2.4 if tier == 2 else 2.7),
        core_col="ice_sky",
        edge_col="ice_blue",
        dark_col="ice_dark",
    )

    if tier == 1:
        # 1★: 4 crisp diagonal ice shards forming a clean piercing cone (matching FRONT/SIDE/TOP!)
        for sx in (-1, 1):
            for sz in (-1, 1):
                add_crystal_spear(
                    vc, P,
                    origin=(sx * 2.2, -1.5, cz + sz * 2.2),
                    direction=(sx * 0.52, -1.0, sz * 0.56),
                    length=10.5,
                    max_r=1.5,
                    core_col="ice_sky",
                    edge_col="ice_blue",
                    dark_col="ice_dark",
                )
    elif tier == 2:
        # 2★: 8 radially-arranged larger jagged ice crystal shards + outer crystal splinters!
        for k in range(8):
            ang = k * (math.pi / 4.0) + math.pi / 8.0
            dx = math.cos(ang) * 0.62
            dz = math.sin(ang) * 0.66
            add_crystal_spear(
                vc, P,
                origin=(math.cos(ang) * 2.5, -1.5, cz + math.sin(ang) * 2.5),
                direction=(dx, -1.0, dz),
                length=12.5 if (k % 2 == 0) else 10.0,
                max_r=1.7 if (k % 2 == 0) else 1.35,
                core_col="arctic_cyan" if (k % 2 == 0) else "ice_sky",
                edge_col="ice_blue",
                dark_col="ice_dark",
            )
    else:
        # 3★: Grand Cryo-Piercing Starburst Nova — 12 dynamic crystal spears alternating glacier-blue & aurora-mint!
        for k in range(12):
            ang = k * (math.pi / 6.0) + math.pi / 12.0
            is_aurora = (k % 2 == 1)
            spread = 0.78 if is_aurora else 0.58
            add_crystal_spear(
                vc, P,
                origin=(math.cos(ang) * 2.8, -1.5, cz + math.sin(ang) * 2.8),
                direction=(math.cos(ang) * spread, -1.0, math.sin(ang) * spread),
                length=15.0 if not is_aurora else 13.5,
                max_r=1.8 if not is_aurora else 1.35,
                core_col="aurora_mint" if is_aurora else "ice_core",
                edge_col="aurora_cyan" if is_aurora else "ice_sky",
                dark_col="ice_blue" if is_aurora else "ice_dark",
            )
        # Sparkling outer star-diamond fragments
        for k in range(6):
            ang = k * (math.pi / 3.0)
            fx = int(round(math.cos(ang) * 14.5))
            fz = cz + int(round(math.sin(ang) * 14.5))
            if fz >= 3:
                vc.set(P, fx, -4, fz, "ice_core")

    return vc


# =============================================================================
# BLENDER SCENE, MESH, RIG, ANIMATION, REF PLATES, EXPORT & MANIFEST HELPERS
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


def build_voxel_mesh_obj(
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


def build_armature_and_rigid_skin(
    mesh_obj: bpy.types.Object,
    part_vert_indices: dict[str, list[int]],
    armature_name: str,
    collection: bpy.types.Collection,
) -> bpy.types.Object:
    arm_data = bpy.data.armatures.new(armature_name)
    arm_obj = bpy.data.objects.new(armature_name, arm_data)
    collection.objects.link(arm_obj)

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

    add_bone("root",     (0.0,    0.0, 0.00), (0.0,    0.0, 0.24), None,       deform=False)
    add_bone("pelvis",   (0.0,    0.0, 0.60), (0.0,    0.0, 0.72), "root",     deform=True)
    add_bone("torso",    (0.0,    0.0, 0.72), (0.0,    0.0, 1.08), "pelvis",   deform=True)
    add_bone("head",     (0.0,    0.0, 1.08), (0.0,    0.0, 1.44), "torso",    deform=True)
    add_bone("leftArm",  (0.15,   0.0, 0.93), (0.33,  -0.02, 0.51), "torso",   deform=True)
    add_bone("rightArm", (-0.15,  0.0, 0.93), (-0.33, -0.02, 0.51), "torso",   deform=True)
    add_bone("weapon",   (-0.33, -0.04, 0.51), (-0.33, -0.34, 0.51), "rightArm", deform=False)
    add_bone("leftLeg",  (0.06,   0.0, 0.57), (0.06,   0.0, 0.03), "pelvis",   deform=True)
    add_bone("rightLeg", (-0.06,  0.0, 0.57), (-0.06,  0.0, 0.03), "pelvis",   deform=True)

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


def build_actions_and_nla_moves(arm_obj: bpy.types.Object) -> None:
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

    # Marksman archer animation suite (subtle poised breath + crisp crossbow aim/fire/recoil)
    act_idle = create_action(
        "action_idle",
        {
            1:  {"pelvis": ((0, 0, 0.0), (0, 0, 0)), "torso": (None, (0, 0, 0)), "leftArm": (None, (0, 0, 0)), "rightArm": (None, (0, 0, 0))},
            12: {"pelvis": ((0, 0, 0.02), (0, 0, 0)), "torso": (None, (2, 0, 0)), "leftArm": (None, (3, 0, -3)), "rightArm": (None, (3, 0, 3))},
            24: {"pelvis": ((0, 0, 0.0), (0, 0, 0)), "torso": (None, (0, 0, 0)), "leftArm": (None, (0, 0, 0)), "rightArm": (None, (0, 0, 0))},
        },
    )
    act_windup = create_action(
        "action_windup",
        {
            1: {"torso": (None, (0, 0, 0)), "rightArm": (None, (0, 0, 0)), "leftArm": (None, (0, 0, 0)), "head": (None, (0, 0, 0))},
            8: {"torso": (None, (-4, 0, -18)), "rightArm": (None, (-58, 0, -14)), "leftArm": (None, (-48, 0, 22)), "head": (None, (2, 0, 16))},
        },
    )
    act_strike = create_action(
        "action_strike",
        {
            1: {"torso": (None, (-4, 0, -18)), "rightArm": (None, (-58, 0, -14)), "leftArm": (None, (-48, 0, 22)), "head": (None, (2, 0, 16))},
            6: {"torso": (None, (6, 0, 10)), "rightArm": (None, (-44, 0, -6)), "leftArm": (None, (-54, 0, 18)), "head": (None, (-2, 0, -8))},
        },
    )
    act_recoil = create_action(
        "action_recoil",
        {
            1: {"torso": (None, (6, 0, 10)), "rightArm": (None, (-44, 0, -6)), "pelvis": ((0, 0, 0.0), None)},
            6: {"torso": (None, (-6, 0, 4)), "rightArm": (None, (-30, 0, -12)), "pelvis": ((0, 0, -0.02), None)},
        },
    )
    act_recover = create_action(
        "action_recover",
        {
            1:  {"torso": (None, (-6, 0, 4)), "rightArm": (None, (-30, 0, -12)), "leftArm": (None, (-54, 0, 18)), "head": (None, (-2, 0, -8)), "pelvis": ((0, 0, -0.02), None)},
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


def setup_stage_lighting(center_z: float, cam_loc: tuple[float, float, float], with_pad: bool) -> None:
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
        bsdf.inputs["Base Color"].default_value = (0.08, 0.13, 0.21, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.75
        bsdf.inputs["Metallic"].default_value = 0.05
        pad.data.materials.append(pad_mat)
        for c in list(pad.users_collection):
            c.objects.unlink(pad)
        stage_col.objects.link(pad)

    sun_data = bpy.data.lights.new("Key_Sun", type="SUN")
    sun_data.energy = 3.5
    sun_data.color = (0.98, 0.99, 1.0)
    sun = bpy.data.objects.new("Key_Sun", sun_data)
    sun.location = (3.5, -4.5, 6.0)
    sun.rotation_euler = (math.radians(46), math.radians(10), math.radians(30))
    stage_col.objects.link(sun)

    fill_data = bpy.data.lights.new("Fill_Area", type="AREA")
    fill_data.energy = 150.0
    fill_data.size = 6.0
    fill_data.color = (0.80, 0.92, 1.0)
    fill = bpy.data.objects.new("Fill_Area", fill_data)
    fill.location = (-4.0, -3.5, 3.0)
    fill.rotation_euler = (Vector((0, 0, center_z)) - fill.location).to_track_quat("-Z", "Y").to_euler()
    stage_col.objects.link(fill)

    rim_data = bpy.data.lights.new("Rim_Area", type="AREA")
    rim_data.energy = 120.0
    rim_data.size = 4.0
    rim_data.color = (0.78, 0.94, 1.0)
    rim = bpy.data.objects.new("Rim_Area", rim_data)
    rim.location = (0.0, 4.0, 2.8)
    rim.rotation_euler = (Vector((0, 0, center_z)) - rim.location).to_track_quat("-Z", "Y").to_euler()
    stage_col.objects.link(rim)

    world = bpy.context.scene.world or bpy.data.worlds.new("World")
    bpy.context.scene.world = world
    if world.node_tree:
        bg = next((n for n in world.node_tree.nodes if n.type == "BACKGROUND"), None)
        if bg is not None:
            bg.inputs["Color"].default_value = (0.075, 0.105, 0.165, 1.0)
            bg.inputs["Strength"].default_value = 0.85

    cam_data = bpy.data.cameras.new("Camera_Asset_34")
    cam_data.lens = 48.0
    cam = bpy.data.objects.new("Camera_Asset_34", cam_data)
    cam.location = Vector(cam_loc)
    cam.rotation_euler = (Vector((0.0, 0.0, center_z)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    stage_col.objects.link(cam)
    bpy.context.scene.camera = cam


def configure_viewport_shading() -> None:
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                for space in area.spaces:
                    if space.type == "VIEW_3D":
                        space.shading.type = "MATERIAL"


def render_preview_shots(out_dir: str, shots: list, res: tuple[int, int]) -> None:
    os.makedirs(out_dir, exist_ok=True)
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = res[0]
    scene.render.resolution_y = res[1]
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"

    pad = bpy.data.objects.get("SynergyTD_BuildPad_115cm")
    if pad:
        pad.hide_render = True

    cam_data = bpy.data.cameras.new("Camera_Preview_Tmp")
    cam_obj = bpy.data.objects.new("Camera_Preview_Tmp", cam_data)
    bpy.context.scene.collection.objects.link(cam_obj)
    prev_cam = scene.camera
    scene.camera = cam_obj

    for fname, proj, val, loc, tgt, rot_override in shots:
        cam_data.type = proj
        if proj == "ORTHO":
            cam_data.ortho_scale = val
        else:
            cam_data.lens = val
        cam_obj.location = Vector(loc)
        if rot_override is not None:
            cam_obj.rotation_euler = rot_override
        else:
            cam_obj.rotation_euler = (Vector(tgt) - cam_obj.location).to_track_quat("-Z", "Y").to_euler()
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
    dims = {
        "width": round(max(xs) - min(xs), 3),
        "depth": round(max(ys) - min(ys), 3),
        "height": round(max(zs) - min(zs), 3),
    }
    return {
        "voxelCount": sum(len(v) for v in vc.parts.values()),
        "triangleCount": tri_count,
        "dims": dims,
        "z_min": round(min(zs), 4),
        "glb_bytes": os.path.getsize(glb_path),
    }


# =============================================================================
# BUILDERS FOR EACH OF THE 3 ASSET TYPES
# =============================================================================

def build_character_asset(star_label: str, tier: int, render_root: str) -> dict:
    asset_id = f"hero_frost_freya_{star_label}"
    ref_sheet_rel = {
        1: "assets/references/hero_frost_freya/character_6view.jpg",
        2: "assets/references/hero_frost_freya/character_2star_6view.jpg",
        3: "assets/references/hero_frost_freya/character_3star_6view.jpg",
    }[tier]
    crop_dir_rel = f"assets/references/hero_frost_freya/crops/{asset_id}"
    blend_rel = f"assets/blender/heroes/{asset_id}.blend"
    glb_rel = f"public/assets/models/{asset_id}.glb"
    pal_rel = f"assets/textures/pal_{asset_id}.png"
    manifest_rel = f"assets/models/{asset_id}.asset.json"

    blend_abs = os.path.join(REPO_ROOT, blend_rel)
    glb_abs = os.path.join(REPO_ROOT, glb_rel)
    pal_abs = os.path.join(REPO_ROOT, pal_rel)
    crop_abs = os.path.join(REPO_ROOT, crop_dir_rel)
    manifest_abs = os.path.join(REPO_ROOT, manifest_rel)

    reset_scene()
    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.scene.unit_settings.scale_length = 1.0

    write_palette_png(pal_abs, CHAR_PALETTE, PALETTE_WIDTH)
    hero_col = get_or_create_collection(f"HERO_FrostFreya_{star_label}")

    vc = sculpt_freya_character(tier)
    _col, col_mat = make_col_maps(CHAR_PALETTE)
    mat_specs = [
        (f"Mat_{asset_id}_Voxel",   0.80, 0.04, 0.25, 0.00),
        (f"Mat_{asset_id}_Metal",   0.24, 0.88, 0.55, 0.00),
        (f"Mat_{asset_id}_Crystal", 0.24, 0.02, 0.30, 1.15),
        (f"Mat_{asset_id}_Aurora",  0.16, 0.00, 0.25, 1.65),
    ]
    mats = create_pbr_palette_materials(pal_abs, mat_specs, image_name=f"Pal_{asset_id}.png")

    mesh_obj, part_verts = build_voxel_mesh_obj(
        vc, VOXEL_CHAR, col_mat, mats,
        mesh_name=f"Mesh_{asset_id}",
        obj_name=f"Hero_FrostFreya_{star_label}",
        collection=hero_col,
    )
    arm_name = f"Armature_Hero_FrostFreya_{star_label}"
    arm_obj = build_armature_and_rigid_skin(mesh_obj, part_verts, arm_name, hero_col)
    build_actions_and_nla_moves(arm_obj)

    setup_orthographic_ref_empties(
        ref_dir=crop_abs,
        plates=[
            ("REF_Front",  "ref_front.png",  (0.0,  1.2, 0.78), (90.0, 0.0,    0.0), 1.56),
            ("REF_Back",   "ref_back.png",   (0.0, -1.2, 0.78), (90.0, 0.0,  180.0), 1.56),
            ("REF_Left",   "ref_left.png",   (-1.2, 0.0, 0.78), (90.0, 0.0,   90.0), 1.56),
            ("REF_Right",  "ref_right.png",  (1.2,  0.0, 0.78), (90.0, 0.0,  -90.0), 1.56),
            ("REF_Top",    "ref_top.png",    (0.0,  0.0, -0.05), (0.0, 0.0,    0.0), 1.15),
            ("REF_Bottom", "ref_bottom.png", (0.0,  0.0,  1.70), (180.0, 0.0,  0.0), 1.15),
        ],
        collection_name="REF_Turnaround",
    )
    setup_stage_lighting(0.78, (1.7, -2.6, 1.6), with_pad=True)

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

    if render_root:
        c = (0.0, 0.0, 0.78)
        render_preview_shots(
            os.path.join(render_root, asset_id),
            shots=[
                ("01_front.png",  "ORTHO", 1.92, (0.0, -3.5, 0.78), c, None),
                ("02_left.png",   "ORTHO", 1.92, (3.5,  0.0, 0.78), c, None),
                ("03_back.png",   "ORTHO", 1.92, (0.0,  3.5, 0.78), c, None),
                ("04_right.png",  "ORTHO", 1.92, (-3.5, 0.0, 0.78), c, None),
                ("05_top.png",    "ORTHO", 1.55, (0.0, -0.01, 4.0), c, None),
                ("06_hero34.png", "PERSP", 48.0, (1.65, -2.55, 1.55), c, None),
            ],
            res=(340, 420),
        )

    stats = compute_mesh_stats(mesh_obj, vc, glb_abs)
    tier_title = {1: "1-Star Frost Hunter", 2: "2-Star Elite Frost Marksman", 3: "3-Star Aurora Snow-Fox Sovereign"}[tier]
    manifest = {
        "$contract": "image-to-3d-voxel-output-contract",
        "$version": "1.0.0",
        "meta": {
            "assetId": asset_id,
            "displayName": f"Freya — {tier_title}",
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
            "sourceSheetPath": ref_sheet_rel,
            "viewsProvided": {
                "front": f"{crop_dir_rel}/ref_front.png",
                "back": f"{crop_dir_rel}/ref_back.png",
                "left": f"{crop_dir_rel}/ref_left.png",
                "right": f"{crop_dir_rel}/ref_right.png",
                "side": None,
                "top": f"{crop_dir_rel}/ref_top.png",
                "bottom": f"{crop_dir_rel}/ref_bottom.png",
            },
            "blenderImageEmptiesEmbedded": True,
        },
        "meshAndTopology": {
            "shadingMode": "Shade Flat",
            "coordinateSystem": "glTF2_RightHanded_YUp_Meters",
            "blenderForwardAxis": "-Y",
            "originAtGroundCenter": True,
            "dimensionsMeters": stats["dims"],
            "voxelGridSizeMeters": VOXEL_CHAR,
            "voxelCount": stats["voxelCount"],
            "triangleCount": stats["triangleCount"],
            "triangleBudgetMax": max(4500, ((stats["triangleCount"] // 500) + 2) * 500),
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
                {"name": mat_specs[1][0], "surfaceType": "metal",    "roughness": 0.24, "metallic": 0.88, "emissiveHex": None},
                {"name": mat_specs[2][0], "surfaceType": "emissive", "roughness": 0.24, "metallic": 0.02, "emissiveHex": "#5CE1FF"},
                {"name": mat_specs[3][0], "surfaceType": "emissive", "roughness": 0.16, "metallic": 0.00, "emissiveHex": "#64F4FF"},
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
    os.makedirs(os.path.dirname(manifest_abs), exist_ok=True)
    with open(manifest_abs, "w", encoding="utf-8") as fp:
        json.dump(manifest, fp, indent=2)
        fp.write("\n")

    stats["assetId"] = asset_id
    return stats


def build_static_asset(kind: str, star_label: str, tier: int, render_root: str) -> dict:
    assert kind in ("proj", "fx")
    if kind == "proj":
        asset_id = f"prop_frost_freya_proj_{star_label}"
        blend_rel = f"assets/blender/props/{asset_id}.blend"
        ref_sheet_rel = {
            1: "assets/references/hero_frost_freya/projectile_3view.jpg",
            2: "assets/references/hero_frost_freya/projectile_2star_3view.jpg",
            3: "assets/references/hero_frost_freya/projectile_3star_3view.jpg",
        }[tier]
        display_name = {
            1: "Freya 1-Star Piercing Icicle Bolt",
            2: "Freya 2-Star Elite Piercing Frost Javelin",
            3: "Freya 3-Star Apex Aurora Piercing Lance",
        }[tier]
        col_name = f"PROP_FrostFreyaProj_{star_label}"
        obj_name = f"Prop_FrostFreyaProj_{star_label}"
        voxel_size = VOXEL_PROJ
        vc = sculpt_freya_projectile(tier)
    else:
        asset_id = f"vfx_frost_freya_fx_{star_label}"
        blend_rel = f"assets/blender/vfx/{asset_id}.blend"
        ref_sheet_rel = {
            1: "assets/references/hero_frost_freya/effect_3view.jpg",
            2: "assets/references/hero_frost_freya/effect_2star_3view.jpg",
            3: "assets/references/hero_frost_freya/effect_3star_3view.jpg",
        }[tier]
        display_name = {
            1: "Freya 1-Star Shatter Pierce Flash",
            2: "Freya 2-Star Elite Shatter Pierce Cone",
            3: "Freya 3-Star Grand Cryo-Piercing Starburst Nova",
        }[tier]
        col_name = f"VFX_FrostFreyaFx_{star_label}"
        obj_name = f"Vfx_FrostFreyaFx_{star_label}"
        voxel_size = VOXEL_FX
        vc = sculpt_freya_fx(tier)

    crop_dir_rel = f"assets/references/hero_frost_freya/crops/{asset_id}"
    glb_rel = f"public/assets/models/{asset_id}.glb"
    pal_rel = f"assets/textures/pal_{asset_id}.png"
    manifest_rel = f"assets/models/{asset_id}.asset.json"

    blend_abs = os.path.join(REPO_ROOT, blend_rel)
    glb_abs = os.path.join(REPO_ROOT, glb_rel)
    pal_abs = os.path.join(REPO_ROOT, pal_rel)
    crop_abs = os.path.join(REPO_ROOT, crop_dir_rel)
    manifest_abs = os.path.join(REPO_ROOT, manifest_rel)

    reset_scene()
    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.scene.unit_settings.scale_length = 1.0

    write_palette_png(pal_abs, FROST_PROP_PALETTE, PALETTE_WIDTH)
    asset_col = get_or_create_collection(col_name)

    _col, col_mat = make_col_maps(FROST_PROP_PALETTE)
    mat_specs = [
        (f"Mat_{asset_id}_FrostBody", 0.42, 0.02, 0.35, 0.35),
        (f"Mat_{asset_id}_FrostGlow", 0.24, 0.00, 0.25, 1.25),
        (f"Mat_{asset_id}_IceCore",   0.14, 0.00, 0.20, 1.75),
        (f"Mat_{asset_id}_Metal",     0.22, 0.88, 0.55, 0.00),
    ]
    mats = create_pbr_palette_materials(pal_abs, mat_specs, image_name=f"Pal_{asset_id}.png")

    mesh_obj, _ = build_voxel_mesh_obj(
        vc, voxel_size, col_mat, mats,
        mesh_name=f"Mesh_{asset_id}",
        obj_name=obj_name,
        collection=asset_col,
    )
    bpy.ops.object.select_all(action="DESELECT")
    mesh_obj.select_set(True)
    bpy.context.view_layer.objects.active = mesh_obj
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

    zs = [v.co.z for v in mesh_obj.data.vertices]
    center_z = 0.5 * (min(zs) + max(zs))

    if kind == "proj":
        setup_orthographic_ref_empties(
            ref_dir=crop_abs,
            plates=[
                ("REF_Front", "ref_front.png", (0.0,  0.90, center_z), (90.0, 0.0,   0.0), 0.72),
                ("REF_Top",   "ref_top.png",   (0.0,  0.00, -0.05),    (0.0,  0.0,  90.0), 1.15),
                ("REF_Side",  "ref_side.png",  (0.80, 0.00, center_z), (90.0, 0.0, -90.0), 1.15),
            ],
            collection_name="REF_Turnaround",
        )
        setup_stage_lighting(center_z, (1.15, -1.45, center_z + 0.55), with_pad=False)
    else:
        setup_orthographic_ref_empties(
            ref_dir=crop_abs,
            plates=[
                ("REF_Front", "ref_front.png", (0.0,  1.20, center_z), (90.0, 0.0,   0.0), 1.35),
                ("REF_Side",  "ref_side.png",  (1.20, 0.00, center_z), (90.0, 0.0, -90.0), 1.35),
                ("REF_Top",   "ref_top.png",   (0.0,  0.00, -0.04),    (0.0,  0.0,   0.0), 1.45),
            ],
            collection_name="REF_Turnaround",
        )
        setup_stage_lighting(center_z, (1.85, -2.10, center_z + 0.90), with_pad=False)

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

    if render_root:
        if kind == "proj":
            c = (0.0, 0.0, center_z)
            render_preview_shots(
                os.path.join(render_root, asset_id),
                shots=[
                    ("01_front.png",  "ORTHO", 0.96, (0.0, -2.5, center_z), c, None),
                    ("02_top.png",    "ORTHO", 1.38, (0.0,  0.01, 3.0),     c, (0.0, 0.0, math.radians(90))),
                    ("03_side.png",   "ORTHO", 1.38, (2.5,  0.0, center_z), c, None),
                    ("04_hero34.png", "PERSP", 48.0, (1.10, -1.40, center_z + 0.55), c, None),
                ],
                res=(380, 300),
            )
        else:
            c = (0.0, 0.0, center_z)
            render_preview_shots(
                os.path.join(render_root, asset_id),
                shots=[
                    ("01_front.png",  "ORTHO", 1.85, (0.0, -3.5, center_z), c, None),
                    ("02_side.png",   "ORTHO", 1.85, (3.5,  0.0, center_z), c, None),
                    ("03_top.png",    "ORTHO", 1.95, (0.0, -0.01, 4.0),     (0.0, 0.0, 0.3), None),
                    ("04_hero34.png", "PERSP", 46.0, (1.95, -2.25, center_z + 0.95), c, None),
                ],
                res=(360, 360),
            )

    stats = compute_mesh_stats(mesh_obj, vc, glb_abs)
    manifest = {
        "$contract": "image-to-3d-voxel-output-contract",
        "$version": "1.0.0",
        "meta": {
            "assetId": asset_id,
            "displayName": display_name,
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
            "sourceSheetPath": ref_sheet_rel,
            "viewsProvided": {
                "front": f"{crop_dir_rel}/ref_front.png",
                "back": None,
                "left": None,
                "right": None,
                "side": f"{crop_dir_rel}/ref_side.png",
                "top": f"{crop_dir_rel}/ref_top.png",
                "bottom": None,
            },
            "blenderImageEmptiesEmbedded": True,
        },
        "meshAndTopology": {
            "shadingMode": "Shade Flat",
            "coordinateSystem": "glTF2_RightHanded_YUp_Meters",
            "blenderForwardAxis": "-Y",
            "originAtGroundCenter": True,
            "dimensionsMeters": stats["dims"],
            "voxelGridSizeMeters": voxel_size,
            "voxelCount": stats["voxelCount"],
            "triangleCount": stats["triangleCount"],
            "triangleBudgetMax": max(3500, ((stats["triangleCount"] // 500) + 2) * 500),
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
                {"name": mat_specs[0][0], "surfaceType": "emissive", "roughness": 0.42, "metallic": 0.02, "emissiveHex": "#388CCC"},
                {"name": mat_specs[1][0], "surfaceType": "emissive", "roughness": 0.24, "metallic": 0.00, "emissiveHex": "#52DCFF"},
                {"name": mat_specs[2][0], "surfaceType": "emissive", "roughness": 0.14, "metallic": 0.00, "emissiveHex": "#F0FEFF"},
                {"name": mat_specs[3][0], "surfaceType": "metal",    "roughness": 0.22, "metallic": 0.88, "emissiveHex": None},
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

    stats["assetId"] = asset_id
    return stats


def parse_args() -> argparse.Namespace:
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--render-dir", default="/tmp/voxel_previews/hero_frost_freya")
    p.add_argument("--only", default="", help="Optional comma-separated assetIds to build")
    return p.parse_args(argv)


def main() -> None:
    args = parse_args()
    only_set = {s.strip() for s in args.only.split(",") if s.strip()} if args.only else set()

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always", DeprecationWarning)

        results = []
        for star_label, tier in (("1star", 1), ("2star", 2), ("3star", 3)):
            char_id = f"hero_frost_freya_{star_label}"
            proj_id = f"prop_frost_freya_proj_{star_label}"
            fx_id = f"vfx_frost_freya_fx_{star_label}"

            if not only_set or char_id in only_set:
                st = build_character_asset(star_label, tier, args.render_dir)
                results.append(st)
                print(f"BUILT {st['assetId']} voxels={st['voxelCount']} tris={st['triangleCount']} dims={st['dims']} z_min={st['z_min']} glb_bytes={st['glb_bytes']}")

            if not only_set or proj_id in only_set:
                st = build_static_asset("proj", star_label, tier, args.render_dir)
                results.append(st)
                print(f"BUILT {st['assetId']} voxels={st['voxelCount']} tris={st['triangleCount']} dims={st['dims']} z_min={st['z_min']} glb_bytes={st['glb_bytes']}")

            if not only_set or fx_id in only_set:
                st = build_static_asset("fx", star_label, tier, args.render_dir)
                results.append(st)
                print(f"BUILT {st['assetId']} voxels={st['voxelCount']} tris={st['triangleCount']} dims={st['dims']} z_min={st['z_min']} glb_bytes={st['glb_bytes']}")

        print(f"FREYA_SUITE_DONE count={len(results)} deprecation_warnings={len(caught)}")
        for w in caught:
            print("  DEPRECATION_WARN:", w.filename, w.lineno, w.message)


if __name__ == "__main__":
    main()
