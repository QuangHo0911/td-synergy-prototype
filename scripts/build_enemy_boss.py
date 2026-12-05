#!/usr/bin/env python3
"""
Procedural Voxel Sculpt, Rig, NLA Moves, REF_Turnaround, Eevee 6-View Render & GLB Exporter
Asset: enemy_boss — Boss Khổng Lồ (Crimson Dreadlord Titan)
Skill: image-to-3d-voxel-blender (Blender 5.3+)
"""

from __future__ import annotations

import argparse
import math
import os
import sys
import warnings

SKILL_SCRIPTS = "/Users/apple/.gemini/config/skills/image-to-3d-voxel-blender/scripts"
if SKILL_SCRIPTS not in sys.path:
    sys.path.insert(0, SKILL_SCRIPTS)

import bpy
import bmesh
from mathutils import Vector

from voxel_builder_lib import (
    VoxelCanvas,
    write_palette_png,
    greedy_mesh_part,
    create_pbr_palette_materials,
    setup_orthographic_ref_empties,
)

VOXEL = 0.042  # 58 voxels tall -> ~2.436m (towering 1.7x-2x Boss Titan scale!)
PALETTE_WIDTH = 32

# Palette entries: (name, (R, G, B, A), material_slot_index)
# Material slots: 0 = Matte (Bone/Cloth/Leather/Recess), 1 = Metal (Obsidian/Crimson Iron/Gold), 2 = Emissive (Magma/Ember)
PALETTE: list[tuple[str, tuple[int, int, int, int], int]] = [
    ("recess_dark",    (0x1A, 0x10, 0x14, 255), 0),  # #1A1014 Deep Armor Crevice / Eye Hollow
    ("obsidian_iron",  (0x2B, 0x1C, 0x22, 255), 1),  # #2B1C22 Volcanic Obsidian Iron
    ("smolder_plate",  (0x47, 0x2A, 0x32, 255), 1),  # #472A32 Smoldered Iron Plate
    ("obsidian_edge",  (0x64, 0x3E, 0x48, 255), 1),  # #643E48 Obsidian Bevel Highlight
    ("crimson_plate",  (0x8C, 0x1D, 0x24, 255), 1),  # #8C1D24 Dreadlord Crimson Plate
    ("crimson_bright", (0xB5, 0x26, 0x2E, 255), 1),  # #B5262E Crimson Armor Bevel
    ("crimson_cloth",  (0x8C, 0x1D, 0x24, 255), 0),  # #8C1D24 Matte Crimson War-Banner Tabard
    ("crimson_shade",  (0x61, 0x12, 0x18, 255), 0),  # #611218 Tabard Fold Shadow / Grip Wrap
    ("bone_shadow",    (0xC4, 0xB4, 0x9B, 255), 0),  # #C4B49B Recessed Bone
    ("bone_trophy",    (0xE5, 0xD9, 0xC3, 255), 0),  # #E5D9C3 Titan Trophy Bone
    ("bone_bright",    (0xF6, 0xF0, 0xE2, 255), 0),  # #F6F0E2 Bone Crest / Spike Tip
    ("gold_dark",      (0xA6, 0x82, 0x22, 255), 1),  # #A68222 Aged Gilded Gold Trim
    ("gold_war",       (0xD4, 0xAF, 0x37, 255), 1),  # #D4AF37 Gilded War Gold
    ("gold_solar",     (0xFE, 0xF0, 0x8A, 255), 1),  # #FEF08A Sovereign Solar Gold
    ("magma_scarlet",  (0xDC, 0x18, 0x18, 255), 2),  # #DC2626 Magma Scarlet Rune (Emissive)
    ("ember_core",     (0xF9, 0x62, 0x08, 255), 2),  # #F97316 Molten Ember Core (Emissive)
    ("ember_hot",      (0xFD, 0xC8, 0x20, 255), 2),  # #FDC820 White-Hot Ember Core (Emissive)
]

COLOR_INDEX = {name: i for i, (name, _, _) in enumerate(PALETTE)}
COL_TO_MAT = {i: mat_idx for i, (_, _, mat_idx) in enumerate(PALETTE)}


def add_spike(
    vc: VoxelCanvas,
    part: str,
    origin: tuple[float, float, float],
    direction: tuple[float, float, float],
    length: int,
    base_radius: float,
    col_base: str,
    col_mid: str,
    col_tip: str,
) -> None:
    ox, oy, oz = origin
    d = Vector(direction).normalized()
    steps = max(length * 3, 6)
    for s in range(steps + 1):
        t = (s / steps) * length
        frac = s / steps
        rad = base_radius * (1.0 - frac * 0.88)
        cx = ox + d.x * t
        cy = oy + d.y * t
        cz = oz + d.z * t
        col = col_base if frac < 0.35 else (col_mid if frac < 0.78 else col_tip)
        r_int = int(math.ceil(rad))
        for dx in range(-r_int, r_int + 1):
            for dy in range(-r_int, r_int + 1):
                for dz in range(-r_int, r_int + 1):
                    if dx * dx + dy * dy + dz * dz <= rad * rad + 0.15:
                        vc.set(part, round(cx + dx), round(cy + dy), round(cz + dz), col)


