#!/usr/bin/env python3
"""
Synergy TD — Enemy Grunt (Bộ Binh — Voxel Cyclops Grunt) 3D Voxel Asset Builder
Target: Blender 5.3+ headless -> .blend + glTF 2.0 .glb + 32x1 palette PNG + 6-view Eevee renders.
Contract: image-to-3d-voxel-output-contract v1.0.0 (rigged_character, gameRole="enemy").

Coordinate Convention (Anti-Mirror Locked):
  -Y = Front (exports to glTF +Z)
  +Y = Back  (exports to glTF -Z)
  +Z = Up    (Z_min = 0.0m grounded)
  +X = Character LEFT  (viewer RIGHT in Front view) — diagonal baldric shoulder + pale-sage mottling
  -X = Character RIGHT (viewer LEFT in Front view)  — grips Iron-Bound Voxel War Club
"""

from __future__ import annotations

import argparse
import math
import os
import sys
import warnings

import bpy
import bmesh
from mathutils import Euler, Matrix, Vector

SKILL_SCRIPTS_DIR = "/Users/apple/.gemini/config/skills/image-to-3d-voxel-blender/scripts"
if SKILL_SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SKILL_SCRIPTS_DIR)

from voxel_builder_lib import (
    VoxelCanvas,
    create_pbr_palette_materials,
    greedy_mesh_part,
    setup_orthographic_ref_empties,
    write_palette_png,
)

VOXEL = 0.030  # 0.030m/voxel -> 48 voxels tall = 1.44m
PALETTE_WIDTH = 32

# Material slot indices: 0 = Matte Voxel, 1 = Slate Steel Metal
PALETTE: list[tuple[str, tuple[int, int, int, int], int]] = [
    ("skin_sage",     (143, 168, 108, 255), 0),  # #8FA86C Olive Sage Voxel Hide
    ("skin_moss",     (111, 135,  79, 255), 0),  # #6F874F Moss Orc Shade
    ("skin_mottle",   (174, 196, 138, 255), 0),  # #AEC48A Pale Sage Mottling (LEFT shoulder only)
    ("skin_deep",     ( 86, 107,  60, 255), 0),  # #566B3C Deep Crevice Olive
    ("leather_dark",  ( 74,  46,  27, 255), 0),  # #4A2E1B Dark Walnut Leather (belt, baldric, grip)
    ("leather_tan",   (107,  68,  42, 255), 0),  # #6B442A Tanned Brute Leather (loincloth, cuffs)
    ("leather_hi",    (128,  84,  52, 255), 0),  # #805434 Warm Leather Highlight
    ("wood_mahog",    ( 90,  58,  40, 255), 0),  # #5A3A28 Mahogany Club Wood & Mohawk
    ("wood_dark",     ( 64,  39,  26, 255), 0),  # #40271A Shaded Wood / Mohawk Core
    ("ink_charcoal",  ( 31,  39,  46, 255), 0),  # #1F272E Charcoal Slate Ink (pupil, mouth recess)
    ("eye_white",     (242, 244, 240, 255), 0),  # #F2F4F0 Bright White Sclera
    ("ivory_tusk",    (237, 231, 213, 255), 0),  # #EDE7D5 Ivory Tusks
    ("steel_slate",   (148, 163, 184, 255), 1),  # #94A3B8 Synergy Slate Steel (buckle, bands, studs)
    ("steel_glint",   (226, 232, 240, 255), 1),  # #E2E8F0 Steel Bevel Highlight
    ("steel_dark",    ( 92, 106, 124, 255), 1),  # #5C6A7C Shaded Steel Rivet / Rim
]

COLOR_INDEX = {name: idx for idx, (name, _, _) in enumerate(PALETTE)}
COL_TO_MAT = {idx: mat_slot for idx, (_, _, mat_slot) in enumerate(PALETTE)}


