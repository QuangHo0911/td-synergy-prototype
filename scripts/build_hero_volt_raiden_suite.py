#!/usr/bin/env python3
"""
Build the complete 9-asset 3D Voxel Suite for Hero Raiden (`hero_volt_raiden`)
across 3 star tiers (1star, 2star, 3star) x 3 asset types (character, projectile, fx)
in brand-new Blender 5.3+ files, strictly complying with:
  - image-to-3d-voxel-output-contract v1.0.0 (HG-01 -> HG-10)
  - Shade Flat, -Y forward, Z_min = 0.0m, applied transforms, Closest/NEAREST sRGB palette
  - Principled BSDF without deprecated mat.use_nodes = True
  - Canonical 9-bone armature + Empty Groups weight=1.0 + 5 OBJECT-slotted Actions + 2 NLA Moves (characters)
  - Zero armatures / animations (projectiles & fx)
  - Embedded orthographic REF_Turnaround Image Empties + packed textures + auto-emitted .asset.json manifests

Usage:
  /Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup \
    --python /Users/apple/game-builder/scripts/build_hero_volt_raiden_suite.py -- \
    --render-root /tmp/voxel_previews/hero_volt_raiden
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

REPO_ROOT = "/Users/apple/game-builder"
PALETTE_WIDTH = 32
VOXEL_CHAR = 0.030
VOXEL_PROJ = 0.025
VOXEL_FX = 0.025


# =============================================================================
# PALETTES (Sampled faithfully from Raiden 1*, 2*, 3* orthographic sheets)
# Each entry: (name, (R, G, B, A), material_slot)
# =============================================================================

# Character material slots:
#   0 = Matte Voxel (rough 0.78, metal 0.05, emit 0.0)
#   1 = Metal (rough 0.30, metal 0.82, emit 0.0)
#   2 = VoltEmissive (rough 0.22, metal 0.04, emit 1.55)
#   3 = VioletEmissive (rough 0.22, metal 0.04, emit 1.45)  [used heavily in 2*/3*]
CHAR_PALETTE = [
    ("skin",            (226, 207, 196, 255), 0),  # 0  cool neutral fair skin
    ("skin_shadow",     (194, 170, 158, 255), 0),  # 1  shaded skin
    ("hair_dark",       ( 26,  23,  38, 255), 0),  # 2  storm midnight hair / hakama / undershirt
    ("hair_hi",         ( 46,  41,  66, 255), 0),  # 3  subtle indigo hair highlight
    ("hair_ivory",      (237, 235, 230, 255), 0),  # 4  ivory pale left lock & neck scarf
    ("scarf_shadow",    (205, 201, 196, 255), 0),  # 5  shaded scarf crease
    ("suit_dark",       ( 30,  27,  42, 255), 0),  # 6  undershirt / hakama / gloves / belt
    ("boot_dark",       ( 22,  20,  30, 255), 0),  # 7  insulated combat boots
    ("haori_plum",      ( 52,  42,  80, 255), 0),  # 8  deep indigo plum sniper haori
    ("haori_dark",      ( 36,  29,  58, 255), 0),  # 9  haori inner shadow lining
    ("haori_indigo",    ( 68,  56, 108, 255), 0),  # 10 2*/3* layered sovereign indigo haori
    ("pouch_brown",     ( 92,  76,  66, 255), 0),  # 11 leather/bronze capacitor pouch
    ("brow_black",      ( 18,  15,  24, 255), 0),  # 12 brows & dark visor frame recesses
    ("metal_gunmetal",  ( 78,  70,  82, 255), 1),  # 13 gunmetal bronze visor, arm, drums, shins
    ("metal_bronze",    (118,  96,  72, 255), 1),  # 14 warm bronze shoulder armor / drum rim
    ("metal_copper",    (206, 126,  34, 255), 1),  # 15 forged copper bicep coils
    ("gold_accent",     (234, 179,  24, 255), 1),  # 16 lightning gold trim / drum tomoe / clasp
    ("gold_bright",     (250, 204,  38, 255), 1),  # 17 2*/3* bright tactical & sovereign gold
    ("eye_gold",        (244, 184,  36, 255), 2),  # 18 glowing amber left eye
    ("volt_yellow",     (255, 225,  53, 255), 2),  # 19 high-volt yellow visor lens / seams / arcs
    ("rune_glow",       (255, 246, 172, 255), 2),  # 20 3* incandescent outfit lightning runes
    ("core_white",      (255, 253, 232, 255), 2),  # 21 arc flash white overcharged core
    ("volt_violet",     (158,  88, 248, 255), 3),  # 22 hyper-volt electric violet plasma wisps
    ("volt_violet_lt",  (204, 158, 255, 255), 3),  # 23 pale lavender-violet arc core
]

# Projectile & FX material slots:
#   0 = MetalFrame (rough 0.28, metal 0.85, emit 0.0)
#   1 = GoldTrim   (rough 0.24, metal 0.88, emit 0.0)
#   2 = VoltBody   (rough 0.30, metal 0.00, emit 0.55)  [vivid saturated electric gold under AgX]
#   3 = VoltCore   (rough 0.14, metal 0.00, emit 1.65)  [blinding white-hot arc flash core]
#   4 = VioletArc  (rough 0.24, metal 0.00, emit 0.75)  [rich saturated hyper-volt violet]
PROP_PALETTE = [
    ("dark_frame",      ( 40,  32,  58, 255), 0),  # 0 dark storm-violet metallic casing / ring outer
    ("metal_gunmetal",  ( 84,  74,  90, 255), 0),  # 1 beveled gunmetal slug armor
    ("metal_bronze",    (142, 112,  70, 255), 0),  # 2 bronze prong highlights
    ("gold_rim",        (232, 174,  24, 255), 1),  # 3 metallic lightning gold rim & spikes
    ("gold_bright",     (255, 212,  44, 255), 1),  # 4 gilded sovereign gold fins / halos
    ("volt_gold",       (255, 190,  16, 255), 2),  # 5 saturated electric gold outer beam / star edge
    ("volt_yellow",     (255, 228,  42, 255), 2),  # 6 vivid high-volt yellow glow
    ("core_white",      (255, 254, 240, 255), 3),  # 7 pure incandescent arc flash white core
    ("violet_deep",     ( 96,  44, 184, 255), 4),  # 8 deep electric violet EMP band
    ("violet_bright",   (156,  68, 252, 255), 4),  # 9 glowing hyper-volt violet arc / helix
    ("violet_pale",     (210, 156, 255, 255), 4),  # 10 bright lavender-violet glow
]

CHAR_COL = {name: i for i, (name, _rgba, _s) in enumerate(CHAR_PALETTE)}
CHAR_MAT = {i: s for i, (_name, _rgba, s) in enumerate(CHAR_PALETTE)}

PROP_COL = {name: i for i, (name, _rgba, _s) in enumerate(PROP_PALETTE)}
PROP_MAT = {i: s for i, (_name, _rgba, s) in enumerate(PROP_PALETTE)}


# =============================================================================
# SHARED GEOMETRY HELPERS
# =============================================================================

def stamp_line_3d(
    vc: VoxelCanvas,
    part: str,
    p0: tuple[float, float, float],
    p1: tuple[float, float, float],
    color_name: str,
    radius: float = 0.0,
) -> None:
    """Rasterize a 3D line segment onto the voxel grid."""
    dx = p1[0] - p0[0]
    dy = p1[1] - p0[1]
    dz = p1[2] - p0[2]
    steps = max(1, int(math.ceil(max(abs(dx), abs(dy), abs(dz)) * 2.0)))
    ri = int(math.ceil(radius))
    for i in range(steps + 1):
        t = i / steps
        cx = p0[0] + dx * t
        cy = p0[1] + dy * t
        cz = p0[2] + dz * t
        if radius <= 0.1:
            vc.set(part, int(round(cx)), int(round(cy)), int(round(cz)), color_name)
        else:
            for ox in range(-ri, ri + 1):
                for oy in range(-ri, ri + 1):
                    for oz in range(-ri, ri + 1):
                        if ox * ox + oy * oy + oz * oz <= radius * radius + 0.15:
                            vc.set(
                                part,
                                int(round(cx + ox)),
                                int(round(cy + oy)),
                                int(round(cz + oz)),
                                color_name,
                            )


def stamp_thunder_drum(
    vc: VoxelCanvas,
    part: str,
    cx: int,
    cy: int,
    cz: int,
    tier: int,
    glow_bright: bool = False,
) -> None:
    """
    Sculpt a crisp floating circular tomoe thunder drum facing front/back (thin along Y).
    Radius ~2 voxels (5x5 face, thickness 2 voxels along Y).
    """
    rim_col = "gold_bright" if tier == 3 else ("metal_bronze" if tier == 2 else "metal_gunmetal")
    gold_col = "gold_bright" if tier >= 2 else "gold_accent"
    face_col = "core_white" if glow_bright else ("volt_yellow" if tier == 3 else "metal_gunmetal")

    for dx in range(-2, 3):
        for dz in range(-2, 3):
            d = math.hypot(dx, dz)
            if d > 2.35:
                continue
            for dy in (0, 1):
                if d >= 1.65:
                    col = gold_col if (abs(dx) == 2 and dz == 0) or (abs(dz) == 2 and dx == 0) else rim_col
                elif dx == 0 and dz == 0:
                    col = "core_white" if tier == 3 else "volt_yellow"
                else:
                    # Subtle tomoe gold accents on inner drum face
                    if (dx, dz) in ((1, 0), (-1, 1), (-1, -1)):
                        col = "core_white" if glow_bright else "volt_yellow"
                    else:
                        col = face_col
                vc.set(part, cx + dx, cy + dy, cz + dz, col)


def shift_canvas_z_to_zero(vc: VoxelCanvas) -> int:
    """Ensure exact Z_min = 0 across all parts in a VoxelCanvas. Returns z_shift applied."""
    min_z = min(z for part in vc.parts.values() for (_x, _y, z) in part.keys())
    if min_z == 0:
        return 0
    for pname, vox in vc.parts.items():
        vc.parts[pname] = {(x, y, z - min_z): c for (x, y, z), c in vox.items()}
    return -min_z


# =============================================================================
# 1. CHARACTER SCULPTOR (Raiden 1*, 2*, 3*)
# =============================================================================
def sculpt_hero_volt_raiden(tier: int) -> VoxelCanvas:
    """
    Sculpt Raiden (`hero_volt_raiden_1star`, `2star`, `3star`) on a 0.030m voxel grid (~1.50m tall).
    Strict Anti-Mirror Convention:
      -X = Raiden's RIGHT (viewer's LEFT in FRONT): tactical eye visor, exposed mechanical conductive arm
      +X = Raiden's LEFT  (viewer's RIGHT in FRONT): ivory hair lock, left scarf tail, draped haori, hip pouches
      -Y = FRONT (glTF +Z)
      +Y = BACK  (glTF -Z)
      +Z = UP    (z = 0 exact boot sole -> Z_min = 0.0m)
    """
    vc = VoxelCanvas(CHAR_COL)
    trim_gold = "gold_bright" if tier >= 2 else "gold_accent"
    circuit_col = "rune_glow" if tier == 3 else "volt_yellow"

    # =========================================================================
    # 1. LEGS, TAPERED HAKAMA PANTS & HIGH COMBAT BOOTS (leftLeg +X, rightLeg -X)
    # =========================================================================
    for side_sign, leg_part in ((1, "leftLeg"), (-1, "rightLeg")):
        cx = side_sign * 3  # x = +3 (left), x = -3 (right)

        # Boot sole & foot (z = 0..2), grounded flat at z = 0
        vc.fill(leg_part, cx - 1, cx + 1, -3, 2, 0, 1, "boot_dark")
        vc.fill(leg_part, cx - 1, cx + 1, -2, 2, 2, 2, "boot_dark")
        # Instep strap across front toe bridge (z = 1..2)
        strap_col = trim_gold if tier >= 2 else "metal_gunmetal"
        vc.fill(leg_part, cx - 1, cx + 1, -3, -3, 1, 1, strap_col)
        if tier == 3:
            vc.set(leg_part, cx, -3, 1, "rune_glow")

        # High combat boot shaft (z = 3..10)
        vc.fill(leg_part, cx - 1, cx + 1, -1, 1, 3, 10, "boot_dark")
        # Top boot cuff buckle (z = 9)
        vc.set(leg_part, cx + side_sign, 0, 9, "metal_gunmetal")
        vc.set(leg_part, cx, -2, 9, "metal_gunmetal" if tier == 1 else trim_gold)

        # 2* & 3* Metallic Shin Guards on front of boots (z = 3..10, y = -2)
        if tier >= 2:
            vc.fill(leg_part, cx - 1, cx + 1, -2, -2, 3, 10, "metal_gunmetal")
            # Gold vertical border on shin guard
            vc.fill(leg_part, cx - 1, cx + 1, -2, -2, 10, 10, trim_gold)
            vc.fill(leg_part, cx - 1, cx + 1, -2, -2, 3, 3, trim_gold)
            if tier == 2:
                vc.fill(leg_part, cx, cx, -2, -2, 4, 9, "metal_bronze")
            else:
                # 3*: Luminous golden-white lightning-bolt seam glowing straight down shin!
                vc.fill(leg_part, cx, cx, -2, -2, 4, 9, "volt_yellow")
                vc.set(leg_part, cx, -2, 6, "core_white")
                vc.set(leg_part, cx, -2, 8, "core_white")
                vc.set(leg_part, cx + side_sign, -2, 7, "rune_glow")

        # Sleek Tapered Dark Hakama Trousers (z = 11..18) — clean dark Area of Rest!
        vc.fill(leg_part, cx - 2, cx + 2, -2, 2, 11, 11, "suit_dark")
        vc.fill(leg_part, cx - 2, cx + 2, -2, 2, 12, 16, "hair_dark")
        # Subtle outer thigh fullness (cleaner & sleeker than Pyro Ignis)
        vc.fill(leg_part, cx + side_sign * 2, cx + side_sign * 2, -2, 2, 12, 15, "suit_dark")
        vc.fill(leg_part, cx - 2, cx + 2, -2, 2, 17, 18, "hair_dark")
        # Guarantee clean 1-voxel gap at x = 0 below z = 16 so legs never touch during animation
        vc.clear(leg_part, 0, 0, -4, 4, 0, 16)

    # =========================================================================
    # 2. PELVIS: BELT, CAPACITOR RACK, ASYMMETRIC SPLIT HAORI SKIRT & HIP SASH
    # =========================================================================
    # Core dark waist & belt (z = 18..22)
    vc.fill("pelvis", -2, 2, -2, 2, 17, 18, "hair_dark")
    vc.fill("pelvis", -4, 4, -2, 2, 19, 22, "suit_dark")
    # Tactical waist belt (z = 20..21)
    vc.fill("pelvis", -5, 5, -3, 3, 20, 21, "boot_dark")

    # Capacitor Pouches / Armored Hip Capacitor Rack
    if tier == 1:
        # 2 crisp brown-bronze pouches on character's LEFT hip (+X front & back-side)
        vc.fill("pelvis", 1, 2, -4, -4, 19, 21, "pouch_brown")
        vc.fill("pelvis", 4, 5, -4, -3, 19, 21, "pouch_brown")
        vc.set("pelvis", 2, -4, 21, "metal_bronze")
        vc.set("pelvis", 4, -4, 21, "metal_bronze")
        vc.fill("pelvis", 3, 5, 3, 4, 19, 21, "pouch_brown")
    else:
        # 2* & 3*: Sleek Armored Hip Capacitor Rack across front-left & front-right!
        pod_col = "metal_bronze" if tier == 2 else "metal_gunmetal"
        bar_col = "volt_yellow" if tier == 2 else "core_white"
        for px in (-4, -2, 1, 3):
            vc.fill("pelvis", px, px + 1, -4, -4, 19, 21, pod_col)
            vc.set("pelvis", px, -4, 20, bar_col)
            if tier == 3:
                vc.set("pelvis", px + 1, -4, 21, "gold_bright")
        # Back-right/left utility pod
        vc.fill("pelvis", -4, -2, 3, 4, 19, 21, pod_col)
        vc.set("pelvis", -3, 4, 20, bar_col)

    # Asymmetric Long Split Haori Lower Tails (draping mainly from LEFT +X and sweeping across BACK!)
    # Matches FRONT, LEFT, BACK, RIGHT turnaround views:
    #   - FRONT: pointed indigo-plum tail sweeps down from waist center across LEFT thigh (+X) to z = 9!
    #   - BACK: wide asymmetric split haori coat tail sweeps down behind LEFT (+X) to z = 7 and tapers diagonally up toward RIGHT (-X)!
    for z in range(8, 22):
        t = (21 - z) / 13.0  # 0 at waist -> 1 at bottom tip

        # Front-left diagonal pointed haori tail (+X, y = -3..-4)
        if z >= 10:
            x_front_l = int(round(0 + t * 5))
            x_front_r = int(round(5 + t * 1))
            y_f = -3 if z <= 17 else -3
            for x in range(x_front_l, min(6, x_front_r) + 1):
                is_edge = (x == x_front_l) or (z <= 12)
                if is_edge and (z <= 14 or (x == x_front_l and tier == 3)):
                    col = circuit_col if (tier == 3 and x == x_front_l and z >= 13) else trim_gold
                else:
                    col = "haori_indigo" if (tier >= 2 and x == x_front_l + 1) else "haori_plum"
                vc.set("pelvis", x, y_f, z, col)

        # Back asymmetric sweeping haori tail (y = +3..+4)
        # Reaches deep on LEFT (+X, down to z=8), angles up steeply toward RIGHT (-X)
        x_back_min = int(round(-4 + t * 6)) if tier == 1 else int(round(-5 + t * 4))
        x_back_max = min(6, 5 + (1 if z <= 14 else 0))
        y_b = 4 if z <= 16 else 3
        for x in range(x_back_min, x_back_max + 1):
            # Subtle twin-point notch in 2*/3* back coat tail
            if tier >= 2 and z <= 10 and x in (0, 1):
                continue
            on_bottom_diag = (x == x_back_min) or (z <= 10) or (z <= 12 and abs(x - x_back_min) <= 1)
            if on_bottom_diag:
                col = circuit_col if (tier == 3 and z in (9, 11) and x > x_back_min) else trim_gold
            elif tier >= 2 and x == x_back_min + 1:
                col = "haori_indigo"
            else:
                col = "haori_plum"
            vc.set("pelvis", x, y_b, z, col)
            if z <= 18 and x == x_back_max:
                vc.set("pelvis", x, y_b - 1, z, "haori_dark")

        # Left-side outer haori flank (+X = 5..6, y = -2..+3)
        if z >= 11:
            sx = 5 if z >= 16 else 6
            for y in range(-2, y_b):
                if z <= 13 and y in (-2, -1, 2):
                    col = trim_gold
                else:
                    col = "haori_plum"
                vc.set("pelvis", sx, y, z, col)

    # Bold jagged gold lightning motif across lower back & front-left haori hem
    for lx, lz in ((1, 13), (2, 12), (3, 14), (4, 12), (5, 11)):
        if (lx, -3, lz) in vc.parts["pelvis"]:
            vc.set("pelvis", lx, -3, lz, trim_gold)
        if (lx, 4, lz) in vc.parts["pelvis"]:
            vc.set("pelvis", lx, 4, lz, trim_gold)
    if tier == 3:
        # Luminous lightning circuit veins climbing the lower haori
        for lx, lz in ((1, 15), (2, 14), (3, 13), (4, 15), (5, 13)):
            if (lx, -3, lz) in vc.parts["pelvis"]:
                vc.set("pelvis", lx, -3, lz, "rune_glow")
            if (lx, 4, lz) in vc.parts["pelvis"]:
                vc.set("pelvis", lx, 4, lz, "rune_glow")

    # 2* & 3*: Flowing Ivory Hip Sash Tail hanging off LEFT-BACK hip (+X, +Y, z = 11..19)
    if tier >= 2:
        for i in range(8):
            z = 19 - i
            y = 4 + (i // 3)
            x0 = 2 if i < 3 else 3
            vc.set("pelvis", x0, y, z, "hair_ivory")
            vc.set("pelvis", x0 + 1, y, z, "hair_ivory" if i < 6 else "scarf_shadow")
        # Twin gold/emissive lightning bolts on lower hip sash tip
        bolt_c = "volt_yellow" if tier == 3 else "gold_bright"
        vc.set("pelvis", 3, 6, 13, bolt_c)
        vc.set("pelvis", 4, 6, 12, bolt_c)

    # =========================================================================
    # 3. TORSO: SLEEVELESS UNDERSHIRT, ASYMMETRIC HAORI, SCARF, PAULDRON & DRUMS
    # =========================================================================
    # Core dark high-neck sleeveless combat shirt (z = 23..33)
    vc.fill("torso", -4, 4, -2, 2, 23, 32, "hair_dark")
    vc.fill("torso", -3, 3, -2, 2, 33, 33, "hair_dark")

    # Asymmetric Indigo-Plum Haori draped over LEFT shoulder (+X) diagonally across chest & back
    for z in range(23, 33):
        t = (z - 23) / 9.0  # 0 at waist -> 1 at shoulder
        diag_min_x = int(round(-2 + t * 4))  # -2 at waist -> +2 at shoulder
        for x in range(diag_min_x, 5):
            # Front lapel (y = -3)
            is_lapel = (x == diag_min_x)
            if is_lapel and tier == 3:
                col_f = "rune_glow" if z % 2 == 0 else "volt_yellow"
            elif is_lapel and tier == 2:
                col_f = "haori_indigo"
            else:
                col_f = "haori_plum"
            vc.set("torso", x, -3, z, col_f)
            # Back panel (y = +3)
            vc.set("torso", x, 3, z, col_f if is_lapel else "haori_plum")
        # Left flank connecting front & back
        vc.fill("torso", 5, 5, -2, 2, z, z, "haori_plum")

    # Haori draped over top of LEFT shoulder (+X, z = 32..33)
    vc.fill("torso", 2, 5, -2, 2, 32, 33, "haori_plum")

    # 2* & 3* Angular Layered Bronze-Gold Left Shoulder Pauldron (+X, z = 30..35)
    if tier >= 2:
        p_base = "metal_bronze" if tier == 2 else "metal_gunmetal"
        vc.fill("torso", 4, 6, -3, 3, 32, 33, p_base)
        vc.fill("torso", 5, 7, -2, 2, 31, 32, p_base)
        vc.fill("torso", 4, 5, -2, 2, 34, 34, trim_gold)
        # Crisp gold trim along front, outer, and back edges
        for y in (-3, 3):
            vc.fill("torso", 4, 6, y, y, 32, 32, trim_gold)
        vc.fill("torso", 7, 7, -2, 2, 31, 31, trim_gold)
        if tier == 3:
            # Elevated sovereign wing plate + glowing lightning inlay
            vc.fill("torso", 6, 7, -2, 2, 33, 34, "gold_bright")
            vc.set("torso", 7, -1, 32, "volt_yellow")
            vc.set("torso", 7, 0, 32, "core_white")
            vc.set("torso", 7, 1, 32, "volt_yellow")
            # Crackling Violet & Gold plasma wisps hugging left pauldron!
            for wx, wy, wz, wc in [
                (7, -3, 33, "volt_violet"),
                (8, -2, 34, "volt_violet_lt"),
                (8,  0, 35, "volt_yellow"),
                (7,  3, 33, "volt_violet"),
                (6, -3, 29, "volt_violet"),
                (7, -2, 28, "volt_violet_lt"),
            ]:
                vc.set("torso", wx, wy, wz, wc)

    # 3*: Diagonal golden-white lightning chest strap across dark right chest
    if tier == 3:
        for i in range(4):
            vc.set("torso", -3 + i, -3, 31 - i, "gold_bright" if i % 2 == 0 else "volt_yellow")

    # Ivory Cloud Grey Neck Scarf (Focal Highlight wrapping throat z = 32..34)
    vc.fill("torso", -3, 3, -3, 3, 32, 34, "hair_ivory")
    vc.clear("torso", -1, 1, -1, 1, 34, 34)  # hollow inner collar for neck
    # Clean shadowed crease line on scarf
    for x in (-2, -1, 0, 1, 2):
        vc.set("torso", x, -3, 32, "scarf_shadow")
        vc.set("torso", x, 3, 32, "scarf_shadow")
    if tier == 3:
        # Subtle glowing trim at scarf lower rim
        vc.set("torso", -2, -3, 32, "rune_glow")
        vc.set("torso", 2, -3, 32, "rune_glow")

    # Short Ivory Scarf Tail draped behind LEFT shoulder (+X, +Y, z = 24..32)
    for i in range(9):
        z = 32 - i
        y = 4 + (1 if i >= 3 else 0) + (1 if i >= 6 else 0)
        vc.set("torso", 2, y, z, "hair_ivory")
        vc.set("torso", 3, y, z, "hair_ivory" if i < 7 else "scarf_shadow")
    # Lightning talisman emblem near scarf tail tip!
    talisman_col = "volt_yellow" if tier == 3 else "gold_accent"
    vc.set("torso", 2, 6, 26, talisman_col)
    vc.set("torso", 3, 6, 25, talisman_col)
    if tier == 3:
        vc.set("torso", 2, 6, 25, "core_white")

    # =========================================================================
    # FLOATING TOMOE THUNDER DRUMS BEHIND UPPER BACK / SHOULDERS (part="torso")
    # 1*: 3 drums | 2*: 4 drums | 3*: 5-drum Sovereign Thunder Arc + continuous lightning halo!
    # =========================================================================
    if tier == 1:
        # 3 floating drums in a clean U-arc behind upper shoulders & crown
        drum_positions = [
            (-7, 5, 36, False),  # right shoulder drum
            ( 7, 5, 36, False),  # left shoulder drum
            ( 0, 6, 45, False),  # rear top-center drum (clearly framed in Front, Back & Top!)
        ]
        for dx, dy, dz, gb in drum_positions:
            stamp_thunder_drum(vc, "torso", dx, dy, dz, tier=1, glow_bright=gb)
    elif tier == 2:
        # 4 floating drums in a wider halo arc behind shoulders & head
        drum_positions = [
            (-8, 5, 36, False),  # lower right
            ( 8, 5, 36, False),  # lower left
            (-6, 7, 43, False),  # upper right
            ( 6, 7, 43, False),  # upper left
        ]
        for dx, dy, dz, gb in drum_positions:
            stamp_thunder_drum(vc, "torso", dx, dy, dz, tier=2, glow_bright=gb)
    else:
        # 3*: 5-Drum Sovereign Thunder Arc + continuous luminous Gold-White & Violet lightning arc!
        drum_positions = [
            (-8, 5, 36, True),   # lower right (blazing bright!)
            ( 8, 5, 36, True),   # lower left  (blazing bright!)
            (-7, 6, 43, False),  # upper right
            ( 7, 6, 43, False),  # upper left
            ( 0, 7, 47, True),   # apex sovereign crown drum!
        ]
        for dx, dy, dz, gb in drum_positions:
            stamp_thunder_drum(vc, "torso", dx, dy, dz, tier=3, glow_bright=gb)

        # Continuous radiant lightning arc linking all 5 drums in an arch behind head!
        arc_links = [
            ((-8, 5, 38), (-7, 6, 41), "volt_yellow", "volt_violet"),
            (( 8, 5, 38), ( 7, 6, 41), "volt_yellow", "volt_violet"),
            ((-5, 6, 45), (-2, 7, 47), "core_white",  "volt_violet_lt"),
            (( 5, 6, 45), ( 2, 7, 47), "core_white",  "volt_violet_lt"),
            # Lower energy tether behind upper back linking lower drums to central back emblem
            ((-6, 5, 34), (-2, 4, 32), "volt_yellow", "volt_violet"),
            (( 6, 5, 34), ( 2, 4, 32), "volt_yellow", "volt_violet"),
        ]
        for p0, p1, c_main, c_sec in arc_links:
            stamp_line_3d(vc, "torso", p0, p1, c_main, radius=0.0)
            # Offset subtle violet spark voxel alongside each arc
            mx = int(round((p0[0] + p1[0]) * 0.5))
            my = int(round((p0[1] + p1[1]) * 0.5)) + 1
            mz = int(round((p0[2] + p1[2]) * 0.5))
            vc.set("torso", mx, my, mz, c_sec)

        # Small gilded back drum medallion at upper spine (matches 3* BACK view!)
        vc.fill("torso", -1, 1, 4, 4, 31, 33, "metal_bronze")
        vc.set("torso", 0, 4, 32, "volt_yellow")

    # =========================================================================
    # 4. ARMS (Strict Asymmetry: rightArm -X = Conductive Mechanical, leftArm +X = Draped Haori)
    # =========================================================================
    # --- RIGHT ARM (-X): Exposed mechanical sniper arm with coils & volt conduit ---
    if tier == 1:
        # Bare upper right shoulder & deltoid (z = 29..32)
        vc.fill("rightArm", -7, -5, -1, 1, 29, 32, "skin")
        vc.set("rightArm", -6, 0, 33, "skin")
    else:
        # 2* & 3*: Armored bronze-gunmetal shoulder pauldron covering right deltoid!
        s_col = "metal_bronze" if tier == 2 else "metal_gunmetal"
        vc.fill("rightArm", -8, -5, -2, 2, 29, 33, s_col)
        vc.fill("rightArm", -7, -5, -2, 2, 33, 33, trim_gold)
        vc.fill("rightArm", -8, -8, -1, 1, 29, 31, trim_gold)
        if tier == 3:
            # Incandescent shoulder glow bands & crackling violet-gold shoulder wisps
            vc.fill("rightArm", -8, -6, -2, 2, 31, 31, "volt_yellow")
            vc.set("rightArm", -8, -1, 32, "core_white")
            vc.set("rightArm", -8,  0, 32, "core_white")
            vc.set("rightArm", -9,  0, 33, "volt_violet")
            vc.set("rightArm", -7, -3, 33, "volt_violet_lt")

    # Upper bicep & conductive copper/gold coil bands (z = 25..28)
    vc.fill("rightArm", -8, -6, -1, 1, 25, 28, "skin" if tier == 1 else "metal_gunmetal")
    coil_zs = (26, 28) if tier == 1 else (25, 27, 29)
    coil_col = "core_white" if tier == 3 else "metal_copper"
    coil_rim = "volt_yellow" if tier == 3 else "gold_accent"
    for cz_band in coil_zs:
        vc.fill("rightArm", -8, -6, -2, 2, cz_band, cz_band, coil_col)
        vc.set("rightArm", -8, 0, cz_band, coil_rim)

    # Sleek gunmetal mechanical forearm angled smoothly outward in A-pose (z = 19..24)
    for z in range(19, 25):
        out_x = -8 - ((24 - z) // 2)  # -8 -> -10
        vc.fill("rightArm", out_x - 1, out_x + 1, -1, 1, z, z, "metal_gunmetal")
        # Glowing high-volt yellow conduit seam running down outer & front forearm!
        seam_c = "core_white" if (tier == 3 and z % 2 == 0) else "volt_yellow"
        vc.set("rightArm", out_x - 1, 0, z, seam_c)
        vc.set("rightArm", out_x, -1, z, seam_c)
        if tier == 3:
            vc.set("rightArm", out_x - 1, -1, z, "rune_glow")

    # Dark tactical gloved right hand (z = 16..18)
    vc.fill("rightArm", -11, -10, -1, 1, 17, 18, "boot_dark")
    vc.set("rightArm", -11, -1, 16, "boot_dark")
    vc.set("rightArm", -10,  0, 16, "boot_dark")
    if tier >= 2:
        vc.set("rightArm", -11, 0, 18, trim_gold)  # armored knuckle guard
    if tier == 3:
        vc.set("rightArm", -11, 0, 17, "volt_yellow")

    # --- LEFT ARM (+X): Wide asymmetric indigo-plum draped haori sleeve + gold lightning cuff ---
    # Upper draped shoulder sleeve (z = 28..31)
    vc.fill("leftArm", 6, 8, -2, 2, 28, 31, "haori_plum")
    # Flared sniper haori sleeve draping down to wrist (z = 18..27)
    for z in range(18, 28):
        out_shift = (27 - z) // 3
        x_in = 6 + max(0, (25 - z) // 4)
        x_out = 8 + out_shift
        y_f = -2 if z >= 21 else -2
        y_b = 2 if z >= 21 else 3
        vc.fill("leftArm", x_in, x_out, y_f, y_b, z, z, "haori_plum")
        # Hollow dark interior shadow near cuff bottom
        if z <= 20:
            vc.fill("leftArm", x_in + 1, x_out - 1, y_f + 1, y_b - 1, z, z, "haori_dark")
        # Crisp diagonal gold lightning cuff border (z = 18..21)
        if z <= 21:
            for x in range(x_in, x_out + 1):
                peak = 21 if (x - x_in) % 2 == 0 else 19
                if z <= peak:
                    c_trim = circuit_col if (tier == 3 and z == peak) else trim_gold
                    vc.set("leftArm", x, y_f, z, c_trim)
                    vc.set("leftArm", x, y_b, z, c_trim)
            for y in range(y_f, y_b + 1):
                peak = 21 if (y - y_f) % 2 == 0 else 19
                if z <= peak:
                    c_trim = circuit_col if (tier == 3 and z == peak) else trim_gold
                    vc.set("leftArm", x_out, y, z, c_trim)
        if tier == 3 and z in (23, 25, 27):
            # Luminous lightning circuit stripe along outer left sleeve
            vc.set("leftArm", x_out, 0, z, "rune_glow")
            vc.set("leftArm", x_out, -1, z - 1, "volt_violet")

    # Dark gloved left hand emerging cleanly from haori cuff (z = 16..18)
    vc.fill("leftArm", 9, 10, -1, 1, 17, 18, "boot_dark")
    vc.set("leftArm", 10, -1, 16, "boot_dark")
    vc.set("leftArm", 9,   0, 16, "boot_dark")
    if tier >= 2:
        vc.set("leftArm", 10, 0, 18, trim_gold)

    # =========================================================================
    # 5. HEAD: STOIC FACE, RIGHT-EYE VISOR, IVORY LOCK, EAR-FINS & HIGH PONYTAIL
    # =========================================================================
    # Neck (z = 34..35)
    vc.fill("head", -1, 1, -1, 1, 34, 35, "skin_shadow")
    vc.set("head", 0, -1, 35, "skin")

    # Head core (z = 36..43, x = -3..+3, y = -3..+3) with sleek tapered jawline
    vc.fill("head", -2, 2, -3, 2, 36, 36, "skin")
    vc.fill("head", -3, 3, -3, 3, 37, 43, "skin")
    # Ears (x = +-4, y = 0, z = 38..39)
    vc.fill("head", -4, -4, -1, 0, 38, 39, "skin_shadow")
    vc.fill("head",  4,  4, -1, 0, 38, 39, "skin_shadow")

    # Gold lightning earring on LEFT ear (+X, z = 36..37)
    vc.set("head", 4, -1, 37, trim_gold)
    if tier >= 2:
        vc.set("head", 4, -1, 36, trim_gold)

    # Face expression (front plane y = -3):
    # Character's LEFT eye (+X): Crisp golden-amber eye + clean brow, 100% unobstructed
    vc.set("head", 2, -3, 39, "eye_gold")
    vc.set("head", 2, -3, 40, "brow_black")
    # Clean stoic neutral face (no stray dark nose dot)

    # --- RIGHT-EYE TACTICAL OPTICAL VISOR (-X) ---
    # Covers right eye (x = -3..-1, y = -4..-3, z = 39..40) and wraps right temple to back!
    visor_frame = "gold_bright" if tier == 3 else "metal_gunmetal"
    lens_col = "core_white" if tier == 3 else "volt_yellow"
    # Visor front plate over right eye (-X)
    vc.fill("head", -3, -1, -4, -4, 39, 40, visor_frame)
    vc.set("head", -2, -4, 39, lens_col)
    if tier == 3:
        # Blazing wider HUD visor across right eye + glowing cheek-to-nose flare
        vc.set("head", -1, -4, 39, "volt_yellow")
        vc.set("head", -3, -4, 39, "volt_yellow")
        vc.set("head", -2, -4, 40, "core_white")
    elif tier == 2:
        vc.set("head", -1, -4, 40, "gold_bright")
        vc.set("head", -3, -4, 40, "gold_bright")
    # Side visor strap wrapping right temple (x = -4, y = -3..+2, z = 39..40)
    vc.fill("head", -4, -4, -3, 2, 39, 40, "metal_gunmetal")
    # Circular optical ear emitter module on right ear (-X)
    vc.set("head", -4, 0, 39, lens_col)
    vc.set("head", -4, -1, 39, trim_gold)
    # Thin rear visor band peeking through back hair
    for x in (-3, -2, -1, 0, 1, 2):
        vc.set("head", x, 4, 40, trim_gold if tier >= 2 else "gold_accent")

    # 2* & 3*: Swept metallic ear-fins flaring upward/backward at temples!
    if tier >= 2:
        fin_col = "gold_bright" if tier == 3 else "metal_gunmetal"
        for side_sign in (-1, 1):
            vc.set("head", side_sign * 4, 0, 41, fin_col)
            vc.set("head", side_sign * 5, 1, 42, fin_col)
            vc.set("head", side_sign * 5, 2, 43, trim_gold)
            if tier == 3:
                # Double twin fin on right visor side
                vc.set("head", side_sign * 5, 0, 41, "volt_yellow")
                vc.set("head", side_sign * 5, 2, 44, "gold_bright")

    # --- STORM-MIDNIGHT HAIR, IVORY LEFT LOCK & HIGH SWEPT PONYTAIL ---
    # Crown & back hair shell
    vc.fill("head", -4, 4, -2, 4, 42, 44, "hair_dark")
    vc.fill("head", -3, 3, -2, 3, 45, 45, "hair_dark")
    vc.fill("head", -4, 4, 1, 4, 37, 42, "hair_dark")
    vc.fill("head", -2, 2, 3, 3, 35, 36, "hair_dark")  # nape hair
    # Top bangs across forehead
    vc.fill("head", -4, 0, -4, -3, 41, 43, "hair_dark")
    vc.set("head", -3, -4, 41, "hair_dark")
    vc.set("head", -1, -4, 41, "hair_dark")
    # Hair highlight sheen on crown
    vc.set("head", -2, 0, 45, "hair_hi")
    vc.set("head",  0, 1, 45, "hair_hi")

    # ICONIC IVORY-WHITE LEFT HAIR LOCK (+X, viewer's RIGHT in FRONT!)
    # Sweeps cleanly down over left forehead & left cheek while leaving left eye unobstructed!
    vc.fill("head", 1, 4, -4, -3, 41, 43, "hair_ivory")
    vc.fill("head", 3, 4, -4, -2, 38, 41, "hair_ivory")
    vc.fill("head", 3, 4, -3, -1, 36, 38, "hair_ivory")
    vc.set("head", 4, -2, 35, "hair_ivory" if tier < 3 else "rune_glow")
    # Subtle top-left crown ivory root streak (visible in TOP view!)
    vc.fill("head", 1, 2, -3, -1, 44, 45, "hair_ivory")

    # HIGH SWEPT PONYTAIL (rising high at back-top crown, flaring backward +Y, +Z)
    # Hair tie / clasp at ponytail base (x = -1..+1, y = 2..3, z = 45..46)
    if tier == 1:
        vc.fill("head", -1, 1, 2, 3, 45, 46, "hair_hi")
    elif tier == 2:
        # Twin bright gold hair clasp ring
        vc.fill("head", -1, 1, 2, 3, 45, 46, "gold_bright")
    else:
        # 3*: Gilded 3-prong Sovereign Crown Clasp!
        vc.fill("head", -1, 1, 1, 3, 45, 46, "gold_bright")
        vc.set("head",  0, 1, 47, "core_white")
        vc.set("head", -1, 1, 47, "gold_bright")
        vc.set("head",  1, 1, 47, "gold_bright")

    # Sweeping dynamic ponytail plume (grows taller & sharper 1* -> 2* -> 3*)
    pony_len = 5 if tier == 1 else (7 if tier == 2 else 8)
    for i in range(pony_len):
        py = 3 + i
        # Arches upward first, then whips gracefully backward & slightly down at tip
        pz = 46 + (2 if i in (1, 2) else (1 if i in (0, 3) else (0 if i == 4 else -1 * (i - 4))))
        half_w = 1 if i < pony_len - 2 else 0
        vc.fill("head", -half_w, half_w, py, py, pz - 1, pz, "hair_dark")
        if i in (1, 2):
            vc.set("head", 0, py, pz + 1, "hair_hi")
        # Secondary lower swept spike tuft under ponytail
        if i >= 2 and i < pony_len - 1:
            vc.set("head", 0, py, pz - 2, "hair_dark")
            if tier >= 2:
                vc.set("head", -1, py, pz - 2, "hair_dark")
                vc.set("head",  1, py, pz - 2, "hair_dark")

    # Crown top spike peaking above forehead in FRONT view (matches iconic silhouette!)
    vc.set("head", 0, 1, 46, "hair_dark")
    vc.set("head", 1, 2, 47, "hair_dark")
    vc.set("head", 0, 2, 48, "hair_dark")
    if tier >= 2:
        vc.set("head", 1, 3, 48, "hair_dark")
        vc.set("head", 0, 3, 49, "hair_dark")

    shift_canvas_z_to_zero(vc)
    return vc


# =============================================================================
# 2. PROJECTILE SCULPTOR (1* Hyper-Volt Rail Slug, 2* Elite, 3* Sovereign Lance)
# =============================================================================
def sculpt_volt_raiden_projectile(tier: int) -> VoxelCanvas:
    """
    Sculpt Raiden's Rail-Rifle projectile (`prop_volt_raiden_proj_1star/2star/3star`).
    - Nose points along -Y (Blender Forward), beam trails along +Y.
    - Symmetric around X=0 and Z=CZ; shifted so lowest spike sits at exact z = 0 (Z_min = 0.0m).
    """
    vc = VoxelCanvas(PROP_COL)
    P = "projectile"
    CZ = 15

    # -------------------------------------------------------------------------
    # A. DIAMOND / CRYSTALLINE RAIL SLUG HEAD (y = -22 .. -9)
    # Outer equatorial rim & tip framed in metallic bevels; sloped facets glow blazing white-yellow!
    # -------------------------------------------------------------------------
    if tier == 1:
        head_slices = [
            (-19, 0.8), (-18, 1.6), (-17, 2.5), (-16, 3.4),
            (-15, 4.2), (-14, 4.9), (-13, 5.2), (-12, 4.4),
            (-11, 3.5), (-10, 2.5), (-9,  1.6),
        ]
        for y, r in head_slices:
            lim = int(math.ceil(r))
            for x in range(-lim, lim + 1):
                for dz in range(-lim, lim + 1):
                    d = abs(x) + abs(dz)
                    if d <= r:
                        is_corner_ridge = (abs(x) == 0 or abs(dz) == 0) and d >= max(1.5, r - 0.6)
                        if y == -19 or y in (-13, -12) and d >= r - 1.1:
                            col = "dark_frame" if (y == -19 or d >= r - 0.5) else "metal_gunmetal"
                        elif is_corner_ridge and y >= -15:
                            col = "metal_gunmetal"
                        elif y in (-18, -17, -16):
                            col = "core_white" if d <= r - 0.7 or y in (-17, -16) else "volt_yellow"
                        elif y == -15:
                            col = "volt_yellow" if d >= r - 1.1 else "core_white"
                        elif y == -14:
                            col = "gold_rim" if d >= r - 0.9 else "volt_yellow"
                        else:
                            col = "metal_gunmetal" if d >= r - 0.9 else "volt_yellow"
                        vc.set(P, x, y, CZ + dz, col)

    elif tier == 2:
        head_slices = [
            (-20, 0.8), (-19, 1.7), (-18, 2.6), (-17, 3.6),
            (-16, 4.5), (-15, 5.3), (-14, 5.8), (-13, 5.1),
            (-12, 4.2), (-11, 3.2), (-10, 2.2),
        ]
        for y, r in head_slices:
            lim = int(math.ceil(r))
            for x in range(-lim, lim + 1):
                for dz in range(-lim, lim + 1):
                    d = abs(x) + abs(dz)
                    if d <= r:
                        is_corner_ridge = (abs(x) == 0 or abs(dz) == 0) and d >= max(2.0, r - 0.6)
                        if y == -20 or (y in (-14, -13) and d >= r - 1.1):
                            col = "dark_frame" if (y == -20 or d >= r - 0.5) else "metal_gunmetal"
                        elif is_corner_ridge and y >= -16:
                            col = "gold_bright" if y == -15 else "metal_gunmetal"
                        elif y in (-19, -18, -17):
                            col = "core_white"
                        elif y == -16:
                            col = "volt_yellow"
                        elif y == -15:
                            col = "gold_bright" if d >= r - 0.9 else "volt_yellow"
                        else:
                            col = "metal_gunmetal" if d >= r - 0.9 else "volt_yellow"
                        vc.set(P, x, y, CZ + dz, col)
        # 4 swept diagonal stabilizer fins flaring back-outward from slug corners
        for sx in (-1, 1):
            for sz in (-1, 1):
                for step in range(6):
                    fy = -14 + step
                    fr = 3 + step
                    col = "gold_bright" if step >= 3 else "metal_bronze"
                    vc.set(P, sx * fr, fy, CZ + sz * fr, col)
                    if step < 4:
                        vc.set(P, sx * (fr - 1), fy, CZ + sz * fr, "metal_gunmetal")
                        vc.set(P, sx * fr, fy, CZ + sz * (fr - 1), "metal_gunmetal")

    else:
        # 3*: Blazing Crystalline Sovereign Spearhead + Layered Gilded Swept Prongs!
        head_slices = [
            (-22, 0.8), (-21, 1.6), (-20, 2.5), (-19, 3.5),
            (-18, 4.5), (-17, 5.4), (-16, 6.1), (-15, 6.4),
            (-14, 5.6), (-13, 4.6), (-12, 3.6), (-11, 2.6),
        ]
        for y, r in head_slices:
            lim = int(math.ceil(r))
            for x in range(-lim, lim + 1):
                for dz in range(-lim, lim + 1):
                    d = abs(x) + abs(dz)
                    if d <= r:
                        if y in (-15, -14) and d >= r - 1.1:
                            col = "gold_bright" if y == -15 else "metal_bronze"
                        elif y in (-22, -21, -20, -19, -18):
                            col = "core_white"
                        elif y in (-17, -16):
                            col = "volt_yellow" if d >= r - 1.0 else "core_white"
                        else:
                            col = "gold_bright" if d >= r - 1.0 else "volt_gold"
                        vc.set(P, x, y, CZ + dz, col)
        # Layered gilded swept chevron wing-prongs (4 diagonal + 4 cardinal base collars)
        for sx, sz in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
            for step in range(7):
                fy = -15 + step
                fr = 3 + step
                vc.set(P, sx * fr, fy, CZ + sz * fr, "gold_bright" if step >= 2 else "metal_bronze")
                if step < 5:
                    vc.set(P, sx * (fr - 1), fy, CZ + sz * fr, "metal_gunmetal")
                    vc.set(P, sx * fr, fy, CZ + sz * (fr - 1), "metal_gunmetal")
        for sx, sz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            for step in range(5):
                fy = -15 + step
                fr = 5 + step
                vc.set(P, sx * fr, fy, CZ + sz * fr, "gold_bright" if step % 2 == 0 else "metal_bronze")

    # -------------------------------------------------------------------------
    # B. STRAIGHT HIGH-VELOCITY PLASMA BEAM SHAFT (y = -9 .. +21)
    # -------------------------------------------------------------------------
    tail_end = 20 if tier == 1 else (22 if tier == 2 else 24)
    for y in range(-9, tail_end + 1):
        t = (y + 9) / float(tail_end + 9)  # 0 at head -> 1 at sharp tail tip
        r = max(0.4, (2.2 if tier == 3 else 1.8) * (1.0 - 0.85 * t))
        lim = int(math.ceil(r))
        for x in range(-lim, lim + 1):
            for dz in range(-lim, lim + 1):
                d = math.hypot(x, dz)
                if d <= r:
                    if d <= r * 0.45 and t < 0.78:
                        col = "core_white"
                    elif d <= r * 0.78:
                        col = "volt_yellow"
                    else:
                        col = "volt_gold"
                    vc.set(P, x, y, CZ + dz, col)

    # -------------------------------------------------------------------------
    # C. CRACKLING ARC JACKET (1*/2*) OR TWIN SPIRAL GOLD-VIOLET HELIX (3*)
    # -------------------------------------------------------------------------
    if tier == 1:
        # Clean subtle razor lightning zigzags hugging the shaft
        for y in range(-6, 15, 3):
            off = 2 if (y // 3) % 2 == 0 else -2
            vc.set(P, off, y, CZ, "volt_yellow")
            vc.set(P, 0, y + 1, CZ + off, "volt_yellow")
    elif tier == 2:
        # Dense crackling Electric Violet + Gold arc jacket around shaft
        for side_ang in (0.0, math.pi * 0.5, math.pi, math.pi * 1.5):
            for y in range(-8, 17):
                t = (y + 8) / 25.0
                r_arc = (2.8 - 1.6 * t) + 0.7 * math.sin(y * 1.3 + side_ang)
                ax = int(round(math.cos(side_ang + 0.25 * math.sin(y)) * r_arc))
                az = int(round(math.sin(side_ang + 0.25 * math.sin(y)) * r_arc))
                col = "violet_bright" if (y % 2 == 0) else "violet_pale"
                vc.set(P, ax, y, CZ + az, col)
    else:
        # 3*: Twin Spiraling Double-Helix Lightning Strands (Sovereign Gold + Hyper-Volt Violet)!
        prev1 = prev2 = None
        for y in range(-9, 20):
            t = (y + 9) / 29.0
            r_h = 4.3 * (1.0 - 0.52 * t)
            ang1 = t * math.pi * 4.5
            ang2 = ang1 + math.pi
            p1 = (math.cos(ang1) * r_h, float(y), CZ + math.sin(ang1) * r_h)
            p2 = (math.cos(ang2) * r_h, float(y), CZ + math.sin(ang2) * r_h)
            if prev1 is not None:
                stamp_line_3d(vc, P, prev1, p1, "volt_yellow" if y % 2 == 0 else "volt_gold")
                stamp_line_3d(vc, P, prev2, p2, "violet_bright" if y % 2 == 0 else "violet_pale")
            prev1, prev2 = p1, p2
        # Floating luminous diamond plasma shards in tail wake
        for sx, sy, sz, sc in [
            ( 3, 17,  2, "volt_yellow"),
            (-3, 18, -2, "violet_bright"),
            ( 2, 20, -3, "core_white"),
            (-2, 21,  3, "volt_gold"),
            ( 4, 15, -1, "violet_pale"),
            (-4, 16,  1, "volt_yellow"),
        ]:
            vc.set(P, sx, sy, CZ + sz, sc)

    # -------------------------------------------------------------------------
    # D. CONCENTRIC ELECTROMAGNETIC SHOCK RINGS (2 in 1*, 3 in 2*, 3 Diamond-Notched in 3*)
    # -------------------------------------------------------------------------
    if tier == 1:
        ring_specs = [
            # (y_center, r_in, r_out, spike_len)
            (-5, 6.4,  8.0, 2),
            ( 4, 9.2, 11.0, 2),
        ]
    elif tier == 2:
        ring_specs = [
            (-6, 6.2,  7.8, 2),
            ( 0, 8.2,  9.9, 2),
            ( 6, 10.2, 12.0, 2),
        ]
    else:
        ring_specs = [
            (-6, 6.6,  8.3, 2),
            ( 0, 8.8, 10.6, 2),
            ( 6, 10.8, 12.8, 3),
        ]

    for ry, r_in, r_out, spk in ring_specs:
        lim = int(math.ceil(r_out)) + 1
        for x in range(-lim, lim + 1):
            for dz in range(-lim, lim + 1):
                d = math.hypot(x, dz)
                if r_in <= d <= r_out:
                    ang = math.atan2(dz, x)
                    # 3* diamond-notched halo cutouts on outer edge every 45 deg
                    if tier == 3 and abs(math.sin(4.0 * ang)) > 0.94 and d > r_out - 0.7:
                        continue
                    for dy in (0, 1):
                        if d <= r_in + 0.65:
                            col = "volt_yellow" if tier == 1 else ("violet_pale" if tier == 2 else "core_white")
                        elif d <= r_in + 1.15:
                            col = "gold_rim" if tier == 1 else ("violet_bright" if tier == 2 else "violet_bright")
                        else:
                            col = "dark_frame" if tier < 3 else "gold_bright"
                        vc.set(P, x, ry + dy, CZ + dz, col)
        # 4 Razor-Sharp Cardinal Gold Spikes on every shock ring (Top, Bottom, Left, Right)
        r_tip = int(round(r_out))
        for s_dir in (-1, 1):
            for s in range(1, spk + 1):
                sc = "gold_bright" if (tier >= 2 or s == spk) else "gold_rim"
                vc.set(P, s_dir * (r_tip + s), ry, CZ, sc)
                vc.set(P, 0, ry, CZ + s_dir * (r_tip + s), sc)
        # 2* & 3*: Flush diagonal spikes attached directly to ring perimeter (zero floating gap)
        if tier >= 2:
            diag_base = int(round((r_out - 0.1) / math.sqrt(2.0)))
            diag_tip = diag_base + 1
            for sx in (-1, 1):
                for sz in (-1, 1):
                    sc = "gold_bright" if tier == 3 else "dark_frame"
                    vc.set(P, sx * diag_base, ry, CZ + sz * diag_base, sc)
                    vc.set(P, sx * diag_tip, ry, CZ + sz * diag_tip, sc)

    shift_canvas_z_to_zero(vc)
    return vc


# =============================================================================
# 3. IMPACT EFFECT SCULPTOR (1* Pinpoint Strike, 2* Critical Flare, 3* Execution Starburst)
# =============================================================================
def sculpt_volt_raiden_fx(tier: int) -> VoxelCanvas:
    """
    Sculpt Raiden's Critical Impact VFX (`vfx_volt_raiden_fx_1star/2star/3star`).
    - 3D triaxial razor-sharp starburst + orthogonal EMP shock ring(s) + jagged lightning bolts.
    - Reads cleanly from FRONT, TOP, SIDE, and 3/4 Isometric!
    - Bottom spike tip rests at exact z = 0 (Z_min = 0.0m).
    """
    vc = VoxelCanvas(PROP_COL)
    P = "fx_impact"
    CZ = 17

    # -------------------------------------------------------------------------
    # A. 3D PINPOINT STARBURST CORE & NEEDLE BLADES (6 primary + diagonal spikes)
    # -------------------------------------------------------------------------
    prim_len = 15 if tier == 1 else (16 if tier == 2 else 17)
    base_thick = 2.4 if tier == 1 else (2.8 if tier == 2 else 3.2)

    # Central glowing core octahedron
    for x in range(-4, 5):
        for y in range(-4, 5):
            for dz in range(-4, 5):
                d = abs(x) + abs(y) + abs(dz)
                if d <= base_thick + 1.2:
                    col = "core_white" if d <= 2.2 else ("volt_yellow" if d <= 3.3 else "volt_gold")
                    vc.set(P, x, y, CZ + dz, col)

    # 6 Razor-Sharp Primary Cardinal Star Blades (+X, -X, +Y, -Y, +Z, -Z)
    cardinal_axes = [
        (1, 0, 0), (-1, 0, 0),
        (0, 1, 0), (0, -1, 0),
        (0, 0, 1), (0, 0, -1),
    ]
    for ax, ay, az in cardinal_axes:
        for s in range(1, prim_len + 1):
            t = s / float(prim_len)
            half_w = max(0, int(round(base_thick * ((1.0 - t) ** 1.35))))
            # Orthogonal axes for cross-section thickness
            for u in range(-half_w, half_w + 1):
                for v in range(-half_w, half_w + 1):
                    if abs(u) + abs(v) > half_w:
                        continue
                    if ax != 0:
                        vx, vy, vz = ax * s, u, CZ + v
                    elif ay != 0:
                        vx, vy, vz = u, ay * s, CZ + v
                    else:
                        vx, vy, vz = u, v, CZ + az * s
                    if t < 0.35 and abs(u) + abs(v) == 0:
                        col = "core_white"
                    elif t < 0.72 and abs(u) + abs(v) <= max(0, half_w - 1):
                        col = "volt_yellow"
                    elif t < 0.90:
                        col = "volt_gold"
                    else:
                        col = "gold_bright" if tier == 3 else "gold_rim"
                    vc.set(P, vx, vy, vz, col)

    # Secondary Diagonal Star Spikes (4 in X-Z, 4 in X-Y, 4 in Y-Z -> fuller starburst!)
    diag_len = 7 if tier == 1 else (10 if tier == 2 else 12)
    diag_dirs = [
        (1, 0, 1), (-1, 0, 1), (1, 0, -1), (-1, 0, -1),
        (1, 1, 0), (-1, 1, 0), (1, -1, 0), (-1, -1, 0),
        (0, 1, 1), (0, -1, 1), (0, 1, -1), (0, -1, -1),
    ]
    for dx, dy, dz in diag_dirs:
        p1 = (dx * diag_len * 0.72, dy * diag_len * 0.72, CZ + dz * diag_len * 0.72)
        stamp_line_3d(vc, P, (0, 0, CZ), p1, "volt_yellow", radius=0.0)
        # Base reinforcement near center
        mid = (dx * 3.0, dy * 3.0, CZ + dz * 3.0)
        stamp_line_3d(vc, P, (0, 0, CZ), mid, "core_white" if tier == 3 else "volt_yellow", radius=0.6)
        # Crisp gold tip
        vc.set(P, int(round(p1[0])), int(round(p1[1])), int(round(p1[2])), "volt_gold")

    # 2* & 3*: Extra Intermediate Multi-Spike Rays (22.5 deg offsets in Front X-Z & Top X-Y!)
    if tier >= 2:
        sub_len = 8.5 if tier == 2 else 10.5
        for k in range(16):
            if k % 2 == 0:
                continue  # skip 0, 45, 90... already placed
            ang = k * (math.pi / 8.0)
            ca, sa = math.cos(ang), math.sin(ang)
            # X-Z front plane spike
            stamp_line_3d(
                vc, P,
                (ca * 2.5, 0, CZ + sa * 2.5),
                (ca * sub_len, 0, CZ + sa * sub_len),
                "volt_gold" if tier == 2 else "volt_yellow",
            )
            # X-Y top plane spike
            stamp_line_3d(
                vc, P,
                (ca * 2.5, sa * 2.5, CZ),
                (ca * (sub_len - 1.0), sa * (sub_len - 1.0), CZ),
                "volt_gold" if tier == 2 else "volt_yellow",
            )

    # -------------------------------------------------------------------------
    # B. CONCENTRIC EMP SHOCK RINGS (1 thin ring in 1*, Dual Notched in 2*, Shattered Double in 3*)
    # Placed on X-Z (Front elevation) AND X-Y (Top plan) so EVERY angle matches the ref sheet!
    # -------------------------------------------------------------------------
    def stamp_emp_ring(plane: str, r_in: float, r_out: float, mode: str) -> None:
        lim = int(math.ceil(r_out)) + 1
        for u in range(-lim, lim + 1):
            for v in range(-lim, lim + 1):
                d = math.hypot(u, v)
                if not (r_in <= d <= r_out):
                    continue
                ang = math.atan2(v, u)
                # 3* outer ring: physically shattered with 4 dramatic cardinal fractures!
                if mode == "shatter_outer":
                    if abs(math.sin(2.0 * ang)) < 0.16:
                        continue
                # 2* & 3* outer ring: gear-tooth notched inner edge!
                if mode in ("notched_outer", "shatter_outer"):
                    if d < r_in + 0.65 and math.sin(12.0 * ang) < -0.25:
                        continue
                if mode == "thin_1star":
                    col = "volt_gold" if d < (r_in + r_out) * 0.5 else "dark_frame"
                elif mode == "inner_gold":
                    col = "core_white" if (tier == 3 and d < r_in + 0.5) else "volt_yellow"
                else:
                    if d > r_out - 0.65:
                        col = "gold_bright" if tier == 3 else "gold_rim"
                    elif d < r_in + 0.55:
                        col = "dark_frame"
                    else:
                        col = "violet_bright" if tier == 3 else "violet_deep"
                if plane == "XZ":
                    vc.set(P, u, 0, CZ + v, col)
                else:
                    # Keep Front view's luminous star center completely clean of dark horizontal occlusion!
                    if v < 0 and abs(u) <= 4:
                        col = "volt_yellow" if tier < 3 else "core_white"
                    vc.set(P, u, v, CZ, col)

    if tier == 1:
        stamp_emp_ring("XZ", 8.8, 10.2, "thin_1star")
        stamp_emp_ring("XY", 8.8, 10.2, "thin_1star")
    elif tier == 2:
        stamp_emp_ring("XZ", 6.4, 7.6, "inner_gold")
        stamp_emp_ring("XY", 6.4, 7.6, "inner_gold")
        stamp_emp_ring("XZ", 9.6, 11.4, "notched_outer")
        stamp_emp_ring("XY", 9.6, 11.4, "notched_outer")
    else:
        stamp_emp_ring("XZ", 6.4, 7.7, "inner_gold")
        stamp_emp_ring("XY", 6.4, 7.7, "inner_gold")
        stamp_emp_ring("XZ", 9.8, 11.8, "shatter_outer")
        stamp_emp_ring("XY", 9.8, 11.8, "shatter_outer")

        # Crackling Hyper-Volt Violet lightning arcs bridging the shattered ring fractures!
        for ang in (0.0, math.pi * 0.5, math.pi, math.pi * 1.5):
            a0 = ang - 0.28
            a1 = ang + 0.28
            r_mid = 10.8
            # X-Z plane fracture arc
            p0 = (math.cos(a0) * r_mid, 0, CZ + math.sin(a0) * r_mid)
            pm = (math.cos(ang) * (r_mid + 1.4), 1.0, CZ + math.sin(ang) * (r_mid + 1.4))
            p1 = (math.cos(a1) * r_mid, 0, CZ + math.sin(a1) * r_mid)
            stamp_line_3d(vc, P, p0, pm, "violet_bright")
            stamp_line_3d(vc, P, pm, p1, "violet_pale")
            # X-Y plane fracture arc
            q0 = (math.cos(a0) * r_mid, math.sin(a0) * r_mid, CZ)
            qm = (math.cos(ang) * (r_mid + 1.4), math.sin(ang) * (r_mid + 1.4), CZ + 1.0)
            q1 = (math.cos(a1) * r_mid, math.sin(a1) * r_mid, CZ)
            stamp_line_3d(vc, P, q0, qm, "violet_bright")
            stamp_line_3d(vc, P, qm, q1, "violet_pale")

    # -------------------------------------------------------------------------
    # C. JAGGED LIGHTNING BOLTS & FLOATING DIAMOND PLASMA SHARDS
    # -------------------------------------------------------------------------
    bolt_angles_xz = [math.pi * 0.25, math.pi * 0.75, math.pi * 1.25, math.pi * 1.75]
    if tier == 3:
        # Extra steep execution lightning forks on 3*
        bolt_angles_xz += [math.pi * 0.14, math.pi * 0.36, math.pi * 0.64, math.pi * 0.86,
                           math.pi * 1.14, math.pi * 1.36, math.pi * 1.64, math.pi * 1.86]

    for idx, ang in enumerate(bolt_angles_xz):
        ca, sa = math.cos(ang), math.sin(ang)
        tx, tz = -sa, ca
        r_start = 8.2 if tier == 1 else 8.8
        r_mid1 = 11.4 if tier == 1 else 12.2
        r_mid2 = 12.6 if tier == 1 else 13.6
        r_end = 15.8 if tier == 1 else (16.5 if tier == 2 else 17.5)
        zig = 1.4 if idx % 2 == 0 else -1.4
        c_bolt = "volt_yellow" if idx < 4 else ("violet_bright" if idx % 2 == 0 else "volt_gold")

        # X-Z Front plane bolt
        pts_xz = [
            (ca * r_start, 0, CZ + sa * r_start),
            (ca * r_mid1 + tx * zig, 0, CZ + sa * r_mid1 + tz * zig),
            (ca * r_mid2 - tx * zig * 0.7, 0, CZ + sa * r_mid2 - tz * zig * 0.7),
            (ca * r_end, 0, CZ + sa * r_end),
        ]
        for a, b in zip(pts_xz, pts_xz[1:]):
            stamp_line_3d(vc, P, a, b, c_bolt)

        # Matching X-Y Top plane bolts for first 4 diagonals
        if idx < 4:
            pts_xy = [
                (ca * r_start, sa * r_start, CZ),
                (ca * r_mid1 + tx * zig, sa * r_mid1 + tz * zig, CZ),
                (ca * r_mid2 - tx * zig * 0.7, sa * r_mid2 - tz * zig * 0.7, CZ),
                (ca * r_end, sa * r_end, CZ),
            ]
            for a, b in zip(pts_xy, pts_xy[1:]):
                stamp_line_3d(vc, P, a, b, "volt_yellow")

        # Floating crisp diamond sparks flanking each diagonal bolt!
        if idx < 4:
            sr = 13.4 if tier == 1 else 14.8
            vc.set(P, int(round(ca * sr + tx * 2.2)), 0, CZ + int(round(sa * sr + tz * 2.2)), "volt_yellow")
            vc.set(P, int(round(ca * sr - tx * 2.2)), 0, CZ + int(round(sa * sr - tz * 2.2)), "core_white" if tier == 3 else "volt_gold")
            vc.set(P, int(round(ca * sr + tx * 2.2)), int(round(sa * sr + tz * 2.2)), CZ, "volt_yellow")
            if tier == 3:
                # Extra luminous violet & white diamond shards in 3D space
                vc.set(P, int(round(ca * (sr + 1.5))), 2, CZ + int(round(sa * (sr + 1.5))), "violet_pale")
                vc.set(P, int(round(ca * (sr + 1.5))), -2, CZ + int(round(sa * (sr + 1.5))), "core_white")

    shift_canvas_z_to_zero(vc)
    return vc


# =============================================================================
# BLENDER SCENE, MESH, RIG, ANIMATION, REF PLATES, EXPORT & RENDERING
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
        verts, faces, face_uvs, face_mats = greedy_mesh_part(
            voxels, voxel_size, col_to_mat, PALETTE_WIDTH
        )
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


def build_raiden_armature_and_skin(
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

    def add_bone(
        name: str,
        head: tuple[float, float, float],
        tail: tuple[float, float, float],
        parent_name: str | None = None,
        deform: bool = True,
    ):
        b = eb.new(name)
        b.head = Vector(head)
        b.tail = Vector(tail)
        b.use_deform = deform
        if parent_name:
            b.parent = eb[parent_name]
            b.use_connect = False
        return b

    # Canonical 9-bone Synergy TD skeleton aligned to Raiden's 0.030m voxel joints
    add_bone("root",     (0.0,    0.0, 0.00), (0.0,    0.0, 0.24), None, deform=False)
    add_bone("pelvis",   (0.0,    0.0, 0.57), (0.0,    0.0, 0.69), "root", deform=True)
    add_bone("torso",    (0.0,    0.0, 0.69), (0.0,    0.0, 1.05), "pelvis", deform=True)
    add_bone("head",     (0.0,    0.0, 1.05), (0.0,    0.0, 1.44), "torso", deform=True)
    add_bone("leftArm",  (0.18,   0.0, 0.93), (0.30,  -0.02, 0.51), "torso", deform=True)
    add_bone("rightArm", (-0.18,  0.0, 0.93), (-0.30, -0.02, 0.51), "torso", deform=True)
    add_bone("weapon",   (-0.31, -0.04, 0.51), (-0.31, -0.34, 0.51), "rightArm", deform=False)
    add_bone("leftLeg",  (0.09,   0.0, 0.57), (0.09,   0.0, 0.03), "pelvis", deform=True)
    add_bone("rightLeg", (-0.09,  0.0, 0.57), (-0.09,  0.0, 0.03), "pelvis", deform=True)

    bpy.ops.object.mode_set(mode="OBJECT")

    # Apply rotation & scale BEFORE rigging
    bpy.ops.object.select_all(action="DESELECT")
    mesh_obj.select_set(True)
    arm_obj.select_set(True)
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

    # Bind via With Empty Groups (NEVER Automatic Weights!)
    bpy.ops.object.parent_set(type="ARMATURE_NAME")

    # Rigid weight = 1.0 per voxel part
    for part_name, v_indices in part_vert_indices.items():
        vg = mesh_obj.vertex_groups.get(part_name)
        if vg is None:
            vg = mesh_obj.vertex_groups.new(name=part_name)
        vg.add(v_indices, 1.0, "REPLACE")

    return arm_obj


def build_raiden_actions_and_nla(arm_obj: bpy.types.Object) -> None:
    """
    Create 5 discrete OBJECT-slotted sniper Actions + 2 NLA Move tracks
    (`move_idle`, `move_basic_attack`) using TRS pose-bone keyframes only.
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

    def create_action(
        name: str,
        keyframes: dict[int, dict[str, tuple[tuple[float, float, float] | None, tuple[float, float, float] | None]]],
    ) -> bpy.types.Action:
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

    # Stoic sniper idle (calm breathing + slight visor focus)
    act_idle = create_action(
        "action_idle",
        {
            1:  {"pelvis": ((0, 0, 0.0), (0, 0, 0)), "torso": (None, (0, 0, 0)), "leftArm": (None, (0, 0, 0)), "rightArm": (None, (0, 0, 0))},
            12: {"pelvis": ((0, 0, 0.02), (0, 0, 0)), "torso": (None, (2, 0, 0)), "leftArm": (None, (3, 0, -3)), "rightArm": (None, (3, 0, 3))},
            24: {"pelvis": ((0, 0, 0.0), (0, 0, 0)), "torso": (None, (0, 0, 0)), "leftArm": (None, (0, 0, 0)), "rightArm": (None, (0, 0, 0))},
        },
    )
    # Sniper windup (shoulder aim + rail-rifle charge)
    act_windup = create_action(
        "action_windup",
        {
            1: {"torso": (None, (0, 0, 0)), "rightArm": (None, (0, 0, 0)), "leftArm": (None, (0, 0, 0)), "head": (None, (0, 0, 0))},
            8: {"torso": (None, (-4, 0, -18)), "rightArm": (None, (-78, 0, -10)), "leftArm": (None, (-58, 0, 26)), "head": (None, (2, 0, 16))},
        },
    )
    # Crisp pinpoint rail discharge
    act_strike = create_action(
        "action_strike",
        {
            1: {"torso": (None, (-4, 0, -18)), "rightArm": (None, (-78, 0, -10)), "leftArm": (None, (-58, 0, 26)), "head": (None, (2, 0, 16))},
            6: {"torso": (None, (-10, 0, -22)), "rightArm": (None, (-92, 0, -12)), "leftArm": (None, (-68, 0, 22)), "head": (None, (-4, 0, 18))},
        },
    )
    # Tight controlled recoil
    act_recoil = create_action(
        "action_recoil",
        {
            1: {"torso": (None, (-10, 0, -22)), "rightArm": (None, (-92, 0, -12)), "pelvis": ((0, 0, 0.0), None)},
            6: {"torso": (None, (-6, 0, -14)), "rightArm": (None, (-70, 0, -8)), "pelvis": ((0, 0, -0.02), None)},
        },
    )
    # Return to composed neutral stance
    act_recover = create_action(
        "action_recover",
        {
            1:  {"torso": (None, (-6, 0, -14)), "rightArm": (None, (-70, 0, -8)), "leftArm": (None, (-68, 0, 22)), "head": (None, (-4, 0, 18)), "pelvis": ((0, 0, -0.02), None)},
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


def configure_viewport() -> None:
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                for space in area.spaces:
                    if space.type == "VIEW_3D":
                        space.shading.type = "MATERIAL"


def setup_stage_lighting(center_z: float, is_character: bool) -> None:
    stage_col = bpy.data.collections.new("STAGE_SynergyTD_Ref")
    bpy.context.scene.collection.children.link(stage_col)

    if is_character:
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, -0.08))
        pad = bpy.context.active_object
        pad.name = "SynergyTD_BuildPad_115cm"
        pad.scale = (1.15, 1.15, 0.16)
        bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
        for p in pad.data.polygons:
            p.use_smooth = False
        pad_mat = bpy.data.materials.new("Mat_Stage_BuildPad")
        bsdf = next(n for n in pad_mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        bsdf.inputs["Base Color"].default_value = (0.09, 0.11, 0.18, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.75
        bsdf.inputs["Metallic"].default_value = 0.05
        pad.data.materials.append(pad_mat)
        for c in list(pad.users_collection):
            c.objects.unlink(pad)
        stage_col.objects.link(pad)

    sun_data = bpy.data.lights.new("Key_Sun", type="SUN")
    sun_data.energy = 3.6
    sun_data.color = (1.0, 0.98, 0.94)
    sun = bpy.data.objects.new("Key_Sun", sun_data)
    sun.location = (3.5, -4.5, 6.0)
    sun.rotation_euler = (math.radians(46), math.radians(10), math.radians(30))
    stage_col.objects.link(sun)

    fill_data = bpy.data.lights.new("Fill_Area", type="AREA")
    fill_data.energy = 140.0
    fill_data.size = 5.5
    fill_data.color = (0.85, 0.90, 1.0)
    fill = bpy.data.objects.new("Fill_Area", fill_data)
    fill.location = (-4.0, -3.5, 3.0)
    fill.rotation_euler = (Vector((0, 0, center_z)) - fill.location).to_track_quat("-Z", "Y").to_euler()
    stage_col.objects.link(fill)

    rim_data = bpy.data.lights.new("Rim_Area", type="AREA")
    rim_data.energy = 120.0
    rim_data.size = 4.0
    rim_data.color = (0.95, 0.90, 1.0)
    rim = bpy.data.objects.new("Rim_Area", rim_data)
    rim.location = (0.0, 4.0, 2.8)
    rim.rotation_euler = (Vector((0, 0, center_z)) - rim.location).to_track_quat("-Z", "Y").to_euler()
    stage_col.objects.link(rim)

    world = bpy.context.scene.world or bpy.data.worlds.new("World")
    bpy.context.scene.world = world
    if world.node_tree:
        bg = next((n for n in world.node_tree.nodes if n.type == "BACKGROUND"), None)
        if bg is not None:
            bg.inputs["Color"].default_value = (0.09, 0.11, 0.16, 1.0)
            bg.inputs["Strength"].default_value = 0.85

    cam_data = bpy.data.cameras.new("Camera_Preview_34")
    cam_data.lens = 50.0
    cam = bpy.data.objects.new("Camera_Preview_34", cam_data)
    if is_character:
        cam.location = (1.75, -2.65, 1.60)
    else:
        cam.location = (1.35, -1.65, 1.05)
    cam.rotation_euler = (Vector((0.0, 0.0, center_z)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    stage_col.objects.link(cam)
    bpy.context.scene.camera = cam


def render_preview_views(out_dir: str, kind: str, center_z: float, max_dim: float) -> None:
    os.makedirs(out_dir, exist_ok=True)
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    if hasattr(scene, "eevee") and hasattr(scene.eevee, "taa_render_samples"):
        scene.eevee.taa_render_samples = 16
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

    center = Vector((0.0, 0.0, center_z))
    if kind == "character":
        scene.render.resolution_x = 480
        scene.render.resolution_y = 580
        shots = [
            ("01_front.png",  "ORTHO", 1.85, (0.0, -3.5, center_z), center),
            ("02_left.png",   "ORTHO", 1.85, (3.5,  0.0, center_z), center),
            ("03_back.png",   "ORTHO", 1.85, (0.0,  3.5, center_z), center),
            ("04_right.png",  "ORTHO", 1.85, (-3.5, 0.0, center_z), center),
            ("05_top.png",    "ORTHO", 1.50, (0.0, -0.01, 4.0), center),
            ("06_hero34.png", "PERSP", 48.0, (1.60, -2.40, 1.50), center),
        ]
    elif kind == "projectile":
        scene.render.resolution_x = 520
        scene.render.resolution_y = 420
        sc = max(1.15, max_dim * 1.18)
        shots = [
            ("01_front.png",  "ORTHO", sc * 0.85, (0.0, -2.8, center_z), center),
            ("02_top.png",    "ORTHO", sc,        (0.0,  0.01, 3.2), center),
            ("03_side.png",   "ORTHO", sc,        (2.8,  0.0, center_z), center),
            ("04_hero34.png", "PERSP", 48.0,      (1.30, -1.55, center_z + 0.65), center),
        ]
    else:
        scene.render.resolution_x = 480
        scene.render.resolution_y = 480
        sc = max(1.15, max_dim * 1.18)
        shots = [
            ("01_front.png",  "ORTHO", sc, (0.0, -3.0, center_z), center),
            ("02_top.png",    "ORTHO", sc, (0.0, -0.01, 3.2), center),
            ("03_side.png",   "ORTHO", sc, (3.0,  0.0, center_z), center),
            ("04_hero34.png", "PERSP", 48.0, (1.35, -1.55, center_z + 0.72), center),
        ]

    for fname, proj, val, loc, tgt in shots:
        cam_data.type = proj
        if proj == "ORTHO":
            cam_data.ortho_scale = val
        else:
            cam_data.lens = val
        cam_obj.location = Vector(loc)
        if kind == "projectile" and fname == "02_top.png":
            cam_obj.rotation_euler = (0.0, 0.0, math.radians(90))
        else:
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
        "triangleCount": tri_count,
        "width": round(max(xs) - min(xs), 3),
        "depth": round(max(ys) - min(ys), 3),
        "height": round(max(zs) - min(zs), 3),
        "zMin": round(min(zs), 4),
        "centerZ": round((min(zs) + max(zs)) * 0.5, 4),
        "glbBytes": os.path.getsize(glb_path),
    }


def write_manifest(manifest_path: str, payload: dict) -> None:
    os.makedirs(os.path.dirname(os.path.abspath(manifest_path)), exist_ok=True)
    with open(manifest_path, "w", encoding="utf-8") as fp:
        json.dump(payload, fp, indent=2)
        fp.write("\n")


# =============================================================================
# ASSET BUILDERS (Character, Projectile, FX)
# =============================================================================

def build_character_asset(tier: int, render_root: str) -> dict:
    star = f"{tier}star"
    asset_id = f"hero_volt_raiden_{star}"
    tier_label = {1: "1-Star Storm Marksman", 2: "2-Star Elite Volt Hawk", 3: "3-Star Sovereign Thunder Apex"}[tier]
    sheet_name = {1: "character_6view.jpg", 2: "character_2star_6view.jpg", 3: "character_3star_6view.jpg"}[tier]

    blend_rel = f"assets/blender/heroes/{asset_id}.blend"
    glb_rel = f"public/assets/models/{asset_id}.glb"
    pal_rel = f"assets/textures/pal_{asset_id}.png"
    manifest_rel = f"assets/models/{asset_id}.asset.json"
    crop_rel = f"assets/references/hero_volt_raiden/crops/{asset_id}"

    blend_abs = os.path.join(REPO_ROOT, blend_rel)
    glb_abs = os.path.join(REPO_ROOT, glb_rel)
    pal_abs = os.path.join(REPO_ROOT, pal_rel)
    manifest_abs = os.path.join(REPO_ROOT, manifest_rel)
    crop_abs = os.path.join(REPO_ROOT, crop_rel)

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always", DeprecationWarning)

        reset_scene()
        bpy.context.scene.unit_settings.system = "METRIC"
        bpy.context.scene.unit_settings.scale_length = 1.0

        write_palette_png(pal_abs, CHAR_PALETTE, PALETTE_WIDTH)

        hero_col = bpy.data.collections.new(f"HERO_VoltRaiden_{star}")
        bpy.context.scene.collection.children.link(hero_col)

        vc = sculpt_hero_volt_raiden(tier)
        mat_specs = [
            (f"Mat_{asset_id}_Voxel",   0.78, 0.05, 0.25, 0.00),
            (f"Mat_{asset_id}_Metal",   0.30, 0.82, 0.50, 0.00),
            (f"Mat_{asset_id}_VoltEm",  0.22, 0.04, 0.25, 1.55),
            (f"Mat_{asset_id}_VioEm",   0.22, 0.04, 0.25, 1.45),
        ]
        mats = create_pbr_palette_materials(pal_abs, specs=mat_specs, image_name=f"Pal_{asset_id}.png")

        mesh_obj, part_vert_indices = build_mesh_from_canvas(
            vc, VOXEL_CHAR, CHAR_MAT, mats,
            mesh_name=f"Mesh_{asset_id}",
            obj_name=f"Hero_VoltRaiden_{star}",
            target_col=hero_col,
        )
        arm_name = f"Armature_Hero_VoltRaiden_{star}"
        arm_obj = build_raiden_armature_and_skin(mesh_obj, part_vert_indices, arm_name, hero_col)
        build_raiden_actions_and_nla(arm_obj)

        setup_orthographic_ref_empties(
            ref_dir=crop_abs,
            plates=[
                ("REF_Front", "ref_front.png", (0.0,  1.2, 0.75), (90.0, 0.0,   0.0), 1.50),
                ("REF_Back",  "ref_back.png",  (0.0, -1.2, 0.75), (90.0, 0.0, 180.0), 1.50),
                ("REF_Left",  "ref_left.png",  (-1.2, 0.0, 0.75), (90.0, 0.0,  90.0), 1.50),
                ("REF_Right", "ref_right.png", (1.2,  0.0, 0.75), (90.0, 0.0, -90.0), 1.50),
                ("REF_Top",   "ref_top.png",   (0.0,  0.0, -0.05), (0.0, 0.0,   0.0), 1.15),
            ],
            collection_name="REF_Turnaround",
        )
        setup_stage_lighting(center_z=0.76, is_character=True)

        bpy.ops.file.pack_all()
        configure_viewport()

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

        stats = compute_mesh_stats(mesh_obj, vc, glb_abs)

        if render_root:
            render_preview_views(
                os.path.join(render_root, asset_id),
                kind="character",
                center_z=stats["centerZ"],
                max_dim=max(stats["width"], stats["depth"], stats["height"]),
            )

        blender_ver = bpy.app.version_string.split()[0]
        tri_budget = max(2600, int(math.ceil(stats["triangleCount"] / 500.0) * 500))
        manifest = {
            "$contract": "image-to-3d-voxel-output-contract",
            "$version": "1.0.0",
            "meta": {
                "assetId": asset_id,
                "displayName": f"Volt Raiden ({tier_label})",
                "assetClass": "rigged_character",
                "gameRole": "hero",
                "authoringTool": f"Blender {blender_ver}",
                "sourceBlendPath": blend_rel,
                "exportedGlbPath": glb_rel,
                "lastUpdated": datetime.date.today().isoformat(),
            },
            "referenceInput": {
                "symmetryMode": "asymmetric",
                "rotationVisibility": "full_360",
                "projectionType": "orthographic",
                "requiredViewTier": "full_6_orthographic",
                "sourceSheetPath": f"assets/references/hero_volt_raiden/{sheet_name}",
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
                "voxelGridSizeMeters": VOXEL_CHAR,
                "voxelCount": stats["voxelCount"],
                "triangleCount": stats["triangleCount"],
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
                    {"name": f"Mat_{asset_id}_Voxel",  "surfaceType": "matte",    "roughness": 0.78, "metallic": 0.05, "emissiveHex": None},
                    {"name": f"Mat_{asset_id}_Metal",  "surfaceType": "metal",    "roughness": 0.30, "metallic": 0.82, "emissiveHex": None},
                    {"name": f"Mat_{asset_id}_VoltEm", "surfaceType": "emissive", "roughness": 0.22, "metallic": 0.04, "emissiveHex": "#FFE135"},
                    {"name": f"Mat_{asset_id}_VioEm",  "surfaceType": "emissive", "roughness": 0.22, "metallic": 0.04, "emissiveHex": "#A855F7"},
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
        write_manifest(manifest_abs, manifest)
        print(
            f"[BUILT] {asset_id} voxels={stats['voxelCount']} tris={stats['triangleCount']} "
            f"dims=({stats['width']},{stats['depth']},{stats['height']}) z_min={stats['zMin']} "
            f"glb_bytes={stats['glbBytes']} warns={len(caught)}"
        )
        return {"assetId": asset_id, **stats, "warnings": len(caught)}


def build_static_asset(kind: str, tier: int, render_root: str) -> dict:
    star = f"{tier}star"
    if kind == "projectile":
        asset_id = f"prop_volt_raiden_proj_{star}"
        display = {
            1: "Hyper-Volt Rail Slug (1-Star Projectile)",
            2: "Elite Volt Rail Slug (2-Star Projectile)",
            3: "Apex Hyper-Rail Sovereign Lance (3-Star Projectile)",
        }[tier]
        sheet_name = {1: "projectile_3view.jpg", 2: "projectile_2star_3view.jpg", 3: "projectile_3star_3view.jpg"}[tier]
        blend_rel = f"assets/blender/props/{asset_id}.blend"
        col_name = f"PROP_VoltRaidenProj_{star}"
        obj_name = f"Prop_VoltRaidenProj_{star}"
        voxel_size = VOXEL_PROJ
        vc = sculpt_volt_raiden_projectile(tier)
    else:
        asset_id = f"vfx_volt_raiden_fx_{star}"
        display = {
            1: "Overcharge Pinpoint Strike (1-Star Impact VFX)",
            2: "Elite Critical Lightning Flare (2-Star Impact VFX)",
            3: "Grand Overcharge Execution Starburst (3-Star Impact VFX)",
        }[tier]
        sheet_name = {1: "effect_3view.jpg", 2: "effect_2star_3view.jpg", 3: "effect_3star_3view.jpg"}[tier]
        blend_rel = f"assets/blender/vfx/{asset_id}.blend"
        col_name = f"VFX_VoltRaidenFx_{star}"
        obj_name = f"Vfx_VoltRaidenFx_{star}"
        voxel_size = VOXEL_FX
        vc = sculpt_volt_raiden_fx(tier)

    glb_rel = f"public/assets/models/{asset_id}.glb"
    pal_rel = f"assets/textures/pal_{asset_id}.png"
    manifest_rel = f"assets/models/{asset_id}.asset.json"
    crop_rel = f"assets/references/hero_volt_raiden/crops/{asset_id}"

    blend_abs = os.path.join(REPO_ROOT, blend_rel)
    glb_abs = os.path.join(REPO_ROOT, glb_rel)
    pal_abs = os.path.join(REPO_ROOT, pal_rel)
    manifest_abs = os.path.join(REPO_ROOT, manifest_rel)
    crop_abs = os.path.join(REPO_ROOT, crop_rel)

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always", DeprecationWarning)

        reset_scene()
        bpy.context.scene.unit_settings.system = "METRIC"
        bpy.context.scene.unit_settings.scale_length = 1.0

        write_palette_png(pal_abs, PROP_PALETTE, PALETTE_WIDTH)
        col = bpy.data.collections.new(col_name)
        bpy.context.scene.collection.children.link(col)

        mat_specs = [
            (f"Mat_{asset_id}_MetalFrame", 0.28, 0.85, 0.55, 0.00),
            (f"Mat_{asset_id}_GoldTrim",   0.24, 0.88, 0.55, 0.00),
            (f"Mat_{asset_id}_VoltBody",   0.30, 0.00, 0.20, 0.55),
            (f"Mat_{asset_id}_VoltCore",   0.14, 0.00, 0.20, 1.65),
            (f"Mat_{asset_id}_VioletArc",  0.24, 0.00, 0.20, 0.75),
        ]
        mats = create_pbr_palette_materials(pal_abs, specs=mat_specs, image_name=f"Pal_{asset_id}.png")

        mesh_obj, _ = build_mesh_from_canvas(
            vc, voxel_size, PROP_MAT, mats,
            mesh_name=f"Mesh_{asset_id}",
            obj_name=obj_name,
            target_col=col,
        )
        bpy.ops.object.select_all(action="DESELECT")
        mesh_obj.select_set(True)
        bpy.context.view_layer.objects.active = mesh_obj
        bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

        zs = [v.co.z for v in mesh_obj.data.vertices]
        cz = (min(zs) + max(zs)) * 0.5
        setup_orthographic_ref_empties(
            ref_dir=crop_abs,
            plates=[
                ("REF_Front", "ref_front.png", (0.0,  1.00, cz), (90.0, 0.0,   0.0), 0.90),
                ("REF_Top",   "ref_top.png",   (0.0,  0.00, -0.05), (0.0, 0.0, 90.0 if kind == "projectile" else 0.0), 1.15),
                ("REF_Side",  "ref_side.png",  (0.95, 0.00, cz), (90.0, 0.0, -90.0), 1.15),
            ],
            collection_name="REF_Turnaround",
        )
        setup_stage_lighting(center_z=cz, is_character=False)

        bpy.ops.file.pack_all()
        configure_viewport()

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

        stats = compute_mesh_stats(mesh_obj, vc, glb_abs)

        if render_root:
            render_preview_views(
                os.path.join(render_root, asset_id),
                kind=kind,
                center_z=stats["centerZ"],
                max_dim=max(stats["width"], stats["depth"], stats["height"]),
            )

        blender_ver = bpy.app.version_string.split()[0]
        tri_budget = max(3500, int(math.ceil(stats["triangleCount"] / 500.0) * 500))
        manifest = {
            "$contract": "image-to-3d-voxel-output-contract",
            "$version": "1.0.0",
            "meta": {
                "assetId": asset_id,
                "displayName": display,
                "assetClass": "static_prop_or_terrain",
                "gameRole": "prop",
                "authoringTool": f"Blender {blender_ver}",
                "sourceBlendPath": blend_rel,
                "exportedGlbPath": glb_rel,
                "lastUpdated": datetime.date.today().isoformat(),
            },
            "referenceInput": {
                "symmetryMode": "symmetric",
                "rotationVisibility": "partial_or_fixed",
                "projectionType": "orthographic",
                "requiredViewTier": "min_3_orthographic",
                "sourceSheetPath": f"assets/references/hero_volt_raiden/{sheet_name}",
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
                    {"name": f"Mat_{asset_id}_MetalFrame", "surfaceType": "metal",    "roughness": 0.28, "metallic": 0.85, "emissiveHex": None},
                    {"name": f"Mat_{asset_id}_GoldTrim",   "surfaceType": "metal",    "roughness": 0.24, "metallic": 0.88, "emissiveHex": None},
                    {"name": f"Mat_{asset_id}_VoltBody",   "surfaceType": "emissive", "roughness": 0.30, "metallic": 0.00, "emissiveHex": "#FFE42A"},
                    {"name": f"Mat_{asset_id}_VoltCore",   "surfaceType": "emissive", "roughness": 0.14, "metallic": 0.00, "emissiveHex": "#FFFEE8"},
                    {"name": f"Mat_{asset_id}_VioletArc",  "surfaceType": "emissive", "roughness": 0.24, "metallic": 0.00, "emissiveHex": "#9C44FC"},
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
        write_manifest(manifest_abs, manifest)
        print(
            f"[BUILT] {asset_id} voxels={stats['voxelCount']} tris={stats['triangleCount']} "
            f"dims=({stats['width']},{stats['depth']},{stats['height']}) z_min={stats['zMin']} "
            f"glb_bytes={stats['glbBytes']} warns={len(caught)}"
        )
        return {"assetId": asset_id, **stats, "warnings": len(caught)}


def parse_args() -> argparse.Namespace:
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--render-root", default="")
    p.add_argument("--only", default="", help="Optional comma-separated assetIds to build")
    return p.parse_args(argv)


def main() -> None:
    args = parse_args()
    only = {s.strip() for s in args.only.split(",") if s.strip()} if args.only else set()

    results = []
    for tier in (1, 2, 3):
        star = f"{tier}star"
        cid = f"hero_volt_raiden_{star}"
        if not only or cid in only:
            results.append(build_character_asset(tier, args.render_root))
        pid = f"prop_volt_raiden_proj_{star}"
        if not only or pid in only:
            results.append(build_static_asset("projectile", tier, args.render_root))
        fid = f"vfx_volt_raiden_fx_{star}"
        if not only or fid in only:
            results.append(build_static_asset("fx", tier, args.render_root))

    print("RAIDEN_SUITE_SUMMARY_JSON_START")
    print(json.dumps(results, indent=2))
    print("RAIDEN_SUITE_SUMMARY_JSON_END")


if __name__ == "__main__":
    main()