def sculpt_enemy_boss() -> VoxelCanvas:
    """
    Sculpt Crimson Dreadlord Titan matching enemy_boss/character_6view.jpg & weapon_3view.jpg.
    -Y Front, +Y Back, +X Character Left, -X Character Right, Z=0 Grounded.
    Total height: z = 0..57 -> 58 * 0.042 = 2.436m (towering Boss Titan).
    """
    vc = VoxelCanvas(COLOR_INDEX)

    # =========================================================================
    # 1. LEGS: Colossal Spiked Volcanic-Obsidian Greaves & Dread-Boots
    #    leftLeg (+X: x=2..8), rightLeg (-X: x=-8..-2), clean air gap x=-1..1
    # =========================================================================
    for side, part in ((1, "leftLeg"), (-1, "rightLeg")):
        def sx(lx: int) -> int:
            return side * lx

        def fill_leg(lx0: int, lx1: int, y0: int, y1: int, z0: int, z1: int, col: str) -> None:
            xa, xb = sorted((sx(lx0), sx(lx1)))
            vc.fill(part, xa, xb, y0, y1, z0, z1, col)

        # Massive flat-soled volcanic-obsidian spiked dread-boots (z = 0..5)
        fill_leg(2, 8, -5, 3, 0, 1, "recess_dark")      # grounded heavy iron sole
        fill_leg(2, 8, -5, 3, 1, 3, "obsidian_iron")    # colossal boot hull
        fill_leg(3, 7, -6, -5, 0, 2, "obsidian_iron")   # wide armored toe block
        fill_leg(3, 7, -5, -5, 3, 3, "smolder_plate")   # beveled upper foot plate
        fill_leg(2, 8, 3, 4, 1, 3, "obsidian_iron")     # rear armored heel
        # Front toe spikes (2 bold spikes per boot)
        vc.set(part, sx(3), -6, 2, "smolder_plate")
        vc.set(part, sx(3), -7, 2, "obsidian_edge")
        vc.set(part, sx(7), -6, 2, "smolder_plate")
        vc.set(part, sx(7), -7, 2, "obsidian_edge")
        # Outer boot ankle spike
        vc.set(part, sx(9), -1, 2, "smolder_plate")
        vc.set(part, sx(9), -1, 3, "obsidian_edge")

        # Heavy beveled obsidian-iron shin greaves (z = 5..12)
        fill_leg(2, 7, -3, 3, 4, 12, "obsidian_iron")
        fill_leg(3, 7, -4, 2, 5, 11, "smolder_plate")
        fill_leg(4, 6, -4, -4, 6, 11, "obsidian_edge")  # front shin bevel ridge
        fill_leg(8, 8, -2, 1, 5, 11, "smolder_plate")   # flared outer greave plate
        # Outward shin spikes
        vc.set(part, sx(9), 0, 7, "obsidian_edge")
        vc.set(part, sx(9), 0, 10, "obsidian_edge")

        # Massive angular spiked knee guards (z = 11..16)
        fill_leg(2, 8, -5, 1, 12, 15, "smolder_plate")
        fill_leg(3, 7, -5, -5, 12, 15, "obsidian_edge")
        fill_leg(4, 6, -6, -5, 13, 16, "obsidian_edge")  # protruding diamond knee crest
        # Iconic upward-outward bone knee spikes (matching Front/Back/Side!)
        add_spike(vc, part, (sx(7), -3, 14), (side * 0.65, -0.55, 0.55), 3, 0.95, "bone_shadow", "bone_trophy", "bone_bright")
        vc.set(part, sx(3), -5, 14, "bone_trophy")
        vc.set(part, sx(3), -6, 15, "bone_bright")

        # Heavy obsidian-wrapped armored thighs (z = 15..19)
        fill_leg(2, 7, -3, 3, 15, 19, "obsidian_iron")
        fill_leg(3, 7, -3, -3, 16, 18, "smolder_plate")

    # =========================================================================
    # 2. PELVIS: Heavy Gilded War-Belt, Horned Skull Buckle, Crimson Tassets & Tabard
    # =========================================================================
    vc.fill("pelvis", -7, 7, -4, 4, 20, 25, "obsidian_iron")

    # Heavy Gilded War-Belt (z = 21..25)
    vc.fill("pelvis", -8, 8, -5, 5, 22, 25, "gold_war")
    vc.fill("pelvis", -8, 8, -5, 5, 22, 22, "gold_dark")    # bottom belt bevel
    vc.fill("pelvis", -8, 8, -5, 5, 25, 25, "gold_solar")   # gleaming top rim
    # Rear gilded belt studs
    for bx in (-5, -2, 2, 5):
        vc.set("pelvis", bx, 5, 23, "gold_solar")
    for by in (-3, 0, 3):
        vc.set("pelvis", -8, by, 23, "gold_solar")
        vc.set("pelvis", 8, by, 23, "gold_solar")

    # Front Horned Ivory-and-Gold Skull Belt Buckle (y = -6..-7, z = 20..26)
    vc.fill("pelvis", -2, 2, -6, -6, 21, 25, "bone_trophy")
    vc.fill("pelvis", -1, 1, -6, -6, 25, 25, "bone_bright")
    vc.fill("pelvis", -2, 2, -6, -6, 20, 21, "bone_shadow")
    vc.set("pelvis", -1, -6, 23, "recess_dark")   # buckle eye L
    vc.set("pelvis", 1, -6, 23, "recess_dark")    # buckle eye R
    vc.set("pelvis", 0, -6, 22, "recess_dark")    # buckle nose
    vc.set("pelvis", 0, -7, 24, "bone_bright")    # brow ridge
    # Mini curved bone horns on belt buckle
    for side in (-1, 1):
        vc.set("pelvis", side * 3, -6, 24, "bone_trophy")
        vc.set("pelvis", side * 3, -6, 25, "bone_bright")
        vc.set("pelvis", side * 4, -6, 26, "bone_bright")

    # Flared Crimson & Bone-Trimmed Hip Tassets (|x| = 7..10, z = 14..21)
    for side in (-1, 1):
        xa, xb = sorted((side * 8, side * 9))
        vc.fill("pelvis", xa, xb, -4, 4, 16, 21, "crimson_plate")
        vc.fill("pelvis", side * 9, side * 9, -4, 4, 15, 16, "bone_trophy")   # lower bone trim
        vc.fill("pelvis", side * 9, side * 9, -4, -4, 16, 21, "bone_trophy")  # front edge bone trim
        vc.fill("pelvis", side * 9, side * 9, 4, 4, 16, 21, "bone_trophy")    # back edge bone trim
        vc.fill("pelvis", side * 10, side * 10, -2, 2, 14, 16, "crimson_bright")
        # Front/back flanking tasset wings (x = ±5..±7 at y = ±5)
        fxa, fxb = sorted((side * 5, side * 7))
        vc.fill("pelvis", fxa, fxb, -5, -5, 16, 21, "crimson_plate")
        vc.fill("pelvis", fxa, fxb, -5, -5, 15, 15, "bone_trophy")
        vc.fill("pelvis", fxa, fxb, 5, 5, 16, 21, "crimson_plate")
        vc.fill("pelvis", fxa, fxb, 5, 5, 15, 15, "bone_trophy")

    # Long Tattered Crimson War-Banner Tabard with Pale Gold Trim (front y=-5, back y=+5)
    # Front tabard (x = -3..3, z = 8..21; asymmetric longer torn tail on +X LEFT!)
    vc.fill("pelvis", -3, 3, -5, -5, 12, 21, "crimson_cloth")
    vc.fill("pelvis", -3, -3, -5, -5, 13, 20, "gold_war")      # right border trim
    vc.fill("pelvis", 3, 3, -5, -5, 12, 20, "gold_war")        # left border trim
    vc.fill("pelvis", -2, -2, -5, -5, 13, 20, "crimson_shade")
    # Pale solar-gold geometric chevron sigil near lower front banner
    vc.set("pelvis", 0, -5, 13, "gold_solar")
    vc.set("pelvis", -1, -5, 14, "gold_solar")
    vc.set("pelvis", 1, -5, 14, "gold_solar")
    vc.set("pelvis", -2, -5, 15, "gold_war")
    vc.set("pelvis", 2, -5, 15, "gold_war")
    # Asymmetric tattered lower edge (longer on character's LEFT +X)
    vc.fill("pelvis", 1, 3, -5, -5, 9, 11, "crimson_cloth")
    vc.set("pelvis", 2, -5, 8, "crimson_shade")
    vc.set("pelvis", 0, -5, 10, "crimson_cloth")
    vc.set("pelvis", -2, -5, 11, "crimson_shade")
    vc.clear("pelvis", -1, -1, -5, -5, 11, 12)

    # Back tattered crimson war-banner (y = +5, longer torn tail on +X LEFT)
    vc.fill("pelvis", -3, 3, 5, 5, 13, 21, "crimson_cloth")
    vc.fill("pelvis", -3, -3, 5, 5, 14, 20, "gold_dark")
    vc.fill("pelvis", 3, 3, 5, 5, 13, 20, "gold_dark")
    vc.fill("pelvis", 1, 3, 5, 5, 10, 12, "crimson_cloth")
    vc.set("pelvis", 2, 5, 9, "crimson_shade")
    vc.set("pelvis", -2, 5, 12, "crimson_shade")
    vc.clear("pelvis", 0, 0, 5, 5, 12, 13)

    # =========================================================================
    # 3. TORSO: Hulking Obsidian Core, Horned Ivory-Bone Skull Chestplate,
    #    Glowing Magma Rune Fissures, Magma Spine Core & Twin Dorsal Spikes!
    # =========================================================================
    # Lower torso waist (z = 26..29)
    vc.fill("torso", -7, 7, -5, 5, 26, 29, "obsidian_iron")
    # Colossal upper Titan chest (z = 30..39)
    vc.fill("torso", -9, 9, -5, 5, 30, 39, "obsidian_iron")
    # Smoldered iron side ribs & upper trapezius collar
    vc.fill("torso", -9, -8, -4, 4, 30, 38, "smolder_plate")
    vc.fill("torso", 8, 9, -4, 4, 30, 38, "smolder_plate")
    vc.fill("torso", -7, 7, -4, 4, 39, 40, "smolder_plate")
    vc.fill("torso", -3, 3, -3, 3, 40, 41, "recess_dark")      # thick neck base

    # --- Glowing Emissive Magma-Scarlet Torso Rune Fissures (Front y = -5) ---
    # Radiating volcanic rune cracks across sternum & lower ribs
    for rx in (-6, -5, -4, -3, 3, 4, 5, 6):
        vc.set("torso", rx, -5, 31, "magma_scarlet")
    for rx in (-4, -3, 3, 4):
        vc.set("torso", rx, -5, 34, "magma_scarlet")
        vc.set("torso", rx, -5, 29, "magma_scarlet")
    # Hot molten core fissure V-rune beneath chest skull (z = 26..30)
    vc.fill("torso", -1, 1, -5, -5, 27, 29, "magma_scarlet")
    vc.set("torso", 0, -5, 28, "ember_core")
    vc.set("torso", -2, -5, 28, "magma_scarlet")
    vc.set("torso", 2, -5, 28, "magma_scarlet")
    vc.set("torso", -3, -5, 27, "ember_core")
    vc.set("torso", 3, -5, 27, "ember_core")
    vc.set("torso", -5, -5, 33, "ember_core")
    vc.set("torso", 5, -5, 33, "ember_core")

    # --- Horned Ivory-Bone Skull Chestplate (y = -6..-7, z = 30..39) ---
    # Crimson backing plate framing chest skull
    vc.fill("torso", -5, 5, -5, -5, 32, 38, "crimson_plate")
    # Re-stamp magma glow flares peeking out sides of chest skull
    for side in (-1, 1):
        vc.set("torso", side * 4, -5, 35, "magma_scarlet")
        vc.set("torso", side * 5, -5, 34, "ember_core")
        vc.set("torso", side * 4, -5, 32, "magma_scarlet")
    # Sculpted ivory skull centerpiece (y = -6)
    vc.fill("torso", -3, 3, -6, -6, 33, 38, "bone_trophy")
    vc.fill("torso", -2, 2, -6, -6, 37, 38, "bone_bright")     # skull brow highlight
    vc.fill("torso", -2, 2, -7, -7, 35, 37, "bone_trophy")     # raised 3D skull relief
    vc.fill("torso", -2, 2, -6, -6, 30, 32, "bone_trophy")     # jaw & fangs
    vc.set("torso", -2, -6, 30, "bone_bright")                 # left fang
    vc.set("torso", 2, -6, 30, "bone_bright")                  # right fang
    vc.set("torso", 0, -6, 30, "recess_dark")                  # jaw gap
    # Glowing magma eyes inside the chest skull!
    vc.set("torso", -2, -7, 35, "magma_scarlet")
    vc.set("torso", 2, -7, 35, "magma_scarlet")
    vc.set("torso", -1, -7, 35, "ember_core")
    vc.set("torso", 1, -7, 35, "ember_core")
    vc.set("torso", 0, -7, 33, "recess_dark")                  # chest skull nose cavity
    # Twin bone horns flaring outward from chest skull toward shoulders
    for side in (-1, 1):
        vc.set("torso", side * 4, -6, 37, "bone_trophy")
        vc.set("torso", side * 5, -6, 38, "bone_trophy")
        vc.set("torso", side * 6, -6, 39, "bone_bright")

    # --- Back Glowing Magma-Slit Spine Core (y = +5..+6, z = 28..41) ---
    # Armored obsidian spine housing
    vc.fill("torso", -3, 3, 5, 6, 29, 40, "obsidian_iron")
    vc.fill("torso", -2, 2, 6, 6, 30, 39, "smolder_plate")
    # Blazing vertical magma core vent slit
    vc.fill("torso", -1, 1, 6, 6, 30, 40, "magma_scarlet")
    vc.fill("torso", 0, 0, 6, 6, 31, 39, "ember_core")
    vc.set("torso", 0, 6, 36, "ember_hot")
    vc.set("torso", 0, 6, 35, "ember_hot")
    # Horizontal cross-slit at upper spine (matches Back turnaround!)
    vc.fill("torso", -2, 2, 6, 6, 36, 36, "magma_scarlet")
    vc.fill("torso", -1, 1, 6, 6, 36, 36, "ember_core")

    # --- Twin Towering Volcanic Dorsal Exhaust/Trophy Spikes (rising visibly behind shoulders to z = 52!) ---
    for side in (-1, 1):
        # Sweeping upward-backward-outward jagged obsidian trophy spikes
        add_spike(
            vc,
            "torso",
            (side * 5.0, 5.5, 36.0),
            (side * 0.28, 0.22, 0.93),
            15,
            2.15,
            "obsidian_iron",
            "smolder_plate",
            "obsidian_edge",
        )
        # Glowing crimson exhaust vent slats on lower back of dorsal spikes
        vc.set("torso", side * 5, 7, 38, "magma_scarlet")
        vc.set("torso", side * 6, 7, 40, "ember_core")
        vc.set("torso", side * 6, 7, 42, "magma_scarlet")

    # =========================================================================
    # 4. HEAD: Faceted Obsidian Dread-Skull Helm, Blazing Molten Eyes,
    #    Ivory Jaw Fangs, Huge Gold-Banded Demon Horns (chipped left horn +X!)
    # =========================================================================
    # Exposed ivory jaw fangs & obsidian jawbone (z = 41..43)
    vc.fill("head", -3, 3, -4, 3, 41, 43, "obsidian_iron")
    vc.fill("head", -2, 2, -5, -4, 41, 42, "bone_trophy")     # exposed ivory jaw teeth
    vc.set("head", -2, -5, 42, "bone_bright")                 # prominent right fang
    vc.set("head", 2, -5, 42, "bone_bright")                  # prominent left fang
    vc.set("head", -1, -5, 41, "recess_dark")                 # tooth notch
    vc.set("head", 1, -5, 41, "recess_dark")

    # Faceted volcanic-obsidian dread-skull cranium (z = 43..49)
    vc.fill("head", -4, 4, -4, 4, 43, 48, "obsidian_iron")
    vc.fill("head", -3, 3, -3, 3, 49, 49, "smolder_plate")    # crown dome
    vc.fill("head", -4, 4, -5, -5, 46, 47, "smolder_plate")   # menacing angular brow plate
    vc.fill("head", -2, 2, -5, -5, 48, 48, "obsidian_edge")   # crown ridge facet
    vc.fill("head", -4, -4, -3, 3, 44, 47, "smolder_plate")
    vc.fill("head", 4, 4, -3, 3, 44, 47, "smolder_plate")
    # Recessed nasal hollow
    vc.set("head", 0, -5, 44, "recess_dark")
    vc.set("head", 0, -5, 43, "recess_dark")

    # Blazing Emissive Molten Eyes (y = -5, z = 44..45)
    vc.fill("head", -3, -1, -5, -5, 44, 45, "magma_scarlet")
    vc.fill("head", 1, 3, -5, -5, 44, 45, "magma_scarlet")
    vc.set("head", -2, -5, 45, "ember_core")                  # right molten pupil
    vc.set("head", 2, -5, 45, "ember_core")                   # left molten pupil

    # Huge Twin Swept-Up Obsidian Demon Horns with Bright Gilded War-Gold Bands (up to z=57 -> 2.436m!)
    # Smooth dense interpolation guarantees ZERO gaps; shallow outer battle-chip on LEFT horn (+X)!
    boss_horn_ctrl = [
        (4.0,  0.0, 46.0, 1.55, "obsidian_iron"),
        (5.6,  0.0, 46.2, 1.50, "gold_war"),       # lower gilded gold band 1
        (6.6, -0.3, 46.6, 1.45, "gold_solar"),
        (8.2, -0.7, 47.6, 1.38, "obsidian_iron"),
        (9.8, -1.0, 49.4, 1.28, "obsidian_iron"),
        (10.2, -1.0, 51.2, 1.22, "gold_war"),      # upper gilded gold band 2
        (9.8, -1.0, 52.4, 1.15, "gold_solar"),
        (9.0, -1.0, 54.0, 1.02, "obsidian_iron"),
        (8.0, -1.0, 55.6, 0.85, "smolder_plate"),
        (7.2, -1.0, 57.0, 0.68, "obsidian_edge"),
    ]
    for side in (-1, 1):
        for i in range(len(boss_horn_ctrl) - 1):
            x0, y0, z0, r0, c0 = boss_horn_ctrl[i]
            x1, y1, z1, r1, c1 = boss_horn_ctrl[i + 1]
            for s in range(7):
                u = s / 6.0
                hx = x0 + (x1 - x0) * u
                hy = y0 + (y1 - y0) * u
                hz = z0 + (z1 - z0) * u
                rad = r0 + (r1 - r0) * u
                col = c0 if u < 0.5 else c1
                r_int = int(math.ceil(rad))
                for dx in range(-r_int, r_int + 1):
                    for dy in range(-r_int, r_int + 1):
                        for dz in range(-r_int, r_int + 1):
                            if dx * dx + dy * dy + dz * dz <= rad * rad + 0.08:
                                vx = round(side * (hx + dx))
                                vy = round(hy + dy)
                                vz = round(hz + dz)
                                # Crisp shallow battle-scarred chip notch on OUTER curve of LEFT horn (+X)
                                # Keeps inner horn core 100% solid and connected!
                                if side == 1 and vx >= 10 and vz == 53:
                                    continue
                                vc.set("head", vx, vy, vz, col)

    # =========================================================================
    # 5. ARMS: Colossal Tiered Spiked Bone-and-Crimson Pauldrons,
    #    Forged-Gold Trophy Chain on LEFT Pauldron (+X), Spiked Gauntlets
    #    Clean air gap from torso (|x| >= 10) for crisp rigid bone rotation!
    # =========================================================================
    for side, part in ((1, "leftArm"), (-1, "rightArm")):
        def sx(lx: int) -> int:
            return side * lx

        def fill_arm(lx0: int, lx1: int, y0: int, y1: int, z0: int, z1: int, col: str) -> None:
            xa, xb = sorted((sx(lx0), sx(lx1)))
            vc.fill(part, xa, xb, y0, y1, z0, z1, col)

        # --- Colossal Tiered Spiked Bone-and-Crimson Shoulder Pauldron (|x|=10..17, z=32..42) ---
        # Broad DEEP CRIMSON armor faces on Front/Back/Side framed ONLY on 1-voxel outer edges by bone trim!
        # Lower tier crimson plate (z = 32..36)
        fill_arm(10, 17, -6, 6, 33, 36, "crimson_plate")
        fill_arm(11, 16, -6, 6, 34, 35, "crimson_bright")
        fill_arm(10, 17, -6, 6, 32, 32, "bone_trophy")        # lower bone rim border
        fill_arm(10, 10, -6, 6, 32, 36, "bone_trophy")        # inner edge bone trim
        fill_arm(17, 17, -6, 6, 32, 33, "bone_trophy")        # outer lower edge bone trim
        fill_arm(10, 17, -6, -6, 36, 36, "bone_trophy")       # tier-split bone bevel front
        fill_arm(10, 17, 6, 6, 36, 36, "bone_trophy")         # tier-split bone bevel back

        # Upper tier crimson dome + bone crest edge (z = 37..41)
        fill_arm(10, 15, -5, 5, 37, 40, "crimson_plate")
        fill_arm(11, 14, -4, 4, 40, 41, "crimson_bright")
        fill_arm(10, 10, -5, 5, 37, 41, "bone_trophy")        # inner collar bone crest
        fill_arm(10, 15, -5, 5, 41, 41, "bone_trophy")        # top bone ridge border
        fill_arm(15, 15, -5, 5, 37, 37, "bone_trophy")        # upper tier outer lip
        # Dark obsidian studs on crimson faces
        vc.set(part, sx(13), -5, 39, "obsidian_iron")
        vc.set(part, sx(13), 5, 39, "obsidian_iron")
        vc.set(part, sx(14), -6, 34, "obsidian_iron")
        vc.set(part, sx(14), 6, 34, "obsidian_iron")

        # Colossal Conical Bone Pauldron Spikes (crisp faceted cones!)
        # Towering top spike
        add_spike(vc, part, (sx(13), 0, 41), (side * 0.45, 0.0, 0.89), 5, 1.55, "bone_shadow", "bone_trophy", "bone_bright")
        # Wide outer upper spike
        add_spike(vc, part, (sx(15), 0, 38), (side * 0.88, 0.0, 0.48), 5, 1.35, "bone_shadow", "bone_trophy", "bone_bright")
        # Wide outer lower spike
        add_spike(vc, part, (sx(16), 0, 34), (side * 0.98, 0.0, 0.18), 4, 1.20, "bone_shadow", "bone_trophy", "bone_bright")
        # Front & back bone spikes for rich side/top silhouette
        add_spike(vc, part, (sx(14), -5, 38), (side * 0.30, -0.94, 0.18), 3, 1.05, "bone_shadow", "bone_trophy", "bone_bright")
        add_spike(vc, part, (sx(14), 5, 38),  (side * 0.30,  0.94, 0.18), 3, 1.05, "bone_shadow", "bone_trophy", "bone_bright")

        # --- Asymmetric Forged-Gold Trophy Chain Draped on LEFT Pauldron (+X)! ---
        if side == 1:
            chain_pts = [
                (11, -7, 37), (12, -7, 36), (13, -7, 35), (14, -7, 34),
                (15, -7, 33), (16, -6, 32), (17, -4, 32), (18, -2, 32),
                (18,  0, 32), (18,  2, 32), (17,  4, 33), (16,  6, 34),
                (14,  7, 35), (12,  7, 36),
                # Hanging trophy chain loop off outer-front left pauldron!
                (16, -6, 31), (17, -5, 30), (17, -3, 29), (17, -1, 30), (17, 1, 31),
            ]
            for idx, (cx, cy, cz) in enumerate(chain_pts):
                col = "gold_solar" if idx % 2 == 0 else "gold_war"
                vc.set(part, cx, cy, cz, col)
                vc.set(part, cx, cy, cz - 1 if cz > 32 else cz, "gold_dark")

        # --- Hulking Obsidian Upper Arm (z = 27..32) ---
        fill_arm(10, 14, -3, 3, 27, 32, "obsidian_iron")
        fill_arm(11, 14, -3, 3, 28, 30, "smolder_plate")

        # --- Massive Spiked Obsidian-Crimson Forearm Gauntlet (z = 19..27) ---
        # Deep crimson gauntlet faces framed ONLY on upper/lower/outer rims with bone trim!
        fill_arm(11, 15, -4, 4, 19, 27, "obsidian_iron")
        fill_arm(11, 15, -4, 4, 20, 26, "crimson_plate")
        fill_arm(12, 14, -4, -4, 21, 25, "crimson_bright")    # rich crimson front panel
        fill_arm(12, 14, 4, 4, 21, 25, "crimson_plate")       # rich crimson back panel
        # Crisp 1-voxel bone trim borders (top cuff, bottom wrist, outer edge)
        fill_arm(11, 15, -4, 4, 26, 27, "bone_trophy")
        fill_arm(11, 15, -4, 4, 19, 19, "bone_trophy")
        fill_arm(15, 15, -4, 4, 20, 26, "bone_trophy")
        # 3 Outward Gauntlet Bone Spikes
        for gz in (20, 23, 25):
            add_spike(vc, part, (sx(15), 0, gz), (side * 0.98, 0.0, 0.18), 3, 0.95, "bone_shadow", "bone_trophy", "bone_bright")

        # --- Massive Clenched Spiked Fist (z = 15..19) ---
        fill_arm(11, 14, -3, 3, 15, 19, "obsidian_iron")
        fill_arm(11, 14, -4, -3, 16, 18, "crimson_plate")
        # Knuckle spikes
        vc.set(part, sx(15), -2, 16, "bone_bright")
        vc.set(part, sx(15), 1, 16, "bone_bright")

    # =========================================================================
    # 6. WEAPON: Colossal Double-Notched Crimson Dreadlord Greataxe (RIGHT hand -X)
    #    Matches enemy_boss/weapon_3view.jpg & character_6view.jpg!
    # =========================================================================
    grip = Vector((-12.5, -1.0, 17.5))
    d_axe = Vector((-0.44, -0.28, -0.85)).normalized()
    # Blade plane oriented boldly for Front/Back/3/4 silhouette clarity!
    b_raw = Vector((-0.94, -0.20, 0.25))
    b_dir = (b_raw - d_axe * b_raw.dot(d_axe)).normalized()
    n_dir = d_axe.cross(b_dir).normalized()

    def set_axe(t: float, r: float, w: float, col: str) -> None:
        p = grip + d_axe * t + b_dir * r + n_dir * w
        vz = max(2, round(p.z))  # guarantee weapon never dips below ground Z=0
        vc.set("weapon", round(p.x), round(p.y), vz, col)

    # Fluted Obsidian-Iron Shaft wrapped in Crimson Grip Leather + Gilded Bands (t = -8.5 .. +15.0)
    for ti in range(-17, 31):
        t = ti * 0.5
        is_gold_ring = abs(t - (-5.0)) < 0.45 or abs(t - 2.0) < 0.45 or abs(t - 6.0) < 0.45
        is_wrap = -4.5 <= t <= 1.8
        col = "gold_war" if is_gold_ring else ("crimson_shade" if is_wrap else "obsidian_iron")
        rad = 0.72 if is_gold_ring else 0.55
        for ri in (-1, 0, 1):
            for wi in (-1, 0, 1):
                r, w = ri * rad, wi * rad
                set_axe(t, r, w, col)

    # Spiked Gilded-Gold Anvil Pommel (t = -11.0 .. -8.5)
    for ti in range(-22, -16):
        t = ti * 0.5
        frac = abs(t + 9.5) / 1.5
        rad = max(0.3, 1.25 * (1.0 - frac * 0.75))
        for ri in range(-3, 4):
            for wi in range(-3, 4):
                r, w = ri * 0.45, wi * 0.45
                if abs(r) + abs(w) <= rad + 0.25:
                    set_axe(t, r, w, "gold_solar" if t <= -10.0 else "gold_war")

    # Heavy Bolted Crimson-Obsidian Greataxe Collar Hub (t = +7.5 .. +14.5)
    for ti in range(15, 30):
        t = ti * 0.5
        for ri in range(-3, 4):
            for wi in range(-3, 4):
                r, w = ri * 0.5, wi * 0.5
                if abs(r) <= 1.45 and abs(w) <= 1.25:
                    col = "crimson_plate" if abs(w) >= 0.85 else "obsidian_iron"
                    set_axe(t, r, w, col)

    # Horned Gilded-Bone Skull Centerpiece on BOTH faces of Greataxe Hub (t = 9.5..13.0)
    for w_side in (-1.5, 1.5):
        for dt in (-1.2, -0.6, 0.0, 0.6, 1.2):
            for dr in (-0.8, 0.0, 0.8):
                col = "gold_solar" if dt > 0.3 else "gold_war"
                if abs(dr) > 0.4 and abs(dt) < 0.35:
                    col = "recess_dark"  # skull eyes
                set_axe(11.2 + dt, dr, w_side, col)
        # Curving ivory trophy horns sweeping out from hub skull across both blades!
        for r_s in (-1, 1):
            for k in range(1, 5):
                set_axe(11.5 - k * 0.35, r_s * (1.0 + k * 0.65), w_side, "bone_trophy" if k < 4 else "bone_bright")
                set_axe(12.0 + k * 0.25, r_s * (1.0 + k * 0.55), w_side, "bone_trophy")

    # Tall Crowned Gilded-Gold Top Finial Spear-Spike (t = +14.5 .. +18.5)
    for ti in range(29, 38):
        t = ti * 0.5
        frac = (t - 14.5) / 4.0
        rad = 1.15 * (1.0 - frac * 0.88)
        for ri in range(-3, 4):
            for wi in range(-3, 4):
                r, w = ri * 0.4, wi * 0.4
                if abs(r) + abs(w) <= rad + 0.15:
                    set_axe(t, r, w, "gold_solar" if frac > 0.4 else "gold_war")

    # Twin Double-Notched Crimson-Obsidian Execution Blades with Glowing Magma Runes & Solar-Gold Edges!
    # Main Outer Blade (r = +1.5 .. +7.5) + Rear Counter-Blade (r = -1.5 .. -6.5)
    for b_sign, r_max_len in ((1, 7.5), (-1, 6.5)):
        steps_r = int(r_max_len * 2)
        for ri in range(3, steps_r + 1):
            r_abs = ri * 0.5
            r = b_sign * r_abs
            t_min = 8.2 - (r_abs - 1.5) * 0.65
            t_max = 14.0 + (r_abs - 1.5) * 0.58
            if r_abs > r_max_len - 1.4:
                shrink = (r_abs - (r_max_len - 1.4)) * 1.45
                t_min += shrink
                t_max -= shrink

            t_cur = t_min
            while t_cur <= t_max:
                # Iconic DOUBLE WAR NOTCHES cut into the outer blade profile!
                notch1 = (r_abs >= r_max_len - 1.9) and (9.0 <= t_cur <= 10.0)
                notch2 = (r_abs >= r_max_len - 1.9) and (13.3 <= t_cur <= 14.3)
                if notch1 or notch2:
                    t_cur += 0.45
                    continue

                is_gold_bevel = r_abs >= r_max_len - 1.35 or (r_abs >= 4.0 and (t_cur <= t_min + 0.65 or t_cur >= t_max - 0.65))
                # Glowing magma-scarlet rune vein running along mid-blade!
                is_rune = (2.8 <= r_abs <= r_max_len - 1.8) and (
                    abs(t_cur - 11.2) < 0.42
                    or abs(t_cur - (8.8 + (r_abs - 2.5) * 0.5)) < 0.35
                    or abs(t_cur - (13.5 - (r_abs - 2.5) * 0.5)) < 0.35
                )

                if is_gold_bevel:
                    col = "gold_solar" if r_abs >= r_max_len - 0.8 else "gold_war"
                    half_w = 0.0
                elif is_rune:
                    col = "ember_core" if r_abs < 4.5 else "magma_scarlet"
                    half_w = 0.45
                else:
                    col = "crimson_plate" if r_abs >= 3.2 else "obsidian_iron"
                    half_w = 0.55 if r_abs < 3.5 else 0.38

                if half_w == 0.0:
                    set_axe(t_cur, r, 0.0, col)
                else:
                    set_axe(t_cur, r, -half_w, col)
                    set_axe(t_cur, r, 0.0, col)
                    set_axe(t_cur, r, half_w, col)
                t_cur += 0.45

    return vc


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


