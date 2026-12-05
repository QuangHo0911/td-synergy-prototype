#!/usr/bin/env python3
"""
Build the 3D Voxel static diorama terrain 'map_07' (Lo Ren Chat Hep — Cramped Magma Foundry, Biome 3)
from the 3-view orthographic sheet (FRONT, TOP, SIDE) in a brand-new Blender 5.3+ file.

Exact coordinate alignment with src/render/VoxelStage.ts (WORLD_SCALE = 0.02):
  - VOXEL = 0.20 m (1 voxel = 10 gameplay map units)
  - vx = round((mapX - 430) / 10)  -> -43 .. +43
  - vy = round((270 - mapY) / 10)  -> -27 .. +27  (-Y South/Front, +Y North/Back)
  - Grounded Z_min = 0.0 m; stepped plinth z = 0..4; main combat deck z = 5; build slots z = 5..6.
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
ASSET_ID = "map_07"
DISPLAY_NAME = "Map 7: Lo Ren Chat Hep (Cramped Magma Foundry - Biome 3)"

# Palette entries: (name, (R, G, B, A), mat_slot)
# mat_slot:
#   0 = MatteStone (basalt, iron-red stone, ash-slate road)
#   1 = ForgedIron (metal rails, grates, slot rims, blast furnace)
#   2 = TimberOak  (wooden inspection ladders, sleepers)
#   3 = LavaGlow   (molten lava trenches & drainage spouts)
#   4 = EmberCore  (bright firebox core & hot magma streaks)
PALETTE = [
    ("basalt_dark",   ( 34,  27,  29, 255), 0),  # 0 deep volcanic crevices
    ("basalt",        ( 46,  38,  40, 255), 0),  # 1 #2E2628 Basalt Charcoal
    ("basalt_light",  ( 64,  52,  55, 255), 0),  # 2 stepped rock top highlight
    ("iron_red_dark", ( 56,  27,  25, 255), 0),  # 3 recessed iron-red rim
    ("iron_red",      ( 71,  35,  32, 255), 0),  # 4 #472320 Dark Iron-Red Stone
    ("ash_curb",      ( 84,  69,  64, 255), 0),  # 5 road border stone
    ("ash_road",      (107,  88,  80, 255), 0),  # 6 #6B5850 Ash-Slate Road
    ("iron_dark",     ( 78,  72,  68, 255), 1),  # 7 dark furnace armor
    ("iron",          (120, 113, 108, 255), 1),  # 8 #78716C Forged Iron
    ("iron_bright",   (160, 152, 146, 255), 1),  # 9 bolts, rail top highlights
    ("oak_dark",      (108,  72,  38, 255), 2),  # 10 ladder rails
    ("oak",           (156, 107,  59, 255), 2),  # 11 #9C6B3B Warm Timber Oak
    ("lava_deep",     (180,  46,   8, 255), 3),  # 12 molten trench edge
    ("lava",          (245,  94,  12, 255), 3),  # 13 #F97316 Molten Lava Glow (AgX saturated)
    ("ember",         (255, 204,  36, 255), 4),  # 14 #FDE047 Ember Core (AgX saturated)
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
    """Crisp octagonal forged-iron standard build slot (5x5 octagon, z=5..6)."""
    for dx in range(-2, 3):
        for dy in range(-2, 3):
            adx, ady = abs(dx), abs(dy)
            if adx + ady > 3:
                continue
            vc.set(part, cx + dx, cy + dy, base_z, "iron_dark")
            is_rim = (adx == 2 or ady == 2 or adx + ady == 3)
            if is_rim:
                is_rivet = (adx == 2 and ady == 0) or (ady == 2 and adx == 0)
                vc.set(part, cx + dx, cy + dy, base_z + 1, "iron_bright" if is_rivet else "iron")
            else:
                vc.set(part, cx + dx, cy + dy, base_z + 1, "ash_road")


def draw_wooden_ladder(
    vc: VoxelCanvas,
    part: str,
    x: int,
    y: int,
    z0: int,
    z1: int,
    axis: str = "y",
) -> None:
    """Miniature wooden inspection ladder (3 voxels wide) along cliff face."""
    for z in range(z0, z1 + 1):
        is_rung = (z - z0) % 2 == 1
        if axis == "y":  # runs across X, pressed against Y face
            vc.set(part, x - 1, y, z, "oak_dark")
            vc.set(part, x + 1, y, z, "oak_dark")
            if is_rung:
                vc.set(part, x, y, z, "oak")
        else:  # runs across Y, pressed against X face
            vc.set(part, x, y - 1, z, "oak_dark")
            vc.set(part, x, y + 1, z, "oak_dark")
            if is_rung:
                vc.set(part, x, y, z, "oak")


def sculpt_map_07() -> VoxelCanvas:
    vc = VoxelCanvas(COL)
    P = ASSET_ID

    # =========================================================================
    # 1. CHAMFERED STEPPED BASALT PLINTH & PLAYABLE DECK (z = 0..5)
    # =========================================================================
    for x in range(-44, 45):
        for y in range(-28, 29):
            # z = 0..1 widest volcanic cliff skirt
            if in_chamfer(x, y, 44, 28, 8):
                # Stepped basalt strata variation (clean broad bands for greedy meshing)
                col0 = "basalt_dark" if (abs(x) == 44 or abs(y) == 28) else "basalt"
                vc.set(P, x, y, 0, col0)
                vc.set(P, x, y, 1, "basalt")
            # z = 2..3 mid stepped rock tier
            if in_chamfer(x, y, 43, 27, 8):
                vc.set(P, x, y, 2, "basalt")
                vc.set(P, x, y, 3, "basalt")
            # z = 4 sub-deck basalt lip + outer lava trench bed
            if in_chamfer(x, y, 42, 26, 8):
                vc.set(P, x, y, 4, "basalt")
            # z = 5 main foundry deck & outer parapet
            if in_chamfer(x, y, 42, 26, 8):
                outer_wall = not in_chamfer(x, y, 40, 24, 8)
                trench_band = in_chamfer(x, y, 40, 24, 8) and not in_chamfer(x, y, 37, 21, 7)
                if outer_wall:
                    vc.set(P, x, y, 5, "basalt_light")
                elif trench_band:
                    # Recessed glowing outer perimeter lava trench!
                    # Leave z=5 empty, paint glowing lava at z=4
                    is_hot = (abs(x) == 39 or abs(y) == 23 or (abs(x) + abs(y) == 54))
                    vc.set(P, x, y, 4, "ember" if is_hot else "lava")
                else:
                    # Main Dark Iron-Red Stone foundry plateau
                    edge_trim = not in_chamfer(x, y, 36, 20, 7)
                    vc.set(P, x, y, 5, "iron_red_dark" if edge_trim else "iron_red")

    # Sculpted blocky cliff buttresses along the South front edge (y = -28..-25)
    # and East/West profiles for rich stepped volcanic silhouette in Front & Side views
    buttresses = [
        (-42, -33, -28, -26, 3),
        (-30, -24, -28, -26, 4),
        (-16,  -8, -28, -26, 2),
        ( -4,   5, -28, -26, 3),
        ( 12,  21, -28, -26, 2),
        ( 26,  35, -28, -26, 4),
    ]
    for x0, x1, y0, y1, ztop in buttresses:
        for x in range(x0, x1 + 1):
            for y in range(y0, y1 + 1):
                if in_chamfer(x, y, 44, 28, 7):
                    for z in range(0, ztop + 1):
                        vc.set(P, x, y, z, "basalt_light" if z == ztop else "basalt")

    # Front South lava drainage sluice pouring down cliff at x = -23..-21 (clear y=-28 z=1 lip!)
    for x in range(-23, -20):
        vc.set(P, x, -26, 4, "iron_dark")
        vc.set(P, x, -26, 5, "iron")
        vc.clear(P, x, x, -28, -28, 1, 5)
        for z in range(0, 5):
            vc.set(P, x, -27, z, "ember" if x == -22 else "lava")
        vc.set(P, x, -28, 0, "ember" if x == -22 else "lava")
    vc.set(P, -24, -27, 4, "iron")
    vc.set(P, -20, -27, 4, "iron")
    vc.set(P, -24, -28, 0, "lava_deep")
    vc.set(P, -20, -28, 0, "lava_deep")

    # East Side lava drainage spout at y = -12..-10 (matches Side Profile)
    for y in range(-12, -9):
        vc.set(P, 42, y, 4, "iron_dark")
        for z in range(0, 4):
            vc.set(P, 43, y, z, "ember" if y == -11 else "lava")
        vc.set(P, 44, y, 0, "lava")

    # =========================================================================
    # 2. STEEP STEPPED QUARRY WALLS (NW, SW, NE CORNERS)
    # =========================================================================
    # NW quarry rock cliff framing the Mine Portal Spawn (top-left in Top Plan)
    for x in range(-39, -15):
        for y in range(6, 23):
            if not in_chamfer(x, y, 39, 22, 7):
                continue
            # Carve corridor for the spawn track at y in [9..15] when x >= -37
            if x >= -37 and 9 <= y <= 15:
                continue
            # Two terraced rock levels
            d_corner = math.hypot((x + 34) * 0.7, (y - 16) * 0.9)
            if d_corner < 12.0:
                h = 10 if (y >= 17 or x <= -35) else 8
                if d_corner < 7.0 and y >= 17:
                    h = 11
                for z in range(6, h + 1):
                    vc.set(P, x, y, z, "basalt_light" if z == h else "basalt")

    # SW stepped quarry ridge (bottom-left in Top Plan)
    for x in range(-39, -20):
        for y in range(-22, -4):
            if not in_chamfer(x, y, 39, 22, 7):
                continue
            if (x + 37) + (y + 20) < 16:
                h = 9 if (x + 37) + (y + 20) < 9 else 7
                for z in range(6, h + 1):
                    vc.set(P, x, y, z, "basalt_light" if z == h else "basalt")

    # NE stepped quarry cliff (top-right in Top Plan)
    for x in range(18, 40):
        for y in range(6, 23):
            if not in_chamfer(x, y, 39, 22, 7):
                continue
            if (38 - x) + (21 - y) < 15:
                h = 10 if (38 - x) + (21 - y) < 8 else 8
                for z in range(6, h + 1):
                    vc.set(P, x, y, z, "basalt_light" if z == h else "basalt")

    # =========================================================================
    # 3. Z-SWITCHBACK ASH-SLATE ROAD WITH MINECART RAILS & SMELTER GRATES
    # =========================================================================
    # Exact gameplay waypoints: (0,145) -> (560,145) -> (300,390) -> (860,390)
    # Slight smooth S-bend on diagonal around O3 (-4, -4) so O3 sits cleanly on
    # the East edge of the diagonal without overlapping the road!
    path_pts = [
        (-42.0,  12.0),  # (0, 145)
        ( 13.0,  12.0),  # (560, 145)
        (  6.5,   4.5),  # clean pass East of O2 (0, +5)
        ( -1.5,   0.5),  # clean midpoint between O2 (0,+5) and O3 (-4,-4)
        (-10.5,  -2.5),  # clean pass West of O3 (-4, -4)
        (-13.0, -12.0),  # (300, 390)
        ( 42.0, -12.0),  # (860, 390)
    ]

    for x in range(-42, 43):
        for y in range(-20, 20):
            best_d = 999.0
            best_seg = 0
            best_t = 0.0
            for si in range(len(path_pts) - 1):
                ax, ay = path_pts[si]
                bx, by = path_pts[si + 1]
                d, t = dist_point_to_seg(x, y, ax, ay, bx, by)
                if d < best_d:
                    best_d = d
                    best_seg = si
                    best_t = t
            # Slightly leaner width on the tight diagonal segments (1..4) so O2 & O3 have crisp margin
            max_w = 2.05 if (1 <= best_seg <= 4) else 2.55
            curb_w = 1.55 if (1 <= best_seg <= 4) else 2.00
            rail_lo = 0.85 if (1 <= best_seg <= 4) else 1.15
            rail_hi = 1.40 if (1 <= best_seg <= 4) else 1.75
            if best_d <= max_w:
                # Clear quarry overhang above road
                vc.clear(P, x, x, y, y, 6, 12)
                # Ensure solid road base
                vc.set(P, x, y, 4, "basalt")
                if best_d >= curb_w:
                    vc.set(P, x, y, 5, "ash_curb")
                elif rail_lo <= best_d <= rail_hi:
                    # Twin forged-iron minecart rails!
                    vc.set(P, x, y, 5, "iron")
                else:
                    # Periodic smelter grates with subtle lava under-glow & oak sleepers
                    ax, ay = path_pts[best_seg]
                    bx, by = path_pts[best_seg + 1]
                    seg_len = math.hypot(bx - ax, by - ay)
                    along = int(round(best_t * seg_len))
                    is_grate = (
                        (best_seg == 0 and -16 <= x <= -12)
                        or (best_seg == 5 and 10 <= x <= 14)
                    )
                    if is_grate and best_d <= 0.85:
                        vc.set(P, x, y, 5, "lava" if (along % 2 == 0) else "iron_dark")
                    elif along % 3 == 0 and best_d <= 0.9:
                        vc.set(P, x, y, 5, "oak_dark")
                    else:
                        vc.set(P, x, y, 5, "ash_road")

    # =========================================================================
    # 4. EXACT 5 STANDARD OCTAGONAL BUILD SLOTS (ZERO BOOST SLOTS)
    # =========================================================================
    # O1 (245,220), O2 (430,220), O3 (385,315), O4 (545,315), O5 (700,315)
    slots = [
        (245, 220),
        (430, 220),
        (385, 315),
        (545, 315),
        (700, 315),
    ]
    for mx, my in slots:
        draw_octagonal_slot(vc, P, m2vx(mx), m2vy(my), base_z=5)

    # =========================================================================
    # 5. UPPER-LEFT BOLTED IRON MINE-PORTAL SPAWN BULKHEAD at (0, 145) -> (-39, +12)
    # =========================================================================
    sx, sy = -38, 12
    # Heavy bolted iron pillars flanking the track
    for x in range(sx - 1, sx + 2):
        for z in range(6, 15):
            vc.set(P, x, sy - 4, z, "iron_dark" if x == sx - 1 else "iron")
            vc.set(P, x, sy + 4, z, "iron_dark" if x == sx - 1 else "iron")
            if z in (8, 11, 13) and x == sx + 1:
                vc.set(P, x, sy - 4, z, "iron_bright")
                vc.set(P, x, sy + 4, z, "iron_bright")
    # Heavy bolted cross-lintel beam
    for x in range(sx - 1, sx + 2):
        for y in range(sy - 4, sy + 5):
            for z in (13, 14, 15):
                is_bolt = (z == 14 and x == sx + 1 and y in (sy - 3, sy - 1, sy + 1, sy + 3))
                vc.set(P, x, y, z, "iron_bright" if is_bolt else ("iron" if z >= 14 else "iron_dark"))
    # Glowing warning ember slits inside portal sides
    for z in (7, 8, 9, 10):
        vc.set(P, sx, sy - 3, z, "lava")
        vc.set(P, sx, sy + 3, z, "lava")
    # Dark interior mine tunnel backdrop at x = -42..-40
    for x in range(-42, sx - 1):
        for y in range(sy - 4, sy + 5):
            for z in range(6, 14):
                if abs(y - sy) <= 2 and z <= 11:
                    vc.set(P, x, y, z, "basalt_dark")
                else:
                    vc.set(P, x, y, z, "basalt")

    # =========================================================================
    # 6. LOWER-RIGHT BLAST-FURNACE BASE ARCHWAY at (860, 390) -> (+37, -12)
    # =========================================================================
    bx, by = 37, -12
    # Heavy armored iron-ribbed blast furnace housing (x = 34..42, y = -17..-7, z = 6..15)
    for x in range(bx - 3, bx + 6):
        for y in range(by - 5, by + 6):
            ay = abs(y - by)
            # Tapered upper silhouette
            for z in range(6, 16):
                if z >= 13 and ay >= 4:
                    continue
                if z == 15 and (ay >= 3 or x == bx - 3):
                    continue
                # Carve fiery furnace mouth facing West (-X)
                in_mouth = (x <= bx + 1) and (ay <= 2) and (6 <= z <= 11) and not (z == 11 and ay == 2)
                if in_mouth:
                    if x == bx + 1:
                        # Blazing ember firebox back wall!
                        vc.set(P, x, y, z, "ember" if (ay <= 1 and 7 <= z <= 9) else "lava")
                    elif z == 6:
                        # Glowing smelter grate floor
                        vc.set(P, x, y, z, "ember" if ((x + y) % 2 == 0) else "iron_dark")
                    else:
                        vc.clear(P, x, x, y, y, z, z)
                    continue
                # Heavy iron-ribbed exterior walls
                is_rib = (x in (bx - 3, bx + 1, bx + 5)) or (ay == 5 and z % 3 == 0) or (z in (12, 14))
                vc.set(P, x, y, z, "iron" if is_rib else "iron_dark")

    # Front arched lip highlights facing West
    for y in range(by - 3, by + 4):
        vc.set(P, bx - 3, y, 12, "iron_bright")
    for z in range(6, 12):
        vc.set(P, bx - 3, by - 3, z, "iron_bright")
        vc.set(P, bx - 3, by + 3, z, "iron_bright")

    # Twin tapered smokestack chimneys on the rear roof (x = 39..41, y = by±2, z = 15..19)
    for cy_off in (-2, 2):
        cy = by + cy_off
        for z in range(15, 20):
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    if z >= 18 and abs(dx) == 1 and abs(dy) == 1:
                        continue
                    if dx == 0 and dy == 0 and z >= 18:
                        vc.set(P, 40 + dx, cy + dy, z, "ember" if z == 18 else "lava")
                    else:
                        vc.set(P, 40 + dx, cy + dy, z, "iron" if z == 19 else "iron_dark")

    # =========================================================================
    # 7. MINIATURE WARM-OAK WOODEN INSPECTION LADDERS
    # =========================================================================
    # Front South cliff ladder near furnace (matches Front view)
    draw_wooden_ladder(vc, P, 23, -27, 1, 6, axis="y")
    # NW quarry wall ladder facing South (matches Top & Front view)
    draw_wooden_ladder(vc, P, -30, 5, 6, 10, axis="y")
    # Front-left cliff ladder below spawn
    draw_wooden_ladder(vc, P, -35, -27, 1, 8, axis="y")
    # NE quarry cliff ladder
    draw_wooden_ladder(vc, P, 26, 15, 6, 10, axis="x")
    # East cliff ladder (matches Side Profile)
    draw_wooden_ladder(vc, P, 43, 14, 1, 7, axis="x")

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
    mesh = bpy.data.meshes.new("Mesh_Map_07")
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

    obj = bpy.data.objects.new("Map_07_MagmaFoundry", mesh)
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
                    "name": "Mat_Map07_MatteStone",
                    "surfaceType": "stone",
                    "roughness": 0.86,
                    "metallic": 0.0,
                    "emissiveHex": None,
                },
                {
                    "name": "Mat_Map07_ForgedIron",
                    "surfaceType": "metal",
                    "roughness": 0.38,
                    "metallic": 0.78,
                    "emissiveHex": None,
                },
                {
                    "name": "Mat_Map07_TimberOak",
                    "surfaceType": "wood",
                    "roughness": 0.78,
                    "metallic": 0.0,
                    "emissiveHex": None,
                },
                {
                    "name": "Mat_Map07_LavaGlow",
                    "surfaceType": "emissive",
                    "roughness": 0.35,
                    "metallic": 0.0,
                    "emissiveHex": "#F97316",
                },
                {
                    "name": "Mat_Map07_EmberCore",
                    "surfaceType": "emissive",
                    "roughness": 0.22,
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

        map_col = bpy.data.collections.new("MAP_07_MagmaFoundry")
        bpy.context.scene.collection.children.link(map_col)

        vc = sculpt_map_07()
        mats = create_pbr_palette_materials(
            args.palette,
            specs=[
                ("Mat_Map07_MatteStone", 0.86, 0.00, 0.20, 0.00),
                ("Mat_Map07_ForgedIron", 0.38, 0.78, 0.50, 0.00),
                ("Mat_Map07_TimberOak",  0.78, 0.00, 0.25, 0.00),
                ("Mat_Map07_LavaGlow",   0.35, 0.00, 0.20, 0.65),
                ("Mat_Map07_EmberCore",  0.22, 0.00, 0.20, 1.15),
            ],
            image_name="Pal_Map_07.png",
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
            f"MAP_07_BUILT voxels={total_voxels} triangles={tri_count} "
            f"dims_m={dims} z_min={min(zs):.4f} glb_bytes={glb_size} warnings={len(caught)}"
        )
        for w in caught:
            print("  WARN:", w.filename, w.lineno, w.message)


if __name__ == "__main__":
    main()
