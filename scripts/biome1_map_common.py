#!/usr/bin/env python3
"""
Shared Biome 1 3D Voxel Diorama Map Builder Utilities for Synergy TD.
Matches `src/render/VoxelStage.ts` (WORLD_SCALE = 0.02, VOXEL = 0.20m -> 1 voxel = 10 map units).

Coordinate mapping from maps.data.ts (860 x 540) to Blender voxel grid:
  vx = round((mapX - 430) / 10)   -> -43 .. +43  (width ~17.4m, +X = East / Base)
  vy = round((270 - mapY) / 10)   -> -27 .. +27  (depth ~11.0m, -Y = South / Front -> glTF +Z)
  z  = 0: turquoise shallow-water rim (Z = 0.00m .. 0.20m, grounded Z_min = 0.0m)
  z  = 1..4: stepped grey limestone cliff skirt
  z  = 5: flat playable lush emerald grass deck & flush sandy-cobble road (top at Z = 1.20m)
  z  = 6..25: Hero pedestals, bridges, trees, and signature diorama landmarks
"""

from __future__ import annotations

import json
import math
import os
import sys
import warnings
from typing import Callable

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
DECK_Z = 5

# Shared vibrant Clash-style Biome 1 Palette
# mat_slot:
#   0 = Terrain (matte roughness 0.78)
#   1 = Water   (glossy shallow turquoise roughness 0.22)
#   2 = Metal   (forged steel & gold battlements roughness 0.28, metallic 0.85)
#   3 = Emissive (glowing emerald runes & sanctuary crystal, emit 1.35)
BIOME1_PALETTE: list[tuple[str, tuple[int, int, int, int], int]] = [
    ("meadow_shadow",  ( 30,  58,  47, 255), 0),  # 0  #1E3A2F deep cliff shadow / dark pine base
    ("meadow_dark",    ( 36,  71,  57, 255), 0),  # 1  #244739 shaded turf / pine midtone / pedestal center
    ("grass_trim",     ( 64, 148,  56, 255), 0),  # 2  #409438 crisp meadow border / shaded canopy
    ("grass_main",     ( 93, 187,  71, 255), 0),  # 3  #5DBB47 vibrant flat playable emerald deck
    ("grass_bright",   (132, 214,  92, 255), 0),  # 4  #84D65C sunlit treetop cap
    ("cobble_slate",   ( 87,  83,  78, 255), 0),  # 5  #57534E road curbs, dark stone trim, iron bands
    ("stone_dark",     ( 82,  94, 104, 255), 0),  # 6  #525E68 shaded cliff undercut & rock shadow
    ("stone_cliff",    (110, 123, 133, 255), 0),  # 7  #6E7B85 stepped limestone cliffs & castle walls
    ("stone_light",    (160, 172, 182, 255), 0),  # 8  #A0ACB6 bright masonry trim & pedestal bevel
    ("road_sand",      (214, 194, 159, 255), 0),  # 9  #D6C29F warm sandy-cobble road surface
    ("road_warm",      (192, 168, 130, 255), 0),  # 10 #C0A882 subtle bridge paving / sandy shoal
    ("wood_dark",      ( 94,  58,  30, 255), 0),  # 11 #5E3A1E dark timber beams / wheel spokes
    ("wood_oak",       (139,  90,  43, 255), 0),  # 12 #8B5A2B oak barrel, pier, crane, logs
    ("wood_cedar",     (196, 122,  60, 255), 0),  # 13 #C47A3C cedar shingle roof, planks, log cut ends
    ("banner_crimson", (217,  70,  62, 255), 0),  # 14 #D9463E sword hilt, archery target, red turret roof
    ("castle_red",     (220,  38,  38, 255), 0),  # 15 #DC2626 vibrant fortress right turret roof
    ("crest_blue",     ( 59, 130, 246, 255), 0),  # 16 #3B82F6 guild banner, fortress left turret roof
    ("crest_blue_dk",  ( 37,  99, 205, 255), 0),  # 17 #2563CD shaded turret roof eaves
    ("target_white",   (244, 246, 248, 255), 0),  # 18 #F4F6F8 archery target white ring
    ("water_deep",     ( 30, 158, 218, 255), 1),  # 19 #1E9EDA outer shallow-water bevel edge
    ("water_shallow",  ( 56, 189, 248, 255), 1),  # 20 #38BDF8 vibrant turquoise rim, brook, ravine
    ("water_foam",     (222, 245, 255, 255), 1),  # 21 #DEF5FF waterfall splash & surf foam
    ("metal_steel",    (201, 214, 226, 255), 2),  # 22 #C9D6E2 forged sword steel & iron pulley
    ("metal_steel_hi", (232, 240, 248, 255), 2),  # 23 #E8F0F8 steel blade center ridge
    ("metal_gold",     (242, 201,  76, 255), 2),  # 24 #F2C94C sword crossguard & golden battlements
    ("metal_gold_dk",  (212, 162,  48, 255), 2),  # 25 #D4A230 citadel gold shadow trim
    ("rune_emerald",   ( 74, 222, 128, 255), 3),  # 26 #4ADE80 glowing Hero pedestal rune rings & crystal
    ("rune_bright",    (168, 252, 200, 255), 3),  # 27 #A8FCC8 crystal inner facet highlight
]

