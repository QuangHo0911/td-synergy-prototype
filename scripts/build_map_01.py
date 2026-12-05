#!/usr/bin/env python3
"""
Build Biome 1 3D Voxel Diorama Map: `map_01` (Thung Lũng Khởi Đầu — Starting Meadow Valley)
Matches `assets/references/map_01/map_01_3view.jpg`, `docs/specs/map_01.spec.json`,
and `src/render/VoxelStage.ts` (VOXEL = 0.20m, WORLD_SCALE = 0.02).
"""

from __future__ import annotations

import argparse
import math
import os
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from biome1_map_common import (
    COL,
    DECK_Z,
    VoxelCanvas,
    add_boulder_mound,
    add_conifer_pine,
    add_puffy_tree,
    add_spawn_arch,
    build_island_base,
    carve_road_path,
    map_to_vx,
    map_to_vy,
    place_build_slot_pedestals,
    run_map_build,
)

MAP_01_PATH = [
    (0, 110),
    (690, 110),
    (690, 270),
    (170, 270),
    (170, 430),
    (860, 430),
]

MAP_01_SLOTS = [
    (240, 190),
    (450, 190),
    (615, 190),
    (250, 350),
    (450, 350),
    (660, 350),
]


def add_giant_sword_cliff(vc: VoxelCanvas, part: str = "terrain") -> None:
    """Lower-left boulder cliff with tilted Giant Ceremonial Sword + banded oak barrel."""
    # Layered stepped limestone crag boulders (clear of road corner at vx=-26, vy=-16)
    add_boulder_mound(vc, -35, -18, DECK_Z + 1, 5.2, 4.6, 5.2, part)
    add_boulder_mound(vc, -40, -21, DECK_Z + 1, 3.2, 3.2, 3.5, part)
    add_boulder_mound(vc, -31, -13, DECK_Z + 1, 2.8, 2.6, 3.2, part)
    add_boulder_mound(vc, -31, -23, DECK_Z + 1, 2.6, 2.2, 2.4, part)

    # Giant Ceremonial Sword tilted diagonally (~26 deg toward -X, +Y) so broad blade faces Front & Top
    bx, by, bz = -33.5, -18.5, DECK_Z + 3.5
    # Orthonormal basis: d (shaft up), w (blade width), t (blade thickness)
    dx, dy, dz = -0.41, 0.25, 0.877
    wx, wy, wz = 0.875, 0.36, 0.323
    # t = d x w
    tx = dy * wz - dz * wy
    ty = dz * wx - dx * wz
    tz = dx * wy - dy * wx

    def stamp_sword(s_min: float, s_max: float, w_half: float, t_half: float, color_fn) -> None:
        s_steps = int(round((s_max - s_min) * 3))
        w_steps = max(1, int(round(w_half * 6)))
        t_steps = max(1, int(round(t_half * 6)))
        for si in range(s_steps + 1):
            s = s_min + (s_max - s_min) * (si / max(s_steps, 1))
            for wi in range(-w_steps, w_steps + 1):
                bw = (wi / w_steps) * w_half
                for ti in range(-t_steps, t_steps + 1):
                    bt = (ti / t_steps) * t_half
                    px = int(round(bx + s * dx + bw * wx + bt * tx))
                    py = int(round(by + s * dy + bw * wy + bt * ty))
                    pz = int(round(bz + s * dz + bw * wz + bt * tz))
                    if pz >= DECK_Z + 1:
                        vc.set(part, px, py, pz, color_fn(s, bw, bt))

    # Broad faceted forged steel blade
    stamp_sword(
        0.0,
        9.6,
        1.75,
        0.55,
        lambda s, bw, bt: "metal_steel_hi" if abs(bw) < 0.55 else "metal_steel",
    )
    # Chunky gold crossguard
    stamp_sword(
        9.6,
        11.3,
        3.55,
        0.95,
        lambda s, bw, bt: "metal_gold_dk" if abs(bw) > 2.75 else "metal_gold",
    )
    # Crimson wrapped hilt
    stamp_sword(
        11.3,
        14.8,
        0.78,
        0.78,
        lambda s, bw, bt: "banner_crimson",
    )
    # Chunky gold pommel
    stamp_sword(
        14.8,
        16.2,
        1.15,
        1.05,
        lambda s, bw, bt: "metal_gold",
    )

    # Banded oak barrel perched on rock ledge beside the sword
    bar_x, bar_y, bar_z = -31, -13, DECK_Z + 4
    for dz_b in range(0, 4):
        for dx_b in range(-1, 2):
            for dy_b in range(-1, 2):
                if abs(dx_b) == 1 and abs(dy_b) == 1 and dz_b in (0, 3):
                    continue
                c = "cobble_slate" if dz_b in (1, 2) and (abs(dx_b) == 1 or abs(dy_b) == 1) else "wood_oak"
                if dz_b == 3 and dx_b == 0 and dy_b == 0:
                    c = "wood_cedar"
                vc.set(part, bar_x + dx_b, bar_y + dy_b, bar_z + dz_b, c)
    # Tiny turquoise spring trickle down the boulder beside the barrel
    for z_t, y_t in ((8, -14), (7, -15), (6, -15)):
        vc.set(part, -32, y_t, z_t, "water_shallow")


