#!/usr/bin/env python3
"""
Build the 3D Voxel Diorama Map 'map_05' (Hai Cổng Tuyết Phủ — Twin Snowbound Gates)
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

# Exact maps.data.ts coordinates for Map 5 (Giant Diagonal X-Crossing!)
PATHS_MAP = [
    [(0, 120), (240, 120), (430, 270), (640, 410), (860, 410)],  # Cổng Bắc
    [(0, 410), (240, 410), (430, 270), (640, 130), (860, 130)],  # Cổng Nam
]

SLOTS_MAP = [
    (180, 210),  # Ô 1
    (180, 330),  # Ô 2
    (430, 165),  # Ô 3 (Tâm)
    (430, 375),  # Ô 4 (Tâm)
    (540, 270),  # Ô 5 (Tâm)
    (705, 225),  # Ô 6
    (705, 320),  # Ô 7
]


def m2v(mx: float, my: float) -> tuple[int, int]:
    return (int(round((mx - 430.0) / 10.0)), int(round((270.0 - my) / 10.0)))


def in_island(vx: int, vy: int) -> bool:
    return abs(vx) <= 43 and abs(vy) <= 27 and (abs(vx) + abs(vy) <= 66)


def carve_road_segment(vc: VoxelCanvas, a: tuple[int, int], b: tuple[int, int]) -> None:
    ax, ay = a
    bx, by = b
    steps = max(abs(bx - ax), abs(by - ay), 1) * 2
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
                if abs(dx) == 2 and abs(dy) == 2:
                    continue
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


def place_carved_ice_spawn_portal(vc: VoxelCanvas, cx: int, cy: int) -> None:
    """Tall faceted translucent blue-ice Snowbound Spawn Portal on West edge."""
    # Twin faceted blue-ice jambs (y = cy-3..cy-2 and cy+2..cy+3, x = cx..cx+2)
    for dy_jamb in (-3, -2, 2, 3):
        for dx in (0, 1, 2):
            h = 13 if abs(dy_jamb) == 2 else 11
            for z in range(6, h + 1):
                cname = "glacier_blue" if (dx != 1 or z > 9) else "glacier_deep"
                if z == 6:
                    cname = "cliff_slate"
                vc.set(PART, cx + dx, cy + dy_jamb, z, cname)
            # Crisp snow cap on outer shoulder
            if abs(dy_jamb) == 3:
                vc.set(PART, cx + dx, cy + dy_jamb, h + 1, "snow_white")
        # Iron clasp + cyan rune
        vc.set(PART, cx + 2, cy + dy_jamb, 8, "frosted_iron")
        if abs(dy_jamb) == 2:
            vc.set(PART, cx + 2, cy + dy_jamb, 10, "arctic_cyan")
    # Faceted ice arch crown (z = 12..14)
    for dx in (0, 1, 2):
        for dy in range(-2, 3):
            vc.set(PART, cx + dx, cy + dy, 13, "glacier_blue")
        for dy in (-1, 0, 1):
            vc.set(PART, cx + dx, cy + dy, 14, "arctic_cyan" if dx == 1 else "glacier_blue")
        vc.set(PART, cx + 1, cy, 15, "ice_flare")
        # Snow drape across arch top
        vc.set(PART, cx, cy - 1, 14, "snow_white")
        vc.set(PART, cx, cy + 1, 14, "snow_white")
    # Luminous portal veil tucked at the very back edge (x = cx) so road enters seamlessly
    for dy in (-1, 0, 1):
        for z in range(6, 12):
            vc.set(PART, cx, cy + dy, z, "ice_flare" if (dy == 0 and 7 <= z <= 10) else "arctic_cyan")


def place_sanctuary_exit_gate(vc: VoxelCanvas, cx: int, cy: int) -> None:
    """Frosted slate & iron Sanctuary Exit Gate on East edge."""
    for dy_jamb in (-3, -2, 2, 3):
        for dx in (-2, -1, 0):
            for z in range(6, 12):
                cname = "cliff_slate" if z < 10 else "frosted_iron"
                if abs(dy_jamb) == 3 and z >= 9:
                    cname = "glacier_blue"
                vc.set(PART, cx + dx, cy + dy_jamb, z, cname)
            vc.set(PART, cx + dx, cy + dy_jamb, 12, "snow_white")
        if abs(dy_jamb) == 2:
            vc.set(PART, cx - 2, cy + dy_jamb, 9, "arctic_cyan")
    # Gate arch lintel & snow crest
    for dx in (-2, -1, 0):
        for dy in range(-2, 3):
            vc.set(PART, cx + dx, cy + dy, 12, "cliff_slate")
            vc.set(PART, cx + dx, cy + dy, 13, "snow_white")
    vc.set(PART, cx - 2, cy, 12, "arctic_cyan")
    # Glowing exit barrier at back face (x = cx)
    for dy in (-1, 0, 1):
        for z in range(6, 11):
            vc.set(PART, cx, cy + dy, z, "ice_flare" if (dy == 0 and 7 <= z <= 9) else "arctic_cyan")


def sculpt_map_05() -> VoxelCanvas:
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

    # Outer cliff strata, snow overhang lip, and stepped rock outcrops (matching Front & Side views)
    for vx in range(-43, 44):
        for vy in range(-27, 28):
            if not in_island(vx, vy):
                continue
            is_edge = any(not in_island(vx + dx, vy + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            if not is_edge:
                continue

            if (vx % 8 == 0 and abs(vy) >= 24) or (vy % 8 == 0 and abs(vx) >= 40):
                vc.set(PART, vx, vy, 1, "deep_slate")
                vc.set(PART, vx, vy, 2, "deep_slate")
                vc.set(PART, vx, vy, 3, "deep_slate")

            vc.set(PART, vx, vy, 4, "snow_shade")
            vc.set(PART, vx, vy, 5, "snow_white")

            # Front (-Y) continuous overhanging snow shelf & stepped cliff buttresses flanking central waterfall
            if vy == -27 and abs(vx) > 6 and abs(vx) <= 38:
                vc.set(PART, vx, -28, 5, "snow_white")
                if (vx + 40) % 7 in (0, 1, 2, 3):
                    vc.set(PART, vx, -28, 4, "snow_shade")
                if (-35 <= vx <= -23) or (-18 <= vx <= -9) or (9 <= vx <= 18) or (23 <= vx <= 35):
                    vc.set(PART, vx, -28, 0, "deep_slate")
                    vc.set(PART, vx, -28, 1, "cliff_slate")
                    vc.set(PART, vx, -28, 2, "cliff_slate" if abs(vx) > 25 else "snow_white")
                    if abs(vx) > 25:
                        vc.set(PART, vx, -28, 3, "snow_white")
                if vx in (-32, -21, -13, 13, 21, 32):
                    vc.set(PART, vx, -28, 4, "glacier_blue")
                    vc.set(PART, vx, -28, 3, "arctic_cyan")

            # East (+X) side cliff buttresses (matching Side Profile)
            if vx == 43 and abs(vy) <= 21:
                if (-20 <= vy <= -11) or (-4 <= vy <= 4) or (11 <= vy <= 20):
                    vc.set(PART, 44, vy, 0, "deep_slate")
                    vc.set(PART, 44, vy, 1, "cliff_slate")
                    vc.set(PART, 44, vy, 2, "snow_white")

    # =========================================================================
    # 2. PACKED FROST-COBBLE DIAGONAL X-CROSSING ROADS (EXACT maps.data.ts)
    # =========================================================================
    for path in PATHS_MAP:
        vpts = [m2v(mx, my) for mx, my in path]
        for i in range(len(vpts) - 1):
            carve_road_segment(vc, vpts[i], vpts[i + 1])

    # =========================================================================
    # 3. SUNKEN OCTAGONAL GLACIAL X-CROSSROADS PLAZA AT (430, 270) -> (0, 0)
    # =========================================================================
    # Radius 6 octagon (|vx|<=6, |vy|<=6, |vx|+|vy|<=9): crisp 2-voxel buffer to Slots 3, 4, 5!
    for dx in range(-6, 7):
        for dy in range(-6, 7):
            m = abs(dx) + abs(dy)
            if m > 9:
                continue
            is_border = (abs(dx) == 6 or abs(dy) == 6 or m == 9)
            is_inner_ring = (abs(dx) == 5 or abs(dy) == 5 or m == 8)
            if is_border:
                vc.set(PART, dx, dy, 5, "road_basalt")
            elif is_inner_ring:
                vc.set(PART, dx, dy, 5, "frosted_iron")
            else:
                # Recessed octagonal plaza deck at z = 4 with glowing radial frost-rune slabs!
                vc.clear(PART, dx, dx, dy, dy, 5, 5)
                if dx == 0 and dy == 0:
                    vc.set(PART, dx, dy, 4, "ice_flare")
                elif abs(dx) <= 1 and abs(dy) <= 1:
                    vc.set(PART, dx, dy, 4, "arctic_cyan")
                elif dx == 0 or dy == 0 or abs(dx) == abs(dy):
                    vc.set(PART, dx, dy, 4, "arctic_cyan")
                else:
                    vc.set(PART, dx, dy, 4, "cliff_slate")
                vc.set(PART, dx, dy, 3, "deep_slate")

    # 8 Perimeter Faceted Blue-Ice Bollards framing the Octagonal Plaza (clear of road lanes!)
    bollards = [
        ( 0,  6), ( 0, -6), ( 6,  0), (-6,  0),
        ( 4,  5), (-4,  5), ( 4, -5), (-4, -5),
    ]
    for bx, by in bollards:
        vc.set(PART, bx, by, 6, "glacier_blue")
        vc.set(PART, bx, by, 7, "glacier_blue")
        vc.set(PART, bx, by, 8, "arctic_cyan")

    # =========================================================================
    # 4. EXACT 7 OCTAGONAL FROSTED-IRON & ARCTIC-CYAN RUNE BUILD SLOTS
    # =========================================================================
    for mx, my in SLOTS_MAP:
        sx, sy = m2v(mx, my)
        place_build_slot(vc, sx, sy)

    # =========================================================================
    # 5. DRAMATIC FROZEN TURQUOISE WATERFALL ON FRONT SOUTH CLIFF (x=390..470)
    # =========================================================================
    # vx = -4 .. +4, spilling cleanly off South rim (vy = -27) down to plinth base (z = 0)!
    # Upper frozen stream lip & crest pool (vy = -23 .. -27, z = 5) — well clear of Slot 4 (vy=-10)
    for vx in range(-4, 5):
        for vy in range(-27, -22):
            if abs(vx) == 4 and vy > -25:
                continue
            vc.set(PART, vx, vy, 5, "glacier_blue" if abs(vx) >= 3 else "arctic_cyan")
            if vx in (-1, 0, 1) and vy <= -25:
                vc.set(PART, vx, vy, 5, "ice_flare")
        # Snow-draped ice rim flanks on left & right of waterfall lip
        for flank_x in (-5, 5):
            vc.set(PART, flank_x, -26, 6, "snow_white")
            vc.set(PART, flank_x, -27, 6, "snow_white")

    # Vertical cascading sculpted ice columns spilling down front South cliff face (vy = -28..-29, z = 0..5)
    for vx in range(-4, 5):
        for z in range(0, 6):
            # Main cascade curtain at vy = -28
            if vx in (-4, 4):
                cname = "glacier_deep"
            elif vx in (-2, 0, 2):
                cname = "arctic_cyan" if z >= 2 else "glacier_blue"
            else:
                cname = "glacier_blue"
            vc.set(PART, vx, -28, z, cname)
            # Sculpted protruding vertical ice ribs at vy = -29 for rich 3D depth in Front & Side views
            if vx in (-3, -1, 0, 1, 3):
                rib_c = "ice_flare" if (vx == 0 and z >= 3) else ("arctic_cyan" if vx in (-1, 1) else "glacier_blue")
                vc.set(PART, vx, -29, z, rib_c)
        # Sharp frozen icicle shards rising from waterfall base mist (matching Front elevation!)
        if vx in (-2, 1):
            vc.set(PART, vx, -30, 0, "glacier_blue")
            vc.set(PART, vx, -30, 1, "arctic_cyan")
            vc.set(PART, vx, -30, 2, "ice_flare")

    # Billowy crisp Snow-Shelf White frozen mist crest at the waterfall plunge base (z = 0..1)
    for vx in range(-5, 6):
        vc.set(PART, vx, -29, 0, "snow_white")
        if abs(vx) <= 4:
            vc.set(PART, vx, -30, 0, "snow_white")
        if abs(vx) in (2, 3, 4):
            vc.set(PART, vx, -29, 1, "snow_white")
        if abs(vx) in (0, 3):
            vc.set(PART, vx, -30, 1, "snow_shade")

    # =========================================================================
    # 6. TWIN CARVED-ICE SPAWN PORTALS (West) & SANCTUARY EXIT GATES (East)
    # =========================================================================
    place_carved_ice_spawn_portal(vc, -42, 15)   # North-West (0, 120)
    place_carved_ice_spawn_portal(vc, -42, -14)  # South-West (0, 410)

    place_sanctuary_exit_gate(vc, 42, 14)   # North-East (860, 130)
    place_sanctuary_exit_gate(vc, 42, -14)  # South-East (860, 410)

    # =========================================================================
    # 7. STEPPED SNOW-CAPPED NORTH/SOUTH BORDER CLIFFS & FROST PINES
    # =========================================================================
    # Elevated crisp snow rock-terrace slabs along outer North, West, and East borders (matching Top & Side)
    terrace_blocks = [
        (-8, 12, 22, 26, 6),   # North central raised cliff terrace
        (-4,  8, 24, 26, 7),   # Second step on North terrace
        (-42, -37, -5, 5, 6),  # West center snow boulder shelf
        (37, 42, -5, 5, 6),    # East center snow boulder shelf
    ]
    for x0, x1, y0, y1, z_top in terrace_blocks:
        for vx in range(x0, x1 + 1):
            for vy in range(y0, y1 + 1):
                if in_island(vx, vy):
                    vc.set(PART, vx, vy, z_top, "snow_white")
                    if vx in (x0, x1) or vy in (y0, y1):
                        vc.set(PART, vx, vy, z_top - 1, "cliff_slate" if z_top > 6 else "snow_shade")

    # Snow-dusted dark evergreen frost pines along outer North & South cliff borders
    pine_spots = [
        # North border
        (-30, 23, 6, 5), (-25, 24, 6, 6), (-19, 22, 6, 5), (-13, 24, 6, 5),
        (16, 23, 6, 5), (22, 24, 6, 6), (28, 22, 6, 5), (33, 21, 6, 4),
        # South border flanking waterfall
        (-28, -23, 6, 5), (-23, -24, 6, 6), (-17, -23, 6, 5), (-11, -24, 6, 4),
        (11, -24, 6, 5), (17, -23, 6, 6), (23, -24, 6, 5), (29, -22, 6, 4),
        # West & East mid-flanks
        (-39, 7, 6, 4), (-38, -7, 6, 4), (38, 7, 6, 5), (39, -7, 6, 4),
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
    mesh = bpy.data.meshes.new("Mesh_Map_05_TwinSnowboundGates")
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

    obj = bpy.data.objects.new("Map_05_TwinSnowboundGates", mesh)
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
    cam.location = (-3.2, -18.5, 13.0)
    cam.rotation_euler = (Vector((0.0, -0.3, 1.1)) - cam.location).to_track_quat("-Z", "Y").to_euler()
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

    center = Vector((0.0, -0.2, 1.3))
    shots = [
        ("01_front.png",  "ORTHO", 20.5, (0.0, -25.0, 1.5), Vector((0.0, 0.0, 1.5))),
        ("02_top.png",    "ORTHO", 20.0, (0.0,  0.0, 26.0), Vector((0.0, 0.0, 0.0))),
        ("03_side.png",   "ORTHO", 14.5, (25.0, 0.0,  1.5), Vector((0.0, 0.0, 1.5))),
        ("04_hero34.png", "PERSP", 36.0, (-3.2, -18.2, 12.6), center),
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
    p.add_argument("--blend", default="/Users/apple/game-builder/assets/blender/maps/map_05.blend")
    p.add_argument("--glb", default="/Users/apple/game-builder/public/assets/models/map_05.glb")
    p.add_argument("--palette", default="/Users/apple/game-builder/assets/textures/pal_map_05.png")
    p.add_argument("--ref-dir", default="/Users/apple/game-builder/assets/references/map_05")
    p.add_argument("--render-dir", default="/Users/apple/game-builder/assets/references/map_05/renders_3d")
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

        map_col = bpy.data.collections.new("MAP_05_TwinSnowboundGates")
        bpy.context.scene.collection.children.link(map_col)

        vc = sculpt_map_05()
        mats = create_pbr_palette_materials(
            args.palette,
            specs=[
                ("Mat_Map05_Terrain",    0.84, 0.00, 0.25, 0.00),
                ("Mat_Map05_IceCrystal", 0.28, 0.05, 0.65, 0.14),
                ("Mat_Map05_Metal",      0.30, 0.80, 0.55, 0.00),
                ("Mat_Map05_Emissive",   0.22, 0.00, 0.35, 1.25),
            ],
            image_name="Pal_Map_05.png",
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
            "assetId": "map_05",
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
            f"MAP_05_BUILT voxels={total_voxels} triangles={tri_count} "
            f"dims_m=({dims['width']}, {dims['depth']}, {dims['height']}) "
            f"z_min={min(zs):.4f} glb_bytes={glb_size} warnings={len(caught)}"
        )
        for w in caught:
            print("  WARN:", w.filename, w.lineno, w.message)


if __name__ == "__main__":
    main()