def sculpt_enemy_grunt() -> tuple[VoxelCanvas, dict[tuple[int, int, int], int]]:
    """
    Sculpt Voxel Cyclops Grunt directly matching enemy_grunt/character_6view.jpg & weapon_3view.jpg.
    Returns (body_canvas, weapon_local_voxels).
    Weapon is sculpted cleanly in local upright voxel space then rigidly placed & rotated in right hand.
    """
    vc = VoxelCanvas(COLOR_INDEX)

    # =========================================================================
    # 1. HEAD (part="head", z = 32..47, centered x = -5..+5, y = -4..+4)
    # =========================================================================
    # Main cubic skull block
    vc.fill("head", -5, 5, -4, 4, 32, 43, "skin_sage")
    # Subtle side & lower-back shading for flat-faceted depth
    vc.fill("head", -5, -5, -2, 4, 32, 41, "skin_moss")
    vc.fill("head",  5,  5, -2, 4, 32, 41, "skin_moss")
    vc.fill("head", -4,  4,  4, 4, 32, 35, "skin_moss")
    vc.fill("head", -4,  4, -4, 4, 32, 32, "skin_moss")

    # Boxy square ears on Left (+X) and Right (-X)
    for sx in (-1, 1):
        ex = 6 * sx
        vc.fill("head", ex, ex, -1, 1, 36, 39, "skin_sage")
        vc.set("head", ex, 0, 37, "skin_deep")
        vc.set("head", ex, 0, 38, "skin_moss")

    # Heavy overhanging brow ridge (proud at y = -5)
    vc.fill("head", -4, 4, -5, -5, 39, 40, "skin_sage")
    vc.fill("head", -3, 3, -5, -5, 39, 39, "skin_moss")  # under-brow shadow bevel

    # Single centered cyclops eye (bright white sclera + crisp charcoal pupil)
    # Recessed cleanly at y = -4 under the y = -5 brow overhang
    vc.fill("head", -2, 2, -4, -4, 36, 38, "eye_white")
    # Dark pupil centered horizontally, touching top lid under brow (exact ref match!)
    vc.fill("head", -1, 1, -4, -4, 37, 38, "ink_charcoal")
    # Keep wide crisp white flanks on both sides & under pupil
    vc.set("head", -2, -4, 38, "eye_white")
    vc.set("head",  2, -4, 38, "eye_white")
    vc.set("head", -2, -4, 37, "eye_white")
    vc.set("head",  2, -4, 37, "eye_white")
    # Subtle dark cheek/eyelid crease below sclera
    vc.fill("head", -2, 2, -4, -4, 35, 35, "skin_moss")

    # Jutting underbite jaw (proud at y = -5, z = 32..34)
    vc.fill("head", -4, 4, -5, -5, 32, 33, "skin_sage")
    vc.fill("head", -3, 3, -5, -5, 32, 32, "skin_moss")  # chin bevel
    # Dark mouth slit recessed behind tusks
    vc.fill("head", -3, 3, -4, -4, 34, 34, "ink_charcoal")
    # Two crisp ivory tusks jutting up from mouth corners
    vc.fill("head", -3, -3, -5, -5, 34, 35, "ivory_tusk")
    vc.fill("head",  3,  3, -5, -5, 34, 35, "ivory_tusk")
    # Central lower lip bump between tusks
    vc.fill("head", -2, 2, -5, -5, 33, 33, "skin_sage")

    # Spiky dark-brown voxel mohawk crest running along top (z=44..47) AND down back of skull (y=5..6)
    # Crown base strip
    vc.fill("head", -1, 1, -3, 4, 44, 45, "wood_mahog")
    vc.fill("head", -1, 1, -2, 4, 44, 44, "wood_dark")
    # Jagged stepped spikes along top crest (4 distinct spiky teeth from front to back)
    for y_spike, h_top in ((-3, 46), (-1, 47), (1, 47), (3, 46)):
        vc.fill("head", -1, 1, y_spike, y_spike, 45, h_top, "wood_mahog")
        vc.set("head", 0, y_spike, h_top, "leather_tan")
    # Rear mohawk continuation down back of skull (matches LEFT, BACK, RIGHT views!)
    vc.fill("head", -1, 1, 5, 5, 35, 44, "wood_mahog")
    vc.fill("head",  0, 0, 5, 5, 34, 43, "wood_dark")
    for z_spike in (43, 41, 39, 37):
        vc.fill("head", -1, 1, 6, 6, z_spike, z_spike, "wood_mahog")
        vc.set("head", 0, 6, z_spike, "leather_tan")

    # =========================================================================
    # 2. TORSO (part="torso", z = 19..31, broad orc chest + diagonal baldric)
    # =========================================================================
    # Neck / trapezius bridge under head
    vc.fill("torso", -5, 5, -3, 3, 31, 31, "skin_sage")
    # Broad upper chest & back (z = 26..30)
    vc.fill("torso", -7, 7, -4, 4, 26, 30, "skin_sage")
    # Muscular lower chest / waist (z = 19..25), slightly narrower for clean A-pose arm gap
    vc.fill("torso", -6, 6, -4, 4, 19, 25, "skin_sage")

    # Sculpted flat-faceted pectorals (proud at y = -5, z = 25..29)
    vc.fill("torso", -6, -1, -5, -5, 25, 29, "skin_sage")
    vc.fill("torso",  1,  6, -5, -5, 25, 29, "skin_sage")
    # Subtle chest shadow under pecs & sternum groove
    vc.fill("torso", -5,  5, -4, -4, 24, 24, "skin_moss")
    vc.fill("torso",  0,  0, -4, -4, 25, 28, "skin_moss")
    # Clean flat shaded sides & lower back (area of rest)
    vc.fill("torso", -6, -6, -3, 3, 19, 25, "skin_moss")
    vc.fill("torso",  6,  6, -3, 3, 19, 25, "skin_moss")
    vc.fill("torso", -5,  5,  4, 4, 19, 23, "skin_moss")
    # Subtle sculpted shoulder-blade ridge on upper back
    vc.fill("torso", -5, -2, 5, 5, 26, 29, "skin_sage")
    vc.fill("torso",  2,  5, 5, 5, 26, 29, "skin_sage")

    # ASYMMETRIC Diagonal Walnut-Leather Baldric Strap:
    # Runs from character's LEFT shoulder (+X, z=31) diagonally to RIGHT hip (-X, z=19) on BOTH front & back!
    # Top shoulder loop over LEFT (+X) trapezius
    vc.fill("torso", 5, 7, -4, 4, 31, 31, "leather_dark")
    vc.fill("torso", 5, 6, -5, -5, 30, 30, "leather_dark")
    vc.fill("torso", 5, 6,  5,  5, 30, 30, "leather_dark")
    # Smooth 2-voxel-wide stepped diagonal across chest & back
    for step in range(12):
        z = 30 - step  # 30 down to 19
        x = round(6 - step * (11.0 / 11.0))  # +6 down to -5
        # Front strap sits cleanly 1 voxel proud of pecs/abs
        y_front = -6 if z >= 25 else -5
        for dx in (0, 1):
            bx = max(-6, min(7, x + dx))
            vc.set("torso", bx, y_front, z, "leather_dark")
            if dx == 0 and step % 3 == 1:
                vc.set("torso", bx, y_front, z, "leather_tan")
        # Back strap sits cleanly 1 voxel proud of back/shoulder blades
        y_back = 6 if (26 <= z <= 29 and (x <= -2 or x >= 2)) else 5
        for dx in (0, 1):
            bx = max(-6, min(7, x + dx))
            vc.set("torso", bx, y_back, z, "leather_dark")
    # Anchor baldric cleanly at RIGHT hip (-X, z=19) + small slate-steel back clasp
    vc.fill("torso", -7, -7, -4, 4, 19, 19, "leather_dark")
    vc.fill("torso", -4, -3, 5, 5, 20, 21, "steel_slate")

    # =========================================================================
    # 3. PELVIS / BELT / LOINCLOTH (part="pelvis", z = 10..18)
    # =========================================================================
    # Solid hip core (z = 15..18) above legs so no hollow gaps appear when legs swing
    vc.fill("pelvis", -6, 6, -4, 4, 15, 18, "skin_moss")

    # Thick dark walnut leather waist belt (z = 16..18, proud by 1 voxel around torso)
    vc.fill("pelvis", -7, 7, -5, 5, 16, 18, "leather_dark")
    for sx in (-5, -4, 4, 5):
        vc.set("pelvis", sx, -5, 17, "leather_tan")

    # Bold closed rectangular Synergy Slate-Steel belt buckle (front center, y = -6, z = 15..18)
    vc.fill("pelvis", -2, 2, -6, -6, 15, 18, "steel_slate")
    vc.fill("pelvis", -2, 2, -6, -6, 18, 18, "steel_glint")  # bright top bevel
    vc.fill("pelvis", -1, 1, -6, -6, 16, 17, "leather_dark")  # dark belt leather inside buckle frame
    vc.fill("pelvis", -1, 0, -6, -6, 17, 17, "steel_glint")   # horizontal buckle pin bar

    # Segmented overlapping brown leather loincloth skirt (hollow shell around upper thighs z = 10..15)
    # Front panels (y = -5)
    vc.fill("pelvis", -7, 7, -5, -5, 12, 15, "leather_tan")
    vc.fill("pelvis", -2, 2, -5, -5, 10, 15, "leather_tan")  # center front flap dips lower
    vc.fill("pelvis", -6, -4, -5, -5, 11, 15, "leather_tan")
    vc.fill("pelvis",  4,  6, -5, -5, 11, 15, "leather_tan")
    # Dark vertical panel separation seams on front loincloth
    vc.fill("pelvis", -3, -3, -5, -5, 12, 15, "leather_dark")
    vc.fill("pelvis",  3,  3, -5, -5, 12, 15, "leather_dark")
    vc.fill("pelvis", -2,  2, -6, -6, 11, 14, "leather_tan")  # raised central overlap flap
    vc.fill("pelvis", -2,  2, -6, -6, 11, 11, "leather_dark")

    # Back panels (y = +5)
    vc.fill("pelvis", -7, 7, 5, 5, 12, 15, "leather_tan")
    vc.fill("pelvis", -2, 2, 5, 5, 10, 15, "leather_tan")
    vc.fill("pelvis", -6, -4, 5, 5, 11, 15, "leather_tan")
    vc.fill("pelvis",  4,  6, 5, 5, 11, 15, "leather_tan")
    vc.fill("pelvis", -3, -3, 5, 5, 12, 15, "leather_dark")
    vc.fill("pelvis",  3,  3, 5, 5, 12, 15, "leather_dark")

    # Side loincloth hip plates (x = ±7, y = -4..+4, z = 12..15) — stays completely clear of legs (x = ±2..±6)!
    vc.fill("pelvis", -7, -7, -4, 4, 12, 15, "leather_tan")
    vc.fill("pelvis",  7,  7, -4, 4, 12, 15, "leather_tan")
    vc.fill("pelvis", -7, -7, -4, 4, 12, 12, "leather_dark")
    vc.fill("pelvis",  7,  7, -4, 4, 12, 12, "leather_dark")

    # =========================================================================
    # 4. ARMS (leftArm at +X, rightArm at -X — clean A-pose air gap from torso)
    # =========================================================================
    for side_name, sx in (("leftArm", 1), ("rightArm", -1)):
        def ax(local_x: int) -> int:
            return local_x * sx

        def fill_arm(lx0: int, lx1: int, y0: int, y1: int, z0: int, z1: int, col: str) -> None:
            x0, x1 = sorted((ax(lx0), ax(lx1)))
            vc.fill(side_name, x0, x1, y0, y1, z0, z1, col)

        # Broad blocky deltoid shoulder (x = 8..12, z = 25..30, tapered crown at z=30)
        fill_arm(8, 12, -3, 3, 25, 29, "skin_sage")
        fill_arm(8, 11, -3, 3, 30, 30, "skin_sage")
        fill_arm(8, 10, -2, 2, 31, 31, "skin_sage")
        # Under-deltoid shadow
        fill_arm(8, 11, -2, 2, 25, 25, "skin_moss")

        # Subtle pale-sage voxel skin mottling ONLY on character's LEFT shoulder (+X)!
        if side_name == "leftArm":
            # Crisp blocky organic patches on outer/top/front/back of LEFT deltoid (NO checkerboard!)
            vc.fill("leftArm", 12, 12, -1, 1, 28, 29, "skin_mottle")
            vc.fill("leftArm", 11, 11, -2, 0, 30, 30, "skin_mottle")
            vc.fill("leftArm", 12, 12,  1, 2, 26, 27, "skin_mottle")
            vc.fill("leftArm", 10, 11,  3, 3, 28, 29, "skin_mottle")
            vc.fill("leftArm", 10, 11, -3, -3, 28, 29, "skin_mottle")

        # Muscular upper arm angled slightly outward (x = 9..12, z = 20..24) -> 2-voxel air gap from torso (x<=6)!
        fill_arm(9, 12, -3, 2, 20, 24, "skin_sage")
        fill_arm(9,  9, -2, 2, 20, 24, "skin_moss")

        # Thick brown leather wrist bracer (x = 9..13, z = 15..19)
        fill_arm(9, 13, -3, 3, 15, 19, "leather_tan")
        fill_arm(9, 13, -3, 3, 19, 19, "leather_dark")  # upper cuff trim
        fill_arm(9, 13, -3, 3, 15, 15, "leather_dark")  # lower cuff trim

        # Chunky voxel fist (x = 10..13, z = 10..14)
        fill_arm(10, 13, -3, 2, 10, 14, "skin_sage")
        fill_arm(10, 13, -3, 2, 10, 10, "skin_moss")
        # Curled thumb on inner-front side
        fill_arm(9, 9, -3, -1, 11, 13, "skin_sage")
        # Knuckle shadow groove
        fill_arm(10, 12, -3, -3, 11, 11, "skin_moss")

    # =========================================================================
    # 5. LEGS & BARE 3-TOED FEET (leftLeg at +X, rightLeg at -X, grounded Z=0)
    # =========================================================================
    for side_name, sx in (("leftLeg", 1), ("rightLeg", -1)):
        def fill_leg(lx0: int, lx1: int, y0: int, y1: int, z0: int, z1: int, col: str) -> None:
            x0, x1 = sorted((lx0 * sx, lx1 * sx))
            vc.fill(side_name, x0, x1, y0, y1, z0, z1, col)

        # Clean air gap between left & right legs: legs occupy x = ±2..±6 (gap at x = -1..+1!)
        # Thigh & knee column (z = 5..14; upper z = 11..14 sits neatly inside hollow loincloth shell)
        fill_leg(3, 6, -3, 3, 5, 14, "skin_sage")
        fill_leg(3, 3, -2, 2, 5, 13, "skin_moss")  # inner leg shade
        fill_leg(3, 6,  3, 3, 5, 12, "skin_moss")  # calf shade
        # Knee highlight block
        fill_leg(4, 5, -3, -3, 8, 9, "skin_sage")

        # Brown leather ankle cuffs (z = 2..4)
        fill_leg(2, 7, -3, 3, 2, 4, "leather_tan")
        fill_leg(2, 7, -3, 3, 4, 4, "leather_dark")
        fill_leg(2, 7, -3, 3, 2, 2, "leather_dark")

        # Grounded flat bare 3-toed voxel feet (z = 0..1 -> Z_min = 0.000m!)
        fill_leg(2, 7, -4, 3, 0, 1, "skin_sage")
        fill_leg(2, 7,  3, 3, 0, 1, "skin_moss")  # heel shade
        # 3 crisp blocky forward-pointing toes at y = -5, z = 0..1
        for toe_x in (2, 4, 6):
            fill_leg(toe_x, toe_x, -5, -5, 0, 1, "skin_sage")
        # Dark toe-gap shadows at y = -4
        for gap_x in (3, 5):
            fill_leg(gap_x, gap_x, -4, -4, 0, 1, "skin_deep")

    # =========================================================================
    # 6. WEAPON: IRON-BOUND VOXEL WAR CLUB (local upright grid, then posed in right hand)
    # =========================================================================
    w_vc = VoxelCanvas(COLOR_INDEX)
    # Local coords: (0, 0, 0) = grip center inside right fist!
    # +Z = toward pommel (up-inward), -Z = toward heavy club barrel & crown (down-outward)!
    # Pommel cap (z = +4..+6)
    w_vc.fill("weapon", -1, 1, -1, 1, 4, 6, "steel_slate")
    w_vc.fill("weapon", -1, 1, -1, 1, 6, 6, "steel_glint")
    w_vc.fill("weapon", -1, 1, -1, 1, 4, 4, "steel_dark")

    # Wooden haft + dark leather wrapped grip (z = -2..+3)
    w_vc.fill("weapon", -1, 0, -1, 0, -2, 3, "wood_mahog")
    w_vc.fill("weapon", -1, 0, -1, 0, -1, 2, "leather_dark")
    w_vc.set("weapon", -1, -1,  1, "leather_tan")
    w_vc.set("weapon",  0, -1,  0, "leather_tan")

    # Tapered wood collar transition (z = -4..-3)
    w_vc.fill("weapon", -2, 1, -2, 1, -4, -3, "wood_mahog")
    w_vc.fill("weapon", -2, 1, -2, 1, -3, -3, "wood_dark")

    # Massive stepped mahogany war club barrel (z = -13..-5) — chunky & clears ground Z=0 cleanly!
    w_vc.fill("weapon", -2, 1, -2, 1, -13, -5, "wood_mahog")
    w_vc.fill("weapon", -3, 2, -2, 1, -12, -6, "wood_mahog")
    w_vc.fill("weapon", -2, 1, -3, 2, -12, -6, "wood_mahog")
    for cx in (-2, 1):
        for cy in (-2, 1):
            w_vc.fill("weapon", cx, cx, cy, cy, -12, -6, "wood_dark")

    # Twin riveted slate-steel iron bands encircling barrel (z = -7..-6 and z = -12..-11)
    for zb in (-7, -12):
        w_vc.fill("weapon", -3, 2, -3, 2, zb, zb + 1, "steel_slate")
        for cx in (-3, 2):
            for cy in (-3, 2):
                w_vc.clear("weapon", cx, cx, cy, cy, zb, zb + 1)
        for r_pos in ((-3, -1), (-3, 0), (2, -1), (2, 0), (-1, -3), (0, -3), (-1, 2), (0, 2)):
            w_vc.set("weapon", r_pos[0], r_pos[1], zb + 1, "steel_glint")
        w_vc.set("weapon", -4, -1, zb, "steel_glint")
        w_vc.set("weapon",  3,  0, zb, "steel_glint")
        w_vc.set("weapon", -1, -4, zb, "steel_glint")
        w_vc.set("weapon",  0,  3, zb, "steel_glint")

    # Chunky pyramidal slate-steel studs protruding from all 4 sides between the bands (z = -10..-8)
    for zs in (-8, -10):
        w_vc.fill("weapon", -4, -4, -1, 0, zs, zs, "steel_slate")
        w_vc.set("weapon",  -4, -1, zs, "steel_glint")
        w_vc.fill("weapon",  3,  3, -1, 0, zs, zs, "steel_slate")
        w_vc.set("weapon",   3,  0, zs, "steel_glint")
        w_vc.fill("weapon", -1,  0, -4, -4, zs, zs, "steel_slate")
        w_vc.set("weapon",  -1, -4, zs, "steel_glint")
        w_vc.fill("weapon", -1,  0,  3,  3, zs, zs, "steel_slate")
        w_vc.set("weapon",   0,  3, zs, "steel_glint")

    # Stepped iron crown cap at far end of club (z = -14..-13)
    w_vc.fill("weapon", -2, 1, -2, 1, -13, -13, "steel_slate")
    w_vc.fill("weapon", -1, 0, -1, 0, -14, -14, "steel_glint")

    return vc, w_vc.parts["weapon"]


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
    weapon_voxels: dict[tuple[int, int, int], int],
    mats: list[bpy.types.Material],
    asset_col: bpy.types.Collection,
) -> tuple[bpy.types.Object, dict[str, list[int]], Vector, Vector]:
    """Build single unified flat-shaded voxel mesh with exact per-part vertex index ranges."""
    mesh = bpy.data.meshes.new("Mesh_Enemy_Grunt")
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

    # Greedy-mesh weapon cleanly in local orthogonal voxel space, then place rigidly in RIGHT hand (-X)
    # Grip pivot sits cleanly inside right fist: x=-11.5*v, y=-0.5*v, z=12.5*v
    w_verts, w_faces, w_uvs, w_mats = greedy_mesh_part(weapon_voxels, VOXEL, COL_TO_MAT, PALETTE_WIDTH)
    weapon_grip_world = Vector((-11.5 * VOXEL, -0.5 * VOXEL, 12.5 * VOXEL))
    # Angle club outward (-X, +36 deg around Y) and slightly forward (-Y, -16 deg around X)
    # Ensures club crown sits cleanly above Z=0.0m (around Z~0.04m) and matches character_6view.jpg!
    weapon_rot = Euler((math.radians(-16.0), math.radians(36.0), 0.0), "XYZ").to_matrix().to_4x4()
    weapon_xform = Matrix.Translation(weapon_grip_world) @ weapon_rot

    w_bm_verts = [bm.verts.new(weapon_xform @ Vector(co)) for co in w_verts]
    part_vert_indices["weapon"] = list(range(vert_cursor, vert_cursor + len(w_verts)))
    vert_cursor += len(w_verts)

    for f_idx, (i0, i1, i2, i3) in enumerate(w_faces):
        try:
            face = bm.faces.new((w_bm_verts[i0], w_bm_verts[i1], w_bm_verts[i2], w_bm_verts[i3]))
        except ValueError:
            continue
        face.smooth = False
        face.material_index = w_mats[f_idx]
        uv_co = w_uvs[f_idx]
        for loop in face.loops:
            loop[uv_layer].uv = uv_co

    weapon_tip_world = weapon_xform @ Vector((0.0, 0.0, -14.0 * VOXEL))

    bm.normal_update()
    bm.to_mesh(mesh)
    bm.free()

    for poly in mesh.polygons:
        poly.use_smooth = False
    mesh.update()

    obj = bpy.data.objects.new("Enemy_Grunt", mesh)
    for mat in mats:
        obj.data.materials.append(mat)
    asset_col.objects.link(obj)
    return obj, part_vert_indices, weapon_grip_world, weapon_tip_world


