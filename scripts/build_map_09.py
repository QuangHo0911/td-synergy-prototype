#!/usr/bin/env python3
"""
Build the 3D Voxel static diorama terrain 'map_09' (Nga Ba Dia Nguc — Hellmouth Funnel, Biome 3 Exam)
from the 3-view orthographic sheet (FRONT, TOP, SIDE) in a brand-new Blender 5.3+ file.

Exact coordinate alignment with src/render/VoxelStage.ts (WORLD_SCALE = 0.02):
  - VOXEL = 0.20 m (1 voxel = 10 gameplay map units)
  - vx = round((mapX - 430) / 10)  -> -43 .. +43
  - vy = round((270 - mapY) / 10)  -> -27 .. +27  (-Y South/Front, +Y North/Back)
  - Grounded Z_min = 0.0 m; deck z = 5; O3 Forge Boost z = 6..10; taller O5 Cyan Range Watchtower z = 6..17.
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
ASSET_ID = "map_09"
DISPLAY_NAME = "Map 9: Nga Ba Dia Nguc (Hellmouth Funnel - Biome 3 Exam)"

# mat_slot:
#   0 = MatteStone  (basalt, iron-red stone, ash-slate entry lanes)
#   1 = ForgedIron  (bolted funnel bridge, standard rims, Base Citadel armor)
#   2 = TimberOak   (wooden cliff inspection ladders)
#   3 = ForgeBoost  (O3 Lo Ren fiery orange-gold dais)
#   4 = RangeCyan   (O5 Dai Cao elevated cyan-crystal watchtower)
#   5 = LavaGlow    (molten lava trenches, skull cauldrons, cliff chutes)
#   6 = EmberCore   (incandescent eyes, anvil rune, cauldron & portcullis cores)
PALETTE = [
    ("basalt_dark",   ( 32,  25,  27, 255), 0),  # 0 deep crevices & shadow
    ("basalt",        ( 46,  38,  40, 255), 0),  # 1 #2E2628 Basalt Charcoal
    ("basalt_light",  ( 92,  80,  82, 255), 0),  # 2 sculpted skull plates & horn highlights
    ("iron_red_dark", ( 56,  27,  25, 255), 0),  # 3 recessed ledge shadow
    ("iron_red",      ( 71,  35,  32, 255), 0),  # 4 #472320 Dark Iron-Red Stone
    ("ash_curb",      ( 84,  69,  64, 255), 0),  # 5 lane border curb
    ("ash_road",      (107,  88,  80, 255), 0),  # 6 #6B5850 Ash-Slate Road
    ("iron_dark",     ( 74,  68,  64, 255), 1),  # 7 citadel armor & bridge girders
    ("iron",          (120, 113, 108, 255), 1),  # 8 #78716C Forged Iron
    ("iron_bright",   (166, 158, 152, 255), 1),  # 9 rivets & battlements
    ("oak_dark",      (108,  72,  38, 255), 2),  # 10 ladder rails
    ("oak",           (156, 107,  59, 255), 2),  # 11 #9C6B3B Warm Timber Oak
    ("forge_orange",  (255, 110,  16, 255), 3),  # 12 #FB923C Forge Boost Orange (AgX saturated)
    ("cyan_deep",     ( 12, 108, 148, 255), 4),  # 13 watchtower crystal shadow base
    ("cyan_crystal",  ( 36, 178, 248, 255), 4),  # 14 #38BDF8 Range Watchtower Cyan
    ("cyan_bright",   (165, 228, 255, 255), 4),  # 15 blazing crystal core facets
    ("lava_deep",     (180,  46,   8, 255), 5),  # 16 magma edge
    ("lava",          (245,  94,  12, 255), 5),  # 17 #F97316 Molten Lava Glow (AgX saturated)
    ("ember",         (255, 204,  36, 255), 6),  # 18 #FDE047 Ember Core (AgX saturated)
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


def draw_octagonal_slot(vc: VoxelCanvas, part: str, cx: int, cy: int, base_z: int = 5) -> None:
    """Standard octagonal forged-iron build slot (z=5..6)."""
    for dx in range(-3, 4):
        for dy in range(-3, 4):
            adx, ady = abs(dx), abs(dy)
            if adx + ady > 4:
                continue
            vc.set(part, cx + dx, cy + dy, base_z, "iron_dark")
            is_rim = (adx == 3 or ady == 3 or adx + ady == 4)
            if is_rim:
                is_rivet = (adx == 3 and ady == 1) or (ady == 3 and adx == 1)
                vc.set(part, cx + dx, cy + dy, base_z + 1, "iron_bright" if is_rivet else "iron")
            else:
                vc.set(part, cx + dx, cy + dy, base_z + 1, "ash_road")


def draw_forge_boost_dais(vc: VoxelCanvas, part: str, cx: int, cy: int, base_z: int = 5) -> None:
    """Fiery Orange-Gold O3 (Lo Ren, +20% AS) raised forge dais (z=6..10)."""
    for dx in range(-4, 5):
        for dy in range(-4, 5):
            adx, ady = abs(dx), abs(dy)
            if adx + ady > 6:
                continue
            is_edge = (adx == 4 or ady == 4 or adx + ady == 6)
            vc.set(part, cx + dx, cy + dy, base_z + 1, "iron_dark" if is_edge else "forge_orange")
            vc.set(part, cx + dx, cy + dy, base_z + 2, "iron" if is_edge else "forge_orange")

    # Top glowing anvil rune deck z=8
    for dx in range(-3, 4):
        for dy in range(-3, 4):
            adx, ady = abs(dx), abs(dy)
            if adx + ady > 4:
                continue
            is_rim = (adx == 3 or ady == 3 or adx + ady == 4)
            is_anvil = (
                (dy == 1 and -2 <= dx <= 2)
                or (dy == 0 and -1 <= dx <= 1)
                or (dy == -1 and dx == 0)
                or (dy == -2 and -1 <= dx <= 1)
            )
            if is_rim:
                vc.set(part, cx + dx, cy + dy, base_z + 3, "forge_orange")
            elif is_anvil:
                vc.set(part, cx + dx, cy + dy, base_z + 3, "ember")
            else:
                vc.set(part, cx + dx, cy + dy, base_z + 3, "iron_red")

    # Central roaring forge hearth brazier flame crest on rear-north lip & 4 corner torches
    for sx in (-3, 3):
        for sy in (-3, 3):
            vc.set(part, cx + sx, cy + sy, base_z + 3, "iron")
            vc.set(part, cx + sx, cy + sy, base_z + 4, "forge_orange")
            vc.set(part, cx + sx, cy + sy, base_z + 5, "ember")


def draw_range_watchtower_dais(vc: VoxelCanvas, part: str, cx: int, cy: int, base_z: int = 5) -> None:
    """
    TALLER O5 (Dai Cao, +15% RNG) elevated cyan-crystal watchtower dais (z=6..18).
    Noticeably taller than O3 in Front & Side elevations with blazing cyan crystal crown!
    """
    # Broad stepped octagonal stone watchtower foundation (z = 6..8, radius 4 -> clean gap from bridge!)
    for z in range(base_z + 1, base_z + 4):
        r = 4 if z <= base_z + 2 else 3
        lim = 5 if r == 4 else 4
        for dx in range(-r, r + 1):
            for dy in range(-r, r + 1):
                adx, ady = abs(dx), abs(dy)
                if adx + ady > lim:
                    continue
                is_rim = (adx == r or ady == r or adx + ady == lim)
                if z == base_z + 1 and is_rim:
                    vc.set(part, cx + dx, cy + dy, z, "cyan_deep" if ((dx + dy) % 2 == 0) else "iron_dark")
                elif is_rim:
                    vc.set(part, cx + dx, cy + dy, z, "iron")
                else:
                    vc.set(part, cx + dx, cy + dy, z, "iron_dark")

    # Elevated octagonal watchtower shaft (z = 9..10) with glowing cyan vertical conduits
    for z in (base_z + 4, base_z + 5):
        for dx in range(-3, 4):
            for dy in range(-3, 4):
                adx, ady = abs(dx), abs(dy)
                if adx + ady > 4:
                    continue
                is_cardinal = (dx == 0 and ady == 3) or (dy == 0 and adx == 3)
                vc.set(part, cx + dx, cy + dy, z, "cyan_crystal" if is_cardinal else "iron_dark")

    # Elevated sighting parapet platform (z = 11) ringed in blazing cyan-crystal trim
    for dx in range(-4, 5):
        for dy in range(-4, 5):
            adx, ady = abs(dx), abs(dy)
            if adx + ady > 5:
                continue
            is_rim = (adx == 4 or ady == 4 or adx + ady == 5)
            is_cross = (dx == 0 or dy == 0) and (adx <= 2 and ady <= 2)
            if is_rim:
                vc.set(part, cx + dx, cy + dy, base_z + 6, "cyan_crystal")
            elif is_cross:
                vc.set(part, cx + dx, cy + dy, base_z + 6, "cyan_bright")
            else:
                vc.set(part, cx + dx, cy + dy, base_z + 6, "cyan_deep")

    # 4 corner watchtower crenellations framing the elevated crystal crown (z = 12..13)
    for sx in (-3, 3):
        for sy in (-3, 3):
            vc.set(part, cx + sx, cy + sy, base_z + 7, "iron")
            vc.set(part, cx + sx, cy + sy, base_z + 8, "cyan_crystal")

    # Blazing sculpted faceted Cyan Crystal Spire crowning the watchtower (z = 12..18)!
    crystal_layers = [
        (base_z + 7,  2, 3),  # z=12 base facets
        (base_z + 8,  2, 3),  # z=13
        (base_z + 9,  2, 2),  # z=14 diamond
        (base_z + 10, 2, 2),  # z=15
        (base_z + 11, 1, 2),  # z=16 taper
        (base_z + 12, 1, 1),  # z=17 tip
        (base_z + 13, 0, 0),  # z=18 apex
    ]
    for z, r, lim in crystal_layers:
        for dx in range(-r, r + 1):
            for dy in range(-r, r + 1):
                if abs(dx) + abs(dy) > lim:
                    continue
                is_core = (abs(dx) + abs(dy) <= max(0, lim - 1)) and z >= base_z + 8
                vc.set(part, cx + dx, cy + dy, z, "cyan_bright" if is_core else "cyan_crystal")


def draw_demon_skull_gate(vc: VoxelCanvas, part: str, gx: int, gy: int) -> None:
    """
    Iconic Horned Demon-Skull Lava-Vent Western Spawn Gateway facing East (+X).
    Sculpted voxel skull visage, sunken blazing eyes, fiery lava mouth, sweeping curved horns!
    """
    # Heavy volcanic rock pedestal flanking the portal (z = 6..11)
    for x in range(gx - 5, gx + 4):
        for y in range(gy - 5, gy + 6):
            ay = abs(y - gy)
            if x == gx + 3 and ay >= 4:
                continue
            for z in range(6, 12):
                # Carve wide gaping fiery mouth exit facing East (x >= gx - 2, ay <= 2, z = 6..9)
                if x >= gx - 2 and ay <= 2 and z <= 9:
                    if x == gx - 2:
                        vc.set(part, x, y, z, "ember" if (ay <= 1 and z <= 8) else "lava")
                    elif z == 6:
                        # Lava pool spilling onto road threshold
                        vc.set(part, x, y, z - 1, "ember" if x == gx - 1 else "lava")
                        vc.clear(part, x, x, y, y, z, z)
                    else:
                        vc.clear(part, x, x, y, y, z, z)
                    continue
                # Jagged fang teeth overhanging upper jaw at x = gx + 2, z = 10
                if x == gx + 2 and ay in (1, 2) and z == 9:
                    vc.set(part, x, y, z, "basalt_light")
                    continue
                if ay <= 4 or z <= 8:
                    vc.set(part, x, y, z, "basalt_dark" if z <= 7 else "basalt")

    # Sculpted Demon Skull Cranium & Cheekbones (z = 10..17)
    for x in range(gx - 4, gx + 4):
        for y in range(gy - 4, gy + 5):
            ay = abs(y - gy)
            for z in range(10, 18):
                # Round off top skull dome
                if z == 17 and (ay >= 2 or x <= gx - 3 or x >= gx + 2):
                    continue
                if z == 16 and (ay >= 3 or x <= gx - 4 or x >= gx + 3):
                    continue
                if z <= 12 and x == gx + 3 and ay <= 2:
                    # Open upper mouth / fang overhang
                    continue
                # Sunken blazing demon eyes on East brow face (x = gx + 2..3, ay = 2, z = 13..14)
                if x >= gx + 2 and ay == 2 and z in (13, 14):
                    vc.set(part, x, y, z, "ember" if x == gx + 2 else "lava")
                    continue
                # Triangular nasal cavity (x = gx + 3, ay = 0, z = 11..12)
                if x == gx + 3 and ay == 0 and z in (11, 12):
                    vc.set(part, x, y, z, "basalt_dark")
                    continue
                # Brow ridge & cheekbone highlights
                is_bone = (x >= gx + 1 and z >= 12) or (z >= 15 and ay <= 2)
                vc.set(part, x, y, z, "basalt_light" if is_bone else "basalt")

    # Massive Sweeping Curved Dark Basalt Horns arching outward & upward (z = 14..22)
    for sgn in (-1, 1):
        horn_curve = [
            (gx - 1, gy + sgn * 4, 14),
            (gx - 1, gy + sgn * 5, 14),
            (gx,     gy + sgn * 6, 15),
            (gx,     gy + sgn * 7, 16),
            (gx + 1, gy + sgn * 8, 17),
            (gx + 1, gy + sgn * 8, 18),
            (gx + 1, gy + sgn * 7, 19),
            (gx + 1, gy + sgn * 7, 20),
            (gx + 1, gy + sgn * 6, 21),
        ]
        for idx, (hx, hy, hz) in enumerate(horn_curve):
            vc.set(part, hx, hy, hz, "basalt_light")
            if idx <= 5:
                vc.set(part, hx - 1, hy, hz, "basalt")
                vc.set(part, hx, hy, hz - 1, "basalt_light" if idx <= 3 else "basalt")


def draw_wooden_ladder(vc: VoxelCanvas, part: str, x: int, y: int, z0: int, z1: int, axis: str = "y") -> None:
    for z in range(z0, z1 + 1):
        is_rung = (z - z0) % 2 == 1
        if axis == "y":
            vc.set(part, x - 1, y, z, "oak_dark")
            vc.set(part, x + 1, y, z, "oak_dark")
            if is_rung:
                vc.set(part, x, y, z, "oak")
        else:
            vc.set(part, x, y - 1, z, "oak_dark")
            vc.set(part, x, y + 1, z, "oak_dark")
            if is_rung:
                vc.set(part, x, y, z, "oak")


def sculpt_map_09() -> VoxelCanvas:
    vc = VoxelCanvas(COL)
    P = ASSET_ID

    # =========================================================================
    # 1. CHAMFERED VOLCANIC PLINTH + LAVA PERIMETER + CENTRAL CHASM (z = 0..5)
    # =========================================================================
    for x in range(-44, 45):
        for y in range(-28, 29):
            if in_chamfer(x, y, 44, 28, 8):
                vc.set(P, x, y, 0, "basalt_dark" if (abs(x) == 44 or abs(y) == 28) else "basalt")
                vc.set(P, x, y, 1, "basalt")
            if not in_chamfer(x, y, 43, 27, 8):
                continue

            # Outer volcanic parapet wall vs outer glowing lava trench vs playable islands
            is_outer_wall = not in_chamfer(x, y, 41, 25, 8)
            is_outer_trench = in_chamfer(x, y, 41, 25, 8) and not in_chamfer(x, y, 38, 22, 7)

            # Central volcanic magma chasm splitting West plateau from East ridge (x in [-4..+32], flanked around bridge y=0)
            # Carve two deep glowing lava trenches hugging the Y-funnel bridge (y in [-4..-2] & [+2..+4] for x in [-2..+32])
            # plus vertical split channel at x in [-5..-2] reaching South cliff & North trench!
            in_chasm_v = (-5 <= x <= -2) and (abs(y) >= 3)
            in_chasm_bridge = (0 <= x <= 32) and (abs(y) <= 4)

            if is_outer_wall:
                for z in range(2, 6):
                    vc.set(P, x, y, z, "basalt_light" if z == 5 else "basalt")
            elif is_outer_trench or in_chasm_v or in_chasm_bridge:
                # Recessed glowing molten lava at z = 2 (chasm) or z = 4 (outer rim)
                lava_z = 2 if (in_chasm_v or in_chasm_bridge) else 4
                for z in range(2, lava_z):
                    vc.set(P, x, y, z, "basalt")
                is_hot = (
                    (is_outer_trench and (abs(x) == 40 or abs(y) == 24 or abs(x) + abs(y) == 56))
                    or (in_chasm_v and x in (-4, -3))
                    or (in_chasm_bridge and abs(y) == 3)
                )
                vc.set(P, x, y, lava_z, "ember" if is_hot else "lava")
            else:
                # Solid Dark Iron-Red volcanic plateaus (West wedge, North Boost ridge, South ridge, East Citadel pad)
                for z in range(2, 5):
                    vc.set(P, x, y, z, "basalt")
                # Crisp basalt border trim where plateau meets chasm or trench
                near_edge = (
                    not in_chamfer(x, y, 37, 21, 7)
                    or x in (-6, -1)
                    or (0 <= x <= 33 and abs(y) == 5)
                )
                vc.set(P, x, y, 5, "basalt_light" if near_edge else "iron_red")

    # Sculpted Front South cliff lava chutes & chasm spillway (matches Front Elevation!)
    # Central chasm waterfall beneath the bridge at x = -5..-2 (clear y=-28 z=1 lip!)
    for x in range(-5, -1):
        vc.clear(P, x, x, -28, -28, 1, 5)
        for y in range(-27, -21):
            vc.clear(P, x, x, y, y, 3, 7)
            vc.set(P, x, y, 2, "ember" if x in (-4, -3) else "lava")
        for z in range(0, 3):
            vc.set(P, x, -27, z, "ember" if x in (-4, -3) else "lava")
        vc.set(P, x, -28, 0, "ember" if x in (-4, -3) else "lava")

    # Side cliff glowing lava rivulets on South cliff face (x = -33, -15, +14)
    for chute_x in (-33, -15, 14):
        vc.clear(P, chute_x, chute_x + 1, -28, -28, 1, 5)
        for z in range(0, 5):
            vc.set(P, chute_x, -27, z, "ember" if z >= 3 else "lava")
            vc.set(P, chute_x + 1, -27, z, "lava")
        vc.set(P, chute_x, -28, 0, "ember")
        vc.set(P, chute_x + 1, -28, 0, "lava")

    # =========================================================================
    # 2. Y-FUNNEL DUAL CONVERGING LANES + BOLTED IRON FUNNEL BRIDGE
    # =========================================================================
    # Top: (0,115)->(350,115)->(430,270)->(860,270)  => (-43,+16)->(-8,+16)->(0,0)->(+43,0)
    # Bot: (0,425)->(350,425)->(430,270)->(860,270)  => (-43,-16)->(-8,-16)->(0,0)->(+43,0)
    top_pts = [(-41.0,  16.0), (-8.0,  16.0), (0.0, 0.0), (41.0, 0.0)]
    bot_pts = [(-41.0, -16.0), (-8.0, -16.0), (0.0, 0.0), (41.0, 0.0)]

    for x in range(-41, 42):
        for y in range(-20, 21):
            best_d = 999.0
            for poly in (top_pts, bot_pts):
                for si in range(len(poly) - 1):
                    d, _t = dist_point_to_seg(x, y, poly[si][0], poly[si][1], poly[si + 1][0], poly[si + 1][1])
                    if d < best_d:
                        best_d = d
            if best_d <= 2.45:
                vc.clear(P, x, x, y, y, 6, 10)
                if x >= 0:
                    # Bolted Forged-Iron narrow funnel bridge spanning the magma chasm!
                    vc.set(P, x, y, 4, "iron_dark")
                    if best_d >= 1.80:
                        vc.set(P, x, y, 5, "iron")
                        if x % 4 == 0:
                            vc.set(P, x, y, 6, "iron_bright")
                    else:
                        vc.set(P, x, y, 5, "iron_dark" if (x % 3 == 0) else "ash_road")
                else:
                    # Dual Western Ash-Slate entry lanes
                    vc.set(P, x, y, 4, "basalt")
                    vc.set(P, x, y, 5, "ash_curb" if best_d >= 1.85 else "ash_road")

    # Iron bridge arch piers spanning chasm at x = 6, 16, 26
    for px in (6, 16, 26):
        for dy in (-2, -1, 0, 1, 2):
            vc.set(P, px, dy, 2, "basalt_dark")
            vc.set(P, px, dy, 3, "iron_dark")
            if abs(dy) == 2:
                vc.set(P, px - 1, dy, 3, "iron_dark")
                vc.set(P, px + 1, dy, 3, "iron_dark")

    # =========================================================================
    # 3. EXACT 6 BUILD SLOTS (4 STANDARD + CONTRASTING O3 ORANGE & O5 CYAN)
    # =========================================================================
    std_slots = [
        (225, 195),  # O1 (-20, +8)
        (225, 345),  # O2 (-20, -8)
        (485, 350),  # O4 (+6, -8)
        (655, 350),  # O6 (+22, -8)
    ]
    for mx, my in std_slots:
        draw_octagonal_slot(vc, P, m2vx(mx), m2vy(my), base_z=5)

    # O3 (Lo Ren, +20% AS) at (485, 190) -> (+6, +8) — Fiery Orange Forge Dais
    draw_forge_boost_dais(vc, P, m2vx(485), m2vy(190), base_z=5)

    # O5 (Dai Cao, +15% RNG) at (655, 190) -> (+22, +8) — TALLER Cyan-Crystal Watchtower Dais
    draw_range_watchtower_dais(vc, P, m2vx(655), m2vy(190), base_z=5)

    # =========================================================================
    # 4. TWIN HORNED DEMON-SKULL LAVA-VENT WESTERN SPAWN GATEWAYS
    #    at (0, 115) -> (-36, +16) and (0, 425) -> (-36, -16)
    # =========================================================================
    draw_demon_skull_gate(vc, P, -36,  16)
    draw_demon_skull_gate(vc, P, -36, -16)

    # =========================================================================
    # 5. HEAVY ARMORED EASTERN BASE CITADEL at (860, 270) -> (+37, 0)
    # =========================================================================
    cx, cy = 37, 0
    for x in range(cx - 5, cx + 6):
        for y in range(cy - 6, cy + 7):
            ax, ay = abs(x - cx), abs(y - cy)
            # Corner bastion turrets (slightly wider & taller)
            is_corner = (ax >= 4 and ay >= 4)
            max_z = 16 if is_corner else 14
            for z in range(6, max_z + 1):
                # Carve fiery portcullis archway facing West (-X)
                in_gate = (x <= cx - 2) and (ay <= 2) and (6 <= z <= 11)
                if in_gate:
                    if x == cx - 2:
                        # Iron portcullis bars over blazing ember hearth!
                        is_bar = (ay in (-1, 1)) or (z in (8, 10))
                        vc.set(P, x, y, z, "iron_dark" if is_bar else ("ember" if z <= 8 else "lava"))
                    else:
                        vc.clear(P, x, x, y, y, z, z)
                    continue
                # Recessed glowing inner cauldron core on roof (Top Plan focal!)
                if z >= 12 and ax <= 2 and ay <= 2:
                    if z == 12:
                        vc.set(P, x, y, z, "ember" if (ax <= 1 and ay <= 1) else "lava")
                    else:
                        vc.clear(P, x, x, y, y, z, z)
                    continue
                # Crenellated battlements on top edge
                if z == max_z and not is_corner and ((x + y) % 2 == 1):
                    continue
                is_trim = (z in (6, 11, max_z)) or (is_corner and (ax == 5 or ay == 6))
                vc.set(P, x, y, z, "iron" if is_trim else "iron_dark")

    # Glowing armored portcullis gate also framed on East Side Profile (x = 42, y = -2..+2, z = 6..11)
    for y in range(-3, 4):
        for z in range(6, 12):
            if abs(y) <= 2 and z <= 10:
                is_bar = (abs(y) == 1)
                vc.set(P, 42, y, z, "iron_dark" if is_bar else ("ember" if z <= 8 else "lava"))
            else:
                vc.set(P, 42, y, z, "iron_bright")

    # =========================================================================
    # 6. MINIATURE WARM-OAK WOODEN LADDERS
    # =========================================================================
    draw_wooden_ladder(vc, P, -24, -27, 1, 6, axis="y")
    draw_wooden_ladder(vc, P,  20, -27, 1, 6, axis="y")
    draw_wooden_ladder(vc, P,  43, -15, 1, 6, axis="x")
    draw_wooden_ladder(vc, P,  43,  15, 1, 6, axis="x")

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
    mesh = bpy.data.meshes.new("Mesh_Map_09")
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

    obj = bpy.data.objects.new("Map_09_HellmouthFunnel", mesh)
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
            ("REF_Front", "ref_front.png", (0.0,  6.8, 2.2), (90.0, 0.0,   0.0), 18.0),
            ("REF_Top",   "ref_top.png",   (0.0,  0.0, -0.2), (0.0, 0.0,   0.0), 18.0),
            ("REF_Side",  "ref_side.png",  (-9.8, 0.0, 2.2), (90.0, 0.0,  90.0), 11.6),
        ],
        collection_name="REF_Turnaround",
    )
    for emp in ref_col.objects:
        emp.hide_render = True

    stage_col = bpy.data.collections.new("STAGE_SynergyTD_Ref")
    bpy.context.scene.collection.children.link(stage_col)

    sun_data = bpy.data.lights.new("Key_Sun", type="SUN")
    sun_data.energy = 3.2
    sun_data.color = (1.0, 0.94, 0.88)
    sun = bpy.data.objects.new("Key_Sun", sun_data)
    sun.location = (10.0, -14.0, 18.0)
    sun.rotation_euler = (math.radians(42), math.radians(12), math.radians(28))
    stage_col.objects.link(sun)

    fill_data = bpy.data.lights.new("Fill_Sun", type="SUN")
    fill_data.energy = 1.15
    fill_data.color = (0.78, 0.86, 1.0)
    fill = bpy.data.objects.new("Fill_Sun", fill_data)
    fill.location = (-12.0, 10.0, 12.0)
    fill.rotation_euler = (math.radians(-38), math.radians(-18), math.radians(-140))
    stage_col.objects.link(fill)

    world = bpy.context.scene.world or bpy.data.worlds.new("World")
    bpy.context.scene.world = world
    if world.node_tree:
        bg = next((n for n in world.node_tree.nodes if n.type == "BACKGROUND"), None)
        if bg is not None:
            bg.inputs["Color"].default_value = (0.07, 0.08, 0.11, 1.0)
            bg.inputs["Strength"].default_value = 0.85

    cam_data = bpy.data.cameras.new("Camera_Map_34")
    cam_data.lens = 42.0
    cam = bpy.data.objects.new("Camera_Map_34", cam_data)
    cam.location = (5.5, -22.5, 16.0)
    cam.rotation_euler = (Vector((0.0, 0.0, 1.6)) - cam.location).to_track_quat("-Z", "Y").to_euler()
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

    center = Vector((0.0, 0.0, 1.8))
    shots = [
        ("01_front.png",  "ORTHO", 20.5, (0.0, -28.0, 2.2), Vector((0.0, 0.0, 2.2))),
        ("02_top.png",    "ORTHO", 20.5, (0.0,   0.0, 32.0), Vector((0.0, 0.0, 0.0))),
        ("03_side.png",   "ORTHO", 14.5, (28.0,  0.0, 2.2), Vector((0.0, 0.0, 2.2))),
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
                    "name": "Mat_Map09_MatteStone",
                    "surfaceType": "stone",
                    "roughness": 0.86,
                    "metallic": 0.0,
                    "emissiveHex": None,
                },
                {
                    "name": "Mat_Map09_ForgedIron",
                    "surfaceType": "metal",
                    "roughness": 0.38,
                    "metallic": 0.78,
                    "emissiveHex": None,
                },
                {
                    "name": "Mat_Map09_TimberOak",
                    "surfaceType": "wood",
                    "roughness": 0.78,
                    "metallic": 0.0,
                    "emissiveHex": None,
                },
                {
                    "name": "Mat_Map09_ForgeBoost",
                    "surfaceType": "emissive",
                    "roughness": 0.30,
                    "metallic": 0.15,
                    "emissiveHex": "#FB923C",
                },
                {
                    "name": "Mat_Map09_RangeCyan",
                    "surfaceType": "emissive",
                    "roughness": 0.18,
                    "metallic": 0.10,
                    "emissiveHex": "#38BDF8",
                },
                {
                    "name": "Mat_Map09_LavaGlow",
                    "surfaceType": "emissive",
                    "roughness": 0.35,
                    "metallic": 0.0,
                    "emissiveHex": "#F97316",
                },
                {
                    "name": "Mat_Map09_EmberCore",
                    "surfaceType": "emissive",
                    "roughness": 0.20,
                    "metallic": 0.0,
                    "emissiveHex": "#FDE047",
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

        map_col = bpy.data.collections.new("MAP_09_HellmouthFunnel")
        bpy.context.scene.collection.children.link(map_col)

        vc = sculpt_map_09()
        mats = create_pbr_palette_materials(
            args.palette,
            specs=[
                ("Mat_Map09_MatteStone", 0.86, 0.00, 0.20, 0.00),
                ("Mat_Map09_ForgedIron", 0.38, 0.78, 0.50, 0.00),
                ("Mat_Map09_TimberOak",  0.78, 0.00, 0.25, 0.00),
                ("Mat_Map09_ForgeBoost", 0.30, 0.15, 0.35, 0.78),
                ("Mat_Map09_RangeCyan",  0.18, 0.10, 0.45, 1.05),
                ("Mat_Map09_LavaGlow",   0.35, 0.00, 0.20, 0.62),
                ("Mat_Map09_EmberCore",  0.20, 0.00, 0.20, 1.15),
            ],
            image_name="Pal_Map_09.png",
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
            f"MAP_09_BUILT voxels={total_voxels} triangles={tri_count} "
            f"dims_m={dims} z_min={min(zs):.4f} glb_bytes={glb_size} warnings={len(caught)}"
        )
        for w in caught:
            print("  WARN:", w.filename, w.lineno, w.message)


if __name__ == "__main__":
    main()
