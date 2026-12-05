#!/usr/bin/env python3
"""
Build the 3D Voxel static diorama terrain 'map_10' (Thanh Co Sam Set — Thunder Citadel, Biome 4 Grand Finale)
from the 3-view orthographic sheet (FRONT, TOP, SIDE) in a brand-new Blender 5.3+ file.

Exact coordinate alignment with src/render/VoxelStage.ts (WORLD_SCALE = 0.02):
  - VOXEL = 0.20 m (1 voxel = 10 gameplay map units)
  - vx = round((mapX - 430) / 10)  -> -43 .. +43
  - vy = round((270 - mapY) / 10)  -> -27 .. +27  (-Y South/Front, +Y North/Back)
  - Grounded Z_min = 0.0 m; deck z = 5; 8 MAX slots (O7 Sanctum Dais z = 6..9);
    Eastern Grand Gate Arcane Golden Tesla Turbine + Electric Cyan-White Energy Dome Cage (z = 6..23).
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

VOXEL = 0.20
PALETTE_WIDTH = 32
ASSET_ID = "map_10"
DISPLAY_NAME = "Map 10: Thanh Co Sam Set (Thunder Citadel - Biome 4 Grand Finale)"

# mat_slot:
#   0 = CitadelStone  (Deep Indigo, Royal Obsidian-Violet, Weathered Lavender-Slate)
#   1 = SlateIron     (Citadel Slate Iron conduits, curbs, slot rims, gate frames)
#   2 = BrassGold     (Polished Brass-Gold lightning rods, slot trim, turbine frame)
#   3 = LightningGold (Glowing #FACC15 / #FDE047 turbine coils, causeway inlays, O7 Sanctum sigils)
#   4 = CyanArc       (Luminous #BAE6FD / #38BDF8 energy dome cage, storm portals, arc tips)
PALETTE = [
    ("indigo_dark",    ( 26,  20,  45, 255), 0),  # 0 deepest foundation shadow
    ("indigo",         ( 36,  28,  59, 255), 0),  # 1 #241C3B Deep Indigo Stone
    ("violet",         ( 52,  40,  84, 255), 0),  # 2 #342854 Royal Obsidian-Violet
    ("violet_light",   ( 74,  58, 118, 255), 0),  # 3 beveled bastion top highlight
    ("slate_curb",     ( 84,  75, 115, 255), 0),  # 4 causeway curb flagstone
    ("slate_road",     (100,  90, 133, 255), 0),  # 5 #645A85 Weathered Lavender-Slate
    ("slate_iron_dk",  ( 58,  52,  82, 255), 1),  # 6 dark conduit / gate shadow
    ("slate_iron",     ( 76,  68, 105, 255), 1),  # 7 #4C4469 Citadel Slate Iron
    ("slate_iron_lt",  (108,  98, 142, 255), 1),  # 8 polished iron pipe highlights
    ("brass_dark",     (158, 115,  14, 255), 2),  # 9 shadowed brass housing
    ("brass",          (212, 160,  23, 255), 2),  # 10 #D4A017 Polished Brass-Gold
    ("lightning_gold", (255, 192,  14, 255), 3),  # 11 #FACC15 Lightning-Gold Coil (AgX saturated)
    ("sigil_gold",     (255, 224,  48, 255), 3),  # 12 #FDE047 Sanctum Sigil Gold
    ("cyan_glow",      ( 34, 174, 248, 255), 4),  # 13 #38BDF8 Storm Portal cyan
    ("cyan_arc",       (140, 222, 255, 255), 4),  # 14 #BAE6FD Electric Cyan-White Arc
]

COL = {name: idx for idx, (name, _rgba, _slot) in enumerate(PALETTE)}
COL_MAT = {idx: slot for idx, (_name, _rgba, slot) in enumerate(PALETTE)}


def m2vx(mx: float) -> int:
    return int(round((mx - 430.0) / 10.0))


def m2vy(my: float) -> int:
    return int(round((270.0 - my) / 10.0))


def in_chamfer(x: int, y: int, hx: int, hy: int, bevel: int) -> bool:
    return abs(x) <= hx and abs(y) <= hy and (abs(x) + abs(y)) <= (hx + hy - bevel)


def dist_point_to_seg(px: float, py: float, ax: float, ay: float, bx: float, by: float) -> tuple[float, float]:
    vx, vy = bx - ax, by - ay
    wx, wy = px - ax, py - ay
    l2 = vx * vx + vy * vy
    if l2 <= 1e-6:
        return math.hypot(wx, wy), 0.0
    t = max(0.0, min(1.0, (wx * vx + wy * vy) / l2))
    cx = ax + t * vx
    cy = ay + t * vy
    return math.hypot(px - cx, py - cy), t


def draw_citadel_slot(vc: VoxelCanvas, part: str, cx: int, cy: int, base_z: int = 5) -> None:
    """Standard brass-trimmed octagonal citadel build slot (#4C4469 / #D4A017, z=5..6)."""
    for dx in range(-3, 4):
        for dy in range(-3, 4):
            adx, ady = abs(dx), abs(dy)
            if adx + ady > 4:
                continue
            vc.set(part, cx + dx, cy + dy, base_z, "slate_iron_dk")
            is_outer = (adx == 3 or ady == 3 or adx + ady == 4)
            is_inner_ring = (adx == 2 or ady == 2 or adx + ady == 3) and not is_outer
            if is_outer:
                vc.set(part, cx + dx, cy + dy, base_z + 1, "brass" if ((adx == 3 and ady <= 1) or (ady == 3 and adx <= 1)) else "slate_iron")
            elif is_inner_ring:
                vc.set(part, cx + dx, cy + dy, base_z + 1, "brass_dark")
            else:
                vc.set(part, cx + dx, cy + dy, base_z + 1, "slate_road")


def draw_sanctum_boost_dais(vc: VoxelCanvas, part: str, cx: int, cy: int, base_z: int = 5) -> None:
    """
    Central ornate golden-violet O7 (Thanh Dien, +15% DMG) Sanctum Dais at (565, 270) -> (+14, 0).
    Radiates glowing #FDE047 lightning floor sigils & brass conductor prongs (z=6..9).
    Fits cleanly inside the Y-convergence throat (radius 4) without blocking the y=+-6 wings!
    """
    # Radiating floor lightning rune rays on surrounding deck (z = 5)
    for dx, dy in [
        (-5, 0), (-4, 2), (-4, -2),
        ( 5, 0), ( 4, 2), ( 4, -2),
        ( 0, 4), ( 0,-4),
    ]:
        vc.set(part, cx + dx, cy + dy, base_z, "sigil_gold")

    # Stepped golden-violet octagonal plinth (z = 6..7, radius 3..4)
    for dx in range(-4, 5):
        for dy in range(-4, 5):
            adx, ady = abs(dx), abs(dy)
            if adx + ady > 5:
                continue
            is_edge = (adx == 4 or ady == 4 or adx + ady == 5)
            vc.set(part, cx + dx, cy + dy, base_z + 1, "brass" if is_edge else "violet")

    for dx in range(-3, 4):
        for dy in range(-3, 4):
            adx, ady = abs(dx), abs(dy)
            if adx + ady > 4:
                continue
            is_rim = (adx == 3 or ady == 3 or adx + ady == 4)
            is_sigil = (adx <= 1 and ady <= 1) or (dx == 0 and ady == 2) or (dy == 0 and adx == 2)
            vc.set(part, cx + dx, cy + dy, base_z + 2, "brass" if is_rim else "violet_light")
            if is_rim:
                vc.set(part, cx + dx, cy + dy, base_z + 3, "brass" if ((adx + ady) % 2 == 0) else "lightning_gold")
            elif is_sigil:
                vc.set(part, cx + dx, cy + dy, base_z + 3, "sigil_gold")
            else:
                vc.set(part, cx + dx, cy + dy, base_z + 3, "violet")

    # 4 Ornate upward-angled brass conductor prongs framing the Sanctum crown (z = 8..9)
    for sx in (-3, 3):
        for sy in (-2, 2):
            vc.set(part, cx + sx, cy + sy, base_z + 3, "brass")
            vc.set(part, cx + sx, cy + sy, base_z + 4, "sigil_gold")


def draw_storm_portal(vc: VoxelCanvas, part: str, sx: int, sy: int) -> None:
    """Western Storm Portal arch at (-39, +-17) glowing with Electric Cyan energy."""
    # Brass & Slate Iron portal pillars (z = 6..13)
    for x in range(sx - 1, sx + 2):
        for z in range(6, 14):
            vc.set(part, x, sy - 3, z, "brass" if (z in (6, 10, 13) or x == sx + 1) else "slate_iron")
            vc.set(part, x, sy + 3, z, "brass" if (z in (6, 10, 13) or x == sx + 1) else "slate_iron")
    # Arched conductor crown (z = 13..15)
    for dy in range(-3, 4):
        top_z = 15 if abs(dy) <= 1 else (14 if abs(dy) == 2 else 13)
        for x in range(sx - 1, sx + 2):
            for z in range(13, top_z + 1):
                vc.set(part, x, sy + dy, z, "brass" if (z == top_z or x == sx + 1) else "slate_iron")
    # Glowing cyan-white storm portal energy curtain inside frame (x = sx - 1, z = 6..12)
    for dy in range(-2, 3):
        for z in range(6, 13):
            if abs(dy) == 2 and z == 12:
                continue
            is_core = abs(dy) <= 1 and 7 <= z <= 11
            vc.set(part, sx - 1, sy + dy, z, "cyan_arc" if is_core else "cyan_glow")


def draw_lightning_rod(vc: VoxelCanvas, part: str, rx: int, ry: int, base_z: int, height: int = 4) -> None:
    """Miniature brass-gold perimeter lightning rod tipped with cyan-white arc."""
    vc.set(part, rx, ry, base_z, "slate_iron")
    for dz in range(1, height):
        vc.set(part, rx, ry, base_z + dz, "brass" if dz >= height - 2 else "brass_dark")
    vc.set(part, rx, ry, base_z + height, "cyan_arc")


def sculpt_map_10() -> VoxelCanvas:
    vc = VoxelCanvas(COL)
    P = ASSET_ID

    # =========================================================================
    # 1. BILATERALLY SYMMETRICAL FACETED PURPLE-BASALT CITADEL PLINTH (z = 0..5)
    # =========================================================================
    for x in range(-44, 45):
        for y in range(-28, 29):
            if in_chamfer(x, y, 44, 28, 8):
                vc.set(P, x, y, 0, "indigo_dark" if (abs(x) == 44 or abs(y) == 28) else "indigo")
                vc.set(P, x, y, 1, "indigo")
            if in_chamfer(x, y, 43, 27, 8):
                vc.set(P, x, y, 2, "indigo")
                vc.set(P, x, y, 3, "violet")
            if in_chamfer(x, y, 42, 26, 8):
                vc.set(P, x, y, 4, "violet")
                # Main playable citadel courtyard deck (z = 5)
                is_perimeter = not in_chamfer(x, y, 39, 23, 7)
                if is_perimeter:
                    vc.set(P, x, y, 5, "violet_light")
                else:
                    # Clean low-noise Deep Indigo courtyard with subtle recessed border
                    is_seam = (abs(x) == 38 or abs(y) == 22)
                    vc.set(P, x, y, 5, "violet" if is_seam else "indigo")

    # Faceted purple-basalt perimeter cliff buttresses & crenellated bastion towers
    # Exact bilateral symmetry across y = 0!
    bastion_x_spans = [
        (-34, -26, 10),  # West corner bastions
        (-14,  -6, 11),  # Mid-West bastions
        (  8,  16, 11),  # Mid-East bastions
    ]
    for x0, x1, top_z in bastion_x_spans:
        for sgn in (-1, 1):
            for x in range(x0, x1 + 1):
                for y_abs in range(23, 27):
                    y = sgn * y_abs
                    if not in_chamfer(x, y, 43, 27, 7):
                        continue
                    for z in range(2, top_z + 1):
                        if z == top_z and ((x - x0) % 2 == 1) and y_abs == 26:
                            continue  # crenellations
                        vc.set(P, x, y, z, "violet_light" if z >= top_z - 1 else ("violet" if z >= 5 else "indigo"))
            # Brass lightning rods crowning each bastion tower (3 per bastion) + jagged cyan spark!
            ymid = sgn * 25
            for rx in (x0 + 1, (x0 + x1) // 2, x1 - 1):
                draw_lightning_rod(vc, P, rx, ymid, top_z + 1, height=3)
            # Jagged crackling cyan electric spark arcing above between rods
            vc.set(P, x0 + 2, ymid, top_z + 5, "cyan_arc")
            vc.set(P, x1 - 2, ymid, top_z + 5, "cyan_arc")

    # Stepped rock ledges along South & North foundation skirts (z = 0..4) + conduits & gold power seams!
    for sgn in (-1, 1):
        y_face = sgn * 27
        y_pipe = sgn * 28
        # Recessed Citadel Slate Iron horizontal electric conduit pipes along foundations
        for x in range(-36, 37):
            if in_chamfer(x, y_face, 43, 27, 7):
                if -30 <= x <= -16 or 12 <= x <= 28:
                    vc.set(P, x, y_pipe, 2, "slate_iron_lt")
                    vc.set(P, x, y_pipe, 1, "slate_iron_dk")
                # Vertical conduit risers up into bastions
                if x in (-30, -16, 12, 28):
                    for z in range(2, 8):
                        vc.set(P, x, y_face, z, "slate_iron_lt" if z % 2 == 0 else "slate_iron")
                # Glowing Lightning-Gold power seams lacing the foundation cliff!
                if x in (-10, 0, 10):
                    for z in range(1, 5):
                        vc.set(P, x, y_face, z, "lightning_gold")
                if -10 <= x <= 10:
                    vc.set(P, x, y_face, 1, "lightning_gold")

    # Perimeter miniature brass lightning rods lining East & West parapets
    for sgn in (-1, 1):
        for rx in (-39, -20, 0, 22, 32):
            ry = sgn * 25
            if in_chamfer(rx, ry, 41, 25, 7) and abs(rx) not in range(8, 17):
                draw_lightning_rod(vc, P, rx, ry, 6, height=3)

    # =========================================================================
    # 2. BILATERALLY MIRRORED GRAND CAUSEWAYS WITH LIGHTNING-GOLD INLAYS
    # =========================================================================
    # North Wing: (0,100)->(310,100)->(310,205)->(560,205)->(640,270)->(860,270)
    #          => (-43,+17)->(-12,+17)->(-12,+6)->(+13,+6)->(+21,0)->(+43,0)
    # South Wing: exact mirror across y = 0!
    north_pts = [
        (-41.0,  17.0),
        (-12.0,  17.0),
        (-12.0,   6.0),
        ( 13.0,   6.0),
        ( 21.0,   0.0),
        ( 41.0,   0.0),
    ]
    south_pts = [(x, -y) for (x, y) in north_pts]

    for x in range(-41, 42):
        for y in range(-22, 23):
            best_d = 999.0
            for poly in (north_pts, south_pts):
                for si in range(len(poly) - 1):
                    d, _t = dist_point_to_seg(x, y, poly[si][0], poly[si][1], poly[si + 1][0], poly[si + 1][1])
                    if d < best_d:
                        best_d = d
            if best_d <= 2.25:
                vc.clear(P, x, x, y, y, 6, 12)
                vc.set(P, x, y, 4, "violet")
                if best_d >= 1.65:
                    vc.set(P, x, y, 5, "slate_iron")
                elif best_d <= 0.48 and x <= 26:
                    # Continuous glowing Lightning-Gold causeway power inlay!
                    vc.set(P, x, y, 5, "lightning_gold")
                else:
                    # Crisp Weathered Lavender-Slate flagstones
                    is_seam = ((x % 4 == 0) or (y % 4 == 0)) and x >= 19
                    vc.set(P, x, y, 5, "slate_curb" if is_seam else "slate_road")

    # =========================================================================
    # 3. EXACT 8 MAX BUILD SLOTS (7 STANDARD BRASS-TRIMMED + O7 SANCTUM BOOST)
    # =========================================================================
    std_slots = [
        (185, 175),  # O1 (-24, +10)
        (425, 130),  # O2 (  0, +14)
        (430, 270),  # O3 (  0,   0)
        (185, 365),  # O4 (-24, -10)
        (425, 410),  # O5 (  0, -14)
        (645, 185),  # O6 (+22,  +8)
        (645, 355),  # O8 (+22,  -8)
    ]
    for mx, my in std_slots:
        draw_citadel_slot(vc, P, m2vx(mx), m2vy(my), base_z=5)

    # Central SPECIAL BOOST O7 (Thanh Dien, +15% DMG) at (565, 270) -> (+14, 0)
    draw_sanctum_boost_dais(vc, P, m2vx(565), m2vy(270), base_z=5)

    # =========================================================================
    # 4. TWIN MIRRORED WESTERN STORM PORTALS at (0, 100) & (0, 440) -> (-39, +-17)
    # =========================================================================
    draw_storm_portal(vc, P, -39,  17)
    draw_storm_portal(vc, P, -39, -17)

    # =========================================================================
    # 5. EASTERN GRAND GATE PLAZA: MONUMENTAL ARCANE GOLDEN TESLA TURBINE
    #    INSIDE SCULPTED VOXEL ELECTRIC CYAN-WHITE CRYSTALLINE ENERGY DOME CAGE
    #    Centered at (35, 0), crowning East Base (860, 270)
    # =========================================================================
    tx, ty = 35, 0

    # Circular Grand Gate Plaza stepped plinth (radius 9, z = 5..7)
    for dx in range(-9, 10):
        for dy in range(-9, 10):
            d = math.hypot(dx, dy)
            if d <= 9.2:
                vc.set(P, tx + dx, ty + dy, 5, "slate_iron" if d >= 8.0 else "indigo")
            if d <= 8.2:
                if d >= 7.2:
                    vc.set(P, tx + dx, ty + dy, 6, "slate_iron_lt" if ((dx + dy) % 2 == 0) else "slate_iron")
                elif d >= 6.1:
                    # Luminous glowing Electric Cyan-White dome emitter ring!
                    vc.set(P, tx + dx, ty + dy, 6, "cyan_glow")
                    vc.set(P, tx + dx, ty + dy, 7, "cyan_arc")
                elif d >= 5.0:
                    vc.set(P, tx + dx, ty + dy, 6, "brass_dark")
                else:
                    # Radial golden turbine floor deck (visible dramatically in Top Plan!)
                    ang = math.atan2(dy, dx)
                    spoke = int(round((ang + math.pi) / (math.pi / 6.0))) % 2
                    vc.set(P, tx + dx, ty + dy, 6, "lightning_gold" if spoke == 0 else "brass")
                    vc.set(P, tx + dx, ty + dy, 7, "sigil_gold" if d <= 2.2 else ("lightning_gold" if spoke == 0 else "brass_dark"))

    # Arcane Golden Tesla Turbine Spire rising at center (z = 8..18)
    for z in range(8, 19):
        # Alternating wide brass/lightning-gold toroidal Tesla coil rings!
        if z in (9, 11, 13, 15, 17):
            r_ring = 3.2 if z <= 13 else 2.5
            for dx in range(-3, 4):
                for dy in range(-3, 4):
                    d = math.hypot(dx, dy)
                    if d <= r_ring:
                        if d <= 1.2:
                            vc.set(P, tx + dx, ty + dy, z, "sigil_gold")
                        elif d >= r_ring - 0.9:
                            vc.set(P, tx + dx, ty + dy, z, "lightning_gold")
                        else:
                            vc.set(P, tx + dx, ty + dy, z, "brass")
        else:
            # Central glowing golden turbine shaft
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    if abs(dx) + abs(dy) <= 1:
                        vc.set(P, tx + dx, ty + dy, z, "sigil_gold" if (dx == 0 and dy == 0) else "brass")

    # Top glowing Tesla terminal orb (z = 18..19)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            if abs(dx) + abs(dy) <= 1:
                vc.set(P, tx + dx, ty + dy, 19, "sigil_gold")

    # Sculpted Voxel Electric Cyan-White (#BAE6FD) Crystalline Energy Dome Arch/Cage (z = 8..23)!
    # Open 6-meridian curved voxel energy arches stopping at an open luminous apex oculus (r=3.4)
    # so the golden Tesla Turbine radial disk shines clearly from TOP, FRONT, SIDE, and 3/4 views!
    dome_r = 7.0
    dome_base_z = 8.0
    dome_h = 15.0  # apex ring at z = 21..22

    # 6 symmetrical meridian crystalline energy ribs arching from base ring to open crown halo
    for k in range(6):
        theta = k * (math.pi / 3.0) + (math.pi / 6.0)
        ca, sa = math.cos(theta), math.sin(theta)
        for step in range(0, 22):
            phi = (step / 21.0) * math.radians(60.0)  # stops at r = 7.0 * cos(60) = 3.5 (open oculus!)
            rr = dome_r * math.cos(phi)
            zz = dome_base_z + dome_h * math.sin(phi)
            vx = int(round(tx + rr * ca))
            vy = int(round(ty + rr * sa))
            vz = int(round(zz))
            vc.set(P, vx, vy, vz, "cyan_arc" if (vz >= 16 or step % 3 != 0) else "cyan_glow")

    # Mid-height energy ring at z = 14 & open luminous crystalline crown oculus ring at z = 21!
    for ring_z, ring_r, cname in [(14, 6.4, "cyan_glow"), (21, 3.6, "cyan_arc")]:
        for deg in range(0, 360, 8):
            rad = math.radians(deg)
            vx = int(round(tx + ring_r * math.cos(rad)))
            vy = int(round(ty + ring_r * math.sin(rad)))
            vc.set(P, vx, vy, ring_z, cname)

    # Flanking Twin Brass Tesla Pylon Towers at (34, +-11) framing the Dome in Side Profile!
    for sgn in (-1, 1):
        py = sgn * 11
        for z in range(6, 14):
            if z <= 9:
                for dx in (-1, 0, 1):
                    for dy in (-1, 0, 1):
                        vc.set(P, tx + dx, py + dy, z, "slate_iron" if z % 2 == 0 else "violet")
            else:
                vc.set(P, tx, py, z, "brass" if z >= 12 else "slate_iron_lt")
                if z == 12:
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        vc.set(P, tx + dx, py + dy, z, "brass")
        vc.set(P, tx, py, 14, "lightning_gold")
        vc.set(P, tx, py, 15, "cyan_arc")

    # Arched Grand Gate Tunnel Portal on East Side Profile (x = 42..43, y = -3..+3, z = 1..6)
    for y in range(-4, 5):
        for z in range(1, 7):
            ay = abs(y)
            in_arch = (ay <= 2 and z <= 5) and not (ay == 2 and z == 5)
            if in_arch:
                vc.set(P, 43, y, z, "indigo_dark")
                vc.set(P, 42, y, z, "indigo_dark")
            elif ay <= 3 and z <= 6:
                vc.set(P, 43, y, z, "slate_iron_lt" if (z == 6 or ay == 3) else "slate_iron")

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
        bpy.data.materials,
        bpy.data.images,
        bpy.data.lights,
        bpy.data.cameras,
    ):
        for item in list(datablock):
            if item.users == 0:
                datablock.remove(item)


def build_static_mesh(vc: VoxelCanvas, mats: list[bpy.types.Material], col: bpy.types.Collection) -> bpy.types.Object:
    mesh = bpy.data.meshes.new("Mesh_Map_10")
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")

    for _part_name, voxels in vc.parts.items():
        verts, faces, face_uvs, face_mats = greedy_mesh_part(voxels, VOXEL, COL_MAT, PALETTE_WIDTH)
        bm_verts = [bm.verts.new(co) for co in verts]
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

    obj = bpy.data.objects.new("Map_10_ThunderCitadel", mesh)
    for m in mats:
        obj.data.materials.append(m)
    col.objects.link(obj)

    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    return obj


def build_stage_and_refs(ref_dir: str) -> None:
    ref_col = setup_orthographic_ref_empties(
        ref_dir=ref_dir,
        plates=[
            ("REF_Front", "ref_front.png", (0.0,  6.8, 2.3), (90.0, 0.0,   0.0), 18.0),
            ("REF_Top",   "ref_top.png",   (0.0,  0.0, -0.2), (0.0, 0.0,   0.0), 18.0),
            ("REF_Side",  "ref_side.png",  (-9.8, 0.0, 2.3), (90.0, 0.0,  90.0), 11.6),
        ],
        collection_name="REF_Turnaround",
    )
    for emp in ref_col.objects:
        emp.hide_render = True

    stage_col = bpy.data.collections.new("STAGE_SynergyTD_Ref")
    bpy.context.scene.collection.children.link(stage_col)

    sun_data = bpy.data.lights.new("Key_Sun", type="SUN")
    sun_data.energy = 3.2
    sun_data.color = (0.96, 0.96, 1.0)
    sun = bpy.data.objects.new("Key_Sun", sun_data)
    sun.location = (10.0, -14.0, 18.0)
    sun.rotation_euler = (math.radians(42), math.radians(12), math.radians(28))
    stage_col.objects.link(sun)

    fill_data = bpy.data.lights.new("Fill_Sun", type="SUN")
    fill_data.energy = 1.3
    fill_data.color = (0.80, 0.85, 1.0)
    fill = bpy.data.objects.new("Fill_Sun", fill_data)
    fill.location = (-12.0, 10.0, 12.0)
    fill.rotation_euler = (math.radians(-38), math.radians(-18), math.radians(-140))
    stage_col.objects.link(fill)

    world = bpy.context.scene.world or bpy.data.worlds.new("World")
    bpy.context.scene.world = world
    if world.node_tree:
        bg = next((n for n in world.node_tree.nodes if n.type == "BACKGROUND"), None)
        if bg is not None:
            bg.inputs["Color"].default_value = (0.06, 0.06, 0.11, 1.0)
            bg.inputs["Strength"].default_value = 0.85

    cam_data = bpy.data.cameras.new("Camera_Map_34")
    cam_data.lens = 42.0
    cam = bpy.data.objects.new("Camera_Map_34", cam_data)
    cam.location = (5.5, -22.5, 16.0)
    cam.rotation_euler = (Vector((0.0, 0.0, 1.7)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    stage_col.objects.link(cam)
    bpy.context.scene.camera = cam


def configure_viewport() -> None:
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                for space in area.spaces:
                    if space.type == "VIEW_3D":
                        space.shading.type = "MATERIAL"


def export_static_glb(mesh_obj: bpy.types.Object, glb_path: str) -> None:
    os.makedirs(os.path.dirname(os.path.abspath(glb_path)), exist_ok=True)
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


def render_4views(out_dir: str) -> None:
    os.makedirs(out_dir, exist_ok=True)
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = 960
    scene.render.resolution_y = 640
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"

    cam_data = bpy.data.cameras.new("Camera_Ortho_Tmp")
    cam_data.clip_end = 200.0
    cam_obj = bpy.data.objects.new("Camera_Ortho_Tmp", cam_data)
    bpy.context.scene.collection.objects.link(cam_obj)
    prev_cam = scene.camera
    scene.camera = cam_obj

    center = Vector((0.0, 0.0, 1.9))
    shots = [
        ("01_front.png",  "ORTHO", 20.5, (0.0, -28.0, 2.3), Vector((0.0, 0.0, 2.3))),
        ("02_top.png",    "ORTHO", 20.5, (0.0,   0.0, 32.0), Vector((0.0, 0.0, 0.0))),
        ("03_side.png",   "ORTHO", 14.5, (28.0,  0.0, 2.3), Vector((0.0, 0.0, 2.3))),
        ("04_hero34.png", "PERSP", 42.0, (5.5, -22.5, 16.0), center),
    ]
    for fname, proj, val, loc, tgt in shots:
        cam_data.type = proj
        if proj == "ORTHO":
            cam_data.ortho_scale = val
        else:
            cam_data.lens = val
        cam_obj.location = Vector(loc)
        if fname == "02_top.png":
            cam_obj.rotation_euler = (0.0, 0.0, 0.0)
        else:
            cam_obj.rotation_euler = (tgt - cam_obj.location).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = os.path.join(out_dir, fname)
        bpy.ops.render.render(write_still=True)

    scene.camera = prev_cam
    bpy.data.objects.remove(cam_obj, do_unlink=True)
    bpy.data.cameras.remove(cam_data)


def write_manifest(
    manifest_path: str,
    total_voxels: int,
    tri_count: int,
    dims: tuple[float, float, float],
) -> None:
    os.makedirs(os.path.dirname(os.path.abspath(manifest_path)), exist_ok=True)
    manifest = {
        "$contract": "image-to-3d-voxel-output-contract",
        "$version": "1.0.0",
        "meta": {
            "assetId": ASSET_ID,
            "displayName": DISPLAY_NAME,
            "assetClass": "static_prop_or_terrain",
            "gameRole": "terrain",
            "authoringTool": f"Blender {bpy.app.version_string.split()[0]}",
            "sourceBlendPath": f"assets/blender/maps/{ASSET_ID}.blend",
            "exportedGlbPath": f"public/assets/models/{ASSET_ID}.glb",
            "lastUpdated": "2026-12-05",
        },
        "referenceInput": {
            "symmetryMode": "symmetric",
            "rotationVisibility": "partial_or_fixed",
            "projectionType": "orthographic",
            "requiredViewTier": "min_3_orthographic",
            "sourceSheetPath": f"assets/references/{ASSET_ID}/{ASSET_ID}_3view.jpg",
            "viewsProvided": {
                "front": f"assets/references/{ASSET_ID}/ref_front.png",
                "back": None,
                "left": None,
                "right": None,
                "side": f"assets/references/{ASSET_ID}/ref_side.png",
                "top": f"assets/references/{ASSET_ID}/ref_top.png",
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
                "width": dims[0],
                "depth": dims[1],
                "height": dims[2],
            },
            "voxelGridSizeMeters": VOXEL,
            "voxelCount": total_voxels,
            "triangleCount": tri_count,
            "triangleBudgetMax": 20000,
            "transformsAppliedBeforeRigging": True,
            "negativeScaleFreeAndNormalsOutward": True,
            "uniformRootScale": True,
        },
        "texture": {
            "paletteMode": "pixel_palette_atlas",
            "texturePath": f"assets/textures/pal_{ASSET_ID}.png",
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
                    "name": "Mat_Map10_CitadelStone",
                    "surfaceType": "stone",
                    "roughness": 0.84,
                    "metallic": 0.0,
                    "emissiveHex": None,
                },
                {
                    "name": "Mat_Map10_SlateIron",
                    "surfaceType": "metal",
                    "roughness": 0.36,
                    "metallic": 0.72,
                    "emissiveHex": None,
                },
                {
                    "name": "Mat_Map10_BrassGold",
                    "surfaceType": "metal",
                    "roughness": 0.28,
                    "metallic": 0.86,
                    "emissiveHex": None,
                },
                {
                    "name": "Mat_Map10_LightningGold",
                    "surfaceType": "emissive",
                    "roughness": 0.24,
                    "metallic": 0.25,
                    "emissiveHex": "#FACC15",
                },
                {
                    "name": "Mat_Map10_CyanArc",
                    "surfaceType": "emissive",
                    "roughness": 0.16,
                    "metallic": 0.05,
                    "emissiveHex": "#BAE6FD",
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
    with open(manifest_path, "w", encoding="utf-8") as fp:
        json.dump(manifest, fp, indent=2)
        fp.write("\n")


def parse_args() -> argparse.Namespace:
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--blend", default=f"/Users/apple/game-builder/assets/blender/maps/{ASSET_ID}.blend")
    p.add_argument("--glb", default=f"/Users/apple/game-builder/public/assets/models/{ASSET_ID}.glb")
    p.add_argument("--palette", default=f"/Users/apple/game-builder/assets/textures/pal_{ASSET_ID}.png")
    p.add_argument("--manifest", default=f"/Users/apple/game-builder/assets/models/{ASSET_ID}.asset.json")
    p.add_argument("--ref-dir", default=f"/Users/apple/game-builder/assets/references/{ASSET_ID}")
    p.add_argument("--render-dir", default=f"/Users/apple/game-builder/assets/references/{ASSET_ID}/renders_3d")
    return p.parse_args(argv)


def main() -> None:
    args = parse_args()
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always", DeprecationWarning)

        reset_scene()
        bpy.context.scene.unit_settings.system = "METRIC"
        bpy.context.scene.unit_settings.scale_length = 1.0

        write_palette_png(args.palette, PALETTE, PALETTE_WIDTH)

        map_col = bpy.data.collections.new("MAP_10_ThunderCitadel")
        bpy.context.scene.collection.children.link(map_col)

        vc = sculpt_map_10()
        mats = create_pbr_palette_materials(
            args.palette,
            specs=[
                ("Mat_Map10_CitadelStone",  0.84, 0.00, 0.22, 0.00),
                ("Mat_Map10_SlateIron",     0.36, 0.72, 0.45, 0.00),
                ("Mat_Map10_BrassGold",     0.28, 0.86, 0.55, 0.00),
                ("Mat_Map10_LightningGold", 0.24, 0.25, 0.40, 0.92),
                ("Mat_Map10_CyanArc",       0.16, 0.05, 0.50, 1.10),
            ],
            image_name="Pal_Map_10.png",
        )
        mesh_obj = build_static_mesh(vc, mats, map_col)
        build_stage_and_refs(args.ref_dir)

        bpy.ops.file.pack_all()
        configure_viewport()

        export_static_glb(mesh_obj, args.glb)
        os.makedirs(os.path.dirname(os.path.abspath(args.blend)), exist_ok=True)
        bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(args.blend))

        if args.render_dir:
            render_4views(args.render_dir)

        mesh = mesh_obj.data
        tri_count = sum(len(p.vertices) - 2 for p in mesh.polygons)
        xs = [v.co.x for v in mesh.vertices]
        ys = [v.co.y for v in mesh.vertices]
        zs = [v.co.z for v in mesh.vertices]
        dims = (round(max(xs) - min(xs), 3), round(max(ys) - min(ys), 3), round(max(zs) - min(zs), 3))
        total_voxels = sum(len(v) for v in vc.parts.values())
        glb_size = os.path.getsize(args.glb)

        write_manifest(args.manifest, total_voxels, tri_count, dims)

        print(
            f"MAP_10_BUILT voxels={total_voxels} triangles={tri_count} "
            f"dims_m={dims} z_min={min(zs):.4f} glb_bytes={glb_size} warnings={len(caught)}"
        )
        for w in caught:
            print("  WARN:", w.filename, w.lineno, w.message)


if __name__ == "__main__":
    main()