def add_brook_footbridge_and_pier(vc: VoxelCanvas, part: str = "terrain") -> None:
    """Bottom-center turquoise brook passing under Lane 3 arched stone footbridge + southern pier."""
    bx_center = map_to_vx(400)  # -3
    road_y = map_to_vy(430)     # -16

    # 1. Carve turquoise brook channel from vy = -15 down to south cliff rim vy = -27
    for vx in range(bx_center - 2, bx_center + 3):
        for vy in range(-27, road_y + 2):
            # Carve out deck & upper cliff down to water channel
            vc.clear(part, vx, vx, vy, vy, 2, DECK_Z + 1)
            # Brook water surface at z = 4 inside island, cascading down at southern rim
            if vy <= -26:
                for z in range(1, 4):
                    vc.set(part, vx, vy, z, "water_foam" if z == 1 else "water_shallow")
                vc.set(part, vx, vy - 1, 0, "water_foam")
                vc.set(part, vx, vy - 2, 0, "water_shallow")
            else:
                vc.set(part, vx, vy, 1, "stone_dark")
                vc.set(part, vx, vy, 2, "stone_dark")
                vc.set(part, vx, vy, 3, "water_shallow")
                vc.set(part, vx, vy, 4, "water_foam" if (vx == bx_center and vy in (-25, -24)) else "water_shallow")

    # Clean stone banks flanking the brook
    for side in (-3, 3):
        for vy in range(-27, road_y - 2):
            vc.set(part, bx_center + side, vy, DECK_Z, "stone_cliff")

    # 2. Arched stone footbridge spanning Lane 3 (vy = -18..-14) over the brook
    arch_profile = [
        (-5, 5, False),
        (-4, 5, False),
        (-3, 6, False),
        (-2, 7, True),
        (-1, 7, True),
        ( 0, 7, True),
        ( 1, 7, True),
        ( 2, 7, True),
        ( 3, 6, False),
        ( 4, 5, False),
        ( 5, 5, False),
    ]
    for dx, top_z, is_open_arch in arch_profile:
        vx = bx_center + dx
        # Clear underneath the arch so turquoise water flows visibly beneath
        if is_open_arch:
            vc.clear(part, vx, vx, road_y - 2, road_y + 2, 5, top_z - 1)
        for vy in range(road_y - 2, road_y + 3):
            is_parapet = vy in (road_y - 2, road_y + 2)
            # Bridge arch masonry & road deck
            if not is_open_arch:
                for z in range(DECK_Z, top_z + 1):
                    vc.set(part, vx, vy, z, "stone_cliff")
            else:
                # Arch ring thickness
                vc.set(part, vx, vy, top_z - 1, "stone_dark" if abs(dx) == 2 else "stone_cliff")
            # Paving surface or smooth arched stone parapet walls (no jagged teeth!)
            if is_parapet:
                vc.set(part, vx, vy, top_z, "stone_cliff")
                if abs(dx) <= 3:
                    vc.set(part, vx, vy, top_z + 1, "stone_light" if abs(dx) <= 2 else "stone_cliff")
            else:
                vc.set(part, vx, vy, top_z, "road_warm" if abs(dx) <= 2 else "road_sand")

    # 3. Small wooden pier jutting out into southern turquoise bay beside the brook
    px0, px1 = bx_center + 4, bx_center + 6
    for vx in range(px0, px1 + 1):
        for vy in range(-30, -24):
            vc.set(part, vx, vy, 1, "wood_dark")
            vc.set(part, vx, vy, 2, "wood_cedar" if (vy % 2 == 0) else "wood_oak")
    # Mooring posts
    for vx in (px0, px1):
        for vy in (-30, -26):
            vc.set(part, vx, vy, 3, "wood_oak")


