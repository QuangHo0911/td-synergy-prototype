#!/usr/bin/env python3
"""
Build Biome 1 3D Voxel Diorama Map: `map_02` (Khúc Cua Đá Cuội — Cobblestone Hairpin Bends)
Matches `assets/references/map_02/map_02_3view.jpg`, `docs/specs/map_02.spec.json`,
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
    add_puffy_tree,
    add_spawn_arch,
    build_island_base,
    carve_road_path,
    inside_chamfer_rect,
    map_to_vx,
    map_to_vy,
    place_build_slot_pedestals,
    run_map_build,
)

MAP_02_PATH = [
    (0, 120),
    (260, 120),
    (260, 420),
    (460, 420),
    (460, 120),
    (670, 120),
    (670, 410),
    (860, 410),
]

MAP_02_SLOTS = [
    (165, 225),
    (360, 280),
    (360, 155),
    (565, 260),
    (565, 395),
    (755, 315),
]


def add_lumber_mill_and_crane(vc: VoxelCanvas, part: str = "terrain") -> None:
    """
    Upper-left stepped cliff plateau crowned by the Timber Lumber Mill,
    dark wooden waterwheel + turquoise millrace pool, cantilevered wooden crane boom,
    and hanging royal-blue guild banner.
    """
    # 1. Stepped limestone plateau north of entrance road (road occupies vy = 13..17, curb at 18)
    for vx in range(-41, -21):
        for vy in range(19, 28):
            if not inside_chamfer_rect(vx, vy, 43, 27, 9):
                continue
            # Chamfer eastern front edge slightly
            if vx >= -23 and vy <= 20:
                continue
            for z in range(DECK_Z + 1, DECK_Z + 5):
                is_rim = (vy == 19 or vx == -22)
                c = "stone_dark" if (is_rim and z == DECK_Z + 1) else ("stone_light" if z == DECK_Z + 4 and is_rim else "stone_cliff")
                vc.set(part, vx, vy, z, c)
            vc.set(part, vx, vy, DECK_Z + 4, "grass_main" if (vx <= -24 and vy >= 21) else "stone_cliff")

    plat_z = DECK_Z + 5  # z = 10

    # 2. Recessed turquoise millrace pool along south edge of plateau (open front view!)
    for vx in range(-38, -28):
        for vy in range(19, 21):
            if inside_chamfer_rect(vx, vy, 43, 27, 9):
                vc.set(part, vx, vy, plat_z - 1, "water_foam" if vx in (-33, -32) else "water_shallow")
                vc.clear(part, vx, vx, vy, vy, plat_z, plat_z + 1)
    # Low recessed stone lip on south rim so turquoise pool & waterwheel shine clearly in 3/4 view!
    for vx in range(-38, -28):
        if inside_chamfer_rect(vx, 19, 43, 27, 9):
            vc.set(part, vx, 19, plat_z - 1, "water_shallow")
            vc.set(part, vx, 19, plat_z - 2, "cobble_slate")

    # 3. Timber Lumber Mill House (vx = -36..-28, vy = 21..26)
    for vx in range(-36, -27):
        for vy in range(21, 27):
            if not inside_chamfer_rect(vx, vy, 43, 27, 9):
                continue
            is_wall = vx in (-36, -28) or vy in (21, 26)
            is_post = vx in (-36, -28) and vy in (21, 26)
            for dz in range(0, 5):
                if is_post:
                    vc.set(part, vx, vy, plat_z + dz, "wood_dark")
                elif is_wall:
                    vc.set(part, vx, vy, plat_z + dz, "wood_cedar" if (dz % 2 == 1) else "wood_oak")
                else:
                    vc.set(part, vx, vy, plat_z + dz, "wood_dark")

    # Warm pitched gable cedar shingle roof (ridge along vx = -36..-28, centered at vy = 23..24)
    for layer in range(0, 4):
        z_r = plat_z + 5 + layer
        y0 = 20 + layer
        y1 = 27 - layer
        for vx in range(-37, -27):
            for vy in range(y0, y1 + 1):
                if not inside_chamfer_rect(vx, vy, 44, 28, 9):
                    continue
                is_eave = (vy == y0 or vy == y1)
                c = "wood_dark" if layer == 3 else ("wood_oak" if is_eave else ("wood_cedar" if (vx % 2 == 0) else "wood_oak"))
                vc.set(part, vx, vy, z_r, c)

    # 4. Toothed Dark Wooden Waterwheel on the south face dipping into millrace pool
    wx, wy, wz = -32, 20, plat_z + 1
    for dx in range(-2, 3):
        for dz in range(-2, 3):
            d = math.hypot(dx, dz)
            if 1.4 <= d <= 2.55:
                vc.set(part, wx + dx, wy, wz + dz, "wood_dark")
            elif d < 0.8:
                vc.set(part, wx + dx, wy, wz + dz, "metal_steel")
            elif dx == 0 or dz == 0:
                vc.set(part, wx + dx, wy, wz + dz, "wood_oak")

    # 5. Cantilevered Wooden Crane Boom extending upward-east from the mill!
    # Timber winch pedestal
    vc.fill(part, -28, -26, 22, 24, plat_z, plat_z + 4, "wood_oak")
    vc.fill(part, -28, -26, 22, 24, plat_z + 5, plat_z + 5, "wood_dark")
    # Diagonal boom truss climbing from (-27, 23, plat_z + 5) to (-18, 23, plat_z + 12)
    for s in range(0, 20):
        t = s / 19.0
        bx = int(round(-27 + t * 9.0))
        bz = int(round((plat_z + 5) + t * 7.0))
        vc.set(part, bx, 23, bz, "wood_oak")
        vc.set(part, bx, 23, bz - 1, "wood_dark")
        # Cross-brace diagonal to lower mast
        if s == 10:
            vc.set(part, bx, 23, bz - 2, "wood_dark")
    # Iron pulley wheel & hanging steel cable + hook at boom tip (-18, 23)
    vc.set(part, -18, 23, plat_z + 12, "metal_steel")
    for z_c in range(plat_z + 7, plat_z + 12):
        vc.set(part, -18, 23, z_c, "cobble_slate")
    vc.set(part, -18, 23, plat_z + 6, "metal_steel")
    vc.set(part, -17, 23, plat_z + 6, "metal_steel")

    # 6. Hanging Royal-Blue Guild Banner west of the Lumber Mill
    fx, fy = -39, 22
    if inside_chamfer_rect(fx, fy, 43, 27, 9):
        for dz in range(0, 8):
            vc.set(part, fx, fy, plat_z + dz, "wood_dark")
        # Crossbar + fluttering blue guild crest banner
        for dx in (-1, 0, 1):
            vc.set(part, fx + dx, fy, plat_z + 7, "wood_oak")
            for dz in (4, 5, 6):
                vc.set(part, fx + dx, fy - 1, plat_z + dz, "crest_blue")
        vc.set(part, fx, fy - 1, plat_z + 3, "crest_blue_dk")


def add_hairpin_retaining_walls(
    vc: VoxelCanvas,
    road_tiles: set[tuple[int, int]],
    part: str = "terrain",
) -> None:
    """
    Low chamfered stone retaining walls (1 voxel tall at z = DECK_Z + 1)
    hugging the four tight cobblestone hairpin bends for crisp quarry terraced readability.
    """
    slot_centers = [(map_to_vx(mx), map_to_vy(my)) for mx, my in MAP_02_SLOTS]

    def near_slot(vx: int, vy: int) -> bool:
        return any(abs(vx - sx) <= 3 and abs(vy - sy) <= 3 for sx, sy in slot_centers)

    # Outer shoulders around the 4 main hairpin turns
    bend_zones = [
        (-22, -13, 12, 19),   # Bend 1 (NW drop)
        (-22,  8, -19, -12),  # Bend 2 (SW U-turn)
        ( -2,  29, 12, 19),   # Bend 3 (NE U-turn)
        ( 20,  29, -18, -11), # Bend 4 (SE exit bend)
    ]
    for x0, x1, y0, y1 in bend_zones:
        for vx in range(x0, x1 + 1):
            for vy in range(y0, y1 + 1):
                if (vx, vy) in road_tiles or near_slot(vx, vy):
                    continue
                if not inside_chamfer_rect(vx, vy, 42, 26, 9):
                    continue
                # Place stone wall ONLY on direct curb ring adjacent to road
                adj_road = any((vx + dx, vy + dy) in road_tiles for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
                if adj_road:
                    # Keep south/north outer bend rims crisp without blocking flat inner grass lanes
                    is_outer_cap = (
                        (vy >= 18 and vx in range(-20, 27))
                        or (vy <= -18 and vx in range(-20, 7))
                        or (vx == -20 and vy in range(-17, 13))
                        or (vx == 27 and vy in range(-11, 17))
                    )
                    if is_outer_cap:
                        vc.set(part, vx, vy, DECK_Z + 1, "stone_cliff")


def add_southern_logs_and_archery_target(vc: VoxelCanvas, part: str = "terrain") -> None:
    """Southern central-bend vignette: stacked felled oak logs + standing red-and-white archery target."""
    # 1. Stacked felled oak logs (vx = -12..-6, vy = -24..-21)
    # Bottom two logs
    for ly in (-23, -21):
        for lx in range(-12, -6):
            is_end = lx in (-12, -7)
            vc.set(part, lx, ly, DECK_Z + 1, "wood_cedar" if is_end else "wood_oak")
            vc.set(part, lx, ly, DECK_Z + 2, "wood_cedar" if is_end else "wood_dark")
    # Top stacked log resting in between
    for lx in range(-11, -6):
        is_end = lx in (-11, -7)
        vc.set(part, lx, -22, DECK_Z + 3, "wood_cedar" if is_end else "wood_oak")

    # 2. Standing Red-and-White Archery Target facing South (-Y) at (vx = -2, vy = -23)
    tx, ty = -2, -23
    # Wooden tripod stand
    vc.set(part, tx - 1, ty, DECK_Z + 1, "wood_dark")
    vc.set(part, tx + 1, ty, DECK_Z + 1, "wood_dark")
    vc.set(part, tx, ty + 1, DECK_Z + 1, "wood_dark")
    vc.set(part, tx, ty + 1, DECK_Z + 2, "wood_dark")
    # Crisp circular bullseye target board (5x5 chamfered disk at z = DECK_Z+2..DECK_Z+6)
    cz = DECK_Z + 4
    for dx in range(-2, 3):
        for dz in range(-2, 3):
            if abs(dx) == 2 and abs(dz) == 2:
                continue
            r = max(abs(dx), abs(dz))
            if r == 0:
                c = "banner_crimson"
            elif r == 1:
                c = "target_white"
            else:
                c = "banner_crimson"
            vc.set(part, tx + dx, ty, cz + dz, c)
            vc.set(part, tx + dx, ty + 1, cz + dz, "wood_oak")


def add_rustic_watch_gate(vc: VoxelCanvas, part: str = "terrain") -> None:
    """Right-bottom Rustic Timber Watch-Gate at (860, 410) with pitched cedar roof & emerald lantern."""
    gx = map_to_vx(825)  # 40
    gy = map_to_vy(410)  # -14

    # Stone foundation piers flanking the road (road occupies vy = gy-2..gy+2)
    for dy_s in (-1, 1):
        py0 = gy + dy_s * 3
        vc.fill(part, gx - 3, min(gx + 3, 43), py0, py0 + dy_s, DECK_Z + 1, DECK_Z + 2, "stone_cliff")
        # Stout timber gatehouse columns
        for vx in (gx - 2, gx + 2):
            if vx <= 43:
                for dz in range(3, 8):
                    vc.set(part, vx, py0, DECK_Z + dz, "wood_dark")
        # Side timber plank walls
        for vx in range(gx - 2, min(gx + 3, 44)):
            for dz in range(3, 8):
                vc.set(part, vx, py0 + dy_s, DECK_Z + dz, "wood_oak" if dz % 2 == 0 else "wood_cedar")

    # Overhead timber gate lintel beam spanning the road
    vc.fill(part, gx - 3, min(gx + 3, 43), gy - 3, gy + 3, DECK_Z + 7, DECK_Z + 7, "wood_dark")

    # Broad overhanging Pitched Cedar Shingle Roof (ridge running N-S along gx)
    for layer in range(0, 5):
        z_r = DECK_Z + 8 + layer
        x0 = gx - 4 + layer
        x1 = min(gx + 4 - layer, 44)
        for vx in range(x0, x1 + 1):
            for vy in range(gy - 5, gy + 6):
                is_edge = (vx == x0 or vx == x1 or layer == 4)
                c = "wood_dark" if is_edge else ("wood_cedar" if (vy % 2 == 0) else "wood_oak")
                vc.set(part, vx, vy, z_r, c)

    # Glowing Emerald Beacon Lantern hanging cleanly from West entrance lintel
    vc.set(part, gx - 3, gy, DECK_Z + 6, "metal_steel")
    vc.set(part, gx - 3, gy, DECK_Z + 5, "rune_emerald")
    vc.set(part, gx - 3, gy, DECK_Z + 4, "rune_bright")
    # Small blue guild pennant on roof ridge
    vc.set(part, gx, gy, DECK_Z + 13, "wood_dark")
    vc.set(part, gx, gy, DECK_Z + 14, "crest_blue")
    vc.set(part, gx - 1, gy, DECK_Z + 14, "crest_blue")


def sculpt_map_02() -> VoxelCanvas:
    vc = VoxelCanvas(COL)
    P = "terrain"

    # 1. Grounded floating island base
    build_island_base(vc, part=P)

    # 2. Exact double U-turn cobblestone hairpin road
    road_tiles = carve_road_path(vc, MAP_02_PATH, part=P, half_width=2)

    # 3. All 6 Hero build pedestals at exact maps.data.ts coordinates
    place_build_slot_pedestals(vc, MAP_02_SLOTS, part=P)

    # 4. Signature Landmarks
    add_lumber_mill_and_crane(vc, part=P)
    add_spawn_arch(vc, map_to_vx(40), map_to_vy(120), base_z=DECK_Z + 1, stone_style=True, part=P)
    add_hairpin_retaining_walls(vc, road_tiles, part=P)
    add_southern_logs_and_archery_target(vc, part=P)
    add_rustic_watch_gate(vc, part=P)

    # 5. Outer-corner puffy emerald tree groves (keeping U-bend interiors & all 6 slots clean!)
    # SW / West rim trees
    add_puffy_tree(vc, -39, -11, radius=2.8, trunk_h=3, part=P)
    add_puffy_tree(vc, -36, -18, radius=2.5, trunk_h=2, part=P)
    add_puffy_tree(vc, -40, -1, radius=2.4, trunk_h=2, part=P)
    add_boulder_mound(vc, -33, -22, DECK_Z + 1, 2.5, 2.0, 2.2, part=P)
    # North-center trees east of crane
    add_puffy_tree(vc, -10, 23, radius=2.9, trunk_h=3, part=P)
    add_puffy_tree(vc, -4, 24, radius=2.2, trunk_h=2, part=P)
    # NE corner dense grove
    add_puffy_tree(vc, 33, 22, radius=3.2, trunk_h=3, part=P)
    add_puffy_tree(vc, 38, 17, radius=2.8, trunk_h=3, part=P)
    add_puffy_tree(vc, 39, 9, radius=2.5, trunk_h=2, part=P)
    add_puffy_tree(vc, 28, 23, radius=2.1, trunk_h=2, part=P)
    # SE cliff boulders
    add_boulder_mound(vc, 30, -23, DECK_Z + 1, 2.6, 2.0, 2.0, part=P)

    return vc


def parse_args() -> argparse.Namespace:
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--blend", default="/Users/apple/game-builder/assets/blender/maps/map_02.blend")
    p.add_argument("--glb", default="/Users/apple/game-builder/public/assets/models/map_02.glb")
    p.add_argument("--palette", default="/Users/apple/game-builder/assets/textures/pal_map_02.png")
    p.add_argument("--ref-dir", default="/Users/apple/game-builder/assets/references/map_02")
    p.add_argument("--render-dir", default="/Users/apple/game-builder/assets/references/map_02/renders_3d")
    p.add_argument("--manifest", default="/Users/apple/game-builder/assets/models/map_02.asset.json")
    return p.parse_args(argv)


def main() -> None:
    args = parse_args()
    run_map_build(
        asset_id="map_02",
        display_name="Map 2: Khúc Cua Đá Cuội (Cobblestone Hairpin Bends)",
        mat_prefix="Map02",
        sculpt_fn=sculpt_map_02,
        blend_path=args.blend,
        glb_path=args.glb,
        palette_path=args.palette,
        ref_dir=args.ref_dir,
        render_dir=args.render_dir,
        manifest_path=args.manifest,
    )


if __name__ == "__main__":
    main()