COL = {name: idx for idx, (name, _rgba, _slot) in enumerate(BIOME1_PALETTE)}
COL_MAT = {idx: slot for idx, (_name, _rgba, slot) in enumerate(BIOME1_PALETTE)}


def map_to_vx(map_x: float) -> int:
    return int(round((map_x - 430.0) / 10.0))


def map_to_vy(map_y: float) -> int:
    return int(round((270.0 - map_y) / 10.0))


def inside_chamfer_rect(vx: int, vy: int, hx: int, hy: int, corner_cut: int) -> bool:
    ax, ay = abs(vx), abs(vy)
    return ax <= hx and ay <= hy and (ax + ay) <= (hx + hy - corner_cut)


def build_island_base(
    vc: VoxelCanvas,
    part: str = "terrain",
    ravine_mask: Callable[[int, int], bool] | None = None,
    water_cutout_extra: Callable[[int, int], bool] | None = None,
) -> None:
    """
    Build the grounded tabletop island:
      z = 0: flat turquoise shallow-water rim extending 3 voxels past cliff
      z = 1..4: stepped chunky grey limestone cliff skirt with organic rock buttresses
      z = 5: flat clean lush emerald meadow deck (Area of Rest, zero checkerboard noise)
    """
    # 1. Flat turquoise shallow-water rim (z = 0 -> Z_min = 0.000m)
    for vx in range(-46, 47):
        for vy in range(-30, 31):
            if inside_chamfer_rect(vx, vy, 46, 30, 10):
                outer_edge = not inside_chamfer_rect(vx, vy, 45, 29, 10)
                cname = "water_deep" if outer_edge else "water_shallow"
                vc.set(part, vx, vy, 0, cname)

    # 2. Stepped limestone cliff skirt (z = 1..4) and meadow deck (z = 5)
    for vx in range(-44, 45):
        for vy in range(-28, 29):
            if ravine_mask is not None and ravine_mask(vx, vy):
                continue

            # Subtle organic rock ledges at z=1 and z=2 along the perimeter
            in_foot = inside_chamfer_rect(vx, vy, 44, 28, 9)
            in_body = inside_chamfer_rect(vx, vy, 43, 27, 9)
            if not in_foot:
                continue

            # Sculpted chunky limestone cliff buttresses along the outer water footing
            buttress = (
                ((abs(vx) % 13) in (2, 3, 4, 5) and abs(vy) >= 26)
                or ((abs(vy) % 11) in (2, 3, 4) and abs(vx) >= 42)
            )

            # z = 1: rock footing
            if in_body or buttress:
                is_rim1 = not inside_chamfer_rect(vx, vy, 42, 26, 9)
                vc.set(part, vx, vy, 1, "stone_dark" if (is_rim1 and (vx + vy) % 6 == 0) else "stone_cliff")

            if not in_body:
                continue

            # z = 2..3: main limestone cliff slab (solid shell, hollow deep core? Keep solid for clean carving!)
            # Note: greedy meshing automatically removes ALL internal hidden faces, so solid volume = 0 extra triangles!
            is_edge = not inside_chamfer_rect(vx, vy, 42, 26, 9)
            for z in (2, 3):
                if is_edge and z == 2 and ((abs(vx) + abs(vy)) % 7 == 0):
                    vc.set(part, vx, vy, z, "stone_dark")
                else:
                    vc.set(part, vx, vy, z, "stone_cliff")

            # z = 4: shaded undercut ledge right under the grass lip
            vc.set(part, vx, vy, 4, "meadow_shadow" if is_edge else "stone_cliff")

            # z = 5: clean vibrant emerald meadow deck
            vc.set(part, vx, vy, DECK_Z, "grass_trim" if is_edge else "grass_main")

            # Optional water foam kiss right along base of cliff at z = 0
            if water_cutout_extra is not None and water_cutout_extra(vx, vy):
                vc.set(part, vx, vy, 0, "water_foam")


