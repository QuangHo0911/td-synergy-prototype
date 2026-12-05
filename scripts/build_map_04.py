#!/usr/bin/env python3
"""
Build the 3D Voxel Diorama Map 'map_04' (Hẻm Núi Chia Đôi — Split Frost Canyon)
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

# Biome 2 Frostpeak Curated Palette
# mat_slot:
#   0 = Terrain (matte rock, basalt, frost-cobble, crisp snow, dark evergreen pine)
#   1 = IceCrystal (translucent-look glacier blue crystal facets, crisp specular + subtle glow)
#   2 = Metal (frosted iron-silver build slot sockets & gate brackets)
#   3 = Emissive (arctic cyan runes, chasm rift glow, sanctuary portal core)
PALETTE = [
    ("deep_slate",   ( 30,  45,  66, 255), 0),  # 0 #1E2D42 Deep Glacial Slate
    ("cliff_slate",  ( 38,  59,  87, 255), 0),  # 1 #263B57 Glacier Cliff Slate
    ("road_basalt",  ( 71,  85, 105, 255), 0),  # 2 #475569 Recessed Road Basalt
    ("road_cobble",  (100, 116, 139, 255), 0),  # 3 #64748B Packed Frost-Cobble
    ("snow_white",   (232, 241, 248, 255), 0),  # 4 #E8F1F8 Crisp Snow-Shelf White
    ("snow_shade",   (203, 224, 240, 255), 0),  # 5 #CBE0F0 Cool Snow Rim Bevel
    ("pine_green",   ( 31,  78,  95, 255), 0),  # 6 #1F4E5F Frost-Pine Evergreen
    ("pine_dark",    ( 21,  55,  68, 255), 0),  # 7 #153744 Pine Trunk & Lower Shade
    ("glacier_blue", ( 59, 130, 246, 255), 1),  # 8 #3B82F6 Translucent Glacier Blue
    ("glacier_deep", ( 37,  99, 235, 255), 1),  # 9 #2563EB Deep Ice Facet Blue
    ("frosted_iron", (148, 163, 184, 255), 2),  # 10 #94A3B8 Frosted Iron-Silver
    ("arctic_cyan",  ( 56, 189, 248, 255), 3),  # 11 #38BDF8 Arctic Cyan Crystal Glow
    ("ice_flare",    (223, 247, 255, 255), 3),  # 12 #DFF7FF Pure Ice Flare Core
]

COL = {name: idx for idx, (name, _rgba, _slot) in enumerate(PALETTE)}
COL_MAT = {idx: slot for idx, (_name, _rgba, slot) in enumerate(PALETTE)}

# Exact maps.data.ts coordinates for Map 4
PATHS_MAP = [
    [(0, 260), (180, 260), (180, 125), (660, 125), (660, 270), (860, 270)],
    [(0, 260), (180, 260), (180, 420), (430, 420), (430, 310), (660, 310), (660, 270), (860, 270)],
]

SLOTS_MAP = [
    (310, 195),  # Ô 1 (Bắc)
    (525, 195),  # Ô 2 (Bắc)
    (295, 345),  # Ô 3 (Nam)
    (535, 380),  # Ô 4 (Nam)
    (660, 195),  # Ô 5 (Giao)
    (750, 345),  # Ô 6 (Giao)
]


def m2v(mx: float, my: float) -> tuple[int, int]:
    return (int(round((mx - 430.0) / 10.0)), int(round((270.0 - my) / 10.0)))


def in_island(vx: int, vy: int) -> bool:
    return abs(vx) <= 43 and abs(vy) <= 27 and (abs(vx) + abs(vy) <= 64)


def in_fissure(vx: int, vy: int) -> bool:
    """Central sunken Glacial Fissure dividing North & South branches (clear of all roads & 6 slots)."""
    if vx < -19 or vx > 17:
        return False
    # Taper ends cleanly into a dramatic jagged diamond/canyon rift
    if vx <= -16:
        half_n = max(1, vx + 20)
        half_s = max(1, vx + 20)
        return -half_s <= vy <= half_n
    if vx >= 13:
        rem = 18 - vx
        return 0 <= vy <= min(4, rem)
    if vx < -3:
        return -4 <= vy <= 4
    # Step north slightly on the East half to clear the raised South canyon branch (vy = -4)
    return 0 <= vy <= 4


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

    # First lay basalt curb (radius 2)
    for px, py in pts:
        for dx in range(-2, 3):
            for dy in range(-2, 3):
                vx, vy = px + dx, py + dy
                if in_island(vx, vy) and not in_fissure(vx, vy):
                    if vc.parts.get(PART, {}).get((vx, vy, 5)) != COL["road_cobble"]:
                        vc.set(PART, vx, vy, 5, "road_basalt")
    # Then lay clean packed frost-cobble center (radius 1)
    for px, py in pts:
        for dx in range(-1, 2):
            for dy in range(-1, 2):
                vx, vy = px + dx, py + dy
                if in_island(vx, vy) and not in_fissure(vx, vy):
                    vc.set(PART, vx, vy, 5, "road_cobble")


def place_build_slot(vc: VoxelCanvas, cx: int, cy: int) -> None:
    """5x5 chamfered octagonal frosted-iron pedestal at z=5..6 with glowing Arctic Cyan rune ring."""
    for dx in range(-2, 3):
        for dy in range(-2, 3):
            if abs(dx) == 2 and abs(dy) == 2:
                continue  # Chamfered octagon corners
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
    # Wide dark evergreen lower boughs (3x3 solid + cardinal flares)
    z1 = base_z + 1
    for dx in range(-1, 2):
        for dy in range(-1, 2):
            vc.set(PART, cx + dx, cy + dy, z1, "pine_dark" if (abs(dx) == 1 and abs(dy) == 1) else "pine_green")
    for dx, dy in ((2, 0), (-2, 0), (0, 2), (0, -2)):
        if in_island(cx + dx, cy + dy):
            vc.set(PART, cx + dx, cy + dy, z1, "pine_green")
    # Second evergreen tier (3x3 diamond, rich teal-green)
    z2 = base_z + 2
    for dx in range(-1, 2):
        for dy in range(-1, 2):
            if abs(dx) + abs(dy) <= 2:
                vc.set(PART, cx + dx, cy + dy, z2, "pine_green")
    # Third tier (plus shape, evergreen with snow flecks on top corners)
    z3 = base_z + 3
    vc.set(PART, cx, cy, z3, "pine_green")
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        vc.set(PART, cx + dx, cy + dy, z3, "pine_green")
    # Fourth tier + crisp snow-dusted crown tip
    z4 = base_z + 4
    vc.set(PART, cx, cy, z4, "pine_green" if height >= 6 else "snow_white")
    if height >= 5:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            vc.set(PART, cx + dx, cy + dy, z4, "snow_white")
        vc.set(PART, cx, cy, z4 + 1, "snow_white")
    if height >= 6:
        vc.set(PART, cx, cy, z4 + 2, "snow_white")


def place_ice_crystal(vc: VoxelCanvas, cx: int, cy: int, base_z: int, height: int, glow_tip: bool = True) -> None:
    """Faceted voxel ice crystal spire."""
    for dz in range(height):
        z = base_z + dz
        if dz < height - 2:
            vc.set(PART, cx, cy, z, "glacier_blue")
            if dz < max(1, height // 2):
                vc.set(PART, cx + 1, cy, z, "glacier_deep")
                vc.set(PART, cx, cy + 1, z, "glacier_blue")
        elif dz == height - 2:
            vc.set(PART, cx, cy, z, "arctic_cyan" if glow_tip else "glacier_blue")
        else:
            vc.set(PART, cx, cy, z, "ice_flare" if glow_tip else "arctic_cyan")


def sculpt_map_04() -> VoxelCanvas:
    vc = VoxelCanvas(COL)

    # =========================================================================
    # 1. CHUNKY STEPPED GLACIAL PLINTH BASE (z = 0..5)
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

    # Stepped rock buttress shelves & overhanging snow rim + hanging icicles along outer cliffs
    for vx in range(-43, 44):
        for vy in range(-27, 28):
            if not in_island(vx, vy):
                continue
            is_edge = any(not in_island(vx + dx, vy + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            if not is_edge:
                continue

            # Dark cliff crevice stripes for architectural rhythm (clean periodic blocks, not noisy)
            if (vx % 9 == 0 and abs(vy) >= 24) or (vy % 8 == 0 and abs(vx) >= 40):
                vc.set(PART, vx, vy, 1, "deep_slate")
                vc.set(PART, vx, vy, 2, "deep_slate")
                vc.set(PART, vx, vy, 3, "deep_slate")

            # Crisp snow overhang lip at z = 4..5
            vc.set(PART, vx, vy, 4, "snow_shade")
            vc.set(PART, vx, vy, 5, "snow_white")

            # Front (-Y) cliff dramatic continuous overhanging snow shelf & hanging icicle fangs
            if vy == -27 and abs(vx) <= 35:
                # Continuous lush overhanging snow shelf (zero noisy comb/piano-key pattern!)
                vc.set(PART, vx, -28, 5, "snow_white")
                if (vx + 40) % 7 in (0, 1, 2, 3):
                    vc.set(PART, vx, -28, 4, "snow_shade")
                # Stepped lower bedrock buttresses with mini snow drifts (matches Front elevation)
                if (-33 <= vx <= -24) or (-14 <= vx <= -4) or (8 <= vx <= 19) or (26 <= vx <= 33):
                    vc.set(PART, vx, -28, 0, "deep_slate")
                    vc.set(PART, vx, -28, 1, "cliff_slate")
                    vc.set(PART, vx, -28, 2, "snow_white")
                # Crisp hanging icicle fangs descending from the smooth overhanging snow shelf
                if vx in (-31, -22, -12, -2, 9, 18, 28):
                    vc.set(PART, vx, -28, 4, "glacier_blue")
                    vc.set(PART, vx, -28, 3, "glacier_blue")
                    vc.set(PART, vx, -28, 2, "arctic_cyan")
                elif vx in (-27, -17, -7, 4, 14, 23, 32):
                    vc.set(PART, vx, -28, 4, "glacier_blue")
                    vc.set(PART, vx, -28, 3, "arctic_cyan")

            # East (+X) side cliff buttress & icicles (matches Side Profile)
            if vx == 43 and abs(vy) <= 19:
                if (-18 <= vy <= -10) or (10 <= vy <= 18):
                    vc.set(PART, 44, vy, 0, "deep_slate")
                    vc.set(PART, 44, vy, 1, "cliff_slate")
                    vc.set(PART, 44, vy, 2, "snow_white")
                if vy in (-16, -9, 9, 16):
                    vc.set(PART, 44, vy, 4, "glacier_blue")
                    vc.set(PART, 44, vy, 3, "arctic_cyan")

    # =========================================================================
    # 2. DEEP RECESSED CENTRAL GLACIAL FISSURE / ICE CHASM
    # =========================================================================
    for vx in range(-20, 19):
        for vy in range(-5, 6):
            if not in_fissure(vx, vy):
                continue
            vc.clear(PART, vx, vx, vy, vy, 2, 5)
            vc.set(PART, vx, vy, 0, "deep_slate")
            vc.set(PART, vx, vy, 1, "deep_slate")
            # Glowing arctic cyan rift vein deep in the chasm floor
            if (vx <= -4 and vy == 0) or (vx > -4 and vy == 2):
                vc.set(PART, vx, vy, 1, "arctic_cyan")

    # Sculpt beveled chasm rim snow walls + jagged crystal teeth inside the chasm
    for vx in range(-20, 19):
        for vy in range(-6, 6):
            if in_fissure(vx, vy):
                continue
            if any(in_fissure(vx + dx, vy + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                vc.set(PART, vx, vy, 4, "snow_shade")
                vc.set(PART, vx, vy, 3, "deep_slate")
                vc.set(PART, vx, vy, 2, "deep_slate")

    # Jagged translucent glowing ice crystal spires erupting from the chasm floor
    chasm_crystals = [
        (-14, -2, 2, 6),
        (-11,  2, 2, 5),
        ( -7, -1, 2, 8),  # Hero tall mid-chasm spire peeking above Front elevation!
        ( -5,  1, 2, 6),
        ( -1,  2, 2, 5),
        (  5,  1, 2, 7),
        (  9,  2, 2, 6),
        ( 13,  2, 2, 5),
    ]
    for cx, cy, bz, h in chasm_crystals:
        place_ice_crystal(vc, cx, cy, bz, h, glow_tip=True)

    # =========================================================================
    # 3. PACKED FROST-COBBLE ROADS (EXACT maps.data.ts NORTH & SOUTH BRANCHES)
    # =========================================================================
    for path in PATHS_MAP:
        vpts = [m2v(mx, my) for mx, my in path]
        for i in range(len(vpts) - 1):
            carve_road_segment(vc, vpts[i], vpts[i + 1])

    # =========================================================================
    # 4. EXACT 6 OCTAGONAL FROSTED-IRON & ARCTIC-CYAN RUNE BUILD SLOTS
    # =========================================================================
    for mx, my in SLOTS_MAP:
        sx, sy = m2v(mx, my)
        place_build_slot(vc, sx, sy)

    # =========================================================================
    # 5. WESTERN FROSTED SPAWN ARCHWAY AT (0,260) & FORK PILLAR AT (180,260)
    # =========================================================================
    # Spawn archway straddling road at vx = -41..-39, vy = 1 (opening vy = -1..+3)
    for vx in (-41, -40, -39):
        for vy_pillar in (-3, -2, 4, 5):
            for z in range(6, 12):
                vc.set(PART, vx, vy_pillar, z, "cliff_slate" if z < 10 else "glacier_blue")
        # Iron bracket accent
        vc.set(PART, -39, -2, 8, "frosted_iron")
        vc.set(PART, -39,  4, 8, "frosted_iron")
        # Cyan rune inset
        vc.set(PART, -39, -2, 9, "arctic_cyan")
        vc.set(PART, -39,  4, 9, "arctic_cyan")
    # Arch lintel & snow cap
    for vx in (-41, -40, -39):
        for vy in range(-3, 6):
            vc.set(PART, vx, vy, 12, "cliff_slate" if abs(vy - 1) <= 2 else "glacier_blue")
            vc.set(PART, vx, vy, 13, "snow_white")
        for vy in range(-1, 4):
            vc.set(PART, vx, vy, 14, "snow_white")
    # Hanging icicle under spawn arch keystone
    vc.set(PART, -40, 1, 11, "arctic_cyan")
    vc.set(PART, -40, 1, 10, "ice_flare")

    # Carved stone fork pillar at (180, 260) -> (-25, 1), offset slightly east to (-22, 1) so road fork is crisp
    fx, fy = -22, 1
    for dx in (-1, 0):
        for dy in (-1, 0, 1):
            vc.set(PART, fx + dx, fy + dy, 6, "cliff_slate")
    for z in range(7, 11):
        vc.set(PART, fx, fy, z, "cliff_slate" if z < 10 else "frosted_iron")
    vc.set(PART, fx, fy - 1, 9, "arctic_cyan")
    vc.set(PART, fx, fy + 1, 9, "arctic_cyan")
    vc.set(PART, fx, fy, 11, "snow_white")

    # =========================================================================
    # 6. EASTERN FROST-PLATED SANCTUARY CITADEL GATE AT (860, 270) -> (+43, 0)
    # =========================================================================
    # Twin snow-capped slate & glacier-ice towers at vy = -6..-3 and vy = +3..+6, vx = 38..42
    for tower_y0, tower_y1 in ((-6, -3), (3, 6)):
        for vx in range(38, 43):
            for vy in range(tower_y0, tower_y1 + 1):
                for z in range(6, 15):
                    is_corner = (vx in (38, 42)) and (vy in (tower_y0, tower_y1))
                    if is_corner and z <= 12:
                        cname = "glacier_blue"
                    elif z == 10:
                        cname = "frosted_iron"
                    else:
                        cname = "cliff_slate"
                    vc.set(PART, vx, vy, z, cname)
                # Battlement crown + thick snow cap
                vc.set(PART, vx, vy, 15, "snow_shade")
                vc.set(PART, vx, vy, 16, "snow_white")
        # Glowing cyan vertical rune slot on inner West face of each tower
        mid_y = (tower_y0 + tower_y1) // 2
        for z in (8, 9, 11, 12):
            vc.set(PART, 38, mid_y, z, "arctic_cyan")
        # Faceted glacier buttress flanking outside of each tower
        out_y = tower_y0 - 1 if tower_y0 < 0 else tower_y1 + 1
        for z in range(6, 10):
            vc.set(PART, 40, out_y, z, "glacier_blue" if z < 9 else "arctic_cyan")

    # Central Citadel Gatehouse wall & glowing Arctic Cyan / Ice Flare Portal Arch (vy = -2..+2)
    for vx in range(39, 43):
        for vy in range(-2, 3):
            # Portal luminous core recessed inside arch
            if vx >= 41:
                for z in range(6, 12):
                    if abs(vy) <= 1 and z <= 10:
                        vc.set(PART, vx, vy, z, "ice_flare" if (vy == 0 and 7 <= z <= 9) else "arctic_cyan")
                    else:
                        vc.set(PART, vx, vy, z, "glacier_blue")
            # Upper gatehouse battlements & glacier armor crown
            vc.set(PART, vx, vy, 12, "glacier_blue")
            vc.set(PART, vx, vy, 13, "glacier_blue" if abs(vy) <= 1 else "cliff_slate")
            if abs(vy) <= 1:
                vc.set(PART, vx, vy, 14, "arctic_cyan")
    # Keystone flare & citadel snow cornice
    vc.set(PART, 39, 0, 13, "ice_flare")
    for vy in (-2, -1, 0, 1, 2):
        vc.set(PART, 41, vy, 14, "snow_white")

    # =========================================================================
    # 7. ELEVATED NORTH RIDGE SNOW LEDGES, OUTER ICE SPIRES & FROST PINES
    # =========================================================================
    # Elevated crisp snow ridge along outer North border (vy = 20..26, z = 6) matching Side profile
    for vx in range(-36, 36):
        for vy in range(20, 27):
            if in_island(vx, vy):
                vc.set(PART, vx, vy, 6, "snow_white")

    # Outer North icicle crystal clusters (matching Top & Front views)
    outer_crystals = [
        (-24, 23, 7, 6), (-22, 24, 7, 4),
        ( -4, 24, 7, 7), ( -2, 23, 7, 5), (-6, 23, 7, 5),
        ( 16, 23, 7, 6), ( 18, 24, 7, 4),
        (-30, -21, 6, 5), (-28, -22, 6, 4),
    ]
    for cx, cy, bz, h in outer_crystals:
        place_ice_crystal(vc, cx, cy, bz, h, glow_tip=True)

    # Snow-dusted dark evergreen frost pines framing outer North & South borders
    pine_spots = [
        # NW cluster
        (-36, 20, 7, 5), (-32, 22, 7, 6), (-28, 20, 7, 5), (-38, 14, 6, 5), (-34, 15, 6, 4),
        # NE cluster
        (24, 22, 7, 5), (28, 21, 7, 6), (32, 19, 7, 5), (36, 15, 6, 5),
        # SW cluster
        (-37, -14, 6, 5), (-34, -19, 6, 5), (-39, -10, 6, 4),
        # SE cluster
        (23, -21, 6, 5), (27, -19, 6, 5), (32, -18, 6, 4),
        # North mid-ridge accents
        (6, 23, 7, 5), (10, 22, 7, 5), (-14, 22, 7, 5),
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
    mesh = bpy.data.meshes.new("Mesh_Map_04_SplitFrostCanyon")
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

    obj = bpy.data.objects.new("Map_04_SplitFrostCanyon", mesh)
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
            ("REF_Front", "ref_front.png", (0.0,  6.5, 1.8), (90.0, 0.0,  0.0), 17.4),
            ("REF_Top",   "ref_top.png",   (0.0,  0.0, -0.2), (0.0,  0.0,  0.0), 17.4),
            ("REF_Side",  "ref_side.png",  (-9.6, 0.0, 1.8), (90.0, 0.0, 90.0), 11.0),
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
    fill.rotation_euler = (Vector((0, 0, 1.2)) - fill.location).to_track_quat("-Z", "Y").to_euler()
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
    cam_data.lens = 38.0
    cam = bpy.data.objects.new("Camera_Map_34", cam_data)
    cam.location = (-4.5, -18.5, 13.5)
    cam.rotation_euler = (Vector((0.2, 0.0, 1.2)) - cam.location).to_track_quat("-Z", "Y").to_euler()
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

    center = Vector((0.0, 0.0, 1.5))
    shots = [
        ("01_front.png",  "ORTHO", 20.5, (0.0, -25.0, 1.7), Vector((0.0, 0.0, 1.7))),
        ("02_top.png",    "ORTHO", 20.0, (0.0,  0.0, 26.0), Vector((0.0, 0.0, 0.0))),
        ("03_side.png",   "ORTHO", 14.0, (25.0, 0.0,  1.7), Vector((0.0, 0.0, 1.7))),
        ("04_hero34.png", "PERSP", 36.0, (-3.8, -17.5, 12.8), center),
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
    p.add_argument("--blend", default="/Users/apple/game-builder/assets/blender/maps/map_04.blend")
    p.add_argument("--glb", default="/Users/apple/game-builder/public/assets/models/map_04.glb")
    p.add_argument("--palette", default="/Users/apple/game-builder/assets/textures/pal_map_04.png")
    p.add_argument("--ref-dir", default="/Users/apple/game-builder/assets/references/map_04")
    p.add_argument("--render-dir", default="/Users/apple/game-builder/assets/references/map_04/renders_3d")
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

        map_col = bpy.data.collections.new("MAP_04_SplitFrostCanyon")
        bpy.context.scene.collection.children.link(map_col)

        vc = sculpt_map_04()
        mats = create_pbr_palette_materials(
            args.palette,
            specs=[
                ("Mat_Map04_Terrain",    0.84, 0.00, 0.25, 0.00),
                ("Mat_Map04_IceCrystal", 0.28, 0.05, 0.65, 0.14),
                ("Mat_Map04_Metal",      0.30, 0.80, 0.55, 0.00),
                ("Mat_Map04_Emissive",   0.22, 0.00, 0.35, 1.25),
            ],
            image_name="Pal_Map_04.png",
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
            "assetId": "map_04",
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
            f"MAP_04_BUILT voxels={total_voxels} triangles={tri_count} "
            f"dims_m=({dims['width']}, {dims['depth']}, {dims['height']}) "
            f"z_min={min(zs):.4f} glb_bytes={glb_size} warnings={len(caught)}"
        )
        for w in caught:
            print("  WARN:", w.filename, w.lineno, w.message)


if __name__ == "__main__":
    main()