def build_skinned_mesh(
    vc: VoxelCanvas,
    mats: list[bpy.types.Material],
    asset_col: bpy.types.Collection,
) -> tuple[bpy.types.Object, dict[str, list[int]]]:
    mesh = bpy.data.meshes.new("Mesh_Enemy_Boss")
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")

    part_vert_indices: dict[str, list[int]] = {}
    vert_cursor = 0

    for part_name, voxels in vc.parts.items():
        verts, faces, face_uvs, face_mats = greedy_mesh_part(voxels, VOXEL, COL_TO_MAT, PALETTE_WIDTH)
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

    obj = bpy.data.objects.new("Enemy_Boss", mesh)
    for mat in mats:
        obj.data.materials.append(mat)
    asset_col.objects.link(obj)
    return obj, part_vert_indices


def build_armature_and_rigid_skin(
    mesh_obj: bpy.types.Object,
    part_vert_indices: dict[str, list[int]],
    asset_col: bpy.types.Collection,
) -> bpy.types.Object:
    arm_data = bpy.data.armatures.new("Armature_Enemy_Boss")
    arm_obj = bpy.data.objects.new("Armature_Enemy_Boss", arm_data)
    asset_col.objects.link(arm_obj)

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

    # Canonical 9-bone skeleton aligned to VOXEL=0.042m towering Titan joints
    add_bone("root",     (0.0,    0.0,   0.00), (0.0,    0.0,   0.38), None, deform=False)
    add_bone("pelvis",   (0.0,    0.0,   0.84), (0.0,    0.0,   1.09), "root", deform=True)
    add_bone("torso",    (0.0,    0.0,   1.09), (0.0,    0.0,   1.72), "pelvis", deform=True)
    add_bone("head",     (0.0,    0.0,   1.72), (0.0,    0.0,   2.38), "torso", deform=True)
    add_bone("leftArm",  (0.46,   0.0,   1.51), (0.55,  -0.04,  0.74), "torso", deform=True)
    add_bone("rightArm", (-0.46,  0.0,   1.51), (-0.55, -0.04,  0.74), "torso", deform=True)
    add_bone("weapon",   (-0.55, -0.04,  0.74), (-0.78, -0.26,  0.22), "rightArm", deform=True)
    add_bone("leftLeg",  (0.21,   0.0,   0.84), (0.21,   0.0,   0.04), "pelvis", deform=True)
    add_bone("rightLeg", (-0.21,  0.0,   0.84), (-0.21,  0.0,   0.04), "pelvis", deform=True)

    bpy.ops.object.mode_set(mode="OBJECT")

    bpy.ops.object.select_all(action="DESELECT")
    mesh_obj.select_set(True)
    arm_obj.select_set(True)
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

    bpy.ops.object.parent_set(type="ARMATURE_NAME")

    for part_name, v_indices in part_vert_indices.items():
        vg = mesh_obj.vertex_groups.get(part_name)
        if vg is None:
            vg = mesh_obj.vertex_groups.new(name=part_name)
        vg.add(v_indices, 1.0, "REPLACE")

    return arm_obj