def carve_road_path(
    vc: VoxelCanvas,
    waypoints_map: list[tuple[float, float]],
    part: str = "terrain",
    half_width: int = 2,
    z: int = DECK_Z,
) -> set[tuple[int, int]]:
    """
    Carve a crisp warm sandy-cobble road flush at z = DECK_Z with 1-voxel slate curbs.
    Returns the set of (vx, vy) road surface tiles.
    """
    pts = [(map_to_vx(mx), map_to_vy(my)) for mx, my in waypoints_map]
    road_tiles: set[tuple[int, int]] = set()

    for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for s in range(steps + 1):
            cx = int(round(x0 + (x1 - x0) * (s / steps)))
            cy = int(round(y0 + (y1 - y0) * (s / steps)))
            for dx in range(-half_width, half_width + 1):
                for dy in range(-half_width, half_width + 1):
                    # Chamfer extreme outer corners of the brush slightly for neat bends
                    if abs(dx) == half_width and abs(dy) == half_width:
                        continue
                    tx, ty = cx + dx, cy + dy
                    if inside_chamfer_rect(tx, ty, 43, 27, 9):
                        road_tiles.add((tx, ty))

    # Paint road surface cleanly (no high-frequency noise!)
    for tx, ty in road_tiles:
        vc.set(part, tx, ty, z, "road_sand")

    # Paint crisp 1-voxel slate curb border around road
    curb_tiles: set[tuple[int, int]] = set()
    for tx, ty in road_tiles:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = tx + dx, ty + dy
            if (nx, ny) not in road_tiles and inside_chamfer_rect(nx, ny, 43, 27, 9):
                curb_tiles.add((nx, ny))
    for nx, ny in curb_tiles:
        vc.set(part, nx, ny, z, "cobble_slate")

    return road_tiles


def place_build_slot_pedestals(
    vc: VoxelCanvas,
    slots_map: list[tuple[float, float]],
    part: str = "terrain",
) -> None:
    """
    Place all 6 chamfered 5x5 octagonal stone Hero build pedestals at exact maps.data.ts coordinates
    with glowing emissive emerald rune rings (#4ADE80) at z = 6.
    """
    for mx, my in slots_map:
        sx, sy = map_to_vx(mx), map_to_vy(my)
        for dx in range(-2, 3):
            for dy in range(-2, 3):
                if abs(dx) + abs(dy) > 3:
                    continue
                px, py = sx + dx, sy + dy
                # z = 5 recessed slate plinth
                vc.set(part, px, py, DECK_Z, "cobble_slate")
                # z = 6 raised octagonal pedestal top with glowing emerald rune ring
                ad = max(abs(dx), abs(dy))
                if ad == 2:
                    vc.set(part, px, py, DECK_Z + 1, "stone_light")
                elif ad == 1:
                    vc.set(part, px, py, DECK_Z + 1, "rune_emerald")
                else:
                    vc.set(part, px, py, DECK_Z + 1, "meadow_dark")