def build_armature_and_rigid_skin(
    mesh_obj: bpy.types.Object,
    part_vert_indices: dict[str, list[int]],
    weapon_grip: Vector,
    weapon_tip: Vector,
    asset_col: bpy.types.Collection,
) -> bpy.types.Object:
    """Create canonical 9-bone Armature and bind with ARMATURE_NAME (Empty Groups, weight=1.0)."""
    arm_data = bpy.data.armatures.new("Armature_Enemy_Grunt")
    arm_obj = bpy.data.objects.new("Armature_Enemy_Grunt", arm_data)
    asset_col.objects.link(arm_obj)

    bpy.ops.object.select_all(action="DESELECT")
    arm_obj.select_set(True)
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode="EDIT")

    eb = arm_data.edit_bones

    def add_bone(
        name: str,
        head: tuple[float, float, float] | Vector,
        tail: tuple[float, float, float] | Vector,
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

    add_bone("root",     (0.0,    0.0, 0.00), (0.0,    0.0, 0.24), None, deform=False)
    add_bone("pelvis",   (0.0,    0.0, 0.45), (0.0,    0.0, 0.57), "root", deform=True)
    add_bone("torso",    (0.0,    0.0, 0.57), (0.0,    0.0, 0.96), "pelvis", deform=True)
    add_bone("head",     (0.0,    0.0, 0.96), (0.0,    0.0, 1.44), "torso", deform=True)
    add_bone("leftArm",  (0.24,   0.0, 0.87), (0.34,  -0.02, 0.36), "torso", deform=True)
    add_bone("rightArm", (-0.24,  0.0, 0.87), (-0.34, -0.02, 0.36), "torso", deform=True)
    add_bone("weapon",   weapon_grip,         weapon_tip,          "rightArm", deform=True)
    add_bone("leftLeg",  (0.135,  0.0, 0.45), (0.135,  0.0, 0.03), "pelvis", deform=True)
    add_bone("rightLeg", (-0.135, 0.0, 0.45), (-0.135, 0.0, 0.03), "pelvis", deform=True)

    bpy.ops.object.mode_set(mode="OBJECT")

    # Apply transforms before skinning
    bpy.ops.object.select_all(action="DESELECT")
    mesh_obj.select_set(True)
    arm_obj.select_set(True)
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

    # Bind With Empty Groups (NEVER Automatic Weights)
    bpy.ops.object.parent_set(type="ARMATURE_NAME")

    for part_name, v_indices in part_vert_indices.items():
        vg = mesh_obj.vertex_groups.get(part_name)
        if vg is None:
            vg = mesh_obj.vertex_groups.new(name=part_name)
        vg.add(v_indices, 1.0, "REPLACE")

    return arm_obj


def build_actions_and_nla_moves(arm_obj: bpy.types.Object) -> None:
    """
    Build 7 discrete Actions (id_type='OBJECT') & 4 NLA Move tracks:
    move_idle, move_walk, move_basic_attack (windup->strike->recoil->recover), move_hit.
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

    # 1) action_idle (1..24, heavy breathing & war club heft — keys ALL bones at rest on frame 1 & 24!)
    act_idle = create_action(
        "action_idle",
        {
            1:  {"pelvis": ((0, 0, 0.0), (0, 0, 0)), "torso": (None, (0, 0, 0)), "head": (None, (0, 0, 0)), "leftArm": (None, (0, 0, 0)), "rightArm": (None, (0, 0, 0)), "weapon": (None, (0, 0, 0)), "leftLeg": (None, (0, 0, 0)), "rightLeg": (None, (0, 0, 0))},
            12: {"pelvis": ((0, 0, 0.02), (0, 0, 0)), "torso": (None, (4, 0, 0)), "head": (None, (-3, 0, 2)), "leftArm": (None, (4, 0, -4)), "rightArm": (None, (-6, 0, 4)), "weapon": (None, (-5, 0, 0)), "leftLeg": (None, (0, 0, 0)), "rightLeg": (None, (0, 0, 0))},
            24: {"pelvis": ((0, 0, 0.0), (0, 0, 0)), "torso": (None, (0, 0, 0)), "head": (None, (0, 0, 0)), "leftArm": (None, (0, 0, 0)), "rightArm": (None, (0, 0, 0)), "weapon": (None, (0, 0, 0)), "leftLeg": (None, (0, 0, 0)), "rightLeg": (None, (0, 0, 0))},
        },
    )

    # 2) action_walk (1..24, heavy lumbering orc stride)
    act_walk = create_action(
        "action_walk",
        {
            1:  {"pelvis": ((0, 0, 0.0), (0, 3, 4)),   "torso": (None, (6, -4, -6)), "head": (None, (-3, 0, 3)),  "leftLeg": (None, (24, 0, 0)),  "rightLeg": (None, (-22, 0, 0)), "leftArm": (None, (-18, 0, 0)), "rightArm": (None, (16, 0, 0))},
            7:  {"pelvis": ((0, 0, 0.03), (0, 0, 0)),  "torso": (None, (3, 0, 0)),   "head": (None, (-2, 0, 0)),  "leftLeg": (None, (0, 0, 0)),   "rightLeg": (None, (0, 0, 0)),   "leftArm": (None, (0, 0, 0)),   "rightArm": (None, (0, 0, 0))},
            13: {"pelvis": ((0, 0, 0.0), (0, -3, -4)), "torso": (None, (6, 4, 6)),   "head": (None, (-3, 0, -3)), "leftLeg": (None, (-22, 0, 0)), "rightLeg": (None, (24, 0, 0)),  "leftArm": (None, (18, 0, 0)),  "rightArm": (None, (-16, 0, 0))},
            19: {"pelvis": ((0, 0, 0.03), (0, 0, 0)),  "torso": (None, (3, 0, 0)),   "head": (None, (-2, 0, 0)),  "leftLeg": (None, (0, 0, 0)),   "rightLeg": (None, (0, 0, 0)),   "leftArm": (None, (0, 0, 0)),   "rightArm": (None, (0, 0, 0))},
            24: {"pelvis": ((0, 0, 0.0), (0, 3, 4)),   "torso": (None, (6, -4, -6)), "head": (None, (-3, 0, 3)),  "leftLeg": (None, (24, 0, 0)),  "rightLeg": (None, (-22, 0, 0)), "leftArm": (None, (-18, 0, 0)), "rightArm": (None, (16, 0, 0))},
        },
    )

    # 3) action_windup (1..8, hoist war club overhead & coil torso)
    act_windup = create_action(
        "action_windup",
        {
            1: {"torso": (None, (0, 0, 0)), "rightArm": (None, (0, 0, 0)), "weapon": (None, (0, 0, 0)), "leftArm": (None, (0, 0, 0)), "head": (None, (0, 0, 0))},
            8: {"torso": (None, (-12, 0, -20)), "rightArm": (None, (-115, 0, -15)), "weapon": (None, (-20, 0, 0)), "leftArm": (None, (20, 0, 12)), "head": (None, (6, 0, 14))},
        },
    )

    # 4) action_strike (1..6, crushing downward club smash)
    act_strike = create_action(
        "action_strike",
        {
            1: {"torso": (None, (-12, 0, -20)), "rightArm": (None, (-115, 0, -15)), "weapon": (None, (-20, 0, 0)), "leftArm": (None, (20, 0, 12)), "head": (None, (6, 0, 14))},
            6: {"torso": (None, (22, 0, 24)),   "rightArm": (None, (62, 0, 14)),    "weapon": (None, (25, 0, 0)),  "leftArm": (None, (-30, 0, -14)), "head": (None, (-8, 0, -14))},
        },
    )

    # 5) action_recoil (1..6, absorb smash impact)
    act_recoil = create_action(
        "action_recoil",
        {
            1: {"torso": (None, (22, 0, 24)), "rightArm": (None, (62, 0, 14)), "weapon": (None, (25, 0, 0)), "pelvis": ((0, 0, 0.0), None)},
            6: {"torso": (None, (12, 0, 14)), "rightArm": (None, (38, 0, 8)),  "weapon": (None, (10, 0, 0)), "pelvis": ((0, 0, -0.035), None)},
        },
    )

    # 6) action_recover (1..10, return to neutral A-pose)
    act_recover = create_action(
        "action_recover",
        {
            1:  {"torso": (None, (12, 0, 14)), "rightArm": (None, (38, 0, 8)), "weapon": (None, (10, 0, 0)), "leftArm": (None, (-30, 0, -14)), "head": (None, (-8, 0, -14)), "pelvis": ((0, 0, -0.035), None)},
            10: {"torso": (None, (0, 0, 0)),   "rightArm": (None, (0, 0, 0)),  "weapon": (None, (0, 0, 0)),  "leftArm": (None, (0, 0, 0)),     "head": (None, (0, 0, 0)),     "pelvis": ((0, 0, 0.0), None)},
        },
    )

    # 7) action_hit (1..8, stagger knockback reaction)
    act_hit = create_action(
        "action_hit",
        {
            1: {"pelvis": ((0, 0, 0.0), (0, 0, 0)),    "torso": (None, (0, 0, 0)),     "head": (None, (0, 0, 0)),   "leftArm": (None, (0, 0, 0)),   "rightArm": (None, (0, 0, 0))},
            3: {"pelvis": ((0, 0.05, -0.02), (-8, 0, 0)), "torso": (None, (-18, 0, 10)), "head": (None, (-14, 0, -8)), "leftArm": (None, (-24, 0, -14)), "rightArm": (None, (-20, 0, 14))},
            8: {"pelvis": ((0, 0, 0.0), (0, 0, 0)),    "torso": (None, (0, 0, 0)),     "head": (None, (0, 0, 0)),   "leftArm": (None, (0, 0, 0)),   "rightArm": (None, (0, 0, 0))},
        },
    )

    anim_data.action = None
    clear_pose()
    bpy.ops.object.mode_set(mode="OBJECT")

    # Assemble NLA Move Tracks
    track_hit = anim_data.nla_tracks.new()
    track_hit.name = "move_hit"
    st_hit = track_hit.strips.new(act_hit.name, 1, act_hit)
    st_hit.action_frame_start = 1
    st_hit.action_frame_end = 8

    track_attack = anim_data.nla_tracks.new()
    track_attack.name = "move_basic_attack"
    cursor = 1
    for act, length in ((act_windup, 8), (act_strike, 6), (act_recoil, 6), (act_recover, 10)):
        strip = track_attack.strips.new(act.name, cursor, act)
        strip.action_frame_start = 1
        strip.action_frame_end = length
        cursor += length

    track_walk = anim_data.nla_tracks.new()
    track_walk.name = "move_walk"
    st_walk = track_walk.strips.new(act_walk.name, 1, act_walk)
    st_walk.action_frame_start = 1
    st_walk.action_frame_end = 24

    track_idle = anim_data.nla_tracks.new()
    track_idle.name = "move_idle"
    st_idle = track_idle.strips.new(act_idle.name, 1, act_idle)
    st_idle.action_frame_start = 1
    st_idle.action_frame_end = 24

    # Leave move_idle active, others muted for crisp neutral rest viewport
    for tr in anim_data.nla_tracks:
        tr.mute = tr.name != "move_idle"

    bpy.context.scene.frame_start = 1
    bpy.context.scene.frame_end = 30
    bpy.context.scene.frame_set(1)


def build_reference_plates_and_stage(ref_dir: str) -> None:
    """Embed cropped orthographic Image Empties in REF_Turnaround + Synergy TD lighting stage."""
    plates = [
        ("REF_Front", "ref_front.png", (0.0,  1.2, 0.72), (90.0, 0.0,    0.0), 1.46),
        ("REF_Back",  "ref_back.png",  (0.0, -1.2, 0.72), (90.0, 0.0,  180.0), 1.46),
        ("REF_Left",  "ref_left.png",  (-1.2, 0.0, 0.72), (90.0, 0.0,   90.0), 1.46),
        ("REF_Right", "ref_right.png", (1.2,  0.0, 0.72), (90.0, 0.0,  -90.0), 1.46),
        ("REF_Top",   "ref_top.png",   (0.0,  0.0, -0.05), (0.0, 0.0,    0.0), 1.15),
    ]
    setup_orthographic_ref_empties(ref_dir, plates, collection_name="REF_Turnaround")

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

    # 3-point studio lighting
    sun_data = bpy.data.lights.new("Key_Sun", type="SUN")
    sun_data.energy = 3.6
    sun_data.color = (1.0, 0.97, 0.92)
    sun = bpy.data.objects.new("Key_Sun", sun_data)
    sun.location = (4.0, -5.0, 7.0)
    sun.rotation_euler = (math.radians(46), math.radians(10), math.radians(32))
    stage_col.objects.link(sun)

    fill_data = bpy.data.lights.new("Fill_Area", type="AREA")
    fill_data.energy = 160.0
    fill_data.size = 6.0
    fill_data.color = (0.85, 0.92, 1.0)
    fill = bpy.data.objects.new("Fill_Area", fill_data)
    fill.location = (-4.5, -4.0, 3.5)
    fill.rotation_euler = (Vector((0, 0, 0.72)) - fill.location).to_track_quat("-Z", "Y").to_euler()
    stage_col.objects.link(fill)

    rim_data = bpy.data.lights.new("Rim_Area", type="AREA")
    rim_data.energy = 120.0
    rim_data.size = 4.0
    rim_data.color = (1.0, 0.92, 0.80)
    rim = bpy.data.objects.new("Rim_Area", rim_data)
    rim.location = (0.0, 4.5, 3.0)
    rim.rotation_euler = (Vector((0, 0, 0.75)) - rim.location).to_track_quat("-Z", "Y").to_euler()
    stage_col.objects.link(rim)

    world = bpy.context.scene.world
    if world is None:
        world = bpy.data.worlds.new("World")
        bpy.context.scene.world = world
    if world.node_tree:
        bg = next((n for n in world.node_tree.nodes if n.type == "BACKGROUND"), None)
        if bg is not None:
            bg.inputs["Color"].default_value = (0.12, 0.15, 0.21, 1.0)
            bg.inputs["Strength"].default_value = 0.95

    cam_data = bpy.data.cameras.new("Camera_Hero_34")
    cam_data.lens = 50.0
    cam = bpy.data.objects.new("Camera_Hero_34", cam_data)
    cam.location = (1.85, -2.85, 1.60)
    cam.rotation_euler = (Vector((0.0, 0.0, 0.72)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    stage_col.objects.link(cam)
    bpy.context.scene.camera = cam


def configure_viewport_shading() -> None:
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                for space in area.spaces:
                    if space.type == "VIEW_3D":
                        space.shading.type = "MATERIAL"


def export_asset_glb(arm_obj: bpy.types.Object, mesh_obj: bpy.types.Object, glb_path: str) -> None:
    """Export Armature + SkinnedMesh + all NLA tracks to glTF 2.0 binary (.glb)."""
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
    for pb in arm_obj.pose.bones:
        pb.location = (0.0, 0.0, 0.0)
        pb.rotation_euler = (0.0, 0.0, 0.0)
        pb.scale = (1.0, 1.0, 1.0)
    bpy.context.scene.frame_set(1)
    bpy.context.view_layer.update()


def render_turnaround_sheet(out_dir: str) -> list[str]:
    """Render 5 orthographic views (Front, Left, Back, Right, Top) + 3/4 Hero view via Eevee."""
    os.makedirs(out_dir, exist_ok=True)
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = 560
    scene.render.resolution_y = 680
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"

    pad = bpy.data.objects.get("SynergyTD_BuildPad_115cm")
    if pad:
        pad.hide_render = True

    cam_data = bpy.data.cameras.new("Camera_Turnaround_Tmp")
    cam_obj = bpy.data.objects.new("Camera_Turnaround_Tmp", cam_data)
    bpy.context.scene.collection.objects.link(cam_obj)
    prev_cam = scene.camera
    scene.camera = cam_obj

    center = Vector((-0.04, 0.0, 0.72))
    shots = [
        ("01_front.png", "ORTHO", 1.85, (-0.04, -3.5, 0.72), center),
        ("02_left.png",  "ORTHO", 1.85, (3.5,   0.0,  0.72), Vector((0.0, 0.0, 0.72))),
        ("03_back.png",  "ORTHO", 1.85, (-0.04, 3.5,  0.72), center),
        ("04_right.png", "ORTHO", 1.85, (-3.5,  0.0,  0.72), Vector((0.0, 0.0, 0.72))),
        ("05_top.png",   "ORTHO", 1.60, (-0.04, -0.01, 4.0), Vector((-0.04, 0.0, 0.72))),
        ("06_hero34.png","PERSP", 48.0, (1.70, -2.50, 1.50), Vector((-0.04, 0.0, 0.72))),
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
    if pad:
        pad.hide_render = False
    return paths


def parse_args() -> argparse.Namespace:
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--blend", default="/Users/apple/game-builder/assets/blender/enemies/enemy_grunt.blend")
    p.add_argument("--glb", default="/Users/apple/game-builder/public/assets/models/enemy_grunt.glb")
    p.add_argument("--palette", default="/Users/apple/game-builder/assets/textures/pal_enemy_grunt.png")
    p.add_argument("--ref-dir", default="/Users/apple/game-builder/assets/references/enemy_grunt")
    p.add_argument("--render-dir", default="/Users/apple/game-builder/assets/references/enemy_grunt/renders_3d")
    return p.parse_args(argv)


def main() -> None:
    args = parse_args()
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always", DeprecationWarning)

        reset_scene()
        bpy.context.scene.unit_settings.system = "METRIC"
        bpy.context.scene.unit_settings.scale_length = 1.0

        write_palette_png(args.palette, PALETTE, PALETTE_WIDTH)
        asset_col = get_or_create_collection("ENEMY_Grunt")

        vc, weapon_voxels = sculpt_enemy_grunt()
        mats = create_pbr_palette_materials(
            args.palette,
            [
                ("Mat_Enemy_Grunt_Voxel", 0.80, 0.05, 0.25, 0.0),
                ("Mat_Enemy_Grunt_Metal", 0.34, 0.78, 0.50, 0.0),
            ],
            image_name="Pal_Enemy_Grunt.png",
        )

        mesh_obj, part_vert_indices, weapon_grip, weapon_tip = build_skinned_mesh(
            vc, weapon_voxels, mats, asset_col
        )
        arm_obj = build_armature_and_rigid_skin(
            mesh_obj, part_vert_indices, weapon_grip, weapon_tip, asset_col
        )
        build_actions_and_nla_moves(arm_obj)
        build_reference_plates_and_stage(args.ref_dir)

        bpy.ops.file.pack_all()
        configure_viewport_shading()

        export_asset_glb(arm_obj, mesh_obj, args.glb)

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
        total_voxels = sum(len(v) for v in vc.parts.values()) + len(weapon_voxels)
        glb_size = os.path.getsize(args.glb)

        print(
            f"ENEMY_GRUNT_BUILT voxels={total_voxels} triangles={tri_count} "
            f"dims_m={dims} z_min={min(zs):.4f} glb_bytes={glb_size} warnings={len(caught)}"
        )
        for w in caught:
            print("  WARN:", w.filename, w.lineno, w.message)


if __name__ == "__main__":
    main()
