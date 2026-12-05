#!/usr/bin/env python3
"""
Procedural Voxel Sculpt, Rig, NLA Moves, REF_Turnaround, Eevee 6-View Render & GLB Exporter
Asset: enemy_armored — Giáp Nặng (Faceted Bone-Steel Juggernaut)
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

VOXEL = 0.032  # 52 voxels tall -> ~1.664m
PALETTE_WIDTH = 32

# Palette entries: (name, (R, G, B, A), material_slot_index)
# Material slots: 0 = Matte (Bone/Leather/Cloth/Horn), 1 = Metal (Iron/Slate-Steel/Blade Edge)
PALETTE: list[tuple[str, tuple[int, int, int, int], int]] = [
    ("iron_dark",     (0x26, 0x2F, 0x3A, 255), 1),  # #262F3A Charcoal Forged Iron
    ("socket_dark",   (0x1E, 0x25, 0x2D, 255), 0),  # #1E252D Hollow Socket Charcoal
    ("leather_dark",  (0x3B, 0x2D, 0x26, 255), 0),  # #3B2D26 Charred War Leather
    ("leather_brown", (0x5C, 0x3C, 0x2A, 255), 0),  # #5C3C2A Saddle Harness Brown
    ("leather_mid",   (0x7A, 0x56, 0x3E, 255), 0),  # #7A563E Highlighted Harness / Arm Wrap
    ("steel_dark",    (0x47, 0x55, 0x69, 255), 1),  # #475569 Tempered Gunmetal Plate
    ("steel_mid",     (0x64, 0x74, 0x8B, 255), 1),  # #64748B Synergy Slate Steel
    ("steel_light",   (0x94, 0xA3, 0xB8, 255), 1),  # #94A3B8 Steel Bevel Highlight
    ("horn_iron",     (0x3A, 0x46, 0x52, 255), 0),  # #3A4652 Dark Bull-Horn Iron
    ("horn_tip",      (0x52, 0x60, 0x6E, 255), 0),  # #52606E Horn Ridge Highlight
    ("bone_shadow",   (0xC7, 0xBC, 0xA3, 255), 0),  # #C7BCA3 Lower Jaw / Recessed Bone
    ("bone_mid",      (0xD8, 0xCF, 0xB8, 255), 0),  # #D8CFB8 Pauldron Bone Plate
    ("bone_ivory",    (0xE8, 0xDF, 0xC8, 255), 0),  # #E8DFC8 Weathered Ivory Bone
    ("chalk_edge",    (0xF8, 0xFA, 0xFC, 255), 1),  # #F8FAFC Razor Steel Edge / Spike Tip
    ("bone_crown",    (0xF8, 0xFA, 0xFC, 255), 0),  # #F8FAFC Matte Chalk Crown Highlight
    ("kilt_orange",   (0xC8, 0x64, 0x20, 255), 0),  # #C86420 Tattered Burnt Orange
    ("kilt_shadow",   (0x9A, 0x45, 0x14, 255), 0),  # #9A4514 Burnt Orange Fold Shadow
    ("kilt_bright",   (0xE0, 0x7A, 0x30, 255), 0),  # #E07A30 Burnt Orange Highlight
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
    """Rasterize a crisp tapered voxel spike along an arbitrary 3D direction."""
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


def sculpt_enemy_armored() -> VoxelCanvas:
    """
    Sculpt Faceted Bone-Steel Juggernaut matching enemy_armored/character_6view.jpg & weapon_3view.jpg.
    -Y Front, +Y Back, +X Character Left, -X Character Right, Z=0 Grounded.
    Total height: z = 0..51 -> 52 * 0.032 = 1.664m.
    """
    vc = VoxelCanvas(COLOR_INDEX)

    # =========================================================================
    # 1. LEGS (leftLeg at +X: x=2..7, rightLeg at -X: x=-7..-2, air gap x=-1..1)
    # =========================================================================
    for side, part in ((1, "leftLeg"), (-1, "rightLeg")):
        def sx(local_x: int) -> int:
            return side * local_x

        def fill_leg(lx0: int, lx1: int, y0: int, y1: int, z0: int, z1: int, col: str) -> None:
            xa, xb = sorted((sx(lx0), sx(lx1)))
            vc.fill(part, xa, xb, y0, y1, z0, z1, col)

        # Heavy wide charcoal-iron sabaton boots (z = 0..4)
        fill_leg(2, 7, -4, 3, 0, 1, "socket_dark")     # grounded heavy sole
        fill_leg(2, 7, -4, 3, 1, 2, "iron_dark")       # boot base
        fill_leg(2, 7, -3, 3, 2, 4, "iron_dark")       # ankle armor
        fill_leg(3, 6, -5, -4, 0, 1, "iron_dark")      # protruding armored toe cap
        fill_leg(3, 6, -4, -4, 2, 2, "steel_dark")     # toe bevel plate
        fill_leg(2, 7, 3, 3, 1, 3, "iron_dark")        # boot heel block

        # Flared slate-steel shin greaves (z = 5..12)
        fill_leg(2, 6, -2, 2, 5, 12, "iron_dark")      # inner calf/shin core
        fill_leg(2, 7, -3, 2, 5, 11, "steel_dark")     # outer gunmetal greave shell
        fill_leg(3, 6, -3, -3, 5, 12, "steel_mid")     # front beveled shin plate
        fill_leg(4, 5, -4, -4, 6, 11, "steel_light")   # crisp vertical front shin ridge
        fill_leg(7, 7, -2, 1, 6, 11, "steel_mid")      # outer faceted greave wing
        # Ankle collar flare
        fill_leg(2, 7, -3, 3, 4, 5, "steel_dark")

        # Angular faceted slate-steel knee guard (z = 11..15)
        fill_leg(2, 7, -4, 1, 12, 14, "steel_mid")
        fill_leg(3, 6, -5, -4, 12, 14, "steel_light")  # protruding diamond knee crest
        fill_leg(4, 5, -5, -5, 13, 15, "steel_light")  # upward knee point
        # Small outward knee bone-steel spike (seen in Front/Back/Side)
        vc.set(part, sx(8), -1, 14, "bone_mid")
        vc.set(part, sx(8), -1, 15, "bone_ivory")
        vc.set(part, sx(9), -1, 15, "chalk_edge")

        # Charred dark-brown wrapped thighs (z = 14..18)
        fill_leg(2, 6, -2, 2, 14, 18, "leather_dark")
        fill_leg(3, 6, -3, -2, 15, 17, "leather_dark")

    # =========================================================================
    # 2. PELVIS: War-Belt, Front & Back Hex Skull Buckles, Hip Tassets, Battle-Kilt
    # =========================================================================
    # Pelvic core (z = 19..23)
    vc.fill("pelvis", -6, 6, -3, 3, 19, 23, "leather_dark")

    # Thick Saddle Harness Brown war-belt (z = 20..23)
    vc.fill("pelvis", -7, 7, -4, 4, 20, 23, "leather_brown")
    vc.fill("pelvis", -7, 7, -4, -4, 21, 22, "leather_brown")
    # Belt metal rivets along waist
    for bx in (-6, -4, 4, 6):
        vc.set("pelvis", bx, -4, 21, "steel_light")
        vc.set("pelvis", bx, 4, 21, "steel_light")
    for by in (-2, 0, 2):
        vc.set("pelvis", -7, by, 21, "steel_light")
        vc.set("pelvis", 7, by, 21, "steel_light")

    # Front & Back Hexagonal Slate-Steel Skull Buckles (z = 19..25, y = -5 / +5)
    for fy in (-5, 5):
        # Hexagonal gunmetal backing plate
        vc.fill("pelvis", -2, 2, fy, fy, 20, 24, "steel_dark")
        vc.fill("pelvis", -1, 1, fy, fy, 19, 25, "steel_mid")
        # Raised ivory skull relief on buckle
        ofy = fy - 1 if fy < 0 else fy + 1
        vc.fill("pelvis", -1, 1, ofy, ofy, 21, 24, "bone_ivory")
        vc.set("pelvis", 0, ofy, 24, "bone_crown")
        vc.set("pelvis", -1, ofy, 22, "socket_dark")   # skull eye L
        vc.set("pelvis", 1, ofy, 22, "socket_dark")    # skull eye R
        vc.set("pelvis", 0, ofy, 21, "socket_dark")    # nasal cavity
        vc.set("pelvis", -1, ofy, 20, "bone_shadow")   # jaw tooth L
        vc.set("pelvis", 1, ofy, 20, "bone_shadow")    # jaw tooth R

    # Tattered Burnt-Orange Battle-Kilt (front y=-4, back y=+4, asymmetric longer on +X left!)
    # Front kilt panel (z = 10..19, x = -3..3)
    vc.fill("pelvis", -3, 3, -4, -4, 13, 19, "kilt_orange")
    vc.fill("pelvis", -2, 2, -4, -4, 12, 19, "kilt_orange")
    # Vertical fold shading
    vc.fill("pelvis", -2, -2, -4, -4, 13, 18, "kilt_shadow")
    vc.fill("pelvis", 1, 1, -4, -4, 13, 18, "kilt_bright")
    # Twin ivory bone beads hanging under front skull buckle
    vc.set("pelvis", 0, -5, 18, "bone_ivory")
    vc.set("pelvis", 0, -5, 16, "bone_mid")
    # Asymmetric tattered jagged lower hem: longer tail on character's LEFT (+X)
    vc.fill("pelvis", 1, 3, -4, -4, 10, 12, "kilt_orange")
    vc.set("pelvis", 2, -4, 9, "kilt_shadow")
    vc.set("pelvis", 3, -4, 11, "kilt_shadow")
    vc.set("pelvis", -1, -4, 11, "kilt_orange")
    vc.set("pelvis", -3, -4, 12, "kilt_shadow")
    vc.clear("pelvis", 0, 0, -4, -4, 11, 12)           # torn V-slit

    # Back kilt flap (y = +4, asymmetric longer tail on +X left)
    vc.fill("pelvis", -3, 3, 4, 4, 13, 19, "kilt_orange")
    vc.fill("pelvis", -1, -1, 4, 4, 14, 18, "kilt_shadow")
    vc.fill("pelvis", 1, 3, 4, 4, 11, 12, "kilt_orange")
    vc.set("pelvis", 2, 4, 10, "kilt_shadow")
    vc.set("pelvis", -2, 4, 12, "kilt_orange")
    vc.clear("pelvis", 0, 0, 4, 4, 12, 13)

    # Layered Bone & Steel Hip Tassets flanking sides (cleanly outside legs at |x|=7..8, z=15..20)
    for side in (-1, 1):
        xa, xb = sorted((side * 7, side * 8))
        vc.fill("pelvis", xa, xb, -3, 3, 17, 20, "steel_dark")
        vc.fill("pelvis", side * 8, side * 8, -2, 2, 16, 19, "bone_mid")
        # Front/back bone-steel tasset fringes flanking the kilt (x = ±4..±6 at y=±4)
        txa, txb = sorted((side * 4, side * 6))
        vc.fill("pelvis", txa, txb, -4, -4, 16, 19, "steel_dark")
        vc.fill("pelvis", txa, txb, 4, 4, 16, 19, "steel_dark")
        vc.set("pelvis", side * 5, -4, 15, "bone_mid")
        vc.set("pelvis", side * 6, -4, 16, "bone_ivory")
        vc.set("pelvis", side * 5, 4, 15, "bone_mid")
        vc.set("pelvis", side * 7, -2, 15, "steel_mid")
        vc.set("pelvis", side * 7, 2, 15, "steel_mid")

    # =========================================================================
    # 3. TORSO: Charred Core, Ivory Ribcage Cuirass, Spinal Ridge & X-Harness
    # =========================================================================
    # Lower waist taper (z = 24..27)
    vc.fill("torso", -6, 6, -4, 4, 24, 27, "leather_dark")
    # Broad juggernaut chest (z = 28..36)
    vc.fill("torso", -8, 8, -4, 4, 28, 36, "leather_dark")
    # Charcoal iron armored side flanks
    vc.fill("torso", -8, -7, -3, 3, 28, 35, "iron_dark")
    vc.fill("torso", 7, 8, -3, 3, 28, 35, "iron_dark")
    # Upper shoulder trapezius & neck base (z = 36..38)
    vc.fill("torso", -6, 6, -3, 3, 36, 37, "iron_dark")
    vc.fill("torso", -2, 2, -2, 2, 37, 38, "socket_dark")

    # Front Articulated Ivory Bone Ribcage Cuirass (y = -5)
    # Dark recessed cavity behind ribs
    vc.fill("torso", -5, 5, -4, -4, 25, 35, "socket_dark")
    # Central ivory sternum column
    vc.fill("torso", -1, 1, -5, -5, 26, 34, "bone_ivory")
    vc.fill("torso", 0, 0, -5, -5, 29, 34, "bone_crown")
    # 4 pairs of sculpted curved horizontal ivory ribs (z = 26, 28, 30, 32, 34)
    for rz, rlen in ((26, 4), (28, 5), (30, 6), (32, 6), (34, 5)):
        vc.fill("torso", -rlen, -2, -5, -5, rz, rz, "bone_ivory")
        vc.fill("torso", 2, rlen, -5, -5, rz, rz, "bone_ivory")
        # Wrap rib ends around front-sides
        vc.set("torso", -rlen - 1, -4, rz, "bone_mid")
        vc.set("torso", rlen + 1, -4, rz, "bone_mid")
    # Collarbone ridges
    vc.fill("torso", -5, -2, -4, -4, 36, 36, "bone_mid")
    vc.fill("torso", 2, 5, -4, -4, 36, 36, "bone_mid")

    # Back Spinal Vertebrae Ridge (y = +5, z = 26..37)
    for vz in range(26, 38):
        if vz % 2 == 0:
            vc.fill("torso", -1, 1, 5, 5, vz, vz, "bone_ivory")
            vc.set("torso", 0, 6, vz, "bone_mid")
        else:
            vc.set("torso", 0, 5, vz, "bone_shadow")

    # Back Brown Leather Diagonal X-Harness (strong primary strap: left shoulder +X -> right hip -X)
    for step in range(13):
        z_h = 24 + step
        # Primary diagonal strap from left shoulder (+6, z=36) to right hip (-6, z=24)
        x_p = round(-6 + step * 1.0)
        vc.fill("torso", x_p - 1, x_p + 1, 5, 5, z_h, z_h, "leather_brown")
        if step % 3 == 0:
            vc.set("torso", x_p, 5, z_h, "steel_light")
        # Secondary diagonal cross strap (right shoulder -6 -> left hip +6)
        x_s = round(6 - step * 1.0)
        vc.set("torso", x_s, 5, z_h, "leather_brown")
        if x_s + 1 <= 7:
            vc.set("torso", x_s + 1, 5, z_h, "leather_brown")
    # Central rectangular steel harness buckle on upper-mid back (z=29..31, y=+6)
    vc.fill("torso", -1, 1, 6, 6, 29, 31, "steel_mid")
    vc.set("torso", 0, 6, 30, "leather_brown")

    # =========================================================================
    # 4. HEAD: Faceted Ivory Skull Helm & Curved Dark-Iron Bull Horns (z = 38..51)
    # =========================================================================
    # Lower jaw (z = 39..41)
    vc.fill("head", -3, 3, -3, 2, 39, 41, "bone_shadow")
    vc.fill("head", -2, 2, -4, -4, 39, 40, "bone_ivory")
    # Crisp vertical teeth crevices on front jaw
    vc.set("head", -1, -4, 39, "socket_dark")
    vc.set("head", 1, -4, 39, "socket_dark")
    vc.set("head", 0, -4, 40, "bone_crown")

    # Main faceted skull cranium & cheekbones (z = 41..47)
    vc.fill("head", -4, 4, -4, 4, 42, 46, "bone_ivory")
    vc.fill("head", -3, 3, -3, 3, 47, 47, "bone_crown")  # bright chalk top crown highlight
    vc.fill("head", -4, 4, -3, 3, 46, 46, "bone_crown")
    # Side temple shading
    vc.fill("head", -4, -4, -2, 3, 42, 45, "bone_mid")
    vc.fill("head", 4, 4, -2, 3, 42, 45, "bone_mid")
    # Rear skull curve
    vc.fill("head", -3, 3, 4, 4, 41, 46, "bone_mid")

    # Deep angular recessed eye sockets & triangular nasal cavity (y = -4)
    vc.fill("head", -3, -1, -4, -4, 43, 44, "socket_dark")  # right eye socket
    vc.fill("head", 1, 3, -4, -4, 43, 44, "socket_dark")    # left eye socket
    vc.set("head", 0, -4, 42, "socket_dark")                # nose cavity
    vc.set("head", 0, -4, 41, "socket_dark")
    # Brow ridge overhang
    vc.fill("head", -3, 3, -5, -5, 45, 45, "bone_crown")
    # Cheekbone facets
    vc.set("head", -3, -4, 42, "bone_mid")
    vc.set("head", 3, -4, 42, "bone_mid")

    # Symmetric Curved Dark-Iron Bull Horns (smoothly interpolated, zero floating tips!)
    horn_ctrl = [
        (4.0,  0.0, 44.0, 1.35, "leather_dark"),
        (5.5,  0.0, 44.0, 1.30, "leather_dark"),
        (7.2, -0.3, 44.2, 1.25, "horn_iron"),
        (9.0, -0.7, 45.5, 1.15, "horn_iron"),
        (10.0, -1.0, 47.5, 1.05, "horn_iron"),
        (9.8, -1.0, 49.5, 0.88, "horn_tip"),
        (8.6, -1.0, 51.0, 0.72, "steel_light"),
    ]
    for side in (-1, 1):
        for i in range(len(horn_ctrl) - 1):
            x0, y0, z0, r0, c0 = horn_ctrl[i]
            x1, y1, z1, r1, c1 = horn_ctrl[i + 1]
            for s in range(6):
                u = s / 5.0
                hx = x0 + (x1 - x0) * u
                hy = y0 + (y1 - y0) * u
                hz = z0 + (z1 - z0) * u
                rad = r0 + (r1 - r0) * u
                col = c0 if u < 0.5 else c1
                r_int = int(math.ceil(rad))
                for dx in range(-r_int, r_int + 1):
                    for dy in range(-r_int, r_int + 1):
                        for dz in range(-r_int, r_int + 1):
                            if dx * dx + dy * dy + dz * dz <= rad * rad + 0.05:
                                vc.set("head", round(side * (hx + dx)), round(hy + dy), round(hz + dz), col)

    # =========================================================================
    # 5. ARMS: Colossal Spiked Bone-Steel Pauldrons & 3-Spiked Gauntlets
    #    Clean 1-voxel gap from torso (|x| >= 9) for crisp rigid bone rotation!
    # =========================================================================
    for side, part in ((1, "leftArm"), (-1, "rightArm")):
        def sx(local_x: int) -> int:
            return side * local_x

        def fill_arm(lx0: int, lx1: int, y0: int, y1: int, z0: int, z1: int, col: str) -> None:
            xa, xb = sorted((sx(lx0), sx(lx1)))
            vc.fill(part, xa, xb, y0, y1, z0, z1, col)

        # --- Colossal Spiked Bone-and-Slate-Steel Shoulder Pauldron (|x|=9..15, z=30..39) ---
        # Inner/lower slate-steel structural armor rim
        fill_arm(9, 10, -5, 5, 31, 39, "steel_dark")
        fill_arm(9, 10, -5, 5, 35, 39, "steel_mid")
        fill_arm(9, 15, -5, 5, 30, 32, "steel_dark")
        fill_arm(10, 15, -5, 5, 31, 32, "steel_mid")
        # Layered weathered ivory bone dome plate
        fill_arm(10, 14, -4, 4, 32, 38, "bone_mid")
        fill_arm(11, 14, -3, 3, 35, 39, "bone_ivory")
        fill_arm(12, 13, -2, 2, 38, 39, "bone_crown")
        fill_arm(14, 15, -3, 3, 32, 36, "bone_mid")
        # Front & back steel accent edge bands
        fill_arm(11, 14, -5, -5, 31, 33, "steel_mid")
        fill_arm(11, 14, 5, 5, 31, 33, "steel_mid")

        # 3 Bold Conical Outward Spikes on Pauldron (crisp faceted cones, no L-hooks!)
        # Top-outer tall spike
        add_spike(vc, part, (sx(12), 0, 38), (side * 0.58, 0.0, 0.82), 4, 1.45, "bone_mid", "bone_ivory", "chalk_edge")
        # Mid-outer wide spike
        add_spike(vc, part, (sx(14), 0, 36), (side * 0.88, 0.0, 0.48), 4, 1.35, "bone_mid", "bone_ivory", "chalk_edge")
        # Lower-outer spike
        add_spike(vc, part, (sx(14), 0, 33), (side * 0.98, 0.0, 0.18), 3, 1.20, "bone_mid", "bone_ivory", "chalk_edge")
        # Front & back pauldron radial bone studs (for rich Left/Right side profile!)
        add_spike(vc, part, (sx(13), -4, 35), (side * 0.30, -0.94, 0.18), 3, 1.05, "bone_mid", "bone_ivory", "chalk_edge")
        add_spike(vc, part, (sx(13), 4, 35),  (side * 0.30,  0.94, 0.18), 3, 1.05, "bone_mid", "bone_ivory", "chalk_edge")

        # --- Muscular Upper Arm (z = 25..30, angled slightly outward in A-pose) ---
        fill_arm(9, 13, -2, 2, 26, 30, "leather_dark")
        fill_arm(10, 13, -2, 2, 27, 29, "leather_mid")   # leather bicep wrap

        # --- Heavy 3-Spiked Slate-Steel Forearm Gauntlet (z = 19..26) ---
        fill_arm(10, 14, -3, 3, 19, 26, "steel_dark")
        fill_arm(11, 14, -3, 2, 20, 25, "steel_mid")
        fill_arm(12, 14, -3, -3, 20, 25, "steel_light")  # front gauntlet bevel
        fill_arm(14, 14, -1, 1, 20, 25, "steel_light")   # outer ridge
        # 3 Outward Forearm Gauntlet Spikes
        for gz in (20, 23, 25):
            add_spike(vc, part, (sx(14), 0, gz), (side * 0.95, 0.0, 0.25), 3, 0.9, "steel_dark", "steel_mid", "chalk_edge")

        # --- Clenched Dark-Leather Gauntlet Fist (z = 15..19) ---
        fill_arm(10, 13, -3, 2, 16, 19, "leather_dark")
        fill_arm(10, 13, -3, 1, 15, 16, "iron_dark")     # knuckle guard bottom
        fill_arm(11, 13, -3, -3, 16, 18, "leather_brown")

    # =========================================================================
    # 6. WEAPON: Faceted Slate-Steel Battle Axe (gripped in RIGHT hand -X)
    #    Matches weapon_3view.jpg & character_6view.jpg downward-outward pose!
    # =========================================================================
    # Fist grip center: (-11.5, -1.0, 17.0)
    # Shaft axis: from pommel (+Z, +Y, +X slight) down-outward-forward (-X, -Y, -Z)
    grip = Vector((-11.5, -1.0, 17.0))
    d_axe = Vector((-0.44, -0.40, -0.80)).normalized()
    # Blade outward direction perpendicular to shaft (pointing cleanly outward -X)
    b_raw = Vector((-0.92, -0.25, 0.30))
    b_dir = (b_raw - d_axe * b_raw.dot(d_axe)).normalized()
    # Thickness normal perpendicular to both shaft and blade plane
    n_dir = d_axe.cross(b_dir).normalized()

    def set_axe(t: float, r: float, w: float, col: str) -> None:
        p = grip + d_axe * t + b_dir * r + n_dir * w
        vc.set("weapon", round(p.x), round(p.y), max(2, round(p.z)), col)

    # Wooden shaft with diagonal leather grip bands (t = -7 .. +14)
    for ti in range(-14, 29):
        t = ti * 0.5
        is_wrap = -4.5 <= t <= 3.5 and (int(round(t * 1.4)) % 2 == 0)
        col = "leather_dark" if is_wrap else "leather_brown"
        for r in (-0.45, 0.45):
            for w in (-0.45, 0.45):
                set_axe(t, r, w, col)

    # Flared Steel Pommel Cap + Bottom Spur (t = -8.5 .. -6.5)
    for ti in range(-17, -13):
        t = ti * 0.5
        rad = 1.05 if t > -8.0 else 0.7
        for ri in range(-2, 3):
            for wi in range(-2, 3):
                r, w = ri * 0.5, wi * 0.5
                if r * r + w * w <= rad * rad:
                    set_axe(t, r, w, "steel_light" if t < -7.5 else "steel_mid")
    # Small pommel spur on blade side
    set_axe(-7.5, 1.3, 0.0, "steel_light")
    set_axe(-7.0, 1.8, 0.0, "chalk_edge")

    # Bolted Slate-Steel Axe Socket Collar (t = +8.5 .. +13.5)
    for ti in range(17, 28):
        t = ti * 0.5
        for ri in range(-3, 4):
            for wi in range(-3, 4):
                r, w = ri * 0.5, wi * 0.5
                if abs(r) <= 1.25 and abs(w) <= 1.15:
                    col = "steel_dark"
                    if abs(w) >= 0.95 and (abs(t - 10.0) < 0.4 or abs(t - 12.5) < 0.4):
                        col = "steel_light"  # socket rivet bolts
                    set_axe(t, r, w, col)

    # Rear Counterweight Hammer Lug (opposite blade, r = -2.2 .. -1.2, t = 10.0 .. 12.0)
    for ti in range(20, 25):
        t = ti * 0.5
        for ri in range(-4, -2):
            for wi in range(-2, 3):
                set_axe(t, ri * 0.5, wi * 0.45, "steel_mid")

    # Top Faceted Finial Spike at axe crown (t = +13.5 .. +16.5)
    for ti in range(27, 34):
        t = ti * 0.5
        frac = (t - 13.5) / 3.0
        rad = 1.0 * (1.0 - frac * 0.85)
        for ri in range(-2, 3):
            for wi in range(-2, 3):
                r, w = ri * 0.45, wi * 0.45
                if abs(r) + abs(w) <= rad + 0.2:
                    set_axe(t, r, w, "chalk_edge" if frac > 0.45 else "steel_mid")

    # Faceted Crescent Single-Edged Battle Axe Blade (r = +1.0 .. +6.5, sweeping t = +6.0 .. +15.0)
    for ri in range(2, 14):
        r = ri * 0.5  # 1.0 .. 6.5
        t_min = 8.8 - (r - 1.0) * 0.62
        t_max = 13.0 + (r - 1.0) * 0.42
        if r > 5.2:
            shrink = (r - 5.2) * 1.15
            t_min += shrink
            t_max -= shrink
        t_cur = t_min
        while t_cur <= t_max:
            is_cutting_edge = r >= 4.7 or (r >= 3.8 and (t_cur <= t_min + 0.65 or t_cur >= t_max - 0.65))
            if 5.2 <= r <= 6.5 and 13.4 <= t_cur <= 14.1:
                t_cur += 0.45
                continue
            half_w = 0.0 if is_cutting_edge else (0.55 if r < 3.0 else 0.35)
            col = "chalk_edge" if is_cutting_edge else ("steel_mid" if r >= 2.8 else "steel_dark")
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
    mesh = bpy.data.meshes.new("Mesh_Enemy_Armored")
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

    obj = bpy.data.objects.new("Enemy_Armored", mesh)
    for mat in mats:
        obj.data.materials.append(mat)
    asset_col.objects.link(obj)
    return obj, part_vert_indices


def build_armature_and_rigid_skin(
    mesh_obj: bpy.types.Object,
    part_vert_indices: dict[str, list[int]],
    asset_col: bpy.types.Collection,
) -> bpy.types.Object:
    arm_data = bpy.data.armatures.new("Armature_Enemy_Armored")
    arm_obj = bpy.data.objects.new("Armature_Enemy_Armored", arm_data)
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

    # Canonical 9-bone skeleton aligned to VOXEL=0.032m joints
    add_bone("root",     (0.0,    0.0,   0.00), (0.0,    0.0,   0.26), None, deform=False)
    add_bone("pelvis",   (0.0,    0.0,   0.61), (0.0,    0.0,   0.77), "root", deform=True)
    add_bone("torso",    (0.0,    0.0,   0.77), (0.0,    0.0,   1.22), "pelvis", deform=True)
    add_bone("head",     (0.0,    0.0,   1.22), (0.0,    0.0,   1.63), "torso", deform=True)
    add_bone("leftArm",  (0.30,   0.0,   1.09), (0.37,  -0.03,  0.54), "torso", deform=True)
    add_bone("rightArm", (-0.30,  0.0,   1.09), (-0.37, -0.03,  0.54), "torso", deform=True)
    add_bone("weapon",   (-0.37, -0.03,  0.54), (-0.55, -0.22,  0.22), "rightArm", deform=True)
    add_bone("leftLeg",  (0.14,   0.0,   0.61), (0.14,   0.0,   0.03), "pelvis", deform=True)
    add_bone("rightLeg", (-0.14,  0.0,   0.61), (-0.14,  0.0,   0.03), "pelvis", deform=True)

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
    with Blender 5.3 Slotted Actions (id_type='OBJECT').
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

    # 1) action_idle (1..24, heavy menacing breathing stance)
    act_idle = create_action(
        "action_idle",
        {
            1:  {"pelvis": ((0, 0, 0.0), (0, 0, 0)), "torso": (None, (0, 0, 0)), "leftArm": (None, (0, 0, 0)), "rightArm": (None, (0, 0, 0)), "head": (None, (0, 0, 0))},
            12: {"pelvis": ((0, 0, 0.02), (0, 0, 0)), "torso": (None, (3, 0, 0)), "leftArm": (None, (3, 0, -4)), "rightArm": (None, (4, 0, 4)), "head": (None, (-2, 0, 0))},
            24: {"pelvis": ((0, 0, 0.0), (0, 0, 0)), "torso": (None, (0, 0, 0)), "leftArm": (None, (0, 0, 0)), "rightArm": (None, (0, 0, 0)), "head": (None, (0, 0, 0))},
        },
    )

    # 2) action_walk (1..24, heavy armored juggernaut march)
    act_walk = create_action(
        "action_walk",
        {
            1:  {"pelvis": ((0, 0, 0.0), (0, 0, 0)), "torso": (None, (4, 0, 0)), "leftLeg": (None, (0, 0, 0)), "rightLeg": (None, (0, 0, 0)), "leftArm": (None, (0, 0, 0)), "rightArm": (None, (0, 0, 0))},
            6:  {"pelvis": ((0, 0, -0.03), (0, 3, 5)), "torso": (None, (7, -3, -7)), "leftLeg": (None, (-26, 0, 0)), "rightLeg": (None, (22, 0, 0)), "leftArm": (None, (18, 0, 0)), "rightArm": (None, (-14, 0, 0))},
            12: {"pelvis": ((0, 0, 0.015), (0, 0, 0)), "torso": (None, (4, 0, 0)), "leftLeg": (None, (0, 0, 0)), "rightLeg": (None, (0, 0, 0)), "leftArm": (None, (0, 0, 0)), "rightArm": (None, (0, 0, 0))},
            18: {"pelvis": ((0, 0, -0.03), (0, -3, -5)), "torso": (None, (7, 3, 7)), "leftLeg": (None, (22, 0, 0)), "rightLeg": (None, (-26, 0, 0)), "leftArm": (None, (-18, 0, 0)), "rightArm": (None, (14, 0, 0))},
            24: {"pelvis": ((0, 0, 0.0), (0, 0, 0)), "torso": (None, (4, 0, 0)), "leftLeg": (None, (0, 0, 0)), "rightLeg": (None, (0, 0, 0)), "leftArm": (None, (0, 0, 0)), "rightArm": (None, (0, 0, 0))},
        },
    )

    # 3) action_windup (1..10, heave battle axe back & high)
    act_windup = create_action(
        "action_windup",
        {
            1:  {"torso": (None, (0, 0, 0)), "rightArm": (None, (0, 0, 0)), "leftArm": (None, (0, 0, 0)), "weapon": (None, (0, 0, 0)), "head": (None, (0, 0, 0))},
            10: {"torso": (None, (-10, 0, -26)), "rightArm": (None, (-82, 0, -16)), "leftArm": (None, (20, 0, 14)), "weapon": (None, (-18, 0, 0)), "head": (None, (5, 0, 16))},
        },
    )

    # 4) action_strike (1..6, crushing downward axe cleave)
    act_strike = create_action(
        "action_strike",
        {
            1: {"torso": (None, (-10, 0, -26)), "rightArm": (None, (-82, 0, -16)), "leftArm": (None, (20, 0, 14)), "weapon": (None, (-18, 0, 0)), "head": (None, (5, 0, 16))},
            6: {"torso": (None, (18, 0, 28)), "rightArm": (None, (62, 0, 18)), "leftArm": (None, (-26, 0, -14)), "weapon": (None, (22, 0, 0)), "head": (None, (-8, 0, -16))},
        },
    )

    # 5) action_recoil (1..6, absorb heavy axe impact)
    act_recoil = create_action(
        "action_recoil",
        {
            1: {"torso": (None, (18, 0, 28)), "rightArm": (None, (62, 0, 18)), "weapon": (None, (22, 0, 0)), "pelvis": ((0, 0, 0.0), None)},
            6: {"torso": (None, (10, 0, 16)), "rightArm": (None, (38, 0, 10)), "weapon": (None, (12, 0, 0)), "pelvis": ((0, 0, -0.035), None)},
        },
    )

    # 6) action_recover (1..10, return to ready guard)
    act_recover = create_action(
        "action_recover",
        {
            1:  {"torso": (None, (10, 0, 16)), "rightArm": (None, (38, 0, 10)), "leftArm": (None, (-26, 0, -14)), "weapon": (None, (12, 0, 0)), "head": (None, (-8, 0, -16)), "pelvis": ((0, 0, -0.035), None)},
            10: {"torso": (None, (0, 0, 0)), "rightArm": (None, (0, 0, 0)), "leftArm": (None, (0, 0, 0)), "weapon": (None, (0, 0, 0)), "head": (None, (0, 0, 0)), "pelvis": ((0, 0, 0.0), None)},
        },
    )

    # 7) action_hit (1..10, armored stagger flinch)
    act_hit = create_action(
        "action_hit",
        {
            1:  {"pelvis": ((0, 0, 0.0), (0, 0, 0)), "torso": (None, (0, 0, 0)), "head": (None, (0, 0, 0)), "leftArm": (None, (0, 0, 0)), "rightArm": (None, (0, 0, 0))},
            4:  {"pelvis": ((0, 0.04, -0.02), (0, 0, 0)), "torso": (None, (-14, 0, -8)), "head": (None, (-16, 0, 10)), "leftArm": (None, (-18, 0, -12)), "rightArm": (None, (-14, 0, 10))},
            10: {"pelvis": ((0, 0, 0.0), (0, 0, 0)), "torso": (None, (0, 0, 0)), "head": (None, (0, 0, 0)), "leftArm": (None, (0, 0, 0)), "rightArm": (None, (0, 0, 0))},
        },
    )

    anim_data.action = None
    clear_pose()
    bpy.ops.object.mode_set(mode="OBJECT")

    # Assemble 4 NLA Move tracks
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

    add_track("move_basic_attack", [(act_windup, 10), (act_strike, 6), (act_recoil, 6), (act_recover, 10)], muted=True)
    add_track("move_walk", [(act_walk, 24)], muted=True)
    add_track("move_hit", [(act_hit, 10)], muted=True)
    add_track("move_idle", [(act_idle, 24)], muted=False)

    bpy.context.scene.frame_start = 1
    bpy.context.scene.frame_end = 32
    bpy.context.scene.frame_set(1)


def build_reference_plates_and_stage(ref_dir: str) -> None:
    plates = [
        ("REF_Front", "ref_front.png", (0.0,  1.4, 0.83), (90.0, 0.0, 0.0),    1.68),
        ("REF_Back",  "ref_back.png",  (0.0, -1.4, 0.83), (90.0, 0.0, 180.0),  1.68),
        ("REF_Left",  "ref_left.png",  (-1.4, 0.0, 0.83), (90.0, 0.0, 90.0),   1.68),
        ("REF_Right", "ref_right.png", (1.4,  0.0, 0.83), (90.0, 0.0, -90.0),  1.68),
        ("REF_Top",   "ref_top.png",   (0.0,  0.0, -0.05),(0.0,  0.0, 0.0),    1.35),
    ]
    setup_orthographic_ref_empties(ref_dir, plates, collection_name="REF_Turnaround")

    stage_col = get_or_create_collection("STAGE_SynergyTD_Ref")

    # Lighting
    sun_data = bpy.data.lights.new("Key_Sun", type="SUN")
    sun_data.energy = 4.0
    sun_data.color = (1.0, 0.97, 0.92)
    sun = bpy.data.objects.new("Key_Sun", sun_data)
    sun.location = (4.0, -5.0, 7.0)
    sun.rotation_euler = (math.radians(46), math.radians(10), math.radians(32))
    stage_col.objects.link(sun)

    fill_data = bpy.data.lights.new("Fill_Area", type="AREA")
    fill_data.energy = 190.0
    fill_data.size = 6.0
    fill_data.color = (0.84, 0.91, 1.0)
    fill = bpy.data.objects.new("Fill_Area", fill_data)
    fill.location = (-4.5, -4.0, 3.5)
    fill.rotation_euler = (Vector((0, 0, 0.83)) - fill.location).to_track_quat("-Z", "Y").to_euler()
    stage_col.objects.link(fill)

    rim_data = bpy.data.lights.new("Rim_Area", type="AREA")
    rim_data.energy = 160.0
    rim_data.size = 4.5
    rim_data.color = (1.0, 0.88, 0.78)
    rim = bpy.data.objects.new("Rim_Area", rim_data)
    rim.location = (0.0, 4.8, 3.2)
    rim.rotation_euler = (Vector((0, 0, 0.85)) - rim.location).to_track_quat("-Z", "Y").to_euler()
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
    cam.location = (1.95, -2.95, 1.80)
    cam.rotation_euler = (Vector((0.0, 0.0, 0.82)) - cam.location).to_track_quat("-Z", "Y").to_euler()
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
    scene.render.resolution_x = 600
    scene.render.resolution_y = 700
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"

    cam_data = bpy.data.cameras.new("Camera_Turnaround_Tmp")
    cam_obj = bpy.data.objects.new("Camera_Turnaround_Tmp", cam_data)
    bpy.context.scene.collection.objects.link(cam_obj)
    prev_cam = scene.camera
    scene.camera = cam_obj

    center = Vector((-0.05, 0.0, 0.84))
    shots = [
        ("01_front.png",  "ORTHO", 2.15, (-0.05, -4.0, 0.84), center),
        ("02_left.png",   "ORTHO", 2.15, (4.0,    0.0, 0.84), Vector((0.0, 0.0, 0.84))),
        ("03_back.png",   "ORTHO", 2.15, (-0.05,  4.0, 0.84), center),
        ("04_right.png",  "ORTHO", 2.15, (-4.0,   0.0, 0.84), Vector((0.0, 0.0, 0.84))),
        ("05_top.png",    "ORTHO", 1.85, (-0.05, -0.01, 4.5), Vector((-0.05, 0.0, 0.84))),
        ("06_hero34.png", "PERSP", 48.0, (1.95,  -2.95, 1.80), Vector((-0.05, 0.0, 0.82))),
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
    p.add_argument("--blend", default="/Users/apple/game-builder/assets/blender/enemies/enemy_armored.blend")
    p.add_argument("--glb", default="/Users/apple/game-builder/public/assets/models/enemy_armored.glb")
    p.add_argument("--palette", default="/Users/apple/game-builder/assets/textures/pal_enemy_armored.png")
    p.add_argument("--ref-dir", default="/Users/apple/game-builder/assets/references/enemy_armored")
    p.add_argument("--render-dir", default="/Users/apple/game-builder/assets/references/enemy_armored/renders_3d")
    return p.parse_args(argv)


def main() -> None:
    args = parse_args()
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always", DeprecationWarning)

        reset_scene()
        bpy.context.scene.unit_settings.system = "METRIC"
        bpy.context.scene.unit_settings.scale_length = 1.0

        write_palette_png(args.palette, PALETTE, PALETTE_WIDTH)
        asset_col = get_or_create_collection("ENEMY_Armored")

        vc = sculpt_enemy_armored()
        mat_specs = [
            ("Mat_Enemy_Armored_Voxel", 0.78, 0.06, 0.25, 0.0),
            ("Mat_Enemy_Armored_Metal", 0.30, 0.80, 0.50, 0.0),
        ]
        mats = create_pbr_palette_materials(args.palette, mat_specs, image_name="Pal_Enemy_Armored.png")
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
            f"ENEMY_ARMORED_BUILT voxels={total_voxels} triangles={tri_count} "
            f"dims_m={dims} z_min={min(zs):.4f} glb_bytes={glb_size} warnings={len(caught)}"
        )
        for w in caught:
            print("  WARN:", w.filename, w.lineno, w.message)


if __name__ == "__main__":
    main()