def add_puffy_tree(
    vc: VoxelCanvas,
    cx: int,
    cy: int,
    base_z: int = DECK_Z + 1,
    radius: float = 2.6,
    trunk_h: int = 3,
    part: str = "terrain",
) -> None:
    """Stylized Clash-style rounded miniature emerald tree (low-noise layered canopy)."""
    # Trunk
    for dz in range(trunk_h):
        vc.set(part, cx, cy, base_z + dz, "wood_oak")
    # Canopy dome
    cz = base_z + trunk_h + int(round(radius * 0.55))
    lim = int(math.ceil(radius))
    for dx in range(-lim, lim + 1):
        for dy in range(-lim, lim + 1):
            for dz in range(-lim, lim + 1):
                # Slightly flattened rounded puffball
                d = math.sqrt(dx * dx + dy * dy + (dz * 1.15) ** 2)
                if d <= radius:
                    if dz <= -1:
                        c = "meadow_dark" if d > radius - 0.8 else "grass_trim"
                    elif dz >= int(radius * 0.55):
                        c = "grass_bright"
                    else:
                        c = "grass_main"
                    vc.set(part, cx + dx, cy + dy, cz + dz, c)


def add_conifer_pine(
    vc: VoxelCanvas,
    cx: int,
    cy: int,
    base_z: int = DECK_Z + 1,
    tiers: int = 3,
    part: str = "terrain",
) -> None:
    """Crisp layered conical evergreen pine tree matching Biome 1 / Map 3 conifer silhouettes."""
    vc.set(part, cx, cy, base_z, "wood_dark")
    vc.set(part, cx, cy, base_z + 1, "wood_dark")
    cur_z = base_z + 1
    for t in range(tiers):
        r0 = max(1, tiers - t)
        for layer in range(2):
            r = max(0, r0 - layer)
            for dx in range(-r, r + 1):
                for dy in range(-r, r + 1):
                    if abs(dx) + abs(dy) <= r + (1 if r >= 2 else 0):
                        if t == tiers - 1 and layer == 1:
                            c = "grass_main"
                        elif layer == 1:
                            c = "grass_trim"
                        else:
                            c = "meadow_dark" if (abs(dx) + abs(dy) >= r) else "meadow_shadow"
                        vc.set(part, cx + dx, cy + dy, cur_z, c)
            cur_z += 1
    vc.set(part, cx, cy, cur_z, "grass_main")


def add_boulder_mound(
    vc: VoxelCanvas,
    cx: int,
    cy: int,
    base_z: int,
    rx: float,
    ry: float,
    rz: float,
    part: str = "terrain",
) -> None:
    """Chunky faceted limestone boulder cluster."""
    lx, ly, lz = int(math.ceil(rx)), int(math.ceil(ry)), int(math.ceil(rz))
    for dx in range(-lx, lx + 1):
        for dy in range(-ly, ly + 1):
            for dz in range(0, lz + 1):
                d = (dx / max(rx, 0.5)) ** 2 + (dy / max(ry, 0.5)) ** 2 + (dz / max(rz, 0.5)) ** 2
                if d <= 1.0:
                    if dz == 0:
                        c = "stone_dark"
                    elif dz >= lz - 1:
                        c = "stone_light"
                    else:
                        c = "stone_cliff"
                    vc.set(part, cx + dx, cy + dy, base_z + dz, c)