def build_actions_and_nla_moves(arm_obj: bpy.types.Object) -> None:
    """
    Create 7 discrete Actions + 4 NLA Move tracks (move_idle, move_walk, move_basic_attack, move_hit)
    for towering Boss Titan (ground-shaking stomp & devastating cleave).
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

    # 1) action_idle (1..32, monumental Titan breathing & ominous loom)
    act_idle = create_action(
        "action_idle",
        {
            1:  {"pelvis": ((0, 0, 0.0), (0, 0, 0)), "torso": (None, (0, 0, 0)), "leftArm": (None, (0, 0, 0)), "rightArm": (None, (0, 0, 0)), "head": (None, (0, 0, 0))},
            16: {"pelvis": ((0, 0, 0.035), (0, 0, 0)), "torso": (None, (4, 0, 0)), "leftArm": (None, (4, 0, -5)), "rightArm": (None, (5, 0, 5)), "head": (None, (-3, 0, 0))},
            32: {"pelvis": ((0, 0, 0.0), (0, 0, 0)), "torso": (None, (0, 0, 0)), "leftArm": (None, (0, 0, 0)), "rightArm": (None, (0, 0, 0)), "head": (None, (0, 0, 0))},
        },
    )

    # 2) action_walk (1..32, ground-shaking Titan stomp)
    act_walk = create_action(
        "action_walk",
        {
            1:  {"pelvis": ((0, 0, 0.0), (0, 0, 0)), "torso": (None, (5, 0, 0)), "leftLeg": (None, (0, 0, 0)), "rightLeg": (None, (0, 0, 0)), "leftArm": (None, (0, 0, 0)), "rightArm": (None, (0, 0, 0))},
            8:  {"pelvis": ((0, 0, -0.06), (0, 4, 6)), "torso": (None, (9, -4, -8)), "leftLeg": (None, (-28, 0, 0)), "rightLeg": (None, (24, 0, 0)), "leftArm": (None, (20, 0, 0)), "rightArm": (None, (-16, 0, 0))},
            16: {"pelvis": ((0, 0, 0.03), (0, 0, 0)), "torso": (None, (5, 0, 0)), "leftLeg": (None, (0, 0, 0)), "rightLeg": (None, (0, 0, 0)), "leftArm": (None, (0, 0, 0)), "rightArm": (None, (0, 0, 0))},
            24: {"pelvis": ((0, 0, -0.06), (0, -4, -6)), "torso": (None, (9, 4, 8)), "leftLeg": (None, (24, 0, 0)), "rightLeg": (None, (-28, 0, 0)), "leftArm": (None, (-20, 0, 0)), "rightArm": (None, (16, 0, 0))},
            32: {"pelvis": ((0, 0, 0.0), (0, 0, 0)), "torso": (None, (5, 0, 0)), "leftLeg": (None, (0, 0, 0)), "rightLeg": (None, (0, 0, 0)), "leftArm": (None, (0, 0, 0)), "rightArm": (None, (0, 0, 0))},
        },
    )

    # 3) action_windup (1..12, colossal dreadlord coil & overhead greataxe heave)
    act_windup = create_action(
        "action_windup",
        {
            1:  {"torso": (None, (0, 0, 0)), "rightArm": (None, (0, 0, 0)), "leftArm": (None, (0, 0, 0)), "weapon": (None, (0, 0, 0)), "head": (None, (0, 0, 0))},
            12: {"torso": (None, (-14, 0, -30)), "rightArm": (None, (-92, 0, -18)), "leftArm": (None, (24, 0, 16)), "weapon": (None, (-22, 0, 0)), "head": (None, (6, 0, 18))},
        },
    )

    # 4) action_strike (1..6, devastating Titan downward cleave)
    act_strike = create_action(
        "action_strike",
        {
            1: {"torso": (None, (-14, 0, -30)), "rightArm": (None, (-92, 0, -18)), "leftArm": (None, (24, 0, 16)), "weapon": (None, (-22, 0, 0)), "head": (None, (6, 0, 18))},
            6: {"torso": (None, (22, 0, 32)), "rightArm": (None, (68, 0, 20)), "leftArm": (None, (-30, 0, -16)), "weapon": (None, (26, 0, 0)), "head": (None, (-10, 0, -18))},
        },
    )

    # 5) action_recoil (1..8, ground-slam recoil)
    act_recoil = create_action(
        "action_recoil",
        {
            1: {"torso": (None, (22, 0, 32)), "rightArm": (None, (68, 0, 20)), "weapon": (None, (26, 0, 0)), "pelvis": ((0, 0, 0.0), None)},
            8: {"torso": (None, (12, 0, 18)), "rightArm": (None, (42, 0, 12)), "weapon": (None, (14, 0, 0)), "pelvis": ((0, 0, -0.06), None)},
        },
    )

    # 6) action_recover (1..12, haul greataxe back to dreadlord stance)
    act_recover = create_action(
        "action_recover",
        {
            1:  {"torso": (None, (12, 0, 18)), "rightArm": (None, (42, 0, 12)), "leftArm": (None, (-30, 0, -16)), "weapon": (None, (14, 0, 0)), "head": (None, (-10, 0, -18)), "pelvis": ((0, 0, -0.06), None)},
            12: {"torso": (None, (0, 0, 0)), "rightArm": (None, (0, 0, 0)), "leftArm": (None, (0, 0, 0)), "weapon": (None, (0, 0, 0)), "head": (None, (0, 0, 0)), "pelvis": ((0, 0, 0.0), None)},
        },
    )

    # 7) action_hit (1..10, heavy immovable Titan recoil)
    act_hit = create_action(
        "action_hit",
        {
            1:  {"pelvis": ((0, 0, 0.0), (0, 0, 0)), "torso": (None, (0, 0, 0)), "head": (None, (0, 0, 0)), "leftArm": (None, (0, 0, 0)), "rightArm": (None, (0, 0, 0))},
            4:  {"pelvis": ((0, 0.04, -0.02), (0, 0, 0)), "torso": (None, (-10, 0, -6)), "head": (None, (-12, 0, 8)), "leftArm": (None, (-12, 0, -10)), "rightArm": (None, (-10, 0, 8))},
            10: {"pelvis": ((0, 0, 0.0), (0, 0, 0)), "torso": (None, (0, 0, 0)), "head": (None, (0, 0, 0)), "leftArm": (None, (0, 0, 0)), "rightArm": (None, (0, 0, 0))},
        },
    )

    anim_data.action = None
    clear_pose()
    bpy.ops.object.mode_set(mode="OBJECT")

    def add_track(track_name: str, items: list[tuple[bpy.types.Action, int]], muted: bool) -> None:
        tr = anim_data.nla_tracks.new()
        tr.name = track_name
        cursor = 1
        for act, length in items:
            st = tr.strips.new(act.name, cursor, act)
            st.action_frame_start = 1
            st.action_frame_end = length
            cursor += length
        tr.mute = muted

    add_track("move_basic_attack", [(act_windup, 12), (act_strike, 6), (act_recoil, 8), (act_recover, 12)], muted=True)
    add_track("move_walk", [(act_walk, 32)], muted=True)
    add_track("move_hit", [(act_hit, 10)], muted=True)
    add_track("move_idle", [(act_idle, 32)], muted=False)

    bpy.context.scene.frame_start = 1
    bpy.context.scene.frame_end = 38
    bpy.context.scene.frame_set(1)


def build_reference_plates_and_stage(ref_dir: str) -> None:
    plates = [
        ("REF_Front", "ref_front.png", (0.0,  2.0, 1.22), (90.0, 0.0, 0.0),    2.48),
        ("REF_Back",  "ref_back.png",  (0.0, -2.0, 1.22), (90.0, 0.0, 180.0),  2.48),
        ("REF_Left",  "ref_left.png",  (-2.0, 0.0, 1.22), (90.0, 0.0, 90.0),   2.48),
        ("REF_Right", "ref_right.png", (2.0,  0.0, 1.22), (90.0, 0.0, -90.0),  2.48),
        ("REF_Top",   "ref_top.png",   (0.0,  0.0, -0.05),(0.0,  0.0, 0.0),    1.95),
    ]
    setup_orthographic_ref_empties(ref_dir, plates, collection_name="REF_Turnaround")

    stage_col = get_or_create_collection("STAGE_SynergyTD_Ref")

    sun_data = bpy.data.lights.new("Key_Sun", type="SUN")
    sun_data.energy = 4.4
    sun_data.color = (1.0, 0.96, 0.92)
    sun = bpy.data.objects.new("Key_Sun", sun_data)
    sun.location = (5.0, -6.5, 9.0)
    sun.rotation_euler = (math.radians(46), math.radians(10), math.radians(32))
    stage_col.objects.link(sun)

    fill_data = bpy.data.lights.new("Fill_Area", type="AREA")
    fill_data.energy = 320.0
    fill_data.size = 7.5
    fill_data.color = (0.86, 0.92, 1.0)
    fill = bpy.data.objects.new("Fill_Area", fill_data)
    fill.location = (-5.5, -5.0, 4.5)
    fill.rotation_euler = (Vector((0, 0, 1.22)) - fill.location).to_track_quat("-Z", "Y").to_euler()
    stage_col.objects.link(fill)

    rim_data = bpy.data.lights.new("Rim_Area", type="AREA")
    rim_data.energy = 280.0
    rim_data.size = 5.5
    rim_data.color = (1.0, 0.80, 0.68)
    rim = bpy.data.objects.new("Rim_Area", rim_data)
    rim.location = (0.0, 6.0, 4.2)
    rim.rotation_euler = (Vector((0, 0, 1.25)) - rim.location).to_track_quat("-Z", "Y").to_euler()
    stage_col.objects.link(rim)

    world = bpy.context.scene.world
    if world is None:
        world = bpy.data.worlds.new("World")
        bpy.context.scene.world = world
    if world.node_tree:
        bg = next((n for n in world.node_tree.nodes if n.type == "BACKGROUND"), None)
        if bg is not None:
            bg.inputs["Color"].default_value = (0.14, 0.16, 0.22, 1.0)
            bg.inputs["Strength"].default_value = 1.05

    cam_data = bpy.data.cameras.new("Camera_Hero_34")
    cam_data.lens = 50.0
    cam = bpy.data.objects.new("Camera_Hero_34", cam_data)
    cam.location = (2.85, -4.25, 2.55)
    cam.rotation_euler = (Vector((-0.08, 0.0, 1.20)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    stage_col.objects.link(cam)
    bpy.context.scene.camera = cam


def configure_viewport_shading() -> None:
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                for space in area.spaces:
                    if space.type == "VIEW_3D":
                        space.shading.type = "MATERIAL"


def export_glb(arm_obj: bpy.types.Object, mesh_obj: bpy.types.Object, glb_path: str) -> None:
    os.makedirs(os.path.dirname(os.path.abspath(glb_path)), exist_ok=True)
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
        export_def_bones=False,
        export_animations=True,
        export_animation_mode="NLA_TRACKS",
    )

    for tr in arm_obj.animation_data.nla_tracks:
        tr.mute = tr.name != "move_idle"


def render_turnaround_sheet(out_dir: str) -> list[str]:
    os.makedirs(out_dir, exist_ok=True)
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = 640
    scene.render.resolution_y = 740
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"

    cam_data = bpy.data.cameras.new("Camera_Turnaround_Tmp")
    cam_obj = bpy.data.objects.new("Camera_Turnaround_Tmp", cam_data)
    bpy.context.scene.collection.objects.link(cam_obj)
    prev_cam = scene.camera
    scene.camera = cam_obj

    center = Vector((-0.08, 0.0, 1.22))
    shots = [
        ("01_front.png",  "ORTHO", 3.10, (-0.08, -5.5, 1.22), center),
        ("02_left.png",   "ORTHO", 3.10, (5.5,    0.0, 1.22), Vector((0.0, 0.0, 1.22))),
        ("03_back.png",   "ORTHO", 3.10, (-0.08,  5.5, 1.22), center),
        ("04_right.png",  "ORTHO", 3.10, (-5.5,   0.0, 1.22), Vector((0.0, 0.0, 1.22))),
        ("05_top.png",    "ORTHO", 2.70, (-0.08, -0.01, 6.0), Vector((-0.08, 0.0, 1.22))),
        ("06_hero34.png", "PERSP", 48.0, (2.85,  -4.25, 2.55), Vector((-0.08, 0.0, 1.20))),
    ]

    paths = []
    for fname, proj, scale_or_lens, loc, target in shots:
        cam_data.type = proj
        if proj == "ORTHO":
            cam_data.ortho_scale = scale_or_lens
        else:
            cam_data.lens = scale_or_lens
        cam_obj.location = Vector(loc)
        cam_obj.rotation_euler = (target - cam_obj.location).to_track_quat("-Z", "Y").to_euler()
        out_p = os.path.join(out_dir, fname)
        scene.render.filepath = out_p
        bpy.ops.render.render(write_still=True)
        paths.append(out_p)

    scene.camera = prev_cam
    bpy.data.objects.remove(cam_obj, do_unlink=True)
    bpy.data.cameras.remove(cam_data)
    return paths


def parse_args() -> argparse.Namespace:
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--blend", default="/Users/apple/game-builder/assets/blender/enemies/enemy_boss.blend")
    p.add_argument("--glb", default="/Users/apple/game-builder/public/assets/models/enemy_boss.glb")
    p.add_argument("--palette", default="/Users/apple/game-builder/assets/textures/pal_enemy_boss.png")
    p.add_argument("--ref-dir", default="/Users/apple/game-builder/assets/references/enemy_boss")
    p.add_argument("--render-dir", default="/Users/apple/game-builder/assets/references/enemy_boss/renders_3d")
    return p.parse_args(argv)


def main() -> None:
    args = parse_args()
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always", DeprecationWarning)

        reset_scene()
        bpy.context.scene.unit_settings.system = "METRIC"
        bpy.context.scene.unit_settings.scale_length = 1.0

        write_palette_png(args.palette, PALETTE, PALETTE_WIDTH)
        asset_col = get_or_create_collection("ENEMY_Boss")

        vc = sculpt_enemy_boss()
        mat_specs = [
            ("Mat_Enemy_Boss_Voxel", 0.78, 0.06, 0.25, 0.0),
            ("Mat_Enemy_Boss_Metal", 0.28, 0.82, 0.50, 0.0),
            ("Mat_Enemy_Boss_MagmaEmissive", 0.30, 0.05, 0.25, 1.35),
        ]
        mats = create_pbr_palette_materials(args.palette, mat_specs, image_name="Pal_Enemy_Boss.png")
        mesh_obj, part_vert_indices = build_skinned_mesh(vc, mats, asset_col)
        arm_obj = build_armature_and_rigid_skin(mesh_obj, part_vert_indices, asset_col)
        build_actions_and_nla_moves(arm_obj)
        build_reference_plates_and_stage(args.ref_dir)

        bpy.ops.file.pack_all()
        configure_viewport_shading()

        export_glb(arm_obj, mesh_obj, args.glb)

        os.makedirs(os.path.dirname(os.path.abspath(args.blend)), exist_ok=True)
        bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(args.blend))

        if args.render_dir:
            render_turnaround_sheet(args.render_dir)

        mesh = mesh_obj.data
        tri_count = sum(len(p.vertices) - 2 for p in mesh.polygons)
        xs = [v.co.x for v in mesh.vertices]
        ys = [v.co.y for v in mesh.vertices]
        zs = [v.co.z for v in mesh.vertices]
        dims = (round(max(xs) - min(xs), 3), round(max(ys) - min(ys), 3), round(max(zs) - min(zs), 3))
        total_voxels = sum(len(v) for v in vc.parts.values())
        glb_size = os.path.getsize(args.glb)

        print(
            f"ENEMY_BOSS_BUILT voxels={total_voxels} triangles={tri_count} "
            f"dims_m={dims} z_min={min(zs):.4f} glb_bytes={glb_size} warnings={len(caught)}"
        )
        for w in caught:
            print("  WARN:", w.filename, w.lineno, w.message)


if __name__ == "__main__":
    main()