def add_sanctuary_gatehouse(vc: VoxelCanvas, part: str = "terrain") -> None:
    """Right-bottom Sanctuary Gatehouse at (860, 430) with golden battlements & glowing emerald crystal."""
    gx = map_to_vx(820)  # 39
    gy = map_to_vy(430)  # -16

    # Stone courtyard plinth
    vc.fill(part, gx - 3, gx + 3, gy - 4, gy + 4, DECK_Z, DECK_Z + 1, "stone_cliff")
    vc.fill(part, gx - 2, gx + 2, gy - 2, gy + 2, DECK_Z + 1, DECK_Z + 1, "road_sand")

    # Curtain walls (North, South, East) + West archway facing incoming road
    for vx in range(gx - 3, gx + 4):
        for vy in range(gy - 4, gy + 5):
            on_perim = vx in (gx - 3, gx + 3) or vy in (gy - 4, gy + 4)
            if not on_perim:
                continue
            # Leave wide West gate passage open for incoming enemy road
            is_west_gate = (vx == gx - 3 and abs(vy - gy) <= 2)
            for z in range(DECK_Z + 1, DECK_Z + 7):
                if is_west_gate and z <= DECK_Z + 4:
                    continue
                c = "stone_dark" if z == DECK_Z + 1 else "stone_cliff"
                vc.set(part, vx, vy, z, c)
            # Golden crenellated battlements along top of curtain walls
            vc.set(part, vx, vy, DECK_Z + 7, "metal_gold")
            if (vx + vy) % 2 == 0:
                vc.set(part, vx, vy, DECK_Z + 8, "metal_gold")

    # Four chunky corner limestone turret towers
    for cx in (gx - 3, gx + 3):
        for cy in (gy - 4, gy + 4):
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    tx, ty = cx + dx, cy + dy
                    if tx > 43:
                        continue
                    for z in range(DECK_Z + 1, DECK_Z + 10):
                        c = "stone_light" if z == DECK_Z + 9 else "stone_cliff"
                        vc.set(part, tx, ty, z, c)
                    # Tower parapet crenellations
                    if abs(dx) == 1 or abs(dy) == 1:
                        if (dx + dy) % 2 == 0:
                            vc.set(part, tx, ty, DECK_Z + 10, "stone_light")

    # Glowing Faceted Emerald Sanctuary Crystal hovering in the center courtyard
    vc.fill(part, gx - 1, gx + 1, gy - 1, gy + 1, DECK_Z + 2, DECK_Z + 3, "cobble_slate")
    crystal_layers = [
        (DECK_Z + 4, 1, "rune_emerald"),
        (DECK_Z + 5, 1, "rune_emerald"),
        (DECK_Z + 6, 2, "rune_emerald"),
        (DECK_Z + 7, 2, "rune_emerald"),
        (DECK_Z + 8, 2, "rune_emerald"),
        (DECK_Z + 9, 1, "rune_emerald"),
        (DECK_Z + 10, 1, "rune_bright"),
        (DECK_Z + 11, 0, "rune_bright"),
    ]
    for z_c, rad, c_col in crystal_layers:
        for dx in range(-rad, rad + 1):
            for dy in range(-rad, rad + 1):
                if abs(dx) + abs(dy) <= rad:
                    c = "rune_bright" if (dx == 0 and dy == 0 and z_c >= DECK_Z + 6) else c_col
                    vc.set(part, gx + dx, gy + dy, z_c, c)


