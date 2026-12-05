#!/usr/bin/env python3
"""
Build the 3D Voxel static diorama terrain 'map_08' (Cau Dung Nham Co — Ancient Magma Bridge, Biome 3)
from the 3-view orthographic sheet (FRONT, TOP, SIDE) in a brand-new Blender 5.3+ file.

Exact coordinate alignment with src/render/VoxelStage.ts (WORLD_SCALE = 0.02):
  - VOXEL = 0.20 m (1 voxel = 10 gameplay map units)
  - vx = round((mapX - 430) / 10)  -> -43 .. +43
  - vy = round((270 - mapY) / 10)  -> -27 .. +27  (-Y South/Front, +Y North/Back)
  - Grounded Z_min = 0.0 m; recessed lava moat z = 2; deck/bridge z = 5; O3 Forge Boost z = 6..10.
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
ASSET_ID = "map_08"
DISPLAY_NAME = "Map 8: Cau Dung Nham Co (Ancient Magma Bridge - Biome 3)"

# mat_slot:
#   0 = MatteStone (basalt, iron-red stone, ash-slate viaduct deck)
#   1 = ForgedIron (riveted bridge rails, viaduct trusses, standard rims, base shrine)
#   2 = TimberOak  (wooden cliff ladders)
#   3 = ForgeBoost (blazing orange-gold O3 Lo Ren boost dais)
#   4 = LavaGlow   (molten lava moat & front cliff waterfalls)
#   5 = EmberCore  (glowing anvil rune emblem & magma waterfall crests)
PALETTE = [
    ("basalt_dark",   ( 34,  27,  29, 255), 0),  # 0 deep cliff crevices
    ("basalt",        ( 46,  38,  40, 255), 0),  # 1 #2E2628 Basalt Charcoal
    ("basalt_light",  ( 64,  52,  55, 255), 0),  # 2 rock ridge highlights
    ("iron_red_dark", ( 56,  27,  25, 255), 0),  # 3 recessed terrace rim
    ("iron_red",      ( 71,  35,  32, 255), 0),  # 4 #472320 Dark Iron-Red Stone
    ("ash_curb",      ( 84,  69,  64, 255), 0),  # 5 bridge border stone
    ("ash_road",      (107,  88,  80, 255), 0),  # 6 #6B5850 Ash-Slate Road
    ("iron_dark",     ( 78,  72,  68, 255), 1),  # 7 bridge pier armor / shrine body
    ("iron",          (120, 113, 108, 255), 1),  # 8 #78716C Forged Iron
    ("iron_bright",   (162, 154, 148, 255), 1),  # 9 rivets & rail highlights
    ("oak_dark",      (108,  72,  38, 255), 2),  # 10 ladder rails
    ("oak",           (156, 107,  59, 255), 2),  # 11 #9C6B3B Warm Timber Oak
    ("forge_orange",  (255, 110,  16, 255), 3),  # 12 #FB923C Forge Boost Orange-Gold (AgX saturated)
    ("lava_deep",     (180,  46,   8, 255), 4),  # 13 molten moat shadow edge
    ("lava",          (245,  94,  12, 255), 4),  # 14 #F97316 Molten Lava Glow (AgX saturated)
    ("ember",         (255, 204,  36, 255), 5),  # 15 #FDE047 Ember Core (AgX saturated)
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
    """Blazing Fiery Orange O3 (Lo Ren, +20% AS) stepped anvil/forge-rune dais (z=6..10)."""
    # Stepped base skirt z=6 (radius 5 octagon)
    for dx in range(-5, 6):
        for dy in range(-5, 6):
            adx, ady = abs(dx), abs(dy)
            if adx + ady > 7:
                continue
            is_edge = (adx == 5 or ady == 5 or adx + ady == 7)
            vc.set(part, cx + dx, cy + dy, base_z + 1, "iron_dark" if is_edge else "forge_orange")

    # Raised stepped forge deck z=7 (radius 4 octagon)
    for dx in range(-4, 5):
        for dy in range(-4, 5):
            adx, ady = abs(dx), abs(dy)
            if adx + ady > 6:
                continue
            is_rim = (adx == 4 or ady == 4 or adx + ady == 6)
            if is_rim:
                vc.set(part, cx + dx, cy + dy, base_z + 2, "forge_orange" if ((adx + ady) % 2 == 0) else "iron")
            else:
                vc.set(part, cx + dx, cy + dy, base_z + 2, "forge_orange")

    # Top glowing anvil-rune platform z=8 (radius 3 octagon)
    for dx in range(-3, 4):
        for dy in range(-3, 4):
            adx, ady = abs(dx), abs(dy)
            if adx + ady > 4:
                continue
            is_rim = (adx == 3 or ady == 3 or adx + ady == 4)
            # Pixel-art glowing anvil rune in the center!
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

    # 4 Blazing corner ember torches / braziers (z = 8..10)
    for sx in (-3, 3):
        for sy in (-3, 3):
            vc.set(part, cx + sx, cy + sy, base_z + 2, "iron_dark")
            vc.set(part, cx + sx, cy + sy, base_z + 3, "iron")
            vc.set(part, cx + sx, cy + sy, base_z + 4, "forge_orange")
            vc.set(part, cx + sx, cy + sy, base_z + 5, "ember")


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


def sculpt_map_08() -> VoxelCanvas:
    vc = VoxelCanvas(COL)
    P = ASSET_ID

    # =========================================================================
    # 1. VOLCANIC BASE PLINTH + RECESSED BUBBLING LAVA MOAT (z = 0..5)
    # =========================================================================
    # Outer volcanic rim + recessed lava moat basin (z = 2) + inner basalt islands (z = 5)
    for x in range(-44, 45):
        for y in range(-28, 29):
            if in_chamfer(x, y, 44, 28, 9):
                vc.set(P, x, y, 0, "basalt_dark" if (abs(x) == 44 or abs(y) == 28) else "basalt")
                vc.set(P, x, y, 1, "basalt")
            if not in_chamfer(x, y, 43, 27, 9):
                continue

            # Determine region: outer cliff rim vs bubbling lava moat vs elevated rock plateaus
            in_moat_basin = in_chamfer(x, y, 36, 21, 7)

            # Elevated solid rock plateaus rising out of the lava moat:
            # 1) Upper-central Forge Island (holds O2 (-12,+7) & O3 (+8,+6))
            on_center_north = (-17 <= x <= 16 and 1 <= y <= 11)
            # 2) Lower-central Island pocket (holds O4 (+8,-8))
            on_center_south = (0 <= x <= 16 and -12 <= y <= -4)
            # 3) West shelf (holds O1 (-28,+8))
            on_west_shelf = (-34 <= x <= -24 and 3 <= y <= 12)
            # 4) East shelf (holds O5 (+32,+6))
            on_east_shelf = (25 <= x <= 37 and 1 <= y <= 11)

            is_island = on_center_north or on_center_south or on_west_shelf or on_east_shelf

            if not in_moat_basin:
                # Outer volcanic cliff frame (z = 2..5, stepped corners z = 6..8)
                for z in range(2, 6):
                    vc.set(P, x, y, z, "basalt")
                # Rugged stepped perimeter cliff walls (clear around West spawn y in [-4..4] and East base y in [-8..5])
                if not (x <= -35 and -4 <= y <= 4) and not (x >= 34 and -8 <= y <= 4):
                    if not in_chamfer(x, y, 40, 24, 8):
                        h = 7 if (abs(x) >= 40 or abs(y) >= 24) else 6
                        if abs(x) + abs(y) >= 56:
                            h = 8
                        for z in range(6, h + 1):
                            vc.set(P, x, y, z, "basalt_light" if z == h else "basalt")
                    else:
                        vc.set(P, x, y, 5, "iron_red_dark")
            elif is_island:
                # Inner basalt island cliffs rising straight out of the lava moat
                for z in range(2, 5):
                    vc.set(P, x, y, z, "basalt")
                # Rim trim vs clean iron_red deck
                vc.set(P, x, y, 5, "iron_red")
            else:
                # Recessed bubbling molten lava moat at z = 2!
                # Add crisp magma swirl/bubble hot spots in ember & lava_deep
                wave = math.sin(x * 0.28 + y * 0.19) + math.cos(x * 0.17 - y * 0.31)
                if wave > 1.25:
                    vc.set(P, x, y, 2, "ember")
                elif wave < -0.95:
                    vc.set(P, x, y, 2, "lava_deep")
                else:
                    vc.set(P, x, y, 2, "lava")

    # Add crisp basalt rims around the 4 islands (z=5 border)
    island_boxes = [
        (-17, 16,   1, 11),
        (  0, 16, -12, -4),
        (-34, -24,  3, 12),
        ( 25, 37,   1, 11),
    ]
    for x0, x1, y0, y1 in island_boxes:
        for x in range(x0, x1 + 1):
            for y in range(y0, y1 + 1):
                if x in (x0, x1) or y in (y0, y1):
                    vc.set(P, x, y, 5, "basalt_light")

    # =========================================================================
    # 2. TWO GLOWING VERTICAL MAGMA WATERFALLS ON FRONT SOUTH CLIFF (y = -28..-21)
    # =========================================================================
    waterfall_spans = [
        (-20, -14),  # West front magma fall
        ( 10,  16),  # East front magma fall
    ]
    for wx0, wx1 in waterfall_spans:
        wmid = (wx0 + wx1) // 2
        for x in range(wx0, wx1 + 1):
            # Carve open notch through South cliff wall from moat (y=-21) to cliff front (y=-28)
            for y in range(-28, -20):
                vc.clear(P, x, x, y, y, 2, 9)
                if y >= -26:
                    is_core = abs(x - wmid) <= 1
                    vc.set(P, x, y, 2, "ember" if is_core else "lava")
            # Uninterrupted vertical cascading magma sheet down South cliff face (y=-27, z=0..2; y=-28, z=0..1)
            vc.clear(P, x, x, -28, -28, 1, 5)
            is_core = abs(x - wmid) <= 1
            for z in range(0, 3):
                vc.set(P, x, -27, z, "ember" if is_core else "lava")
            vc.set(P, x, -28, 0, "ember" if is_core else "lava")
        # Notched basalt cliff cheeks flanking each waterfall
        for side_x in (wx0 - 1, wx1 + 1):
            for y in range(-27, -21):
                for z in range(0, 6):
                    vc.set(P, side_x, y, z, "basalt_light" if z == 5 else "basalt")

    # =========================================================================
    # 3. LOOPING RIVETED-IRON STONE VIADUCT BRIDGE
    # =========================================================================
    # Exact path: (0,270)->(220,270)->(220,120)->(640,120)->(640,410)->(380,410)->(380,290)->(860,290)
    path_pts = [
        (-42.0,   0.0),  # (0, 270)
        (-21.0,   0.0),  # (220, 270)
        (-21.0,  15.0),  # (220, 120)
        ( 21.0,  15.0),  # (640, 120)
        ( 21.0, -14.0),  # (640, 410)
        ( -5.0, -14.0),  # (380, 410)
        ( -5.0,  -2.0),  # (380, 290)
        ( 42.0,  -2.0),  # (860, 290)
    ]

    for x in range(-42, 43):
        for y in range(-20, 20):
            best_d = 999.0
            for si in range(len(path_pts) - 1):
                ax, ay = path_pts[si]
                bx, by = path_pts[si + 1]
                d, _t = dist_point_to_seg(x, y, ax, ay, bx, by)
                if d < best_d:
                    best_d = d
            if best_d <= 2.35:
                vc.clear(P, x, x, y, y, 6, 10)
                # Structural iron-stone viaduct deck slab (z = 4..5)
                vc.set(P, x, y, 4, "iron_dark")
                if best_d >= 1.75:
                    vc.set(P, x, y, 5, "iron")
                    # Riveted parapet studs every 4 voxels along viaduct guardrail
                    if (x + y) % 4 == 0:
                        vc.set(P, x, y, 6, "iron_bright" if (x + y) % 8 == 0 else "iron_dark")
                else:
                    vc.set(P, x, y, 5, "ash_road")

    # Arched viaduct support piers descending into lava moat (z = 2..3) at clean intervals
    pier_centers = [
        (-30,  0), (-21,  7), (-21, 15), (-7, 15), (7, 15), (21, 15),
        ( 21,  5), ( 21, -6), ( 21,-14), ( 8,-14), (-5,-14), (-5, -8),
        (  8, -2), ( 28, -2),
    ]
    for px, py in pier_centers:
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                vc.set(P, px + dx, py + dy, 2, "basalt_dark")
                vc.set(P, px + dx, py + dy, 3, "iron_dark")

    # Arched viaduct undersides (z=3..4 corbels framing open arches over lava)
    for px, py in pier_centers:
        for dx in (-2, 2):
            vc.set(P, px + dx, py, 3, "iron_dark")
        for dy in (-2, 2):
            vc.set(P, px, py + dy, 3, "iron_dark")

    # =========================================================================
    # 4. EXACT 5 BUILD SLOTS (4 STANDARD + 1 BLAZING ORANGE O3 LO REN BOOST)
    # =========================================================================
    std_slots = [
        (145, 195),  # O1 (-28, +8)
        (315, 200),  # O2 (-12, +7)
        (515, 350),  # O4 (+8, -8)
        (745, 215),  # O5 (+32, +6)
    ]
    for mx, my in std_slots:
        draw_octagonal_slot(vc, P, m2vx(mx), m2vy(my), base_z=5)

    # SPECIAL BOOST O3 (Lo Ren, +20% AS) at (515, 205) -> (+8, +6)
    draw_forge_boost_dais(vc, P, m2vx(515), m2vy(205), base_z=5)

    # =========================================================================
    # 5. MID-LEFT VIADUCT SPAWN ARCH at (0, 270) -> (-39, 0)
    # =========================================================================
    sx, sy = -39, 0
    for x in range(sx - 1, sx + 2):
        for z in range(6, 13):
            vc.set(P, x, sy - 3, z, "iron_dark" if z % 2 == 0 else "iron")
            vc.set(P, x, sy + 3, z, "iron_dark" if z % 2 == 0 else "iron")
    # Semicircular riveted stone/iron arch crown
    for dy in range(-3, 4):
        arch_z = 13 + (2 if abs(dy) <= 1 else (1 if abs(dy) == 2 else 0))
        for x in range(sx - 1, sx + 2):
            for z in range(12, arch_z + 1):
                if abs(dy) <= 1 and z == 12:
                    continue
                vc.set(P, x, sy + dy, z, "iron_bright" if (z == arch_z and x == sx + 1) else "iron")
    # Glowing lava conduit slit at spawn arch foot
    for y in (-2, 2):
        vc.set(P, sx, sy + y, 6, "lava")

    # =========================================================================
    # 6. MID-RIGHT HORNED FURNACE BASE SHRINE at (860, 290) -> (+38, -2)
    # =========================================================================
    bx, by = 38, -2
    # Heavy circular/octagonal furnace keep (x = 34..42, y = -7..+3, z = 6..15)
    for x in range(bx - 4, bx + 5):
        for y in range(by - 5, by + 6):
            d = math.hypot(x - bx, y - by)
            if d > 5.0:
                continue
            for z in range(6, 16):
                max_r = 5.0 if z <= 10 else (4.2 if z <= 13 else 3.4)
                if d > max_r:
                    continue
                # Carve fiery furnace mouth facing West (-X)
                in_mouth = (x <= bx) and (abs(y - by) <= 2) and (6 <= z <= 10)
                if in_mouth:
                    if x == bx:
                        vc.set(P, x, y, z, "ember" if (abs(y - by) <= 1 and 7 <= z <= 9) else "lava")
                    else:
                        vc.clear(P, x, x, y, y, z, z)
                    continue
                # Glowing fiery crucible top pool inside crown (z = 14..15)
                if z >= 14 and d <= 2.2:
                    vc.set(P, x, y, z, "ember" if (z == 14 and d <= 1.2) else "lava")
                    continue
                # Glowing furnace eyes on West face at z = 12
                if z == 12 and x <= bx - 2 and abs(y - by) in (1, 2) and d >= 2.8:
                    vc.set(P, x, y, z, "ember")
                    continue
                is_rib = (z in (6, 11, 15)) or (abs(y - by) == 3 and x <= bx - 2)
                vc.set(P, x, y, z, "iron" if is_rib else "iron_dark")

    # Sweeping curved basalt-iron bull horns crowning the Furnace Shrine (z = 13..19)
    for sgn in (-1, 1):
        horn_pts = [
            (bx,     by + sgn * 4, 13),
            (bx,     by + sgn * 5, 14),
            (bx,     by + sgn * 6, 15),
            (bx - 1, by + sgn * 6, 16),
            (bx - 1, by + sgn * 6, 17),
            (bx - 1, by + sgn * 5, 18),
            (bx - 1, by + sgn * 4, 19),
        ]
        for idx, (hx, hy, hz) in enumerate(horn_pts):
            vc.set(P, hx, hy, hz, "basalt_light" if idx >= 5 else "basalt")
            if idx <= 3:
                vc.set(P, hx + 1, hy, hz, "basalt_dark")
                vc.set(P, hx, hy, hz - 1, "basalt")

    # Recessed East magma arch visible in Side Profile (x = 43, y = -2, z = 2..5)
    for y in range(-5, 2):
        for z in range(2, 6):
            if abs(y + 2) <= 2 and z <= 4:
                vc.set(P, 43, y, z, "lava" if z == 2 else "basalt_dark")
            elif z == 5 or abs(y + 2) == 3:
                vc.set(P, 43, y, z, "iron")

    # =========================================================================
    # 7. MINIATURE WARM-OAK WOODEN LADDERS
    # =========================================================================
    draw_wooden_ladder(vc, P, -31, -27, 1, 7, axis="y")
    draw_wooden_ladder(vc, P,  27, -27, 1, 7, axis="y")
    draw_wooden_ladder(vc, P, -26,  25, 5, 8, axis="y")
    draw_wooden_ladder(vc, P,  24,  25, 5, 8, axis="y")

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
    mesh = bpy.data.meshes.new("Mesh_Map_08")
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

    obj = bpy.data.objects.new("Map_08_MagmaBridge", mesh)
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
            ("REF_Front", "ref_front.png", (0.0,  6.8, 2.0), (90.0, 0.0,   0.0), 18.0),
            ("REF_Top",   "ref_top.png",   (0.0,  0.0, -0.2), (0.0, 0.0,   0.0), 18.0),
            ("REF_Side",  "ref_side.png",  (-9.8, 0.0, 2.0), (90.0, 0.0,  90.0), 11.6),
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
    cam.rotation_euler = (Vector((0.0, 0.0, 1.4)) - cam.location).to_track_quat("-Z", "Y").to_euler()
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

    center = Vector((0.0, 0.0, 1.7))
    shots = [
        ("01_front.png",  "ORTHO", 20.5, (0.0, -28.0, 1.9), Vector((0.0, 0.0, 1.9))),
        ("02_top.png",    "ORTHO", 20.5, (0.0,   0.0, 32.0), Vector((0.0, 0.0, 0.0))),
        ("03_side.png",   "ORTHO", 14.5, (28.0,  0.0, 1.9), Vector((0.0, 0.0, 1.9))),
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
                    "name": "Mat_Map08_MatteStone",
                    "surfaceType": "stone",
                    "roughness": 0.86,
                    "metallic": 0.0,
                    "emissiveHex": None,
                },
                {
                    "name": "Mat_Map08_ForgedIron",
                    "surfaceType": "metal",
                    "roughness": 0.38,
                    "metallic": 0.78,
                    "emissiveHex": None,
                },
                {
                    "name": "Mat_Map08_TimberOak",
                    "surfaceType": "wood",
                    "roughness": 0.78,
                    "metallic": 0.0,
                    "emissiveHex": None,
                },
                {
                    "name": "Mat_Map08_ForgeBoost",
                    "surfaceType": "emissive",
                    "roughness": 0.30,
                    "metallic": 0.15,
                    "emissiveHex": "#FB923C",
                },
                {
                    "name": "Mat_Map08_LavaGlow",
                    "surfaceType": "emissive",
                    "roughness": 0.35,
                    "metallic": 0.0,
                    "emissiveHex": "#F97316",
                },
                {
                    "name": "Mat_Map08_EmberCore",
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

        map_col = bpy.data.collections.new("MAP_08_MagmaBridge")
        bpy.context.scene.collection.children.link(map_col)

        vc = sculpt_map_08()
        mats = create_pbr_palette_materials(
            args.palette,
            specs=[
                ("Mat_Map08_MatteStone", 0.86, 0.00, 0.20, 0.00),
                ("Mat_Map08_ForgedIron", 0.38, 0.78, 0.50, 0.00),
                ("Mat_Map08_TimberOak",  0.78, 0.00, 0.25, 0.00),
                ("Mat_Map08_ForgeBoost", 0.30, 0.15, 0.35, 0.78),
                ("Mat_Map08_LavaGlow",   0.35, 0.00, 0.20, 0.62),
                ("Mat_Map08_EmberCore",  0.20, 0.00, 0.20, 1.15),
            ],
            image_name="Pal_Map_08.png",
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
            f"MAP_08_BUILT voxels={total_voxels} triangles={tri_count} "
            f"dims_m={dims} z_min={min(zs):.4f} glb_bytes={glb_size} warnings={len(caught)}"
        )
        for w in caught:
            print("  WARN:", w.filename, w.lineno, w.message)


if __name__ == "__main__":
    main()
