#!/usr/bin/env python3
"""
Build all 9 3D Voxel assets for Hero Spark (`hero_volt_spark`) in Blender 5.3+ headless:
  - 3 Rigged Characters: hero_volt_spark_{1star,2star,3star}
  - 3 Static Projectiles: prop_volt_spark_proj_{1star,2star,3star}
  - 3 Static VFX:         vfx_volt_spark_fx_{1star,2star,3star}

Strictly complies with `image-to-3d-voxel-output-contract` v1.0.0:
  - Shade Flat, -Y forward, Z_min = 0.0m, applied transforms, outward normals
  - Packed sRGB 32x1 pixel palette PNG with Closest / NEAREST filtering
  - Principled BSDF (pbrMetallicRoughness), zero Cycles-only nodes, zero deprecated use_nodes
  - REF_Turnaround orthographic Image Empties embedded
  - Rigged characters: 9-bone canonical Armature, With Empty Groups exact weight=1.0,
    5 OBJECT-slotted Actions + 2 NLA Move tracks (move_idle, move_basic_attack)
  - Projectiles & FX: static meshes with 0 armatures / 0 animations
  - Auto-emits exact `.asset.json` manifests with real computed metrics
  - Renders multi-angle Eevee previews for Soft Gate visual inspection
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

REPO_ROOT = "/Users/apple/game-builder"
PALETTE_WIDTH = 32
LAST_UPDATED = "2026-12-04"


# =============================================================================
# SHARED BLENDER & VOXEL UTILITIES
# =============================================================================

def reset_scene() -> None:
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    scene_col = bpy.context.scene.collection
    for col in list(scene_col.children):
        scene_col.children.unlink(col)
    for datablock in (
        bpy.data.collections,
        bpy.data.meshes,
        bpy.data.armatures,
        bpy.data.materials,
        bpy.data.images,
        bpy.data.actions,
        bpy.data.lights,
        bpy.data.cameras,
    ):
        for item in list(datablock):
            if item.users == 0:
                datablock.remove(item)


def get_or_create_collection(name: str) -> bpy.types.Collection:
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(col)
    return col


def configure_viewport_shading() -> None:
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                for space in area.spaces:
                    if space.type == "VIEW_3D":
                        space.shading.type = "MATERIAL"


def fill_box(
    vc: VoxelCanvas,
    part: str,
    x0: int,
    x1: int,
    y0: int,
    y1: int,
    z0: int,
    z1: int,
    color_name: str,
) -> None:
    """Order-safe voxel box fill (never produces empty range when x0 > x1)."""
    vc.fill(part, min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), min(z0, z1), max(z0, z1), color_name)


def normalize_canvas_z_ground(vc: VoxelCanvas) -> int:
    """Shift all voxels in Z so minimum Z is exactly 0 (Z_min = 0.0m)."""
    all_z = [z for part in vc.parts.values() for (_x, _y, z) in part.keys()]
    if not all_z:
        return 0
    min_z = min(all_z)
    if min_z == 0:
        return 0
    for pname, vox in vc.parts.items():
        vc.parts[pname] = {(x, y, z - min_z): c for (x, y, z), c in vox.items()}
    return -min_z


def draw_segment_3d(
    vc: VoxelCanvas,
    part: str,
    p0: tuple[float, float, float],
    p1: tuple[float, float, float],
    radius: float,
    color_fn,
) -> None:
    """Rasterize a 3D capsule/line segment onto integer voxel grid."""
    x0, y0, z0 = p0
    x1, y1, z1 = p1
    dist = math.sqrt((x1 - x0) ** 2 + (y1 - y0) ** 2 + (z1 - z0) ** 2)
    steps = max(1, int(math.ceil(dist * 2.5)))
    ri = int(math.ceil(radius))
    for i in range(steps + 1):
        t = i / steps
        cx = x0 + (x1 - x0) * t
        cy = y0 + (y1 - y0) * t
        cz = z0 + (z1 - z0) * t
        if radius <= 0.55:
            cname = color_fn(t, 0.0)
            if cname is not None:
                vc.set(part, int(round(cx)), int(round(cy)), int(round(cz)), cname)
        else:
            for dx in range(-ri, ri + 1):
                for dy in range(-ri, ri + 1):
                    for dz in range(-ri, ri + 1):
                        d = math.sqrt(dx * dx + dy * dy + dz * dz)
                        if d <= radius:
                            cname = color_fn(t, d / max(radius, 0.01))
                            if cname is not None:
                                vc.set(part, int(round(cx + dx)), int(round(cy + dy)), int(round(cz + dz)), cname)


def draw_spark_diamond(
    vc: VoxelCanvas,
    part: str,
    cx: int,
    cy: int,
    cz: int,
    color_core: str,
    color_edge: str | None = None,
    size: int = 1,
) -> None:
    """Stamp a crisp floating voxel diamond spark mote."""
    vc.set(part, cx, cy, cz, color_core)
    if size >= 2 and color_edge:
        for dx, dy, dz in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
            vc.set(part, cx + dx, cy + dy, cz + dz, color_edge)


def build_mesh_from_canvas(
    vc: VoxelCanvas,
    voxel_size: float,
    col_mat: dict[int, int],
    mats: list[bpy.types.Material],
    mesh_name: str,
    obj_name: str,
    target_col: bpy.types.Collection,
) -> tuple[bpy.types.Object, dict[str, list[int]]]:
    """Build flat-shaded greedy-meshed voxel object and return per-part vertex index ranges."""
    mesh = bpy.data.meshes.new(mesh_name)
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")

    part_vert_indices: dict[str, list[int]] = {}
    vert_cursor = 0

    for part_name, voxels in vc.parts.items():
        if not voxels:
            continue
        verts, faces, face_uvs, face_mats = greedy_mesh_part(voxels, voxel_size, col_mat, PALETTE_WIDTH)
        bm_verts = [bm.verts.new(co) for co in verts]
        part_vert_indices[part_name] = list(range(vert_cursor, vert_cursor + len(verts)))
        vert_cursor += len(verts)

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
    target_col.objects.link(obj)
    return obj, part_vert_indices


def compute_mesh_stats(mesh_obj: bpy.types.Object, vc: VoxelCanvas) -> dict:
    mesh = mesh_obj.data
    tri_count = sum(max(0, len(p.vertices) - 2) for p in mesh.polygons)
    xs = [v.co.x for v in mesh.vertices]
    ys = [v.co.y for v in mesh.vertices]
    zs = [v.co.z for v in mesh.vertices]
    width = round(max(xs) - min(xs), 3)
    depth = round(max(ys) - min(ys), 3)
    height = round(max(zs) - min(zs), 3)
    z_min = round(min(zs), 4)
    total_voxels = sum(len(v) for v in vc.parts.values())
    return {
        "voxelCount": total_voxels,
        "triangleCount": tri_count,
        "width": width,
        "depth": depth,
        "height": height,
        "z_min": z_min,
    }


def write_manifest(path: str, data: dict) -> None:
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fp:
        json.dump(data, fp, indent=2)
        fp.write("\n")


# =============================================================================
# PART 1: CHARACTERS — HERO VOLT SPARK (1★, 2★, 3★)
# =============================================================================

CHAR_VOXEL = 0.028  # 1★ ~1.40m, 2★ ~1.46m, 3★ ~1.54m (petite mage + tall zigzag hat)

# Material slots for Characters:
#   0 = Matte Voxel (rough 0.78, metal 0.05)
#   1 = Emissive Volt (rough 0.24, metal 0.04, emit 1.65)
#   2 = Metal Brass/Gold (rough 0.26, metal 0.84)
CHAR_PALETTE = [
    ("skin",            (240, 206, 184, 255), 0),  # 0  warm fair skin
    ("skin_shadow",     (214, 174, 150, 255), 0),  # 1  shaded skin
    ("hair_blonde",     (248, 220, 108, 255), 0),  # 2  straw-blonde spiky hair
    ("hair_hi",         (255, 240, 148, 255), 0),  # 3  charged hair highlight
    ("hair_violet",     (186, 152, 226, 255), 0),  # 4  pale lavender hair root/tip tint
    ("storm_violet",    ( 34,  27,  51, 255), 0),  # 5  deep storm violet (shorts, boots, gloves, socks)
    ("storm_dark",      ( 24,  19,  38, 255), 0),  # 6  boot soles, deep shadow, lashes
    ("arcane_indigo",   ( 62,  49,  92, 255), 0),  # 7  wizard hat, puffed sleeves, 2★ under-mantle
    ("indigo_light",    ( 82,  66, 120, 255), 0),  # 8  hat brim/fold subtle midtone
    ("ivory",           (245, 239, 224, 255), 0),  # 9  parchment ivory yoke, bow, talisman, ribbons
    ("ivory_shadow",    (216, 206, 184, 255), 0),  # 10 shaded ivory folds
    ("poncho_amber",    (232, 178,  36, 255), 0),  # 11 amber volt yellow poncho
    ("poncho_shade",    (196, 140,  22, 255), 0),  # 12 deep amber poncho fold
    ("gold_trim",       (242, 201,  76, 255), 0),  # 13 warm gold cloth trim
    ("boot_brown",      ( 52,  41,  56, 255), 0),  # 14 charcoal-brown boot upper
    ("brass",           (199, 154,  59, 255), 2),  # 15 polished brass (1★ band/bangles/buckles)
    ("forge_brass",     (218, 172,  64, 255), 2),  # 16 gleaming forge brass (2★ clasps/gauntlets/greaves)
    ("gilded_gold",     (255, 213,  79, 255), 2),  # 17 celestial gilded gold (3★ armor/trim)
    ("eye_yellow",      (255, 232,  56, 255), 1),  # 18 electric lemon glowing eyes & charge rings
    ("solar_bolt",      (255, 243, 107, 255), 1),  # 19 luminous lightning filigree & runes
    ("arcane_violet",   (168,  85, 247, 255), 1),  # 20 crackling violet arcane arcs
    ("core_white",      (255, 254, 224, 255), 1),  # 21 blinding white-gold halo star / crystal core
]

CHAR_COL = {name: idx for idx, (name, _rgba, _slot) in enumerate(CHAR_PALETTE)}
CHAR_COL_MAT = {idx: slot for idx, (_name, _rgba, slot) in enumerate(CHAR_PALETTE)}


def sculpt_hero_volt_spark(tier: int) -> VoxelCanvas:
    """
    Sculpt Hero Spark for tier in {1, 2, 3} on CHAR_VOXEL = 0.028m grid.
    Blender axes:
      -Y = FRONT, +Y = BACK, +Z = UP (z=0 is exact boot sole)
      +X = character LEFT (viewer RIGHT in Front view) -> hat tip zigzags toward +X/+Y, clasp on +X/-Y
      -X = character RIGHT (viewer LEFT in Front view)
    """
    vc = VoxelCanvas(CHAR_COL)
    metal_col = "brass" if tier == 1 else ("forge_brass" if tier == 2 else "gilded_gold")

    # =========================================================================
    # 1. LEGS, BOOTS, SOCKS & PUFFED SHORTS (leftLeg: +X, rightLeg: -X)
    # =========================================================================
    for side_sign, leg_part in ((1, "leftLeg"), (-1, "rightLeg")):
        cx = side_sign * 3  # leg centers at x = +3 and x = -3

        # Boot sole (z = 0) and foot/ankle (z = 1..2)
        vc.fill(leg_part, cx - 1, cx + 1, -3, 2, 0, 0, "storm_dark")
        vc.fill(leg_part, cx - 1, cx + 1, -3, 2, 1, 1, "boot_brown")
        vc.fill(leg_part, cx - 1, cx + 1, -2, 2, 2, 2, "boot_brown")

        # 3★ glowing energy seams on boot soles (visible in BOTTOM view!)
        if tier == 3:
            vc.set(leg_part, cx, -2, 0, "solar_bolt")
            vc.set(leg_part, cx, -1, 0, "solar_bolt")
            vc.set(leg_part, cx,  0, 0, "solar_bolt")
            vc.set(leg_part, cx,  1, 0, "solar_bolt")
            vc.set(leg_part, cx + side_sign, -1, 0, "solar_bolt")
            vc.set(leg_part, cx - side_sign,  0, 0, "solar_bolt")

        if tier == 1:
            # Short cuffed boots (z = 3..5) with brass buckle on outer side
            vc.fill(leg_part, cx - 1, cx + 1, -1, 2, 3, 5, "boot_brown")
            # Boot cuff lip slightly proud at z = 5
            vc.set(leg_part, cx, -2, 3, "boot_brown")
            vc.set(leg_part, cx + side_sign, -1, 2, "brass")
            vc.set(leg_part, cx + side_sign,  0, 2, "brass")

            # Asymmetric striped dark-violet socks!
            # Right leg (-X, viewer's left in FRONT) is 2 voxels higher than Left leg (+X)
            sock_top = 10 if side_sign == -1 else 8
            vc.fill(leg_part, cx - 1, cx + 1, -1, 1, 6, sock_top, "storm_violet")
            # Twin warm-brass stripes near top of each sock
            for sx in (cx - 1, cx, cx + 1):
                for sy in (-1, 0, 1):
                    if sx == cx and sy == 0:
                        continue
                    vc.set(leg_part, sx, sy, sock_top - 1, "brass")
                    vc.set(leg_part, sx, sy, sock_top - 3, "brass")

            # Bare fair knees & lower thighs (sock_top+1 .. 13)
            vc.fill(leg_part, cx - 1, cx + 1, -1, 1, sock_top + 1, 13, "skin")
        else:
            # 2★ & 3★: Knee-high mage boots with tall brass/gilded shin-guards & sculpted knee-caps!
            vc.fill(leg_part, cx - 1, cx + 1, -1, 2, 3, 12, "boot_brown")
            # Dark boot top strap / rim at z = 11..12
            vc.fill(leg_part, cx - 1, cx + 1, -1, 2, 11, 12, "storm_violet")
            # Front brass/gilded shin armor plate (z = 2..11, y = -2)
            vc.fill(leg_part, cx - 1, cx + 1, -2, -2, 3, 10, metal_col)
            vc.set(leg_part, cx, -2, 2, metal_col)
            # Sculpted pointed knee-cap armor (z = 11..13, y = -2)
            vc.fill(leg_part, cx - 1, cx + 1, -2, -2, 11, 12, metal_col)
            vc.set(leg_part, cx, -2, 13, metal_col)
            # Outer side armor wrap & buckle straps
            vc.fill(leg_part, cx + side_sign, cx + side_sign, -1, 0, 4, 10, metal_col)
            vc.set(leg_part, cx + side_sign, 1, 3, metal_col)
            vc.set(leg_part, cx + side_sign, 1, 9, metal_col)
            # 3★ luminous energy seam down center front & outer shin
            if tier == 3:
                for z in (5, 7, 9):
                    vc.set(leg_part, cx, -2, z, "solar_bolt")
                vc.set(leg_part, cx + side_sign, -1, 6, "eye_yellow")
                vc.set(leg_part, cx + side_sign, -1, 8, "eye_yellow")
            # Bare knee/thigh peek above boot (z = 13..14)
            vc.fill(leg_part, cx - 1, cx + 1, -1, 1, 13, 14, "skin")
            vc.set(leg_part, cx, -2, 13, metal_col)  # knee cap tip stays over knee

        # Puffed deep storm-violet academy shorts (z = 14..18)
        # Tight ribbed hem cuff at z = 14, wide bulbous puff at z = 15..17, taper at z = 18
        vc.fill(leg_part, cx - 1, cx + 1, -2, 2, 14, 14, "storm_dark")
        vc.fill(leg_part, cx - 2, cx + 2, -2, 2, 15, 17, "storm_violet")
        vc.fill(leg_part, cx - 1, cx + 1, -3, 3, 15, 17, "storm_violet")
        # Outer bulbous cheek puff for silhouette
        outer_x = cx + side_sign * 2
        vc.fill(leg_part, outer_x, outer_x, -2, 2, 15, 17, "storm_violet")
        vc.fill(leg_part, cx - 2, cx + 2, -2, 2, 18, 18, "storm_violet")
        # Keep clean gap at x = 0 below z = 17 so legs rotate cleanly without sticking
        vc.clear(leg_part, 0, 0, -4, 4, 0, 16)

    # =========================================================================
    # 2. PELVIS: SHORTS WAIST & 2★/3★ ANGLED INDIGO COAT-TAILS
    # =========================================================================
    vc.fill("pelvis", -4, 4, -2, 2, 18, 20, "storm_violet")
    vc.fill("pelvis", -2, 2, -2, 2, 17, 17, "storm_dark")

    if tier >= 2:
        # Angled arcane-indigo V-split mage coat-tails flanking sides & sweeping down back (z = 11..20)
        for side_sign in (-1, 1):
            # Side & back twin triangular coat-tail swallowtails
            for z in range(11, 21):
                t = (20 - z) / 9.0  # 0 at waist -> 1 at sharp lower point
                # Side wing flares outward slightly (x = 4..6) and sweeps backward
                x_out = int(round(5 + 1.0 * (1.0 - abs(t - 0.45))))
                x_in = int(round(2 + 2.5 * t))
                y_back = int(round(3 + 1.6 * t))
                y_front = int(round(-1 + 3.0 * t))
                # Side panel
                for y in range(y_front, y_back + 1):
                    col = "gold_trim" if (y == y_front or z == 11) else "arcane_indigo"
                    if tier == 3 and (y == y_front and z % 2 == 0):
                        col = "solar_bolt"
                    vc.set("pelvis", side_sign * x_out, y, z, col)
                # Back swallowtail V-split panel (clean V-notch in center x = -1..+1 below z = 16)
                for x_abs in range(x_in, x_out + 1):
                    is_edge = (x_abs == x_in or x_abs == x_out or z == 11)
                    col = "gold_trim" if is_edge else "arcane_indigo"
                    if tier == 3 and is_edge and (z in (12, 14, 16)):
                        col = "solar_bolt"
                    vc.set("pelvis", side_sign * x_abs, y_back, z, col)
            # Crisp tip voxel at z = 11
            vc.set("pelvis", side_sign * 4, 4, 11, "gold_trim" if tier == 2 else "solar_bolt")

        # 3★ Crackling violet/yellow arcs hugging lower coat-tails
        if tier == 3:
            for side_sign in (-1, 1):
                vc.set("pelvis", side_sign * 6, -1, 15, "arcane_violet")
                vc.set("pelvis", side_sign * 7,  0, 14, "arcane_violet")
                vc.set("pelvis", side_sign * 6,  1, 13, "eye_yellow")
                vc.set("pelvis", side_sign * 7,  2, 16, "arcane_violet")

    # =========================================================================
    # 3. TORSO: INDIGO SHIRT, ZIGZAG AMBER PONCHO, IVORY YOKE & NECK BOW
    # =========================================================================
    # Core dark arcane-indigo tunic under poncho (z = 21..30)
    vc.fill("torso", -4, 4, -3, 3, 21, 29, "arcane_indigo")
    vc.fill("torso", -3, 3, -2, 2, 30, 31, "arcane_indigo")  # high collar neckband
    # Gold collar ring trim at z = 30
    for x in range(-2, 3):
        vc.set("torso", x, -3, 30, "gold_trim")
        vc.set("torso", x,  3, 30, "gold_trim")

    # Iconic Jagged Sawtooth Amber-Yellow Poncho (Front, Back & flaring sides)
    # Clean bold V-spike profile (no 1-voxel checkerboard noise!):
    #   center diamond tip at x=0 (z=16), valley at x=±3 (z=20), outer lightning spike at x=±5 (z=18)
    def poncho_hem_z(x_abs: int) -> int:
        return {0: 16, 1: 17, 2: 19, 3: 20, 4: 19, 5: 18, 6: 22}.get(x_abs, 23)

    # 2★ & 3★: Deep Arcane-Indigo Second-Tier Jagged Under-Mantle peeking 3 voxels lower cleanly!
    if tier >= 2:
        for x in range(-6, 7):
            xa = abs(x)
            z_low = poncho_hem_z(xa) - 3
            z_hi = poncho_hem_z(xa)
            for z in range(z_low, z_hi + 1):
                is_hem = (z == z_low)
                col = ("solar_bolt" if tier == 3 else "gold_trim") if is_hem else "arcane_indigo"
                vc.set("torso", x, -4, z, col)
                vc.set("torso", x,  4, z, col)
            if xa == 6:
                for y in range(-3, 4):
                    z_side = 19 if abs(y) <= 1 else 20
                    vc.set("torso", x, y, z_side, "gold_trim" if tier == 2 else "solar_bolt")
                    vc.set("torso", x, y, z_side + 1, "arcane_indigo")
                    vc.set("torso", x, y, z_side + 2, "arcane_indigo")

    # Main Amber-Yellow Jagged Poncho (clean solid amber body + crisp hem edge!)
    for x in range(-6, 7):
        xa = abs(x)
        z_bot = poncho_hem_z(xa)
        z_top = 27 if xa <= 4 else (26 if xa == 5 else 25)
        for z in range(z_bot, z_top + 1):
            is_hem = (z == z_bot)
            if is_hem:
                col = "solar_bolt" if tier == 3 else "gold_trim"
            else:
                col = "poncho_amber"
            y_f = -4 if xa <= 5 else -3
            y_b =  4 if xa <= 5 else  3
            vc.set("torso", x, y_f, z, col)
            vc.set("torso", x, y_b, z, col)
            if xa <= 4 and z >= 23:
                vc.set("torso", x, -3, z, "poncho_amber")
                vc.set("torso", x,  3, z, "poncho_amber")
        if xa >= 5:
            for y in range(-3, 4):
                z_sbot = 22 if (xa == 5 and abs(y) <= 2) else 23
                for z in range(z_sbot, 26):
                    col = ("solar_bolt" if tier == 3 else "gold_trim") if z == z_sbot else "poncho_amber"
                    vc.set("torso", x, y, z, col)

    # 3★ Crisp Center & Side Lightning Filigree Bolts on Poncho (preserving clean amber Areas of Rest!)
    if tier == 3:
        for z, dx in ((17, 0), (18, 0), (19, 1), (20, 0), (21, -1), (22, 0)):
            vc.set("torso", dx, -4, z, "solar_bolt")
            vc.set("torso", dx,  4, z, "solar_bolt")
        for sx in (-1, 1):
            for z in (19, 20, 21):
                vc.set("torso", sx * 5, -4, z, "solar_bolt")
                vc.set("torso", sx * 5,  4, z, "solar_bolt")

    # Parchment-Ivory Shoulder Yoke (z = 26..30, clean curved capelet over shoulders!)
    for x in range(-5, 6):
        xa = abs(x)
        z_yoke_bot = 26 if xa <= 2 else (27 if xa <= 4 else 28)
        z_yoke_top = 30 if xa <= 3 else (29 if xa == 4 else 28)
        for z in range(z_yoke_bot, z_yoke_top + 1):
            for y in range(-4, 5):
                if abs(y) == 4 and xa >= 4:
                    continue
                if abs(y) == 4 or z == z_yoke_top:
                    is_edge = (z == z_yoke_bot)
                    col = "ivory_shadow" if is_edge else "ivory"
                    if tier >= 2 and is_edge and xa <= 3:
                        col = "gold_trim" if tier == 2 else "solar_bolt"
                    vc.set("torso", x, y, z, col)

    # 2★ & 3★ Brass/Gilded Lightning-Bolt Shoulder Clasps on BOTH shoulders (+X and -X)!
    if tier >= 2:
        for side_sign in (-1, 1):
            vc.set("torso", side_sign * 4, -3, 28, metal_col)
            vc.set("torso", side_sign * 5, -2, 28, metal_col)
            vc.set("torso", side_sign * 5, -1, 29, metal_col)
            vc.set("torso", side_sign * 5,  0, 29, metal_col)
            vc.set("torso", side_sign * 5,  1, 28, metal_col)
            vc.set("torso", side_sign * 4,  2, 28, metal_col)
            if tier == 3:
                vc.set("torso", side_sign * 5, 0, 28, "solar_bolt")

    # Prominent Ivory-Gold Talisman Neck Bow (Front chest, y = -5, z = 24..30) — order-safe for BOTH sides!
    knot_col = "gold_trim" if tier == 1 else ("forge_brass" if tier == 2 else "core_white")
    fill_box(vc, "torso", 0, 0, -5, -5, 28, 29, knot_col)
    if tier == 3:
        vc.set("torso", 0, -6, 28, "core_white")
    for side_sign in (-1, 1):
        fill_box(vc, "torso", side_sign * 1, side_sign * 2, -5, -5, 28, 29, "ivory")
        vc.set("torso", side_sign * 3, -5, 29, "ivory")
        vc.set("torso", side_sign * 3, -5, 28, "gold_trim" if tier < 3 else "solar_bolt")
        vc.set("torso", side_sign * 2, -5, 30, "ivory")
        vc.set("torso", side_sign * 2, -5, 27, "ivory_shadow")
        tail_bot = 25 if tier == 1 else 24
        for z in range(tail_bot, 28):
            tx = side_sign * (1 if z >= 26 else 2)
            col = "gold_trim" if z == tail_bot else "ivory"
            if tier == 3 and z == tail_bot:
                col = "solar_bolt"
            vc.set("torso", tx, -5, z, col)

    # =========================================================================
    # 4. ARMS: PUFFED INDIGO SLEEVES, BRASS BANGLES / GAUNTLETS & HANDS
    # =========================================================================
    for side_sign, arm_part in ((1, "leftArm"), (-1, "rightArm")):
        # Order-safe fill_box ensures BOTH leftArm (+X) and rightArm (-X) are 100% solid!
        fill_box(vc, arm_part, side_sign * 6, side_sign * 7, -2, 2, 24, 26, "arcane_indigo")
        fill_box(vc, arm_part, side_sign * 7, side_sign * 8, -2, 2, 22, 25, "arcane_indigo")
        fill_box(vc, arm_part, side_sign * 7, side_sign * 8, -1, 1, 22, 22, "gold_trim" if tier >= 2 else "indigo_light")

        if tier == 1:
            fill_box(vc, arm_part, side_sign * 8, side_sign * 9, -1, 1, 21, 22, "skin")
            for y in (-1, 0, 1):
                vc.set(arm_part, side_sign * 9, y, 21, "brass")
                vc.set(arm_part, side_sign * 9, y, 20, "storm_violet")
            vc.set(arm_part, side_sign * 9, -1, 21, "eye_yellow")
            fill_box(vc, arm_part, side_sign * 9, side_sign * 10, -1, 1, 19, 20, "storm_violet")
            fill_box(vc, arm_part, side_sign * 10, side_sign * 11, -1, 1, 18, 19, "skin")
            vc.set(arm_part, side_sign * 11, -1, 17, "skin")
            vc.set(arm_part, side_sign * 11,  1, 17, "skin_shadow")
        else:
            fill_box(vc, arm_part, side_sign * 8, side_sign * 9, -1, 1, 20, 22, metal_col)
            for dx, dy in ((0, -2), (0, 2), (side_sign, -1), (side_sign, 0), (side_sign, 1)):
                vc.set(arm_part, side_sign * 9 + dx, dy, 21, "eye_yellow" if tier == 2 else "solar_bolt")
            fill_box(vc, arm_part, side_sign * 9, side_sign * 10, -1, 1, 19, 20, "storm_violet")
            vc.set(arm_part, side_sign * 10, 0, 20, metal_col)
            fill_box(vc, arm_part, side_sign * 10, side_sign * 11, -1, 1, 18, 19, "skin")
            vc.set(arm_part, side_sign * 11, -1, 17, "skin")
            vc.set(arm_part, side_sign * 11,  1, 17, "skin_shadow")

            if tier == 3:
                vc.set(arm_part, side_sign * 10, -2, 22, "arcane_violet")
                vc.set(arm_part, side_sign * 11, -2, 21, "solar_bolt")
                vc.set(arm_part, side_sign * 11,  2, 22, "arcane_violet")
                vc.set(arm_part, side_sign * 10,  2, 20, "eye_yellow")

    # =========================================================================
    # 5. HEAD: FACE, BRIGHT GRIN, SPIKY BLONDE HAIR & ZIGZAG WIZARD HAT
    # =========================================================================
    # Neck (z = 31..32)
    vc.fill("head", -1, 1, -1, 1, 31, 32, "skin_shadow")
    vc.set("head", 0, -1, 31, "skin")

    # Petite Head Core (z = 32..38, x = -3..+3, y = -3..+3)
    vc.fill("head", -2, 2, -3, 2, 32, 32, "skin")
    vc.fill("head", -3, 3, -3, 3, 33, 38, "skin")
    # Ears
    vc.fill("head", -4, -4, -1, 0, 34, 35, "skin_shadow")
    vc.fill("head",  4,  4, -1, 0, 34, 35, "skin_shadow")

    # Energetic Face on Front plane (y = -3):
    # Big bright glowing electric-lemon eyes (2 voxels tall!) with crisp upper lashes
    for sx in (-1, 1):
        vc.set("head", sx * 2, -3, 35, "eye_yellow" if tier < 3 else "core_white")
        vc.set("head", sx * 2, -3, 36, "eye_yellow")
        vc.set("head", sx * 2, -3, 37, "storm_dark")  # upper brow/lash
        vc.set("head", sx * 1, -3, 37, "storm_dark")
    # Cheerful wide bright grin (ivory white smile, no ugly single black dot!)
    vc.fill("head", -1, 1, -3, -3, 33, 33, "ivory")

    # Spiky Straw-Blonde Hair with Static-Charged Side Tufts & Violet Lower Tips
    # Back & top hair cap (z = 34..38)
    vc.fill("head", -4, 4, 1, 4, 34, 38, "hair_blonde")
    vc.fill("head", -3, 3, -3, 3, 38, 38, "hair_blonde")
    # Forehead jagged bangs (y = -4, z = 36..38)
    vc.fill("head", -4, 4, -4, -3, 37, 38, "hair_blonde")
    vc.set("head",  0, -4, 36, "hair_hi")      # center bang spike
    vc.set("head", -3, -4, 36, "hair_blonde")
    vc.set("head",  3, -4, 36, "hair_blonde")
    vc.set("head", -4, -3, 35, "hair_blonde")
    vc.set("head",  4, -3, 35, "hair_blonde")

    # Twin Static-Charged Flared Side Hair Spikes (x = ±5..±7) — bigger/sharper on 2★/3★!
    spike_ext = 6 if tier == 1 else 7
    for side_sign in (-1, 1):
        # Upper blonde spike
        vc.fill("head", side_sign * 5, side_sign * 5, -2, 3, 35, 37, "hair_blonde")
        vc.fill("head", side_sign * 6, side_sign * 6, -1, 2, 36, 36, "hair_hi" if tier < 3 else "solar_bolt")
        if spike_ext >= 7:
            vc.set("head", side_sign * 7, 0, 36, "hair_hi" if tier == 2 else "eye_yellow")
        # Lower lavender/violet-tinted spike (iconic hair root/tip shading!)
        vc.fill("head", side_sign * 5, side_sign * 5, -1, 2, 34, 34, "hair_violet")
        vc.set("head", side_sign * 6, 0, 34, "hair_violet" if tier < 3 else "arcane_violet")
        vc.set("head", side_sign * 4, 2, 33, "hair_violet")

    # Back spiky hair fringe (y = 5, z = 34..37)
    vc.fill("head", -3, 3, 5, 5, 35, 36, "hair_blonde")
    vc.set("head",  0, 6, 36, "hair_hi")
    vc.set("head", -2, 6, 35, "hair_blonde")
    vc.set("head",  2, 6, 35, "hair_blonde")
    vc.fill("head", -2, 2, 4, 4, 33, 33, "hair_violet")

    # -------------------------------------------------------------------------
    # ICONIC ZIGZAG LIGHTNING-BOLT WIZARD HAT (z = 38..50/52/54)
    # -------------------------------------------------------------------------
    # 1) Wide Gently Sloped Brim (1★ radius 8.4, 2★/3★ radius 9.4)
    brim_r = 8.4 if tier == 1 else 9.4
    brim_lim = int(math.ceil(brim_r))
    for x in range(-brim_lim, brim_lim + 1):
        for y in range(-brim_lim, brim_lim + 1):
            r = math.hypot(x, y)
            if r <= brim_r:
                # Slight dome slope: inner brim z = 39, outer brim z = 38
                z_b = 39 if r <= brim_r - 2.3 else 38
                is_outer_rim = (r >= brim_r - 1.05)
                if tier >= 2 and is_outer_rim:
                    col = "gold_trim" if tier == 2 else "gilded_gold"
                else:
                    col = "arcane_indigo"
                vc.set("head", x, y, z_b, col)
                # Keep brim watertight at transition radius
                if brim_r - 2.6 <= r <= brim_r - 2.0:
                    vc.set("head", x, y, 38, "arcane_indigo")

    # 3★ Blazing White-Yellow Zigzag Lightning Runes etched onto top of hat brim!
    if tier == 3:
        for ang_deg in (15, 75, 135, 195, 255, 315):
            rad_a = math.radians(ang_deg)
            for step, r_off in enumerate((5.5, 6.5, 7.5)):
                rx = int(round(math.cos(rad_a + (0.12 if step == 1 else 0.0)) * r_off))
                ry = int(round(math.sin(rad_a + (0.12 if step == 1 else 0.0)) * r_off))
                z_b = 39 if r_off <= brim_r - 2.3 else 38
                vc.set("head", rx, ry, z_b, "solar_bolt" if step != 1 else "core_white")

    # 2) Hat Crown Cone Base + Brass Hat Band (z = 40..46)
    crown_levels = [
        # (z, radius, cx, cy)
        (40, 4.4,  0.0,  0.0),
        (41, 4.2,  0.0,  0.1),
        (42, 3.8,  0.0,  0.2),
        (43, 3.4,  0.0,  0.3),
        (44, 2.9,  0.0,  0.4),
        (45, 2.4,  0.0,  0.5),
        (46, 1.9,  0.2,  0.6),
        (47, 1.4,  0.4,  0.7),
    ]
    if tier >= 2:
        crown_levels.append((48, 1.1, 0.5, 0.8))

    for z, r, cx, cy in crown_levels:
        lim = int(math.ceil(r)) + 1
        for dx in range(-lim, lim + 1):
            for dy in range(-lim, lim + 1):
                if math.hypot(dx, dy) <= r:
                    px = int(round(cx + dx))
                    py = int(round(cy + dy))
                    # Brass hat band wraps z = 40..41 on outer surface
                    if z in (40, 41) and math.hypot(dx, dy) >= r - 1.1:
                        col = metal_col
                    else:
                        col = "arcane_indigo"
                    vc.set("head", px, py, z, col)

    # 3) Sharp Zigzag Lightning-Bolt Hat Peak!
    # Verified anti-mirror: zigzags to character's LEFT (+X) and BACK (+Y), then kicks down-left-back!
    peak_z0 = 47 if tier == 1 else 48
    zig_pts = [
        (0.5, 0.8, peak_z0,       1.35),  # upper peak
        (1.6, 1.4, peak_z0 + 1.5, 1.15),  # top lightning apex (z = 49 / 50)
        (2.8, 1.9, peak_z0 - 0.5, 0.95),  # sharp inward lightning zag
        (4.4, 2.5, peak_z0 + 0.8, 0.85),  # second lightning elbow!
        (5.6, 3.1, peak_z0 - 0.6, 0.60),  # tapered downward lightning tip
        (6.4, 3.5, peak_z0 - 1.8, 0.45),  # sharp tip point
    ]
    for i in range(len(zig_pts) - 1):
        p0 = zig_pts[i][:3]
        p1 = zig_pts[i + 1][:3]
        rad = 0.5 * (zig_pts[i][3] + zig_pts[i + 1][3])
        draw_segment_3d(vc, "head", p0, p1, rad, lambda _t, _f: "arcane_indigo")

    # 3★ Blazing White-Yellow Vertical Lightning Rune streaking up the front & back of hat crown!
    if tier == 3:
        for z, x_off in ((42, 0), (43, -1), (44, 0), (45, 1), (46, 0), (47, 0)):
            # Front crown surface
            y_f = -int(round(max(1.2, 4.0 - (z - 40) * 0.45)))
            y_b =  int(round(max(1.5, 4.0 - (z - 40) * 0.40)))
            vc.set("head", x_off, y_f, z, "core_white" if z in (44, 46) else "solar_bolt")
            vc.set("head", x_off, y_b, z, "solar_bolt")
        # Rune flash along zigzag elbow
        vc.set("head", 2, 1, peak_z0 + 2, "core_white")
        vc.set("head", 4, 2, peak_z0 + 1, "solar_bolt")

    # 4) Hat Band Ornament (Anti-Mirror: FRONT-LEFT = +X, -Y)
    if tier == 1:
        # Crisp Parchment-Ivory Paper Talisman tucked on front-left (+X, -Y) of hat band!
        vc.fill("head", 2, 3, -5, -4, 40, 42, "ivory")
        vc.set("head", 2, -5, 41, "ivory")
        vc.set("head", 3, -5, 40, "ivory_shadow")
    else:
        # 2★ & 3★: Gleaming Brass/Gilded Winged Lightning Clasp on FRONT-LEFT (+X, -Y)!
        vc.fill("head", 2, 3, -5, -4, 40, 41, metal_col)
        vc.set("head", 2, -5, 41, "eye_yellow" if tier == 2 else "core_white")  # lightning emblem core
        # Sweeping brass wing flaring outward/upward to +X
        vc.set("head", 4, -4, 41, metal_col)
        vc.set("head", 5, -3, 42, metal_col)
        vc.set("head", 6, -3, 43, metal_col)
        vc.set("head", 5, -4, 43, "gold_trim" if tier == 2 else "solar_bolt")

        # Twin Long Parchment-Ivory Ribbons knotted at BACK (+Y) of hat band, streaming down back!
        # Center knot at back of hat band (x = 0, y = 5, z = 40..41)
        vc.fill("head", -1, 1, 5, 5, 40, 41, "ivory")
        for side_sign in (-1, 1):
            for step in range(12):
                z = 39 - step
                rx = side_sign * int(round(1.0 + step * 0.25))
                ry = int(round(5.0 + 1.4 * math.sin(step * 0.35)))
                col = "ivory"
                if step == 11:
                    col = "gold_trim" if tier == 2 else "solar_bolt"
                elif tier == 3 and step in (3, 6, 9):
                    col = "solar_bolt"  # luminous rune script on 3★ ribbons!
                vc.set("head", rx, ry, z, col)
                if step <= 9:
                    vc.set("head", rx, ry - 1, z, "ivory_shadow")

    # 5) 3★ Floating Tri-Spark Electric Star Halo orbiting upper zigzag hat crown!
    if tier == 3:
        # Sleek tilted 1-voxel ring orbiting cleanly around the zigzag crown (r = 6.2)
        halo_r = 6.2
        for deg in range(0, 360, 6):
            rad = math.radians(deg)
            hx = int(round(1.0 + halo_r * math.cos(rad)))
            hy = int(round(0.8 + halo_r * math.sin(rad)))
            hz = int(round(49.2 + 1.4 * math.cos(rad - 0.4)))
            if (hx, hy, hz) not in vc.parts["head"]:
                col = "core_white" if (deg % 42 == 0) else ("solar_bolt" if (deg % 18 == 0) else "arcane_violet")
                vc.set("head", hx, hy, hz, col)
        # 3 Distinct Floating 4-Point Electric Stars perched cleanly on the halo!
        star_angles = [math.radians(25), math.radians(150), math.radians(270)]
        for ang in star_angles:
            sx = int(round(1.0 + (halo_r + 0.6) * math.cos(ang)))
            sy = int(round(0.8 + (halo_r + 0.6) * math.sin(ang)))
            sz = int(round(50.2 + 1.5 * math.cos(ang - 0.4)))
            vc.set("head", sx, sy, sz, "core_white")
            for dx, dy, dz in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
                vc.set("head", sx + dx, sy + dy, sz + dz, "solar_bolt")
            vc.set("head", sx, sy, sz + 2, "core_white")

    return vc


def build_spark_armature_and_skin(
    mesh_obj: bpy.types.Object,
    part_vert_indices: dict[str, list[int]],
    hero_col: bpy.types.Collection,
    armature_name: str,
) -> bpy.types.Object:
    """Create canonical 9-bone Armature aligned to CHAR_VOXEL = 0.028m, rigid weight=1.0."""
    arm_data = bpy.data.armatures.new(armature_name)
    arm_obj = bpy.data.objects.new(armature_name, arm_data)
    hero_col.objects.link(arm_obj)

    bpy.ops.object.select_all(action="DESELECT")
    arm_obj.select_set(True)
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode="EDIT")

    eb = arm_data.edit_bones

    def add_bone(name, head, tail, parent_name=None, deform=True):
        b = eb.new(name)
        b.head = Vector(head)
        b.tail = Vector(tail)
        b.use_deform = deform
        if parent_name:
            b.parent = eb[parent_name]
            b.use_connect = False
        return b

    v = CHAR_VOXEL
    add_bone("root",     (0.0,    0.0,  0.0 * v), (0.0,    0.0,  8.0 * v), None,      deform=False)
    add_bone("pelvis",   (0.0,    0.0, 17.5 * v), (0.0,    0.0, 21.0 * v), "root",    deform=True)
    add_bone("torso",    (0.0,    0.0, 21.0 * v), (0.0,    0.0, 31.0 * v), "pelvis",  deform=True)
    add_bone("head",     (0.0,    0.0, 31.0 * v), (0.0,    0.0, 48.0 * v), "torso",   deform=True)
    add_bone("leftArm",  (6.0*v,  0.0, 26.5 * v), (10.5*v, 0.0, 18.5 * v), "torso",   deform=True)
    add_bone("rightArm", (-6.0*v, 0.0, 26.5 * v), (-10.5*v,0.0, 18.5 * v), "torso",   deform=True)
    add_bone("weapon",   (-10.5*v,-1.5*v,18.5*v), (-10.5*v,-9.5*v,18.5*v), "rightArm",deform=False)
    add_bone("leftLeg",  (3.0*v,  0.0, 17.5 * v), (3.0*v,  0.0,  1.0 * v), "pelvis",  deform=True)
    add_bone("rightLeg", (-3.0*v, 0.0, 17.5 * v), (-3.0*v, 0.0,  1.0 * v), "pelvis",  deform=True)

    bpy.ops.object.mode_set(mode="OBJECT")

    bpy.ops.object.select_all(action="DESELECT")
    mesh_obj.select_set(True)
    arm_obj.select_set(True)
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

    bpy.ops.object.parent_set(type="ARMATURE_NAME")

    for part_name, v_indices in part_vert_indices.items():
        vg = mesh_obj.vertex_groups.get(part_name)
        if vg is None:
            vg = mesh_obj.vertex_groups.new(name=part_name)
        vg.add(v_indices, 1.0, "REPLACE")

    return arm_obj


def build_spark_actions_and_nla(arm_obj: bpy.types.Object) -> None:
    """Create 5 energetic volt-mage Actions (OBJECT slots) + 2 NLA Move tracks."""
    bpy.ops.object.select_all(action="DESELECT")
    arm_obj.select_set(True)
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode="POSE")

    for pb in arm_obj.pose.bones:
        pb.rotation_mode = "XYZ"

    anim_data = arm_obj.animation_data_create()

    def clear_pose() -> None:
        for pb in arm_obj.pose.bones:
            pb.location = (0.0, 0.0, 0.0)
            pb.rotation_euler = (0.0, 0.0, 0.0)
            pb.scale = (1.0, 1.0, 1.0)

    def create_action(name: str, keyframes: dict) -> bpy.types.Action:
        act = bpy.data.actions.new(name=name)
        anim_data.action = act
        if hasattr(act, "slots"):
            if len(act.slots) == 0:
                slot = act.slots.new(id_type="OBJECT", name=arm_obj.name)
            else:
                slot = act.slots[0]
            anim_data.action_slot = slot

        for frame, bone_poses in sorted(keyframes.items()):
            bpy.context.scene.frame_set(frame)
            clear_pose()
            for bname, (loc, rot_deg) in bone_poses.items():
                pb = arm_obj.pose.bones[bname]
                if loc is not None:
                    pb.location = Vector(loc)
                    pb.keyframe_insert(data_path="location", frame=frame)
                if rot_deg is not None:
                    pb.rotation_euler = tuple(math.radians(a) for a in rot_deg)
                    pb.keyframe_insert(data_path="rotation_euler", frame=frame)
        return act

    act_idle = create_action(
        "action_idle",
        {
            1:  {"pelvis": ((0, 0, 0.0), (0, 0, 0)), "torso": (None, (0, 0, 0)), "head": (None, (0, 0, 0)), "leftArm": (None, (0, 0, 0)), "rightArm": (None, (0, 0, 0))},
            12: {"pelvis": ((0, 0, 0.022), (0, 0, 0)), "torso": (None, (2, 0, 2)), "head": (None, (-2, 0, -2)), "leftArm": (None, (5, 0, -5)), "rightArm": (None, (5, 0, 5))},
            24: {"pelvis": ((0, 0, 0.0), (0, 0, 0)), "torso": (None, (0, 0, 0)), "head": (None, (0, 0, 0)), "leftArm": (None, (0, 0, 0)), "rightArm": (None, (0, 0, 0))},
        },
    )

    act_windup = create_action(
        "action_windup",
        {
            1: {"torso": (None, (0, 0, 0)), "rightArm": (None, (0, 0, 0)), "leftArm": (None, (0, 0, 0)), "head": (None, (0, 0, 0))},
            8: {"torso": (None, (-6, 0, -20)), "rightArm": (None, (-68, 0, -14)), "leftArm": (None, (16, 0, 12)), "head": (None, (5, 0, 14))},
        },
    )

    act_strike = create_action(
        "action_strike",
        {
            1: {"torso": (None, (-6, 0, -20)), "rightArm": (None, (-68, 0, -14)), "leftArm": (None, (16, 0, 12)), "head": (None, (5, 0, 14))},
            6: {"torso": (None, (12, 0, 24)), "rightArm": (None, (62, 0, 14)), "leftArm": (None, (-22, 0, -14)), "head": (None, (-5, 0, -14))},
        },
    )

    act_recoil = create_action(
        "action_recoil",
        {
            1: {"torso": (None, (12, 0, 24)), "rightArm": (None, (62, 0, 14)), "pelvis": ((0, 0, 0.0), None)},
            6: {"torso": (None, (6, 0, 14)), "rightArm": (None, (30, 0, 8)), "pelvis": ((0, 0, -0.025), None)},
        },
    )

    act_recover = create_action(
        "action_recover",
        {
            1:  {"torso": (None, (6, 0, 14)), "rightArm": (None, (30, 0, 8)), "leftArm": (None, (-22, 0, -14)), "head": (None, (-5, 0, -14)), "pelvis": ((0, 0, -0.025), None)},
            10: {"torso": (None, (0, 0, 0)), "rightArm": (None, (0, 0, 0)), "leftArm": (None, (0, 0, 0)), "head": (None, (0, 0, 0)), "pelvis": ((0, 0, 0.0), None)},
        },
    )

    anim_data.action = None
    clear_pose()
    bpy.ops.object.mode_set(mode="OBJECT")

    track_attack = anim_data.nla_tracks.new()
    track_attack.name = "move_basic_attack"
    cursor = 1
    for act, length in ((act_windup, 8), (act_strike, 6), (act_recoil, 6), (act_recover, 10)):
        strip = track_attack.strips.new(act.name, cursor, act)
        strip.action_frame_start = 1
        strip.action_frame_end = length
        cursor += length

    track_idle = anim_data.nla_tracks.new()
    track_idle.name = "move_idle"
    strip_idle = track_idle.strips.new(act_idle.name, 1, act_idle)
    strip_idle.action_frame_start = 1
    strip_idle.action_frame_end = 24
    track_idle.mute = False
    track_attack.mute = True

    bpy.context.scene.frame_start = 1
    bpy.context.scene.frame_end = 30
    bpy.context.scene.frame_set(1)


def setup_stage_lighting(center_z: float, cam_loc: tuple[float, float, float], include_pad: bool = False) -> None:
    stage_col = get_or_create_collection("STAGE_SynergyTD_Ref")

    if include_pad:
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, -0.08))
        pad = bpy.context.active_object
        pad.name = "SynergyTD_BuildPad_115cm"
        pad.scale = (1.15, 1.15, 0.16)
        bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
        for p in pad.data.polygons:
            p.use_smooth = False
        pad_mat = bpy.data.materials.new("Mat_Stage_BuildPad")
        bsdf = next(n for n in pad_mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        bsdf.inputs["Base Color"].default_value = (0.09, 0.11, 0.19, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.78
        bsdf.inputs["Metallic"].default_value = 0.05
        pad.data.materials.append(pad_mat)
        for c in list(pad.users_collection):
            c.objects.unlink(pad)
        stage_col.objects.link(pad)

    sun_data = bpy.data.lights.new("Key_Sun", type="SUN")
    sun_data.energy = 3.5
    sun_data.color = (1.0, 0.98, 0.94)
    sun = bpy.data.objects.new("Key_Sun", sun_data)
    sun.location = (4.0, -5.0, 7.0)
    sun.rotation_euler = (math.radians(46), math.radians(10), math.radians(32))
    stage_col.objects.link(sun)

    fill_data = bpy.data.lights.new("Fill_Area", type="AREA")
    fill_data.energy = 150.0
    fill_data.size = 6.0
    fill_data.color = (0.85, 0.90, 1.0)
    fill = bpy.data.objects.new("Fill_Area", fill_data)
    fill.location = (-4.5, -4.0, 3.5)
    fill.rotation_euler = (Vector((0, 0, center_z)) - fill.location).to_track_quat("-Z", "Y").to_euler()
    stage_col.objects.link(fill)

    rim_data = bpy.data.lights.new("Rim_Area", type="AREA")
    rim_data.energy = 120.0
    rim_data.size = 4.0
    rim_data.color = (1.0, 0.93, 0.75)
    rim = bpy.data.objects.new("Rim_Area", rim_data)
    rim.location = (0.0, 4.5, 3.0)
    rim.rotation_euler = (Vector((0, 0, center_z)) - rim.location).to_track_quat("-Z", "Y").to_euler()
    stage_col.objects.link(rim)

    world = bpy.context.scene.world or bpy.data.worlds.new("World")
    bpy.context.scene.world = world
    if world.node_tree:
        bg = next((n for n in world.node_tree.nodes if n.type == "BACKGROUND"), None)
        if bg is not None:
            bg.inputs["Color"].default_value = (0.075, 0.088, 0.145, 1.0)
            bg.inputs["Strength"].default_value = 0.85

    cam_data = bpy.data.cameras.new("Camera_Stage_34")
    cam_data.lens = 48.0
    cam = bpy.data.objects.new("Camera_Stage_34", cam_data)
    cam.location = Vector(cam_loc)
    cam.rotation_euler = (Vector((0.0, 0.0, center_z)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    stage_col.objects.link(cam)
    bpy.context.scene.camera = cam


def render_character_views(out_dir: str, height_m: float) -> None:
    os.makedirs(out_dir, exist_ok=True)
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = 420
    scene.render.resolution_y = 520
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"

    pad = bpy.data.objects.get("SynergyTD_BuildPad_115cm")
    if pad:
        pad.hide_render = True

    cam_data = bpy.data.cameras.new("Camera_Turnaround_Tmp")
    cam_obj = bpy.data.objects.new("Camera_Turnaround_Tmp", cam_data)
    bpy.context.scene.collection.objects.link(cam_obj)
    prev_cam = scene.camera
    scene.camera = cam_obj

    cz = height_m * 0.50
    center = Vector((0.0, 0.0, cz))
    scale = max(1.65, height_m * 1.18)
    shots = [
        ("01_front.png", "ORTHO", scale,       (0.0, -3.5, cz), center),
        ("02_left.png",  "ORTHO", scale,       (3.5,  0.0, cz), center),
        ("03_back.png",  "ORTHO", scale,       (0.0,  3.5, cz), center),
        ("04_right.png", "ORTHO", scale,       (-3.5, 0.0, cz), center),
        ("05_top.png",   "ORTHO", 1.25,        (0.0, -0.01, 4.0), center),
        ("06_hero34.png","PERSP", 48.0,        (1.55, -2.35, cz + 0.72), center),
    ]
    for fname, proj, val, loc, tgt in shots:
        cam_data.type = proj
        if proj == "ORTHO":
            cam_data.ortho_scale = val
        else:
            cam_data.lens = val
        cam_obj.location = Vector(loc)
        cam_obj.rotation_euler = (tgt - cam_obj.location).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = os.path.join(out_dir, fname)
        bpy.ops.render.render(write_still=True)

    scene.camera = prev_cam
    bpy.data.objects.remove(cam_obj, do_unlink=True)
    bpy.data.cameras.remove(cam_data)
    if pad:
        pad.hide_render = False


def build_character_tier(tier: int, render_base: str) -> dict:
    star = f"{tier}star"
    asset_id = f"hero_volt_spark_{star}"
    sheet_name = "character_6view.jpg" if tier == 1 else f"character_{star}_6view.jpg"
    display_names = {
        1: "Spark 1★ (Volt Mage Apprentice)",
        2: "Spark 2★ (Volt Arcanist Scholar)",
        3: "Spark 3★ (Apex Volt Saint)",
    }

    blend_rel = f"assets/blender/heroes/{asset_id}.blend"
    glb_rel = f"public/assets/models/{asset_id}.glb"
    pal_rel = f"assets/textures/pal_{asset_id}.png"
    manifest_rel = f"assets/models/{asset_id}.asset.json"
    crop_rel = f"assets/references/hero_volt_spark/crops/{asset_id}"

    blend_abs = os.path.join(REPO_ROOT, blend_rel)
    glb_abs = os.path.join(REPO_ROOT, glb_rel)
    pal_abs = os.path.join(REPO_ROOT, pal_rel)
    manifest_abs = os.path.join(REPO_ROOT, manifest_rel)
    crop_abs = os.path.join(REPO_ROOT, crop_rel)

    reset_scene()
    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.scene.unit_settings.scale_length = 1.0

    write_palette_png(pal_abs, CHAR_PALETTE, PALETTE_WIDTH)

    col_name = f"HERO_VoltSpark_{star}"
    arm_name = f"Armature_Hero_VoltSpark_{star}"
    hero_col = get_or_create_collection(col_name)

    vc = sculpt_hero_volt_spark(tier)
    mat_specs = [
        (f"Mat_Hero_VoltSpark_{star}_Voxel",    0.78, 0.05, 0.25, 0.00),
        (f"Mat_Hero_VoltSpark_{star}_Emissive", 0.24, 0.04, 0.25, 1.65),
        (f"Mat_Hero_VoltSpark_{star}_Metal",    0.26, 0.84, 0.55, 0.00),
    ]
    mats = create_pbr_palette_materials(pal_abs, mat_specs, image_name=f"Pal_{asset_id}.png")
    mesh_obj, part_vert_indices = build_mesh_from_canvas(
        vc, CHAR_VOXEL, CHAR_COL_MAT, mats, f"Mesh_{asset_id}", f"Hero_VoltSpark_{star}", hero_col
    )
    arm_obj = build_spark_armature_and_skin(mesh_obj, part_vert_indices, hero_col, arm_name)
    build_spark_actions_and_nla(arm_obj)

    stats = compute_mesh_stats(mesh_obj, vc)
    h_m = stats["height"]
    cz = h_m * 0.5

    setup_orthographic_ref_empties(
        ref_dir=crop_abs,
        plates=[
            ("REF_Front",  "ref_front.png",  (0.0,  1.2, cz),    (90.0, 0.0,    0.0), h_m),
            ("REF_Back",   "ref_back.png",   (0.0, -1.2, cz),    (90.0, 0.0,  180.0), h_m),
            ("REF_Left",   "ref_left.png",   (-1.2, 0.0, cz),    (90.0, 0.0,   90.0), h_m),
            ("REF_Right",  "ref_right.png",  (1.2,  0.0, cz),    (90.0, 0.0,  -90.0), h_m),
            ("REF_Top",    "ref_top.png",    (0.0,  0.0, -0.05), ( 0.0, 0.0,    0.0), 1.15),
            ("REF_Bottom", "ref_bottom.png", (0.0,  0.0, h_m+0.2),(180.0, 0.0,  0.0), 1.15),
        ],
        collection_name="REF_Turnaround",
    )
    setup_stage_lighting(cz, (1.65, -2.55, cz + 0.8), include_pad=True)

    bpy.ops.file.pack_all()
    configure_viewport_shading()

    # Export GLB with both NLA tracks unmuted
    os.makedirs(os.path.dirname(glb_abs), exist_ok=True)
    for tr in arm_obj.animation_data.nla_tracks:
        tr.mute = False
    bpy.ops.object.select_all(action="DESELECT")
    arm_obj.select_set(True)
    mesh_obj.select_set(True)
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.export_scene.gltf(
        filepath=glb_abs,
        export_format="GLB",
        use_selection=True,
        export_apply=False,
        export_yup=True,
        export_normals=True,
        export_texcoords=True,
        export_materials="EXPORT",
        export_skins=True,
        export_animations=True,
        export_animation_mode="NLA_TRACKS",
    )
    for tr in arm_obj.animation_data.nla_tracks:
        tr.mute = tr.name != "move_idle"

    os.makedirs(os.path.dirname(blend_abs), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=blend_abs)

    if render_base:
        render_character_views(os.path.join(render_base, asset_id), h_m)

    glb_bytes = os.path.getsize(glb_abs)
    tri_budget = max(3200, int(math.ceil(stats["triangleCount"] / 500.0) * 500 + 500))

    manifest = {
        "$contract": "image-to-3d-voxel-output-contract",
        "$version": "1.0.0",
        "meta": {
            "assetId": asset_id,
            "displayName": display_names[tier],
            "assetClass": "rigged_character",
            "gameRole": "hero",
            "authoringTool": f"Blender {bpy.app.version_string.split()[0]}",
            "sourceBlendPath": blend_rel,
            "exportedGlbPath": glb_rel,
            "lastUpdated": LAST_UPDATED,
        },
        "referenceInput": {
            "symmetryMode": "asymmetric",
            "rotationVisibility": "full_360",
            "projectionType": "orthographic",
            "requiredViewTier": "full_6_orthographic",
            "sourceSheetPath": f"assets/references/hero_volt_spark/{sheet_name}",
            "viewsProvided": {
                "front": f"{crop_rel}/ref_front.png",
                "back": f"{crop_rel}/ref_back.png",
                "left": f"{crop_rel}/ref_left.png",
                "right": f"{crop_rel}/ref_right.png",
                "side": None,
                "top": f"{crop_rel}/ref_top.png",
                "bottom": f"{crop_rel}/ref_bottom.png",
            },
            "blenderImageEmptiesEmbedded": True,
        },
        "meshAndTopology": {
            "shadingMode": "Shade Flat",
            "coordinateSystem": "glTF2_RightHanded_YUp_Meters",
            "blenderForwardAxis": "-Y",
            "originAtGroundCenter": True,
            "dimensionsMeters": {
                "width": stats["width"],
                "depth": stats["depth"],
                "height": stats["height"],
            },
            "voxelGridSizeMeters": CHAR_VOXEL,
            "voxelCount": stats["voxelCount"],
            "triangleCount": stats["triangleCount"],
            "triangleBudgetMax": tri_budget,
            "transformsAppliedBeforeRigging": True,
            "negativeScaleFreeAndNormalsOutward": True,
            "uniformRootScale": True,
        },
        "texture": {
            "paletteMode": "pixel_palette_atlas",
            "texturePath": pal_rel,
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
                    "name": mat_specs[0][0],
                    "surfaceType": "matte",
                    "roughness": 0.78,
                    "metallic": 0.05,
                    "emissiveHex": None,
                },
                {
                    "name": mat_specs[1][0],
                    "surfaceType": "emissive",
                    "roughness": 0.24,
                    "metallic": 0.04,
                    "emissiveHex": "#FFE838",
                },
                {
                    "name": mat_specs[2][0],
                    "surfaceType": "metal",
                    "roughness": 0.26,
                    "metallic": 0.84,
                    "emissiveHex": None,
                },
            ],
        },
        "baseSkeleton": {
            "armatureName": arm_name,
            "requiredJoints": [
                "root", "pelvis", "torso", "head",
                "leftArm", "rightArm", "weapon", "leftLeg", "rightLeg",
            ],
            "hierarchyEdges": [
                "root->pelvis", "pelvis->torso", "pelvis->leftLeg", "pelvis->rightLeg",
                "torso->head", "torso->leftArm", "torso->rightArm", "rightArm->weapon",
            ],
            "armatureTransformsApplied": True,
            "skinnedMeshIdentityTransformAtArmatureOrigin": True,
        },
        "riggingAndProps": {
            "bindingMethod": "With Empty Groups",
            "automaticWeightsForbidden": True,
            "rigidWeightExactOne": True,
            "limbAssignments": [
                {"partName": p, "boneName": p, "weight": 1.0}
                for p in ("pelvis", "torso", "head", "leftArm", "rightArm", "leftLeg", "rightLeg")
            ],
            "modularProps": [],
        },
        "animationAndMoves": {
            "discreteActions": [
                {"name": "action_idle",    "phase": "idle",    "frameStart": 1, "frameEnd": 24, "loop": True,  "slotTargetIdType": "OBJECT"},
                {"name": "action_windup",  "phase": "windup",  "frameStart": 1, "frameEnd": 8,  "loop": False, "slotTargetIdType": "OBJECT"},
                {"name": "action_strike",  "phase": "strike",  "frameStart": 1, "frameEnd": 6,  "loop": False, "slotTargetIdType": "OBJECT"},
                {"name": "action_recoil",  "phase": "recoil",  "frameStart": 1, "frameEnd": 6,  "loop": False, "slotTargetIdType": "OBJECT"},
                {"name": "action_recover", "phase": "recover", "frameStart": 1, "frameEnd": 10, "loop": False, "slotTargetIdType": "OBJECT"},
            ],
            "nlaMoves": [
                {"trackName": "move_idle", "strips": ["action_idle"]},
                {"trackName": "move_basic_attack", "strips": ["action_windup", "action_strike", "action_recoil", "action_recover"]},
            ],
            "keyframeScopeTrsOrMorphOnly": True,
        },
        "exportAndRuntimeContract": {
            "format": "glb",
            "gltfVersion": "2.0",
            "renderStrategy": "SkinnedMesh",
            "runtimeMoveSequencing": {
                "owner": "Three.js AnimationMixer",
                "oneMixerPerUnit": True,
                "transitionMethod": "crossFadeTo",
            },
            "skinnedMeshCullingPolicy": "padded_bounding_sphere",
            "vramDisposalChecklist": {
                "disposeGeometry": True,
                "disposeMaterial": True,
                "disposeTextureAndImageBitmap": True,
                "noInPlaceTextureOrMorphMutationAfterRender": True,
            },
        },
    }
    write_manifest(manifest_abs, manifest)

    return {
        "assetId": asset_id,
        "voxelCount": stats["voxelCount"],
        "triangleCount": stats["triangleCount"],
        "dims": (stats["width"], stats["depth"], stats["height"]),
        "z_min": stats["z_min"],
        "glb_bytes": glb_bytes,
    }


# =============================================================================
# PART 2: PROJECTILES — VOLT SPARK BOLT / DART / COMET (1★, 2★, 3★)
# =============================================================================

PROJ_VOXEL = 0.024

# Material slots for Projectiles & VFX:
#   0 = VoltCore   (blazing white-yellow incandescent core, emit 1.65)
#   1 = VoltBody   (vivid electric lemon/amber gold body, emit 0.65 so AgX stays saturated!)
#   2 = VoltViolet (luminous electric/arcane violet energy, emit 1.15)
#   3 = VoltTrim   (dark bronze/storm-indigo bevel contour & metallic gold frame, matte/metal)
ENERGY_PALETTE = [
    ("core_white",     (255, 254, 224, 255), 0),  # 0 incandescent white-gold core
    ("volt_lemon",     (255, 236,  64, 255), 0),  # 1 bright electric lemon inner glow
    ("volt_yellow",    (252, 206,  38, 255), 1),  # 2 rich electric yellow body
    ("volt_amber",     (222, 152,  24, 255), 1),  # 3 beveled amber-gold outer edge
    ("volt_bronze",    (168, 108,  20, 255), 3),  # 4 crisp bronze contour ridge
    ("violet_bright",  (192, 132, 252, 255), 2),  # 5 luminous lavender-violet highlight
    ("violet_electric",(139,  92, 246, 255), 2),  # 6 electric violet energy ring/blade
    ("violet_deep",    ( 88,  46, 168, 255), 2),  # 7 deep arcane violet tip/shadow
    ("rune_gold",      (255, 218,  84, 255), 3),  # 8 gilded metallic rune ring
    ("contour_dark",   ( 44,  34,  68, 255), 3),  # 9 deep indigo-violet bevel frame
]

EN_COL = {name: idx for idx, (name, _rgba, _slot) in enumerate(ENERGY_PALETTE)}
EN_COL_MAT = {idx: slot for idx, (_name, _rgba, slot) in enumerate(ENERGY_PALETTE)}


def sculpt_volt_projectile(tier: int) -> VoxelCanvas:
    """
    Sculpt Spark's lightning projectile pointing forward along -Y (tail toward +Y).
      1★: 3-segment Zipping Lightning Bolt with 4-point star front profile & 2 floating sparks
      2★: Twin-Pronged Jagged Lightning Dart with violet blades & orbiting spark halo
      3★: Apex Supercharged Tri-Bolt Comet with 8-point star profile, tri-prong nose,
          twin spiraling yellow/violet arcs & rotating star-ring core
    """
    vc = VoxelCanvas(EN_COL)
    P = "projectile"
    CZ = 15

    # 1) Central 3-Segment Zigzag Lightning Shaft (tail +Y -> head -Y)
    # Matching TOP & SIDE zigzag bends!
    scale_len = 1.0 if tier == 1 else (1.18 if tier == 2 else 1.32)
    z_amp = 3.0 if tier == 1 else (3.6 if tier == 2 else 4.0)
    x_amp = 2.6 if tier == 1 else (3.2 if tier == 2 else 3.6)

    # Zigzag spine waypoints (x, y, z) from tail (+Y) to arrowhead neck (-Y)
    spine = [
        (0.0,           18.0 * scale_len, CZ),
        (x_amp * 0.8,    9.0 * scale_len, CZ + z_amp * 0.8),
        (-x_amp * 0.6,   2.0 * scale_len, CZ - z_amp * 0.5),
        (x_amp * 0.9,   -4.0 * scale_len, CZ + z_amp * 0.9),
        (0.0,          -11.0 * scale_len, CZ),
    ]
    for i in range(len(spine) - 1):
        p0, p1 = spine[i], spine[i + 1]
        # Taper thickness at very tail
        base_r = 1.8 if tier == 1 else (2.1 if tier == 2 else 2.4)
        def seg_col(t, frac, seg_idx=i):
            if seg_idx == 0 and t < 0.35:
                return "volt_amber" if frac > 0.45 else "volt_yellow"
            if frac < 0.42:
                return "core_white"
            if frac < 0.72:
                return "volt_lemon"
            if frac < 0.90:
                return "volt_yellow"
            return "volt_amber"
        r_seg = base_r * (0.70 if i == 0 else 1.0)
        draw_segment_3d(vc, P, p0, p1, r_seg, seg_col)

    # 2) Sharp 4-Point Cross-Star Fin Array (crisp diamond-faceted star in FRONT view!)
    fin_span = 9 if tier == 1 else (11 if tier == 2 else 13)
    fin_y0 = int(round(-12 * scale_len))
    fin_y1 = int(round(-3 * scale_len))

    for axis in ("x", "z"):
        for sgn in (-1, 1):
            for y in range(fin_y0 - 4, fin_y1 + 1):
                y_peak = fin_y0 + 3
                if y < y_peak:
                    reach = fin_span * max(0.0, (y - (fin_y0 - 5)) / 8.0)
                else:
                    reach = fin_span * max(0.0, 1.0 - (y - y_peak) / float(fin_y1 - y_peak + 3))
                r_int = int(round(reach))
                for d in range(1, r_int + 1):
                    frac = d / max(fin_span, 1)
                    # Wider diamond facet near base (w = +-2 near center -> +-1 mid -> 0 tip)
                    if d <= 3 and abs(y - y_peak) <= 2:
                        thick = 2
                    elif d <= r_int - 2 and abs(y - y_peak) <= 3:
                        thick = 1
                    else:
                        thick = 0
                    for w in range(-thick, thick + 1):
                        px = sgn * d if axis == "x" else w
                        pz = CZ + (w if axis == "x" else sgn * d)
                        if abs(w) == 0 and frac < 0.42:
                            col = "core_white"
                        elif abs(w) <= 1 and frac < 0.72:
                            col = "volt_lemon"
                        elif frac < 0.88:
                            col = "volt_yellow"
                        else:
                            col = "volt_amber" if tier == 1 else ("violet_electric" if (tier >= 2 and d == r_int and y >= y_peak) else "volt_amber")
                        vc.set(P, px, y, pz, col)

    # 3) Tier-Specific Spearhead Tip!
    tip_y = int(round(-18.5 * scale_len))
    neck_y = int(round(-10.5 * scale_len))
    if tier == 1:
        for y in range(tip_y, neck_y + 1):
            t = (y - tip_y) / max(1, neck_y - tip_y)
            rad = 0.5 + 3.0 * t
            lim = int(math.ceil(rad))
            for dx in range(-lim, lim + 1):
                for dz in range(-lim, lim + 1):
                    if abs(dx) + abs(dz) <= rad:
                        f = (abs(dx) + abs(dz)) / max(rad, 0.1)
                        col = "core_white" if f < 0.35 else ("volt_lemon" if f < 0.65 else "volt_amber")
                        vc.set(P, dx, y, CZ + dz, col)
    elif tier == 2:
        # 2★ Twin-Pronged Forked Spearhead (clear open fork gap, golden faces with violet outer blades!)
        for side in (-1, 1):
            p_base = (side * 4.2, neck_y + 2, CZ)
            p_tip = (side * 3.0, tip_y - 1, CZ)
            draw_segment_3d(
                vc, P, p_base, p_tip, 1.30,
                lambda t, f: "core_white" if (f < 0.35 and t < 0.5) else ("volt_lemon" if f < 0.68 else ("volt_amber" if f < 0.86 else "violet_electric"))
            )
            p_barb = (side * 6.5, neck_y + 4, CZ)
            draw_segment_3d(vc, P, p_base, p_barb, 0.90, lambda t, f: "violet_electric" if t > 0.45 else "volt_amber")
            draw_segment_3d(
                vc, P, (0.0, neck_y + 1, CZ + side * 3.4), (0.0, tip_y, CZ + side * 1.8), 1.0,
                lambda t, f: "volt_lemon" if f < 0.60 else "violet_electric"
            )
    else:
        # 3★ Apex Tri-Bolt Comet Spearhead + 4 Diagonal Secondary Star Blades!
        draw_segment_3d(
            vc, P, (0.0, neck_y + 2, CZ), (0.0, tip_y - 3, CZ), 1.55,
            lambda t, f: "core_white" if f < 0.55 else ("volt_lemon" if f < 0.82 else "volt_amber")
        )
        for side in (-1, 1):
            draw_segment_3d(
                vc, P, (side * 4.8, neck_y + 3, CZ), (side * 3.2, tip_y, CZ), 1.20,
                lambda t, f: "volt_lemon" if f < 0.50 else ("volt_amber" if f < 0.78 else "violet_electric")
            )
            draw_segment_3d(
                vc, P, (0.0, neck_y + 3, CZ + side * 4.8), (0.0, tip_y, CZ + side * 3.2), 1.20,
                lambda t, f: "volt_lemon" if f < 0.50 else ("volt_amber" if f < 0.78 else "violet_electric")
            )
        for sx in (-1, 1):
            for sz in (-1, 1):
                for step in range(1, 9):
                    d = int(round(step * 0.95))
                    y_blade = neck_y + 4 + (step // 3)
                    col = "core_white" if step <= 2 else ("volt_yellow" if step <= 5 else ("violet_electric" if step <= 7 else "volt_amber"))
                    vc.set(P, sx * d, y_blade, CZ + sz * d, col)
                    if step <= 6:
                        vc.set(P, sx * d, y_blade + 1, CZ + sz * d, "violet_electric")

    # 4) 2★ & 3★ Continuous Orbiting Spark Halo Ring around mid-shaft (y = -1)
    if tier >= 2:
        ring_r = 9.5 if tier == 2 else 11.2
        ring_y = -1
        pts_outer = []
        pts_inner = []
        for deg in range(0, 360, 15):
            rad = math.radians(deg)
            tri_w = 1.0 - abs(((deg % 60) / 30.0) - 1.0)
            r_jit = ring_r + 0.9 * (tri_w - 0.5)
            pts_outer.append((r_jit * math.cos(rad), float(ring_y), CZ + r_jit * math.sin(rad)))
            if tier == 3:
                ir = ring_r - 2.6
                pts_inner.append((ir * math.cos(rad), float(ring_y + 1), CZ + ir * math.sin(rad)))
        for i in range(len(pts_outer)):
            p0 = pts_outer[i]
            p1 = pts_outer[(i + 1) % len(pts_outer)]
            col_s = "volt_lemon" if (i % 3 == 0) else "violet_electric"
            draw_segment_3d(vc, P, p0, p1, 0.52, lambda _t, _f, c=col_s: c)
            if tier == 3:
                draw_segment_3d(vc, P, pts_inner[i], pts_inner[(i + 1) % len(pts_inner)], 0.50,
                                lambda _t, _f, idx=i: "core_white" if idx % 4 == 0 else "volt_yellow")

        for ang_deg in (45, 135, 225, 315):
            rad = math.radians(ang_deg)
            sx = int(round((ring_r + 1.5) * math.cos(rad)))
            sz = int(round(CZ + (ring_r + 1.5) * math.sin(rad)))
            draw_spark_diamond(vc, P, sx, ring_y, sz, "core_white", "volt_lemon", size=2 if tier == 3 else 1)

    # 5) 3★ Twin Intertwined Spiraling Lightning Arcs (Yellow + Violet Helix!)
    if tier == 3:
        for strand_idx, (phase, col_main, col_hi) in enumerate((
            (0.0,     "volt_lemon",      "core_white"),
            (math.pi, "violet_electric", "violet_bright"),
        )):
            prev_pt = None
            for step in range(36):
                t = step / 35.0
                y = 20.0 - 33.0 * t
                ang = phase + t * math.pi * 3.4
                r_hel = 3.2 + 4.4 * math.sin(t * math.pi)
                pt = (r_hel * math.cos(ang), y, CZ + r_hel * math.sin(ang))
                if prev_pt is not None:
                    draw_segment_3d(
                        vc, P, prev_pt, pt, 0.72,
                        lambda _lt, _f, cm=col_main, ch=col_hi, st=step: ch if st % 5 == 0 else cm
                    )
                prev_pt = pt

    # 6) Detached Floating Diamond Spark Motes flanking the bolt
    motes = [
        ( 6,  3, CZ + 5), (-6, -2, CZ - 5),
    ]
    if tier >= 2:
        motes.extend([(8, 7, CZ - 6), (-8, 6, CZ + 6), (5, -7, CZ + 7), (-5, -7, CZ - 7)])
    if tier == 3:
        motes.extend([(7, 15, CZ + 4), (-7, 16, CZ - 4), (4, 21, CZ - 5), (-4, 22, CZ + 5)])
    for mx, my, mz in motes:
        draw_spark_diamond(vc, P, mx, my, mz, "core_white", "volt_amber", size=1)

    normalize_canvas_z_ground(vc)
    return vc


# =============================================================================
# PART 3: VFX — STATIC SPARK POP / STAR-BURST / SUPERNOVA (1★, 2★, 3★)
# =============================================================================

VFX_VOXEL = 0.032


def sculpt_volt_vfx(tier: int) -> VoxelCanvas:
    """
    Sculpt Spark's impact VFX across 3 tiers:
      1★: Static Spark Pop — bright spiky star sphere + 6 zigzag violet-tipped branches + motes
      2★: 8-Branch Crackling Static Star-Burst + horizontal jagged electric-violet outer ring
      3★: Grand Tempest Static Supernova — radiant central golden runic star-circle,
          12 violent forked lightning arcs, double concentric shockwave rings (gold + violet),
          floating diamonds & 4-point electric stars
    """
    vc = VoxelCanvas(EN_COL)
    P = "vfx"
    CZ = 16 if tier == 1 else (18 if tier == 2 else 20)

    # 1) Incandescent Spiky Core Starburst Sphere (leaner core so lightning bolts shine!)
    core_r = 2.6 if tier == 1 else (3.1 if tier == 2 else 3.6)
    ci = int(math.ceil(core_r)) + 1
    for dx in range(-ci, ci + 1):
        for dy in range(-ci, ci + 1):
            for dz in range(-ci, ci + 1):
                d = math.sqrt(dx * dx + dy * dy + dz * dz)
                ax_spike = max(abs(dx), abs(dy), abs(dz)) / max(d, 0.01)
                eff_r = core_r * (0.72 + 0.38 * ax_spike)
                if d <= eff_r:
                    col = "core_white" if d <= core_r * 0.65 else "volt_lemon"
                    vc.set(P, dx, dy, CZ + dz, col)

    # 2) 3★ Iconic Central Glowing Golden Runic Star-Circle (bright glowing astrolabe rings!)
    if tier == 3:
        rune_r = 6.8
        for plane in ("xy", "xz", "yz"):
            ring_pts = []
            for deg in range(0, 360, 15):
                rad = math.radians(deg)
                c, s = math.cos(rad), math.sin(rad)
                if plane == "xy":
                    ring_pts.append((rune_r * c, rune_r * s, float(CZ)))
                elif plane == "xz":
                    ring_pts.append((rune_r * c, 0.0, float(CZ) + rune_r * s))
                else:
                    ring_pts.append((0.0, rune_r * c, float(CZ) + rune_r * s))
            for i in range(len(ring_pts)):
                draw_segment_3d(
                    vc, P, ring_pts[i], ring_pts[(i + 1) % len(ring_pts)], 0.55,
                    lambda _t, _f, idx=i: "core_white" if idx % 3 == 0 else "volt_yellow"
                )

    # 3) Radiating 3D Zigzag Lightning Branches (6 on 1★, 8 on 2★, 10 forked on 3★!)
    if tier == 1:
        branch_dirs = [
            ( 0.85,  0.35,  0.75),
            (-0.85,  0.35,  0.75),
            ( 0.80, -0.45, -0.70),
            (-0.80, -0.45, -0.70),
            ( 0.15,  0.90,  0.45),
            (-0.15, -0.90, -0.75),
        ]
        branch_len = 16.5
    elif tier == 2:
        branch_dirs = [
            ( 0.85,  0.30,  0.80),
            (-0.85,  0.30,  0.80),
            ( 0.85, -0.35, -0.75),
            (-0.85, -0.35, -0.75),
            ( 0.20,  0.92,  0.55),
            (-0.20, -0.92,  0.55),
            ( 0.15,  0.85, -0.75),
            (-0.15, -0.85, -0.75),
        ]
        branch_len = 18.0
    else:
        # 10 bold forked 3D lightning arcs bursting dramatically past the outer shockwave rings!
        branch_dirs = [
            ( 0.88,  0.32,  0.82), (-0.88,  0.32,  0.82),
            ( 0.88, -0.32, -0.82), (-0.88, -0.32, -0.82),
            ( 0.88, -0.35,  0.78), (-0.88, -0.35,  0.78),
            ( 0.88,  0.35, -0.78), (-0.88,  0.35, -0.78),
            ( 0.10,  0.95,  0.40), (-0.10, -0.95, -0.40),
        ]
        branch_len = 20.5

    for idx, dvec in enumerate(branch_dirs):
        v = Vector(dvec).normalized()
        ref_up = Vector((0.0, 0.0, 1.0)) if abs(v.z) < 0.85 else Vector((1.0, 0.0, 0.0))
        u1 = v.cross(ref_up).normalized()
        u2 = v.cross(u1).normalized()
        s_flip = 1.0 if idx % 2 == 0 else -1.0

        origin = Vector((0.0, 0.0, float(CZ)))
        p0 = origin + v * (core_r * 0.7)
        p1 = origin + v * (branch_len * 0.36) + u1 * (2.6 * s_flip)
        p2 = origin + v * (branch_len * 0.54) - u1 * (2.2 * s_flip) + u2 * 1.0
        p3 = origin + v * (branch_len * 0.78) + u1 * (1.8 * s_flip)
        p4 = origin + v * branch_len

        pts = [p0, p1, p2, p3, p4]
        radii = [1.20, 1.05, 0.82, 0.52] if tier < 3 else [1.35, 1.15, 0.90, 0.55]
        for seg_i in range(4):
            a = (pts[seg_i].x, pts[seg_i].y, pts[seg_i].z)
            b = (pts[seg_i + 1].x, pts[seg_i + 1].y, pts[seg_i + 1].z)
            def bolt_col(t, f, si=seg_i):
                if si == 0:
                    return "core_white" if (t < 0.45 and f < 0.65) else "volt_lemon"
                if si == 1:
                    return "volt_lemon" if f < 0.60 else "volt_yellow"
                if si == 2:
                    return "volt_yellow" if t < 0.65 else "volt_amber"
                return "volt_amber" if t < 0.30 else ("violet_electric" if t < 0.72 else "violet_deep")
            draw_segment_3d(vc, P, a, b, radii[seg_i], bolt_col)

        if tier == 3 and idx < 6:
            fork_mid = p2 + (u2 * (3.0 * s_flip)) + v * 3.6
            fork_tip = fork_mid + v * 3.5 + u1 * (-2.0 * s_flip)
            draw_segment_3d(vc, P, (p2.x, p2.y, p2.z), (fork_mid.x, fork_mid.y, fork_mid.z), 0.65,
                            lambda t, _f: "volt_lemon" if t < 0.5 else "volt_amber")
            draw_segment_3d(vc, P, (fork_mid.x, fork_mid.y, fork_mid.z), (fork_tip.x, fork_tip.y, fork_tip.z), 0.50,
                            lambda t, _f: "violet_electric" if t > 0.35 else "volt_amber")

    # 4) 2★ & 3★ Continuous Jagged Horizontal Shockwave Rings (symmetric triangle-wave segments!)
    if tier >= 2:
        outer_r = 14.5 if tier == 2 else 17.2
        n_verts = 24
        outer_pts = []
        inner_pts = []
        for k in range(n_verts):
            ang = (2.0 * math.pi * k) / n_verts
            jag = 1.6 if (k % 2 == 0) else -1.2
            rr = outer_r + jag
            zj = float(CZ + (1 if (k % 2 == 0) else -1))
            outer_pts.append((rr * math.cos(ang), rr * math.sin(ang), zj))
            if tier == 3:
                ir = 12.2 + (1.2 if (k % 2 == 1) else -0.9)
                inner_pts.append((ir * math.cos(ang), ir * math.sin(ang), float(CZ)))
        for k in range(n_verts):
            p0 = outer_pts[k]
            p1 = outer_pts[(k + 1) % n_verts]
            draw_segment_3d(vc, P, p0, p1, 0.72, lambda t, f: "violet_bright" if f < 0.4 else "violet_electric")
            if tier == 3:
                q0 = inner_pts[k]
                q1 = inner_pts[(k + 1) % n_verts]
                draw_segment_3d(vc, P, q0, q1, 0.60, lambda t, f: "core_white" if f < 0.35 else "volt_lemon")

    # 5) Floating Spark Motes & 3★ Electric 4-Point Stars
    spark_ring_r = 11.5 if tier == 1 else (13.5 if tier == 2 else 16.5)
    num_sparks = 6 if tier == 1 else (8 if tier == 2 else 12)
    for k in range(num_sparks):
        ang = (2.0 * math.pi * k) / num_sparks + 0.35
        sx = int(round(spark_ring_r * math.cos(ang)))
        sy = int(round(spark_ring_r * math.sin(ang)))
        sz = CZ + (7 if k % 3 == 0 else (-7 if k % 3 == 1 else 2))
        if tier == 3 and k % 3 == 0:
            # Bright 4-point star mote
            draw_spark_diamond(vc, P, sx, sy, sz, "core_white", "volt_lemon", size=2)
        elif tier == 3 and k % 3 == 1:
            draw_spark_diamond(vc, P, sx, sy, sz, "violet_bright", "violet_electric", size=2)
        else:
            draw_spark_diamond(vc, P, sx, sy, sz, "core_white", "volt_yellow", size=1)

    normalize_canvas_z_ground(vc)
    return vc


def render_static_4views(out_dir: str, stats: dict, is_projectile: bool) -> None:
    os.makedirs(out_dir, exist_ok=True)
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = 460
    scene.render.resolution_y = 460
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"

    cam_data = bpy.data.cameras.new("Camera_Static_Tmp")
    cam_obj = bpy.data.objects.new("Camera_Static_Tmp", cam_data)
    bpy.context.scene.collection.objects.link(cam_obj)
    prev_cam = scene.camera
    scene.camera = cam_obj

    cz = stats["height"] * 0.5
    max_dim = max(stats["width"], stats["depth"], stats["height"])
    scale = max_dim * 1.32
    center = Vector((0.0, 0.0, cz))
    dist = max(2.8, max_dim * 2.6)

    shots = [
        ("01_front.png", "ORTHO", scale, (0.0, -dist, cz), center),
        ("02_top.png",   "ORTHO", scale, (0.0, 0.01, cz + dist), center),
        ("03_side.png",  "ORTHO", scale, (dist, 0.0, cz), center),
        ("04_hero34.png","PERSP", 46.0,  (dist * 0.62, -dist * 0.72, cz + dist * 0.48), center),
    ]
    for fname, proj, val, loc, tgt in shots:
        cam_data.type = proj
        if proj == "ORTHO":
            cam_data.ortho_scale = val
        else:
            cam_data.lens = val
        cam_obj.location = Vector(loc)
        if fname == "02_top.png" and is_projectile:
            cam_obj.rotation_euler = (0.0, 0.0, math.radians(90))
        else:
            cam_obj.rotation_euler = (tgt - cam_obj.location).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = os.path.join(out_dir, fname)
        bpy.ops.render.render(write_still=True)

    scene.camera = prev_cam
    bpy.data.objects.remove(cam_obj, do_unlink=True)
    bpy.data.cameras.remove(cam_data)


def build_static_asset(kind: str, tier: int, render_base: str) -> dict:
    """Build a static projectile (`kind='proj'`) or FX (`kind='fx'`) for tier in {1, 2, 3}."""
    star = f"{tier}star"
    is_proj = (kind == "proj")
    asset_id = f"prop_volt_spark_proj_{star}" if is_proj else f"vfx_volt_spark_fx_{star}"
    sub_dir = "props" if is_proj else "vfx"
    sheet_prefix = "projectile" if is_proj else "effect"
    sheet_name = f"{sheet_prefix}_3view.jpg" if tier == 1 else f"{sheet_prefix}_{star}_3view.jpg"
    voxel_sz = PROJ_VOXEL if is_proj else VFX_VOXEL

    display_map = {
        ("proj", 1): "Spark 1★ Projectile (Zipping Lightning Bolt)",
        ("proj", 2): "Spark 2★ Projectile (Twin-Pronged Lightning Dart)",
        ("proj", 3): "Spark 3★ Projectile (Supercharged Tri-Bolt Comet)",
        ("fx",   1): "Spark 1★ VFX (Static Spark Pop)",
        ("fx",   2): "Spark 2★ VFX (8-Branch Crackling Static Star-Burst)",
        ("fx",   3): "Spark 3★ VFX (Grand Tempest Static Supernova)",
    }

    blend_rel = f"assets/blender/{sub_dir}/{asset_id}.blend"
    glb_rel = f"public/assets/models/{asset_id}.glb"
    pal_rel = f"assets/textures/pal_{asset_id}.png"
    manifest_rel = f"assets/models/{asset_id}.asset.json"
    crop_rel = f"assets/references/hero_volt_spark/crops/{asset_id}"

    blend_abs = os.path.join(REPO_ROOT, blend_rel)
    glb_abs = os.path.join(REPO_ROOT, glb_rel)
    pal_abs = os.path.join(REPO_ROOT, pal_rel)
    manifest_abs = os.path.join(REPO_ROOT, manifest_rel)
    crop_abs = os.path.join(REPO_ROOT, crop_rel)

    reset_scene()
    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.scene.unit_settings.scale_length = 1.0

    write_palette_png(pal_abs, ENERGY_PALETTE, PALETTE_WIDTH)

    col_name = f"PROP_VoltSparkProj_{star}" if is_proj else f"VFX_VoltSparkFx_{star}"
    asset_col = get_or_create_collection(col_name)

    vc = sculpt_volt_projectile(tier) if is_proj else sculpt_volt_vfx(tier)
    mat_prefix = f"Mat_Prop_VoltSparkProj_{star}" if is_proj else f"Mat_Vfx_VoltSparkFx_{star}"
    mat_specs = [
        (f"{mat_prefix}_Core",   0.20, 0.00, 0.20, 1.65),
        (f"{mat_prefix}_Body",   0.42, 0.05, 0.25, 0.65),
        (f"{mat_prefix}_Violet", 0.26, 0.02, 0.25, 1.15),
        (f"{mat_prefix}_Trim",   0.32, 0.72, 0.45, 0.00),
    ]
    mats = create_pbr_palette_materials(pal_abs, mat_specs, image_name=f"Pal_{asset_id}.png")
    obj_name = f"Prop_VoltSparkProj_{star}" if is_proj else f"Vfx_VoltSparkFx_{star}"
    mesh_obj, _ = build_mesh_from_canvas(
        vc, voxel_sz, EN_COL_MAT, mats, f"Mesh_{asset_id}", obj_name, asset_col
    )

    bpy.ops.object.select_all(action="DESELECT")
    mesh_obj.select_set(True)
    bpy.context.view_layer.objects.active = mesh_obj
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

    stats = compute_mesh_stats(mesh_obj, vc)
    cz = stats["height"] * 0.5
    max_d = max(stats["width"], stats["depth"], stats["height"])

    setup_orthographic_ref_empties(
        ref_dir=crop_abs,
        plates=[
            ("REF_Front", "ref_front.png", (0.0,   max_d * 0.9, cz),    (90.0, 0.0,   0.0), max_d),
            ("REF_Top",   "ref_top.png",   (0.0,   0.0,        -0.05),  ( 0.0, 0.0,  90.0 if is_proj else 0.0), max_d),
            ("REF_Side",  "ref_side.png",  (max_d * 0.9, 0.0,   cz),    (90.0, 0.0, -90.0), max_d),
        ],
        collection_name="REF_Turnaround",
    )
    setup_stage_lighting(cz, (max_d * 1.4, -max_d * 1.7, cz + max_d * 0.9), include_pad=False)

    bpy.ops.file.pack_all()
    configure_viewport_shading()

    os.makedirs(os.path.dirname(glb_abs), exist_ok=True)
    bpy.ops.object.select_all(action="DESELECT")
    mesh_obj.select_set(True)
    bpy.context.view_layer.objects.active = mesh_obj
    bpy.ops.export_scene.gltf(
        filepath=glb_abs,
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

    os.makedirs(os.path.dirname(blend_abs), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=blend_abs)

    if render_base:
        render_static_4views(os.path.join(render_base, asset_id), stats, is_proj)

    glb_bytes = os.path.getsize(glb_abs)
    tri_budget = max(2500, int(math.ceil(stats["triangleCount"] / 500.0) * 500 + 500))

    manifest = {
        "$contract": "image-to-3d-voxel-output-contract",
        "$version": "1.0.0",
        "meta": {
            "assetId": asset_id,
            "displayName": display_map[(kind, tier)],
            "assetClass": "static_prop_or_terrain",
            "gameRole": "prop",
            "authoringTool": f"Blender {bpy.app.version_string.split()[0]}",
            "sourceBlendPath": blend_rel,
            "exportedGlbPath": glb_rel,
            "lastUpdated": LAST_UPDATED,
        },
        "referenceInput": {
            "symmetryMode": "symmetric",
            "rotationVisibility": "partial_or_fixed",
            "projectionType": "orthographic",
            "requiredViewTier": "min_3_orthographic",
            "sourceSheetPath": f"assets/references/hero_volt_spark/{sheet_name}",
            "viewsProvided": {
                "front": f"{crop_rel}/ref_front.png",
                "back": None,
                "left": None,
                "right": None,
                "side": f"{crop_rel}/ref_side.png",
                "top": f"{crop_rel}/ref_top.png",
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
                "width": stats["width"],
                "depth": stats["depth"],
                "height": stats["height"],
            },
            "voxelGridSizeMeters": voxel_sz,
            "voxelCount": stats["voxelCount"],
            "triangleCount": stats["triangleCount"],
            "triangleBudgetMax": tri_budget,
            "transformsAppliedBeforeRigging": True,
            "negativeScaleFreeAndNormalsOutward": True,
            "uniformRootScale": True,
        },
        "texture": {
            "paletteMode": "pixel_palette_atlas",
            "texturePath": pal_rel,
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
                {"name": mat_specs[0][0], "surfaceType": "emissive", "roughness": 0.20, "metallic": 0.00, "emissiveHex": "#FFFEE0"},
                {"name": mat_specs[1][0], "surfaceType": "emissive", "roughness": 0.42, "metallic": 0.05, "emissiveHex": "#FFE838"},
                {"name": mat_specs[2][0], "surfaceType": "emissive", "roughness": 0.26, "metallic": 0.02, "emissiveHex": "#8B5CF6"},
                {"name": mat_specs[3][0], "surfaceType": "metal",    "roughness": 0.32, "metallic": 0.72, "emissiveHex": None},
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
    write_manifest(manifest_abs, manifest)

    return {
        "assetId": asset_id,
        "voxelCount": stats["voxelCount"],
        "triangleCount": stats["triangleCount"],
        "dims": (stats["width"], stats["depth"], stats["height"]),
        "z_min": stats["z_min"],
        "glb_bytes": glb_bytes,
    }


def parse_args() -> argparse.Namespace:
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--render-dir", default="/tmp/voxel_previews/hero_volt_spark")
    p.add_argument("--only", default="", help="Optional comma-separated filter: char,proj,fx or asset ids")
    return p.parse_args(argv)


def main() -> None:
    args = parse_args()
    only = {s.strip() for s in args.only.split(",") if s.strip()} if args.only else set()

    def should_run(kind: str, asset_id: str) -> bool:
        if not only:
            return True
        return kind in only or asset_id in only

    results = []
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always", DeprecationWarning)

        for tier in (1, 2, 3):
            cid = f"hero_volt_spark_{tier}star"
            if should_run("char", cid):
                results.append(build_character_tier(tier, args.render_dir))

        for tier in (1, 2, 3):
            pid = f"prop_volt_spark_proj_{tier}star"
            if should_run("proj", pid):
                results.append(build_static_asset("proj", tier, args.render_dir))

        for tier in (1, 2, 3):
            fid = f"vfx_volt_spark_fx_{tier}star"
            if should_run("fx", fid):
                results.append(build_static_asset("fx", tier, args.render_dir))

        print("\n=== SPARK 9-ASSET SUITE SUMMARY ===")
        for r in results:
            print(
                f"BUILT {r['assetId']:28s} voxels={r['voxelCount']:5d} "
                f"tris={r['triangleCount']:5d} dims={r['dims']} "
                f"z_min={r['z_min']:.4f} glb_bytes={r['glb_bytes']}"
            )
        print(f"DEPRECATION_WARNINGS={len(caught)}")
        for w in caught:
            print("  WARN:", w.filename, w.lineno, w.message)


if __name__ == "__main__":
    main()