def add_spawn_arch(
    vc: VoxelCanvas,
    vx_center: int,
    vy_center: int,
    base_z: int = DECK_Z + 1,
    stone_style: bool = True,
    part: str = "terrain",
) -> None:
    """
    Spawn Trailhead Arch straddling an East-West road at (vx_center, vy_center).
    Leaves clear vertical passage z = base_z .. base_z + 4 across vy_center - 2 .. vy_center + 2.
    """
    pillar_col = "stone_cliff" if stone_style else "wood_oak"
    cap_col = "stone_light" if stone_style else "wood_cedar"
    # North & South pillars flanking road (road occupies vy-2..vy+2)
    for dy_sign in (-1, 1):
        py_base = vy_center + dy_sign * 3
        for dx in (-1, 0, 1):
            for dy in (0, dy_sign):
                for dz in range(0, 6):
                    c = "cobble_slate" if dz == 0 else pillar_col
                    vc.set(part, vx_center + dx, py_base + dy, base_z + dz, c)
        # Pillar cap
        for dx in (-1, 0, 1):
            vc.set(part, vx_center + dx, py_base, base_z + 6, cap_col)

    # Semicircular arch span overhead across vy_center - 3 .. vy_center + 3
    arch_profile = [
        (-3, 6, 7),
        (-2, 6, 8),
        (-1, 7, 8),
        ( 0, 7, 9),
        ( 1, 7, 8),
        ( 2, 6, 8),
        ( 3, 6, 7),
    ]
    for dy, z0, z1 in arch_profile:
        for dx in (-1, 0, 1):
            for dz in range(z0, z1 + 1):
                is_keystone = (dy == 0 and dz == z1)
                c = "stone_light" if is_keystone else (cap_col if dz == z1 else pillar_col)
                vc.set(part, vx_center + dx, vy_center + dy, base_z + dz, c)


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


def build_static_map_mesh(
    vc: VoxelCanvas,
    mats: list[bpy.types.Material],
    col: bpy.types.Collection,
    mesh_name: str,
    obj_name: str,
) -> bpy.types.Object:
    mesh = bpy.data.meshes.new(mesh_name)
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

    obj = bpy.data.objects.new(obj_name, mesh)
    for m in mats:
        obj.data.materials.append(m)
    col.objects.link(obj)

    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    return obj


def build_diorama_stage_and_refs(ref_dir: str, map_height_m: float = 4.6) -> None:
    center_z = map_height_m * 0.45
    setup_orthographic_ref_empties(
        ref_dir=ref_dir,
        plates=[
            ("REF_Front", "ref_front.png", (0.0,   7.5, center_z), (90.0, 0.0,   0.0), 19.0),
            ("REF_Top",   "ref_top.png",   (0.0,   0.0, -0.30),    ( 0.0, 0.0,   0.0), 19.0),
            ("REF_Side",  "ref_side.png",  (-10.5, 0.0, center_z), (90.0, 0.0,  90.0), 13.0),
        ],
        collection_name="REF_Turnaround",
    )

    stage_col = bpy.data.collections.new("STAGE_SynergyTD_Ref")
    bpy.context.scene.collection.children.link(stage_col)

    # Crisp bright Clash-style sunlit diorama key + soft sky fill
    sun_data = bpy.data.lights.new("Key_Sun", type="SUN")
    sun_data.energy = 3.6
    sun_data.color = (1.0, 0.98, 0.92)
    sun = bpy.data.objects.new("Key_Sun", sun_data)
    sun.location = (12.0, -14.0, 18.0)
    sun.rotation_euler = (math.radians(44), math.radians(12), math.radians(28))
    stage_col.objects.link(sun)

    fill_data = bpy.data.lights.new("Fill_Sky", type="SUN")
    fill_data.energy = 1.1
    fill_data.color = (0.78, 0.90, 1.0)
    fill = bpy.data.objects.new("Fill_Sky", fill_data)
    fill.location = (-12.0, 10.0, 12.0)
    fill.rotation_euler = (math.radians(60), math.radians(-18), math.radians(-140))
    stage_col.objects.link(fill)

    world = bpy.context.scene.world or bpy.data.worlds.new("World")
    bpy.context.scene.world = world
    if world.node_tree:
        bg = next((n for n in world.node_tree.nodes if n.type == "BACKGROUND"), None)
        if bg is not None:
            bg.inputs["Color"].default_value = (0.88, 0.94, 0.99, 1.0)
            bg.inputs["Strength"].default_value = 0.85

    cam_data = bpy.data.cameras.new("Camera_Map_Hero34")
    cam_data.lens = 42.0
    cam = bpy.data.objects.new("Camera_Map_Hero34", cam_data)
    cam.location = (0.0, -21.0, 16.5)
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