def sculpt_map_01() -> VoxelCanvas:
    vc = VoxelCanvas(COL)
    P = "terrain"

    # 1. Grounded floating island with shallow turquoise water & stepped limestone cliffs
    build_island_base(vc, part=P)

    # 2. Exact 3-tier S-curve sandy-cobble road
    carve_road_path(vc, MAP_01_PATH, part=P, half_width=2)

    # 3. All 6 Hero build pedestals at exact maps.data.ts coordinates
    place_build_slot_pedestals(vc, MAP_01_SLOTS, part=P)

    # 4. Signature Landmarks
    add_giant_sword_cliff(vc, part=P)
    add_brook_footbridge_and_pier(vc, part=P)
    add_spawn_arch(vc, map_to_vx(55), map_to_vy(110), base_z=DECK_Z + 1, stone_style=True, part=P)
    add_sanctuary_gatehouse(vc, part=P)

    # 5. Clean outer-corner stylized miniature foliage & boulders (keeping play deck open!)
    # NW corner trees
    add_puffy_tree(vc, -34, 23, radius=3.0, trunk_h=3, part=P)
    add_puffy_tree(vc, -29, 23, radius=2.1, trunk_h=2, part=P)
    add_puffy_tree(vc, -40, 6, radius=2.7, trunk_h=3, part=P)
    add_puffy_tree(vc, -36, 3, radius=2.0, trunk_h=2, part=P)
    # NE corner trees
    add_puffy_tree(vc, 34, 22, radius=3.1, trunk_h=3, part=P)
    add_puffy_tree(vc, 39, 17, radius=2.2, trunk_h=2, part=P)
    add_puffy_tree(vc, 39, 7, radius=2.9, trunk_h=3, part=P)
    add_puffy_tree(vc, 35, 5, radius=1.9, trunk_h=2, part=P)
    # SW conifers behind sword boulder + bushes
    add_conifer_pine(vc, -37, -7, tiers=3, part=P)
    add_conifer_pine(vc, -33, -7, tiers=2, part=P)
    add_puffy_tree(vc, -34, -22, radius=1.8, trunk_h=1, part=P)
    # SE pine & boulder rim framing Sanctuary Gatehouse
    add_conifer_pine(vc, 27, -23, tiers=3, part=P)
    add_conifer_pine(vc, 31, -23, tiers=3, part=P)
    add_conifer_pine(vc, 23, -24, tiers=2, part=P)
    add_boulder_mound(vc, 35, -24, DECK_Z + 1, 2.8, 2.2, 3.0, part=P)
    add_boulder_mound(vc, 17, -24, DECK_Z + 1, 2.5, 2.0, 2.2, part=P)

    return vc


def parse_args() -> argparse.Namespace:
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--blend", default="/Users/apple/game-builder/assets/blender/maps/map_01.blend")
    p.add_argument("--glb", default="/Users/apple/game-builder/public/assets/models/map_01.glb")
    p.add_argument("--palette", default="/Users/apple/game-builder/assets/textures/pal_map_01.png")
    p.add_argument("--ref-dir", default="/Users/apple/game-builder/assets/references/map_01")
    p.add_argument("--render-dir", default="/Users/apple/game-builder/assets/references/map_01/renders_3d")
    p.add_argument("--manifest", default="/Users/apple/game-builder/assets/models/map_01.asset.json")
    return p.parse_args(argv)


def main() -> None:
    args = parse_args()
    run_map_build(
        asset_id="map_01",
        display_name="Map 1: Thung Lũng Khởi Đầu (Starting Meadow Valley)",
        mat_prefix="Map01",
        sculpt_fn=sculpt_map_01,
        blend_path=args.blend,
        glb_path=args.glb,
        palette_path=args.palette,
        ref_dir=args.ref_dir,
        render_dir=args.render_dir,
        manifest_path=args.manifest,
    )


if __name__ == "__main__":
    main()
