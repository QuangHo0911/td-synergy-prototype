#!/usr/bin/env python3
"""
Build the 3D Voxel Diorama Map 'map_06' (Đỉnh Phong Bão Tuyết — Blizzard Summit)
from the 3-view orthographic sheet (FRONT, TOP, SIDE) in a brand-new Blender 5.3+ file.

Exact Coordinate & Scale Standard (matches VoxelStage.ts WORLD_SCALE = 0.02):
  - VOXEL = 0.20 m (1 voxel = 10 gameplay map units on 860 x 540 board)
  - vx = round((mapX - 430) / 10)  in -43 .. +43
  - vy = round((270 - mapY) / 10)  in -27 .. +27 (-Y Front/South, +Y Back/North)
  - Grounded base Z_min = 0.0 m; playable plateau at z = 5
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
PART = "terrain"

PALETTE = [
    ("deep_slate",   ( 30,  45,  66, 255), 0),  # 0 #1E2D42 Deep Glacial Slate
    ("cliff_slate",  ( 38,  59,  87, 255), 0),  # 1 #263B57 Glacier Cliff Slate
    ("road_basalt",  ( 71,  85, 105, 255), 0),  # 2 #475569 Recessed Road Basalt
    ("road_cobble",  (100, 116, 139, 255), 0),  # 3 #64748B Packed Frost-Cobble
    ("snow_white",   (232, 241, 248, 255), 0),  # 4 #E8F1F8 Crisp Snow-Shelf White
    ("snow_shade",   (203, 224, 240, 255), 0),  # 5 #CBE0F0 Cool Snow Rim Bevel
    ("pine_green",   ( 31,  78,  95, 255), 0),  # 6 #1F4E5F Frost-Pine Evergreen
    ("pine_dark",    ( 21,  55,  68, 255), 0),  # 7 #153744 Pine Trunk & Shade
    ("glacier_blue", ( 59, 130, 246, 255), 1),  # 8 #3B82F6 Translucent Glacier Blue
    ("glacier_deep", ( 37,  99, 235, 255), 1),  # 9 #2563EB Deep Ice Facet Blue
    ("frosted_iron", (148, 163, 184, 255), 2),  # 10 #94A3B8 Frosted Iron-Silver
    ("arctic_cyan",  ( 56, 189, 248, 255), 3),  # 11 #38BDF8 Arctic Cyan Crystal Glow
    ("ice_flare",    (223, 247, 255, 255), 3),  # 12 #DFF7FF Pure Ice Flare Core
]

COL = {name: idx for idx, (name, _rgba, _slot) in enumerate(PALETTE)}
COL_MAT = {idx: slot for idx, (_name, _rgba, slot) in enumerate(PALETTE)}

# Exact maps.data.ts coordinates for Map 6 (Dual Parallel Lanes merging at (640, 270))
PATHS_MAP = [
    [(0, 125), (640, 125), (640, 270), (860, 270)],  # Lane A (North)
    [(0, 415), (640, 415), (640, 270), (860, 270)],  # Lane B (South)
]

SLOTS_MAP = [
    (200, 200),  # Ô 1 (A)
    (400, 200),  # Ô 2 (A)
    (560, 200),  # Ô 3 (A)
    (200, 340),  # Ô 4 (B)
    (400, 340),  # Ô 5 (B)
    (560, 340),  # Ô 6 (B)
    (740, 200),  # Ô 7 (Chốt)
]


def m2v(mx: float, my: float) -> tuple[int, int]:
    return (int(round((mx - 430.0) / 10.0)), int(round((270.0 - my) / 10.0)))


def in_island(vx: int, vy: int) -> bool:
    return abs(vx) <= 43 and abs(vy) <= 27 and (abs(vx) + abs(vy) <= 64)


def carve_road_segment(vc: VoxelCanvas, a: tuple[int, int], b: tuple[int, int]) -> None:
    ax, ay = a
    bx, by = b
    steps = max(abs(bx - ax), abs(by - ay), 1)
    pts: set[tuple[int, int]] = set()
    for i in range(steps + 1):
        t = i / steps
        px = int(round(ax + (bx - ax) * t))
        py = int(round(ay + (by - ay) * t))
        pts.add((px, py))

    # Basalt curb (radius 2)
    for px, py in pts:
        for dx in range(-2, 3):
            for dy in range(-2, 3):
                vx, vy = px + dx, py + dy
                if in_island(vx, vy):
                    if vc.parts.get(PART, {}).get((vx, vy, 5)) != COL["road_cobble"]:
                        vc.set(PART, vx, vy, 5, "road_basalt")
    # Packed frost-cobble center (radius 1)
    for px, py in pts:
        for dx in range(-1, 2):
            for dy in range(-1, 2):
                vx, vy = px + dx, py + dy
                if in_island(vx, vy):
                    vc.set(PART, vx, vy, 5, "road_cobble")


def place_build_slot(vc: VoxelCanvas, cx: int, cy: int) -> None:
    """5x5 chamfered octagonal frosted-iron pad at z=5..6 with glowing Arctic Cyan rune ring."""
    for dx in range(-2, 3):
        for dy in range(-2, 3):
            if abs(dx) == 2 and abs(dy) == 2:
                continue
            vx, vy = cx + dx, cy + dy
            vc.set(PART, vx, vy, 5, "cliff_slate")
            if abs(dx) == 2 or abs(dy) == 2:
                vc.set(PART, vx, vy, 6, "frosted_iron")
            elif dx == 0 and dy == 0:
                vc.set(PART, vx, vy, 6, "ice_flare")
            else:
                vc.set(PART, vx, vy, 6, "arctic_cyan")


def place_frost_pine(vc: VoxelCanvas, cx: int, cy: int, base_z: int = 6, height: int = 5) -> None:
    """Lush dark evergreen frost pine tree (#1F4E5F) with crisp snow-dusted tips (#E8F1F8)."""
    vc.set(PART, cx, cy, base_z, "pine_dark")
    z1 = base_z + 1
    for dx in range(-1, 2):
        for dy in range(-1, 2):
            vc.set(PART, cx + dx, cy + dy, z1, "pine_dark" if (abs(dx) == 1 and abs(dy) == 1) else "pine_green")
    for dx, dy in ((2, 0), (-2, 0), (0, 2), (0, -2)):
        if in_island(cx + dx, cy + dy):
            vc.set(PART, cx + dx, cy + dy, z1, "pine_green")
    z2 = base_z + 2
    for dx in range(-1, 2):
        for dy in range(-1, 2):
            if abs(dx) + abs(dy) <= 2:
                vc.set(PART, cx + dx, cy + dy, z2, "pine_green")
    z3 = base_z + 3
    vc.set(PART, cx, cy, z3, "pine_green")
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        vc.set(PART, cx + dx, cy + dy, z3, "pine_green")
    z4 = base_z + 4
    vc.set(PART, cx, cy, z4, "pine_green" if height >= 6 else "snow_white")
    if height >= 5:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            vc.set(PART, cx + dx, cy + dy, z4, "snow_white")
        vc.set(PART, cx, cy, z4 + 1, "snow_white")
    if height >= 6:
        vc.set(PART, cx, cy, z4 + 2, "snow_white")


def place_frost_brazier(vc: VoxelCanvas, cx: int, cy: int, base_z: int = 6) -> None:
    """Forged frosted-iron brazier bowl with blazing Arctic Cyan & Ice Flare frost flame."""
    for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
        vc.set(PART, cx + dx, cy + dy, base_z, "cliff_slate")
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            if abs(dx) + abs(dy) <= 1:
                vc.set(PART, cx + dx, cy + dy, base_z + 1, "frosted_iron")
    vc.set(PART, cx, cy, base_z + 2, "ice_flare")
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        vc.set(PART, cx + dx, cy + dy, base_z + 2, "arctic_cyan")
    vc.set(PART, cx, cy, base_z + 3, "arctic_cyan")
    vc.set(PART, cx, cy, base_z + 4, "ice_flare")


def place_jagged_boulder(vc: VoxelCanvas, cx: int, cy: int, base_z: int = 6, h: int = 3) -> None:
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            if abs(dx) + abs(dy) <= 2:
                vc.set(PART, cx + dx, cy + dy, base_z, "deep_slate" if abs(dx) + abs(dy) == 2 else "cliff_slate")
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            if abs(dx) + abs(dy) <= 1:
                vc.set(PART, cx + dx, cy + dy, base_z + 1, "cliff_slate")
    if h >= 3:
        vc.set(PART, cx, cy, base_z + 2, "cliff_slate")
        vc.set(PART, cx, cy, base_z + 3, "snow_white")
    else:
        vc.set(PART, cx, cy, base_z + 2, "snow_white")


def place_western_spawn_gate(vc: VoxelCanvas, cx: int, cy: int) -> None:
    """Twin Western Blizzard Spawn Gate straddling Lane A or Lane B."""
    for dy_pillar in (-3, -2, 2, 3):
        for dx in (0, 1, 2):
            for z in range(6, 12):
                cname = "glacier_blue" if (abs(dy_pillar) == 3 and z >= 9) else "cliff_slate"
                vc.set(PART, cx + dx, cy + dy_pillar, z, cname)
        vc.set(PART, cx + 2, cy + dy_pillar, 8, "frosted_iron")
        if abs(dy_pillar) == 2:
            vc.set(PART, cx + 2, cy + dy_pillar, 10, "arctic_cyan")
    # Arch top & snow roof
    for dx in (0, 1, 2):
        for dy in range(-3, 4):
            vc.set(PART, cx + dx, cy + dy, 12, "cliff_slate" if abs(dy) <= 2 else "glacier_blue")
            vc.set(PART, cx + dx, cy + dy, 13, "snow_white")
        for dy in (-1, 0, 1):
            vc.set(PART, cx + dx, cy + dy, 14, "snow_white")
    # Hanging icicle & faint cyan portal glow at back edge
    vc.set(PART, cx + 1, cy, 11, "arctic_cyan")
    for dy in (-1, 0, 1):
        for z in range(6, 11):
            vc.set(PART, cx, cy + dy, z, "ice_flare" if (dy == 0 and 7 <= z <= 9) else "arctic_cyan")


def sculpt_map_06() -> VoxelCanvas:
    vc = VoxelCanvas(COL)

    # =========================================================================
    # 1. CHUNKY STEPPED SUMMIT PLINTH BASE (z = 0..5)
    # =========================================================================
    for vx in range(-43, 44):
        for vy in range(-27, 28):
            if not in_island(vx, vy):
                continue
            vc.set(PART, vx, vy, 0, "deep_slate")
            vc.set(PART, vx, vy, 1, "cliff_slate")
            vc.set(PART, vx, vy, 2, "cliff_slate")
            vc.set(PART, vx, vy, 3, "cliff_slate")
            vc.set(PART, vx, vy, 4, "cliff_slate")
            vc.set(PART, vx, vy, 5, "snow_white")

    # Steep beveled summit cliffs, overhanging snow lips & dramatic front icicles
    for vx in range(-43, 44):
        for vy in range(-27, 28):
            if not in_island(vx, vy):
                continue
            is_edge = any(not in_island(vx + dx, vy + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            if not is_edge:
                continue

            if (vx % 9 == 0 and abs(vy) >= 24) or (vy % 8 == 0 and abs(vx) >= 40):
                vc.set(PART, vx, vy, 1, "deep_slate")
                vc.set(PART, vx, vy, 2, "deep_slate")
                vc.set(PART, vx, vy, 3, "deep_slate")

            vc.set(PART, vx, vy, 4, "snow_shade")
            vc.set(PART, vx, vy, 5, "snow_white")

            if vy == -27 and abs(vx) <= 35:
                vc.set(PART, vx, -28, 5, "snow_white")
                if (vx + 40) % 7 in (0, 1, 2, 3):
                    vc.set(PART, vx, -28, 4, "snow_shade")
                if (-33 <= vx <= -22) or (-14 <= vx <= -3) or (7 <= vx <= 19) or (26 <= vx <= 34):
                    vc.set(PART, vx, -28, 0, "deep_slate")
                    vc.set(PART, vx, -28, 1, "cliff_slate")
                    vc.set(PART, vx, -28, 2, "snow_white")
                if vx in (-31, -24, -15, -7, 2, 11, 19, 28, 33):
                    vc.set(PART, vx, -28, 4, "glacier_blue")
                    vc.set(PART, vx, -28, 3, "glacier_blue")
                    vc.set(PART, vx, -28, 2, "arctic_cyan")

            if vx == 43 and abs(vy) <= 19:
                if (-18 <= vy <= -10) or (10 <= vy <= 18):
                    vc.set(PART, 44, vy, 0, "deep_slate")
                    vc.set(PART, 44, vy, 1, "cliff_slate")
                    vc.set(PART, 44, vy, 2, "snow_white")
                if vy in (-16, -9, 9, 16):
                    vc.set(PART, 44, vy, 4, "glacier_blue")
                    vc.set(PART, 44, vy, 3, "arctic_cyan")

    # =========================================================================
    # 2. PACKED FROST-COBBLE PARALLEL LANES A & B (EXACT maps.data.ts)
    # =========================================================================
    for path in PATHS_MAP:
        vpts = [m2v(mx, my) for mx, my in path]
        for i in range(len(vpts) - 1):
            carve_road_segment(vc, vpts[i], vpts[i + 1])

    # =========================================================================
    # 3. EXACT 7 OCTAGONAL FROSTED-IRON & ARCTIC-CYAN RUNE BUILD SLOTS
    # =========================================================================
    for mx, my in SLOTS_MAP:
        sx, sy = m2v(mx, my)
        place_build_slot(vc, sx, sy)

    # =========================================================================
    # 4. RAISED CENTRAL GLACIER ICE-WALL SPINE (x=70..590, y=240..300 -> vx=-36..+16, vy=-3..+3)
    # =========================================================================
    # Sculpted series of faceted translucent blue-ice monoliths with crisp snow ridges (z=6..12)
    # Leaves clean 1-voxel snow buffer (vy=±4) to Slots 1-6 (whose inner edge is vy=±5)!
    spine_peaks = [
        # (x_center, half_len, half_w, peak_z)
        (-32, 4, 2,  9),
        (-24, 5, 3, 11),
        (-14, 6, 3, 10),
        ( -4, 6, 3, 12),  # Tall central glacier monolith peak!
        (  6, 5, 3, 11),
        ( 13, 3, 2,  9),
    ]
    # Continuous low glacier-rock base plinth along vx = -36..+16, vy = -2..+2
    for vx in range(-36, 17):
        for vy in range(-2, 3):
            if abs(vy) == 2 and (vx < -34 or vx > 14):
                continue
            vc.set(PART, vx, vy, 6, "glacier_deep" if abs(vy) == 2 else "glacier_blue")
            if abs(vy) <= 1 and -35 <= vx <= 15:
                vc.set(PART, vx, vy, 7, "glacier_blue")

    # Faceted stepped glacier crystal monolith peaks along the spine (sharp jagged glacial ridge!)
    for cx, hl, hw, pz in spine_peaks:
        for vx in range(cx - hl, cx + hl + 1):
            if vx < -36 or vx > 16:
                continue
            for vy in range(-hw, hw + 1):
                if abs(vy) > 3:
                    continue
                norm_x = abs(vx - cx) / max(hl, 1)
                norm_y = abs(vy) / max(hw, 1)
                dist = norm_x * 0.65 + norm_y * 0.65
                if dist > 1.05:
                    continue
                local_top = int(round(6 + (pz - 5) * max(0.0, 1.0 - dist * 0.85)))
                for z in range(6, local_top + 1):
                    if z == local_top and dist < 0.28:
                        cname = "snow_white"
                    elif z == local_top and abs(vy) <= 1 and norm_x < 0.50:
                        cname = "arctic_cyan"
                    elif (vx + vy) % 3 == 0 and z >= 7:
                        cname = "glacier_deep"
                    else:
                        cname = "glacier_blue"
                    vc.set(PART, vx, vy, z, cname)
        # Sharp crystal ridge peak on top of each glacier monolith
        if pz >= 10:
            vc.set(PART, cx, 0, pz + 1, "snow_white" if pz == 12 else "arctic_cyan")
            vc.set(PART, cx, 0, pz, "arctic_cyan" if pz == 12 else "glacier_blue")

    # =========================================================================
    # 5. TWIN WESTERN BLIZZARD SPAWN GATES AT (0,125) & (0,415)
    # =========================================================================
    place_western_spawn_gate(vc, -42, 14)   # Lane A (North)
    place_western_spawn_gate(vc, -42, -14)  # Lane B (South)

    # =========================================================================
    # 6. TOWERING 3-TIER ICE-CROWN FORTRESS SPIRE AT (860, 270) -> (39, 0), z = 6..24
    # =========================================================================
    fx, fy = 38, 0  # Centered at x=38 so full octagonal radius 5 sits cleanly on board (33..43) — wait: Slot 7 is at (31,7) so vx=29..33!
    # Put fortress center at fx = 39 (radius 5 -> vx = 34..43, vy = -5..+5) -> clean snow gap to Slot 7 (vx=29..33, vy=5..9)!
    fx, fy = 39, 0

    def in_oct(dx: int, dy: int, r: int, cut: int) -> bool:
        return abs(dx) <= r and abs(dy) <= r and (abs(dx) + abs(dy) <= cut)

    # Tier 1 Keep Base (z = 6..11, r = 5, cut = 7) -> vx in 34..43, vy in -5..+5
    for dx in range(-5, 5):  # clamp at +4 so vx <= 43
        for dy in range(-5, 6):
            if not in_oct(dx, dy, 5, 7):
                continue
            vx, vy = fx + dx, fy + dy
            if not in_island(vx, vy):
                continue
            is_outer = not in_oct(dx, dy, 4, 6)
            for z in range(6, 12):
                # Open arched portal entrance on West face (dx <= -3, |dy| <= 1, z = 6..10)
                if dx <= -2 and abs(dy) <= 1 and z <= 10:
                    if dx == -2:
                        vc.set(PART, vx, vy, z, "ice_flare" if (dy == 0 and 7 <= z <= 9) else "arctic_cyan")
                    elif z == 10 and abs(dy) == 1:
                        vc.set(PART, vx, vy, z, "frosted_iron")
                    continue
                if z == 6:
                    cname = "cliff_slate"
                elif z == 11:
                    cname = "snow_white" if is_outer else "snow_shade"
                elif is_outer and (abs(dx) == 5 or abs(dy) == 5):
                    cname = "glacier_blue" if (dx + dy) % 2 == 0 else "glacier_deep"
                else:
                    cname = "glacier_blue"
                vc.set(PART, vx, vy, z, cname)
            # Thick overhanging snow cornice at z = 11..12
            if is_outer:
                vc.set(PART, vx, vy, 12, "snow_white")

    # Portal iron frame & keystone flare on West face of Tier 1
    for dy in (-2, 2):
        for z in range(6, 11):
            vc.set(PART, fx - 5, dy, z, "frosted_iron" if z in (8, 10) else "cliff_slate")
    vc.set(PART, fx - 5, 0, 11, "ice_flare")
    vc.set(PART, fx - 5, -1, 11, "arctic_cyan")
    vc.set(PART, fx - 5,  1, 11, "arctic_cyan")

    # Tier 2 Stepped Octagonal Ice Keep Drum (z = 12..16, r = 4, cut = 6)
    for dx in range(-4, 5):
        for dy in range(-4, 5):
            if not in_oct(dx, dy, 4, 6):
                continue
            vx, vy = fx + dx, fy + dy
            if not in_island(vx, vy):
                continue
            is_outer = not in_oct(dx, dy, 3, 5)
            for z in range(12, 17):
                if z == 16:
                    cname = "snow_white"
                elif is_outer and (abs(dx) == 4 or abs(dy) == 4):
                    cname = "glacier_deep" if (dx + dy + z) % 3 == 0 else "glacier_blue"
                else:
                    cname = "glacier_blue"
                vc.set(PART, vx, vy, z, cname)
            # Vertical glowing rune strips on Tier 2 cardinal faces
            if (dx == -4 and dy == 0) or (dx == 0 and abs(dy) == 4):
                vc.set(PART, vx, vy, 13, "arctic_cyan")
                vc.set(PART, vx, vy, 14, "arctic_cyan")

    # Tier 3 Upper Ice-Crown Citadel Drum (z = 17..20, r = 2..3, cut = 4)
    for dx in range(-3, 4):
        for dy in range(-3, 4):
            if not in_oct(dx, dy, 3, 4):
                continue
            vx, vy = fx + dx, fy + dy
            if not in_island(vx, vy):
                continue
            for z in range(17, 21):
                if z == 20:
                    cname = "snow_white"
                elif abs(dx) == 3 or abs(dy) == 3:
                    cname = "glacier_blue" if z % 2 == 1 else "glacier_deep"
                else:
                    cname = "glacier_blue"
                vc.set(PART, vx, vy, z, cname)

    # Blazing Multi-Prong Crystalline Crown Spire (z = 21..26!)
    # Central tall flaring ice-crystal spire (z = 21..26)
    for z in range(21, 27):
        vc.set(PART, fx, fy, z, "ice_flare" if z >= 24 else "arctic_cyan")
    # 4 Inner cardinal crystal facets (z = 21..24)
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        vc.set(PART, fx + dx, fy + dy, 21, "glacier_blue")
        vc.set(PART, fx + dx, fy + dy, 22, "arctic_cyan")
        vc.set(PART, fx + dx, fy + dy, 23, "arctic_cyan")
        vc.set(PART, fx + dx, fy + dy, 24, "ice_flare")
    # 4 Diagonal outer crown prongs (z = 21..23)
    for dx, dy in ((2, 0), (-2, 0), (0, 2), (0, -2), (1, 1), (-1, 1), (1, -1), (-1, -1)):
        vc.set(PART, fx + dx, fy + dy, 21, "glacier_blue")
        vc.set(PART, fx + dx, fy + dy, 22, "arctic_cyan")
        if abs(dx) == 2 or abs(dy) == 2:
            vc.set(PART, fx + dx, fy + dy, 23, "ice_flare")

    # =========================================================================
    # 7. GLOWING FROST BRAZIERS, JAGGED SUMMIT BOULDERS & SNOW-PINES
    # =========================================================================
    # Glowing cyan frost braziers flanking merge choke (640,270 -> (21,0)) & borders!
    brazier_spots = [
        (26,  4), (26, -4),   # Flanking the final Fortress choke!
        (-28, 22), (15, 22),  # North border beacons
        (-28, -22), (15, -22),# South border beacons
    ]
    for bx, by in brazier_spots:
        if in_island(bx, by):
            place_frost_brazier(vc, bx, by, base_z=6)

    # Jagged glacier summit boulders framing corners & borders
    boulder_spots = [
        (-36, 21, 6, 3), (-6, 23, 6, 3), (-35, -21, 6, 3), (8, -23, 6, 2), (33, -15, 6, 3),
    ]
    for rx, ry, bz, rh in boulder_spots:
        if in_island(rx, ry):
            place_jagged_boulder(vc, rx, ry, base_z=bz, h=rh)

    # Snow-dusted dark evergreen frost pines along outer North & South borders
    pine_spots = [
        # NW & NE
        (-33, 23, 6, 5), (-22, 23, 6, 5), (-14, 24, 6, 5), (4, 23, 6, 5),
        (21, 22, 6, 5), (26, 21, 6, 6), (31, 18, 6, 5), (35, 14, 6, 5),
        # SW & SE
        (-39, -20, 6, 4), (-32, -23, 6, 5), (-20, -23, 6, 5), (-10, -24, 6, 5),
        (21, -22, 6, 5), (26, -20, 6, 6), (31, -18, 6, 5), (36, -13, 6, 4),
    ]
    for px, py, bz, ph in pine_spots:
        if in_island(px, py):
            place_frost_pine(vc, px, py, base_z=bz, height=ph)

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
    mesh = bpy.data.meshes.new("Mesh_Map_06_BlizzardSummit")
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

    obj = bpy.data.objects.new("Map_06_BlizzardSummit", mesh)
    for m in mats:
        obj.data.materials.append(m)
    col.objects.link(obj)

    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    return obj


def build_stage_and_refs(ref_dir: str) -> None:
    setup_orthographic_ref_empties(
        ref_dir=ref_dir,
        plates=[
            ("REF_Front", "ref_front.png", (0.0,  6.5, 2.2), (90.0, 0.0,  0.0), 17.4),
            ("REF_Top",   "ref_top.png",   (0.0,  0.0, -0.2), (0.0,  0.0,  0.0), 17.4),
            ("REF_Side",  "ref_side.png",  (-9.6, 0.0, 2.2), (90.0, 0.0, 90.0), 11.0),
        ],
        collection_name="REF_Turnaround",
    )

    stage_col = bpy.data.collections.new("STAGE_SynergyTD_Ref")
    bpy.context.scene.collection.children.link(stage_col)

    sun_data = bpy.data.lights.new("Key_Sun", type="SUN")
    sun_data.energy = 3.2
    sun_data.color = (0.98, 0.99, 1.0)
    sun = bpy.data.objects.new("Key_Sun", sun_data)
    sun.location = (6.0, -10.0, 16.0)
    sun.rotation_euler = (math.radians(42), math.radians(12), math.radians(28))
    stage_col.objects.link(sun)

    fill_data = bpy.data.lights.new("Fill_Area", type="AREA")
    fill_data.energy = 450.0
    fill_data.size = 18.0
    fill_data.color = (0.76, 0.89, 1.0)
    fill = bpy.data.objects.new("Fill_Area", fill_data)
    fill.location = (-10.0, -12.0, 10.0)
    fill.rotation_euler = (Vector((0, 0, 1.5)) - fill.location).to_track_quat("-Z", "Y").to_euler()
    stage_col.objects.link(fill)

    rim_data = bpy.data.lights.new("Rim_Sun", type="SUN")
    rim_data.energy = 1.1
    rim_data.color = (0.65, 0.86, 1.0)
    rim = bpy.data.objects.new("Rim_Sun", rim_data)
    rim.location = (-8.0, 12.0, 10.0)
    rim.rotation_euler = (math.radians(-50), math.radians(-10), math.radians(-20))
    stage_col.objects.link(rim)

    world = bpy.context.scene.world or bpy.data.worlds.new("World")
    bpy.context.scene.world = world
    if world.node_tree:
        bg = next((n for n in world.node_tree.nodes if n.type == "BACKGROUND"), None)
        if bg is not None:
            bg.inputs["Color"].default_value = (0.06, 0.09, 0.14, 1.0)
            bg.inputs["Strength"].default_value = 0.85

    cam_data = bpy.data.cameras.new("Camera_Map_34")
    cam_data.lens = 36.0
    cam = bpy.data.objects.new("Camera_Map_34", cam_data)
    cam.location = (-4.5, -18.5, 13.5)
    cam.rotation_euler = (Vector((0.6, 0.0, 1.8)) - cam.location).to_track_quat("-Z", "Y").to_euler()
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
    scene.render.resolution_y = 600
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"

    cam_data = bpy.data.cameras.new("Camera_Ortho_Tmp")
    cam_obj = bpy.data.objects.new("Camera_Ortho_Tmp", cam_data)
    bpy.context.scene.collection.objects.link(cam_obj)
    prev_cam = scene.camera
    scene.camera = cam_obj

    center = Vector((0.6, 0.0, 1.8))
    shots = [
        ("01_front.png",  "ORTHO", 21.0, (0.0, -25.0, 2.3), Vector((0.0, 0.0, 2.3))),
        ("02_top.png",    "ORTHO", 20.0, (0.0,  0.0, 28.0), Vector((0.0, 0.0, 0.0))),
        ("03_side.png",   "ORTHO", 14.5, (25.0, 0.0,  2.4), Vector((0.0, 0.0, 2.4))),
        ("04_hero34.png", "PERSP", 35.0, (-4.5, -18.5, 13.5), center),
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


def parse_args() -> argparse.Namespace:
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--blend", default="/Users/apple/game-builder/assets/blender/maps/map_06.blend")
    p.add_argument("--glb", default="/Users/apple/game-builder/public/assets/models/map_06.glb")
    p.add_argument("--palette", default="/Users/apple/game-builder/assets/textures/pal_map_06.png")
    p.add_argument("--ref-dir", default="/Users/apple/game-builder/assets/references/map_06")
    p.add_argument("--render-dir", default="/Users/apple/game-builder/assets/references/map_06/renders_3d")
    p.add_argument("--stats-json", default="")
    return p.parse_args(argv)


def main() -> None:
    args = parse_args()
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always", DeprecationWarning)

        reset_scene()
        bpy.context.scene.unit_settings.system = "METRIC"
        bpy.context.scene.unit_settings.scale_length = 1.0

        write_palette_png(args.palette, PALETTE, PALETTE_WIDTH)

        map_col = bpy.data.collections.new("MAP_06_BlizzardSummit")
        bpy.context.scene.collection.children.link(map_col)

        vc = sculpt_map_06()
        mats = create_pbr_palette_materials(
            args.palette,
            specs=[
                ("Mat_Map06_Terrain",    0.84, 0.00, 0.25, 0.00),
                ("Mat_Map06_IceCrystal", 0.28, 0.05, 0.65, 0.14),
                ("Mat_Map06_Metal",      0.30, 0.80, 0.55, 0.00),
                ("Mat_Map06_Emissive",   0.22, 0.00, 0.35, 1.25),
            ],
            image_name="Pal_Map_06.png",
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
        dims = {
            "width": round(max(xs) - min(xs), 3),
            "depth": round(max(ys) - min(ys), 3),
            "height": round(max(zs) - min(zs), 3),
        }
        total_voxels = sum(len(v) for v in vc.parts.values())
        glb_size = os.path.getsize(args.glb)

        stats = {
            "assetId": "map_06",
            "voxels": total_voxels,
            "triangles": tri_count,
            "dims_m": dims,
            "z_min": round(min(zs), 4),
            "glb_bytes": glb_size,
            "warnings": len(caught),
        }
        if args.stats_json:
            with open(args.stats_json, "w", encoding="utf-8") as fp:
                json.dump(stats, fp, indent=2)

        print(
            f"MAP_06_BUILT voxels={total_voxels} triangles={tri_count} "
            f"dims_m=({dims['width']}, {dims['depth']}, {dims['height']}) "
            f"z_min={min(zs):.4f} glb_bytes={glb_size} warnings={len(caught)}"
        )
        for w in caught:
            print("  WARN:", w.filename, w.lineno, w.message)


if __name__ == "__main__":
    main()