def render_map_4views(out_dir: str, map_height_m: float = 4.8) -> None:
    os.makedirs(out_dir, exist_ok=True)
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = 960
    scene.render.resolution_y = 600
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"

    # Use Standard view transform for crisp vibrant Clash-style diorama colors in preview renders
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.exposure = -0.15

    cam_data = bpy.data.cameras.new("Camera_Map_Preview_Tmp")
    cam_data.clip_start = 0.1
    cam_data.clip_end = 200.0
    cam_obj = bpy.data.objects.new("Camera_Map_Preview_Tmp", cam_data)
    bpy.context.scene.collection.objects.link(cam_obj)
    prev_cam = scene.camera
    scene.camera = cam_obj

    cz = map_height_m * 0.45
    shots = [
        ("01_front.png",  "ORTHO", 20.5, (0.0,  -30.0, cz),   Vector((0.0, 0.0, cz))),
        ("02_top.png",    "ORTHO", 20.5, (0.0,    0.0, 32.0), Vector((0.0, 0.0, 0.0))),
        ("03_side.png",   "ORTHO", 14.5, (30.0,   0.0, cz),   Vector((0.0, 0.0, cz))),
        ("04_hero34.png", "PERSP", 38.0, (-3.5, -20.5, 14.5), Vector((0.0, 0.2, 1.3))),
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


def write_map_manifest(
    manifest_path: str,
    asset_id: str,
    display_name: str,
    dims: tuple[float, float, float],
    voxel_count: int,
    triangle_count: int,
    mat_prefix: str,
    triangle_budget_max: int = 18000,
) -> None:
    os.makedirs(os.path.dirname(os.path.abspath(manifest_path)), exist_ok=True)
    manifest = {
        "$contract": "image-to-3d-voxel-output-contract",
        "$version": "1.0.0",
        "meta": {
            "assetId": asset_id,
            "displayName": display_name,
            "assetClass": "static_prop_or_terrain",
            "gameRole": "terrain",
            "authoringTool": f"Blender {bpy.app.version_string.split()[0]}",
            "sourceBlendPath": f"assets/blender/maps/{asset_id}.blend",
            "exportedGlbPath": f"public/assets/models/{asset_id}.glb",
            "lastUpdated": "2026-12-05",
        },
        "referenceInput": {
            "symmetryMode": "symmetric",
            "rotationVisibility": "partial_or_fixed",
            "projectionType": "orthographic",
            "requiredViewTier": "min_3_orthographic",
            "sourceSheetPath": f"assets/references/{asset_id}/{asset_id}_3view.jpg",
            "viewsProvided": {
                "front": f"assets/references/{asset_id}/ref_front.png",
                "back": None,
                "left": None,
                "right": None,
                "side": f"assets/references/{asset_id}/ref_side.png",
                "top": f"assets/references/{asset_id}/ref_top.png",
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
            "voxelCount": voxel_count,
            "triangleCount": triangle_count,
            "triangleBudgetMax": triangle_budget_max,
            "transformsAppliedBeforeRigging": True,
            "negativeScaleFreeAndNormalsOutward": True,
            "uniformRootScale": True,
        },
        "texture": {
            "paletteMode": "pixel_palette_atlas",
            "texturePath": f"assets/textures/pal_{asset_id}.png",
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
                    "name": f"Mat_{mat_prefix}_Terrain",
                    "surfaceType": "matte",
                    "roughness": 0.78,
                    "metallic": 0.0,
                    "emissiveHex": None,
                },
                {
                    "name": f"Mat_{mat_prefix}_Water",
                    "surfaceType": "gem",
                    "roughness": 0.22,
                    "metallic": 0.05,
                    "emissiveHex": None,
                },
                {
                    "name": f"Mat_{mat_prefix}_Metal",
                    "surfaceType": "metal",
                    "roughness": 0.28,
                    "metallic": 0.85,
                    "emissiveHex": None,
                },
                {
                    "name": f"Mat_{mat_prefix}_Emissive",
                    "surfaceType": "emissive",
                    "roughness": 0.25,
                    "metallic": 0.0,
                    "emissiveHex": "#4ADE80",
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


def run_map_build(
    asset_id: str,
    display_name: str,
    mat_prefix: str,
    sculpt_fn: Callable[[], VoxelCanvas],
    blend_path: str,
    glb_path: str,
    palette_path: str,
    ref_dir: str,
    render_dir: str,
    manifest_path: str,
) -> None:
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always", DeprecationWarning)

        reset_scene()
        bpy.context.scene.unit_settings.system = "METRIC"
        bpy.context.scene.unit_settings.scale_length = 1.0

        write_palette_png(palette_path, BIOME1_PALETTE, PALETTE_WIDTH)

        map_col = bpy.data.collections.new(f"MAP_{mat_prefix}")
        bpy.context.scene.collection.children.link(map_col)

        vc = sculpt_fn()
        mats = create_pbr_palette_materials(
            palette_path,
            specs=[
                (f"Mat_{mat_prefix}_Terrain",  0.78, 0.00, 0.22, 0.00),
                (f"Mat_{mat_prefix}_Water",    0.22, 0.05, 0.55, 0.00),
                (f"Mat_{mat_prefix}_Metal",    0.28, 0.85, 0.55, 0.00),
                (f"Mat_{mat_prefix}_Emissive", 0.25, 0.00, 0.25, 0.95),
            ],
            image_name=f"Pal_{mat_prefix}.png",
        )
        mesh_obj = build_static_map_mesh(
            vc,
            mats,
            map_col,
            mesh_name=f"Mesh_{mat_prefix}",
            obj_name=f"Terrain_{mat_prefix}",
        )

        zs = [v.co.z for v in mesh_obj.data.vertices]
        xs = [v.co.x for v in mesh_obj.data.vertices]
        ys = [v.co.y for v in mesh_obj.data.vertices]
        dims = (
            round(max(xs) - min(xs), 3),
            round(max(ys) - min(ys), 3),
            round(max(zs) - min(zs), 3),
        )

        build_diorama_stage_and_refs(ref_dir, map_height_m=dims[2])

        bpy.ops.file.pack_all()
        configure_viewport()

        export_static_glb(mesh_obj, glb_path)
        os.makedirs(os.path.dirname(os.path.abspath(blend_path)), exist_ok=True)
        bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(blend_path))

        if render_dir:
            render_map_4views(render_dir, map_height_m=dims[2])

        mesh = mesh_obj.data
        tri_count = sum(len(p.vertices) - 2 for p in mesh.polygons)
        total_voxels = sum(len(v) for v in vc.parts.values())
        glb_size = os.path.getsize(glb_path)

        write_map_manifest(
            manifest_path=manifest_path,
            asset_id=asset_id,
            display_name=display_name,
            dims=dims,
            voxel_count=total_voxels,
            triangle_count=tri_count,
            mat_prefix=mat_prefix,
            triangle_budget_max=18000,
        )

        print(
            f"{asset_id.upper()}_BUILT voxels={total_voxels} triangles={tri_count} "
            f"dims_m={dims} z_min={min(zs):.4f} glb_bytes={glb_size} warnings={len(caught)}"
        )
        for w in caught:
            print("  WARN:", w.filename, w.lineno, w.message)
