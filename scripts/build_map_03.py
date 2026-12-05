#!/usr/bin/env python3
"""
Build Biome 1 3D Voxel Diorama Map: `map_03` (Cầu Đá Pháo Đài — Fortress Stone Bridge)
Matches `assets/references/map_03/map_03_3view.jpg`, `docs/specs/map_03.spec.json`,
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
    add_spawn_arch,
    build_island_base,
    carve_road_path,
    inside_chamfer_rect,
    map_to_vx,
    map_to_vy,
    place_build_slot_pedestals,
    run_map_build,
)

MAP_03_PATH = [
    (0, 150),
    (430, 150),
    (430, 400),
    (180, 400),
    (180, 270),
    (690, 270),
    (690, 140),
    (690, 420),
    (860, 420),
]

MAP_03_SLOTS = [
    (260, 205),
    (355, 335),
    (515, 205),
    (515, 340),
    (615, 195),
    (765, 345),
]


def is_ravine_channel(vx: int, vy: int) -> bool:
    """
    Sunken central turquoise waterfall ravine cutting north-to-south cleanly between
    the west figure-8 road leg (vx = 0, edge vx = 2) and east bridge slots O3/O4 (vx = 9, edge vx = 7).
    Opens wider into dramatic turquoise bays at the north (vy >= 16) and south (vy <= -17) rims!
    """
    if vy >= 16:
        return 1 <= vx <= 6
    if vy <= -17:
        return 1 <= vx <= 6
    return 3 <= vx <= 5


def add_ravine_water_and_viaduct(vc: VoxelCanvas, part: str = "terrain") -> None:
    """
    Populate the sunken central turquoise waterfall ravine + cascading southern waterfall,
    and build the raised Arched Stone Viaduct Bridge spanning cleanly overhead along vy = 0.
    """
    # 1. Ravine turquoise water & rocky canyon bed
    for vy in range(-28, 29):
        for vx in range(1, 7):
            if not is_ravine_channel(vx, vy):
                continue
            if vy <= -26:
                # Plunging southern turquoise waterfall + organic white foam cascade into z=0 rim!
                for z in range(1, 4):
                    is_foam = (z == 1 and vx in (2, 3, 4, 5)) or (z == 3 and vx in (3, 4) and vy == -26)
                    vc.set(part, vx, vy, z, "water_foam" if is_foam else "water_shallow")
                vc.set(part, vx, vy - 1, 0, "water_foam" if vx in (2, 3, 4, 5) else "water_shallow")
                vc.set(part, vx, vy - 2, 0, "water_foam" if vx in (3, 4) else "water_shallow")
            elif vy >= 27:
                # Northern spring bay inflow
                vc.set(part, vx, vy, 0, "water_shallow")
                vc.set(part, vx, vy, 1, "water_shallow")
                vc.set(part, vx, vy, 2, "water_shallow")
            else:
                # Deep ravine riverbed with bright turquoise water at z = 3
                vc.set(part, vx, vy, 1, "stone_dark")
                vc.set(part, vx, vy, 2, "water_deep")
                is_crest = (vy == -25 and vx in (2, 4, 5)) or (vy == -24 and vx == 3)
                vc.set(part, vx, vy, 3, "water_foam" if is_crest else "water_shallow")

    # Clean limestone canyon edge trim bordering the ravine
    for vy in range(-26, 27):
        for vx in range(0, 8):
            if is_ravine_channel(vx, vy):
                continue
            adj_ravine = any(is_ravine_channel(vx + dx, vy) for dx in (-1, 1))
            if adj_ravine and inside_chamfer_rect(vx, vy, 43, 27, 9):
                for z in range(1, DECK_Z):
                    vc.set(part, vx, vy, z, "stone_dark" if z == 1 else "stone_cliff")

    # 2. Raised Arched Stone Viaduct Bridge spanning vx = 0..8 along vy = -2..2
    # Center of ravine is vx = 4; smooth graceful arch vault rising to z = 8 at crown!
    arch_specs = [
        # (vx, deck_z, open_under_arch)
        ( 0, 5, False),
        ( 1, 6, False),
        ( 2, 7, False),
        ( 3, 8, True),
        ( 4, 8, True),
        ( 5, 8, True),
        ( 6, 7, False),
        ( 7, 6, False),
        ( 8, 5, False),
    ]
    for vx, deck_z, open_under in arch_specs:
        if open_under:
            # Open vaulted archway over the turquoise ravine water (z = 4..deck_z-2 clear!)
            vc.clear(part, vx, vx, -2, 2, 4, deck_z - 2)
        for vy in range(-2, 3):
            is_parapet = vy in (-2, 2)
            # Stone arch soffit / abutment piers
            if open_under:
                vc.set(part, vx, vy, deck_z - 1, "stone_cliff")
                if vx in (3, 5):
                    vc.set(part, vx, vy, deck_z - 2, "stone_dark")
            else:
                for z in range(DECK_Z, deck_z):
                    vc.set(part, vx, vy, z, "stone_cliff")

            # Bridge roadway or smooth curved arched stone parapets
            if is_parapet:
                vc.set(part, vx, vy, deck_z, "stone_cliff")
                if 1 <= vx <= 7:
                    vc.set(part, vx, vy, deck_z + 1, "stone_light" if (2 <= vx <= 6) else "stone_cliff")
            else:
                vc.set(part, vx, vy, deck_z, "road_warm" if (2 <= vx <= 6) else "road_sand")


def add_conical_turret(
    vc: VoxelCanvas,
    cx: int,
    cy: int,
    base_z: int,
    wall_h: int,
    roof_color: str,
    roof_dark: str,
    part: str = "terrain",
) -> int:
    """Build a circular medieval castle tower with stepped vibrant conical roof + gold finial & flag."""
    # Cylindrical stone tower shaft (radius ~2.4)
    for dz in range(0, wall_h):
        z = base_z + dz
        for dx in range(-2, 3):
            for dy in range(-2, 3):
                if abs(dx) == 2 and abs(dy) == 2:
                    continue
                if dz == 0:
                    c = "stone_dark"
                elif dz == wall_h - 1:
                    c = "stone_light"
                else:
                    c = "stone_cliff"
                if cx + dx <= 43:
                    vc.set(part, cx + dx, cy + dy, z, c)

    # Stepped vibrant conical turret roof (height 7 voxels)
    roof_z0 = base_z + wall_h
    cone_radii = [2.9, 2.5, 2.1, 1.7, 1.3, 0.9, 0.5]
    for i, r in enumerate(cone_radii):
        z = roof_z0 + i
        lim = int(math.ceil(r))
        for dx in range(-lim, lim + 1):
            for dy in range(-lim, lim + 1):
                if math.hypot(dx, dy) <= r and (cx + dx) <= 44:
                    c = roof_dark if i == 0 else roof_color
                    vc.set(part, cx + dx, cy + dy, z, c)

    # Gold spire finial + fluttering pennant flag
    top_z = roof_z0 + len(cone_radii)
    vc.set(part, cx, cy, top_z, "metal_gold")
    vc.set(part, cx, cy, top_z + 1, "metal_gold")
    vc.set(part, cx + 1, cy, top_z + 1, roof_color)
    vc.set(part, cx + 2, cy, top_z + 1, roof_color)
    return top_z


def add_twin_turret_fortress_castle(vc: VoxelCanvas, part: str = "terrain") -> None:
    """
    Iconic Upper-Right Twin-Turret Medieval Fortress Castle:
      - Elevated crag rock terrace (vx = 29..43, vy = 3..24)
      - Vibrant ROYAL-BLUE left conical turret + CRIMSON-RED right conical turret
      - Golden crenellated battlements (#F2C94C)
      - Cascading turquoise moat waterfall pouring from central culvert into rocky moat pool!
    """
    # 1. Elevated fortress crag foundation (z = 6..9), clear of road spur at vx = 26 (edge 28)
    for vx in range(29, 44):
        for vy in range(4, 26):
            if not inside_chamfer_rect(vx, vy, 43, 27, 9):
                continue
            # Keep southwest notch open for the turquoise moat basin
            if vx <= 33 and vy <= 10:
                continue
            for z in range(DECK_Z + 1, DECK_Z + 5):
                is_rim = (vx == 29 or vy == 4 or (vx == 34 and vy <= 11))
                c = "stone_dark" if (is_rim and z == DECK_Z + 1) else "stone_cliff"
                vc.set(part, vx, vy, z, c)

    keep_z = DECK_Z + 5  # z = 10

    # 2. Fortress curtain walls + courtyard + vibrant Golden Crenellated Battlements
    for vx in range(31, 43):
        for vy in range(8, 22):
            if not inside_chamfer_rect(vx, vy, 43, 27, 9):
                continue
            if vx <= 33 and vy <= 11:
                continue
            on_wall = vx in (31, 42) or vy in (8, 21) or (vx == 34 and vy <= 12) or (vy == 12 and vx <= 34)
            if on_wall:
                for dz in range(0, 5):
                    vc.set(part, vx, vy, keep_z + dz, "stone_cliff" if dz < 4 else "stone_light")
                # Golden crenellated battlements
                vc.set(part, vx, vy, keep_z + 5, "metal_gold")
                if (vx + vy) % 2 == 0:
                    vc.set(part, vx, vy, keep_z + 6, "metal_gold")
            else:
                vc.fill(part, vx, vx, vy, vy, keep_z, keep_z + 2, "stone_cliff")
                vc.set(part, vx, vy, keep_z + 3, "stone_light")

    # 3. Twin Conical Turrets: Left = Royal Blue (#3B82F6), Right = Crimson Red (#DC2626)
    top_l = add_conical_turret(vc, 33, 19, keep_z, wall_h=7, roof_color="crest_blue", roof_dark="crest_blue_dk", part=part)
    top_r = add_conical_turret(vc, 40, 11, keep_z, wall_h=7, roof_color="castle_red", roof_dark="banner_crimson", part=part)

    # Connected festive bunting arch strung cleanly between the two turret cones (zero floating voxels!)
    for s in range(0, 17):
        t = s / 16.0
        bx = int(round(33 + t * 7.0))
        by = int(round(19 - t * 8.0))
        sag = int(round(math.sin(t * math.pi) * 2.0))
        bz = int(round(top_l - 3 - sag))
        vc.set(part, bx, by, bz, "cobble_slate")
        if s in (4, 8, 12):
            c = ("crest_blue", "metal_gold", "castle_red")[(s // 4 - 1) % 3]
            vc.set(part, bx, by, bz - 1, c)

    # 4. Cascading Turquoise Moat Waterfall Sluice & Rocky Moat Pool (vx = 29..33, vy = 5..11)
    # Stone-rimmed shallow turquoise moat pool at deck level (z = 5..6)
    for vx in range(29, 35):
        for vy in range(5, 11):
            d = math.hypot((vx - 31.5) / 2.6, (vy - 7.8) / 2.8)
            if d <= 1.0:
                vc.set(part, vx, vy, DECK_Z, "water_shallow")
                vc.set(part, vx, vy, DECK_Z + 1, "water_foam" if (vx in (32, 33) and vy in (8, 9)) else "water_shallow")
            elif d <= 1.32:
                vc.set(part, vx, vy, DECK_Z + 1, "stone_cliff")

    # Arched golden-framed culvert pouring cascading turquoise waterfall from castle courtyard into moat pool
    vc.fill(part, 34, 36, 11, 13, keep_z + 2, keep_z + 4, "metal_gold")
    for step in range(0, 7):
        wx = 35 - (step // 2)
        wy = 12 - (step // 2)
        wz = keep_z + 2 - step
        if wz >= DECK_Z + 1:
            vc.set(part, wx, wy, wz, "water_foam" if step in (0, 6) else "water_shallow")
            vc.set(part, wx - 1, wy, wz, "water_shallow")


def add_base_bailey_gate(vc: VoxelCanvas, part: str = "terrain") -> None:
    """Fortified Base Bailey Gate at (860, 420) with golden battlements & glowing emerald crystal."""
    gx = map_to_vx(825)  # 40
    gy = map_to_vy(420)  # -15

    # Twin heavy limestone gatehouse bastions flanking the road (road occupies vy = gy-2..gy+2)
    for dy_s in (-1, 1):
        py_base = gy + dy_s * 3
        for vx in range(gx - 2, min(gx + 3, 44)):
            for vy in (py_base, py_base + dy_s):
                if not inside_chamfer_rect(vx, vy, 43, 27, 9):
                    continue
                for z in range(DECK_Z + 1, DECK_Z + 9):
                    vc.set(part, vx, vy, z, "stone_dark" if z == DECK_Z + 1 else "stone_cliff")
                vc.set(part, vx, vy, DECK_Z + 9, "metal_gold")
                if (vx + vy) % 2 == 0:
                    vc.set(part, vx, vy, DECK_Z + 10, "metal_gold")

    # Overhead bridge battlement spanning the gatehouse arch
    for vx in range(gx - 2, min(gx + 3, 44)):
        for vy in range(gy - 2, gy + 3):
            vc.set(part, vx, vy, DECK_Z + 6, "stone_cliff")
            vc.set(part, vx, vy, DECK_Z + 7, "stone_light")
            if vx in (gx - 2, min(gx + 2, 43)):
                vc.set(part, vx, vy, DECK_Z + 8, "metal_gold")

    # Glowing Emerald Sanctuary Crystal framed in the center of the Bailey Gate
    vc.fill(part, gx, gx + 1, gy - 1, gy + 1, DECK_Z + 1, DECK_Z + 1, "cobble_slate")
    for z_c in range(DECK_Z + 2, DECK_Z + 6):
        vc.set(part, gx, gy, z_c, "rune_bright" if z_c in (DECK_Z + 3, DECK_Z + 4) else "rune_emerald")
        if z_c in (DECK_Z + 3, DECK_Z + 4):
            vc.set(part, gx, gy - 1, z_c, "rune_emerald")
            vc.set(part, gx, gy + 1, z_c, "rune_emerald")


def sculpt_map_03() -> VoxelCanvas:
    vc = VoxelCanvas(COL)
    P = "terrain"

    # 1. Grounded floating island with sunken central waterfall ravine cutout
    build_island_base(vc, part=P, ravine_mask=is_ravine_channel)

    # 2. Exact figure-8 cobblestone road crossing the central viaduct twice
    carve_road_path(vc, MAP_03_PATH, part=P, half_width=2)

    # 3. Ravine waterfall + Raised Arched Stone Viaduct Bridge spanning overhead
    add_ravine_water_and_viaduct(vc, part=P)

    # 4. All 6 Hero build pedestals at exact maps.data.ts coordinates
    place_build_slot_pedestals(vc, MAP_03_SLOTS, part=P)

    # 5. Signature Landmarks
    add_spawn_arch(vc, map_to_vx(45), map_to_vy(150), base_z=DECK_Z + 1, stone_style=True, part=P)
    add_twin_turret_fortress_castle(vc, part=P)
    add_base_bailey_gate(vc, part=P)

    # 6. Layered Conical Dark Conifer Pine Clusters around outer rims only
    # NW corner pines
    add_conifer_pine(vc, -38, 21, tiers=3, part=P)
    add_conifer_pine(vc, -33, 22, tiers=3, part=P)
    add_conifer_pine(vc, -30, 18, tiers=2, part=P)
    # SW corner pines
    add_conifer_pine(vc, -39, -11, tiers=3, part=P)
    add_conifer_pine(vc, -37, -18, tiers=3, part=P)
    add_conifer_pine(vc, -33, -22, tiers=2, part=P)
    # North banks flanking ravine
    add_conifer_pine(vc, -15, 23, tiers=2, part=P)
    add_conifer_pine(vc, 17, 23, tiers=3, part=P)
    add_conifer_pine(vc, 22, 22, tiers=2, part=P)
    # SE pines framing Base Bailey Gate
    add_conifer_pine(vc, 37, -23, tiers=3, part=P)
    add_conifer_pine(vc, 32, -23, tiers=2, part=P)
    add_boulder_mound(vc, -23, -23, DECK_Z + 1, 2.6, 2.0, 2.2, part=P)
    add_boulder_mound(vc, 20, -23, DECK_Z + 1, 2.4, 2.0, 2.2, part=P)

    return vc


def parse_args() -> argparse.Namespace:
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--blend", default="/Users/apple/game-builder/assets/blender/maps/map_03.blend")
    p.add_argument("--glb", default="/Users/apple/game-builder/public/assets/models/map_03.glb")
    p.add_argument("--palette", default="/Users/apple/game-builder/assets/textures/pal_map_03.png")
    p.add_argument("--ref-dir", default="/Users/apple/game-builder/assets/references/map_03")
    p.add_argument("--render-dir", default="/Users/apple/game-builder/assets/references/map_03/renders_3d")
    p.add_argument("--manifest", default="/Users/apple/game-builder/assets/models/map_03.asset.json")
    return p.parse_args(argv)


def main() -> None:
    args = parse_args()
    run_map_build(
        asset_id="map_03",
        display_name="Map 3: Cầu Đá Pháo Đài (Fortress Stone Bridge)",
        mat_prefix="Map03",
        sculpt_fn=sculpt_map_03,
        blend_path=args.blend,
        glb_path=args.glb,
        palette_path=args.palette,
        ref_dir=args.ref_dir,
        render_dir=args.render_dir,
        manifest_path=args.manifest,
    )


if __name__ == "__main__":
    main()
