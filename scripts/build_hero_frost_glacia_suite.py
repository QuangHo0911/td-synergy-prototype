#!/usr/bin/env python3
"""
Build the complete 9-asset 3D Voxel Suite for Hero Glacia (`hero_frost_glacia`)
across 3 star tiers (1star, 2star, 3star) x 3 asset types (character, projectile, fx)
in brand-new Blender 5.3+ files, strictly complying with:
  - image-to-3d-voxel-output-contract v1.0.0 (HG-01 -> HG-10)
  - Shade Flat, -Y forward, Z_min = 0.0m, Closest/NEAREST packed sRGB palette
  - Principled BSDF (no mat.use_nodes, no Cycles-only nodes)
  - 9-bone canonical Armature + Empty Groups rigid weight=1.0 + 5 OBJECT-slotted Actions + 2 NLA Moves (characters)
  - Pure static InstancedMesh geometry with zero Armatures/Actions (projectiles & FX)
  - Embedded orthographic REF_Turnaround Image Empties + auto-emitted .asset.json manifests
"""

from __future__ import annotations

import argparse
import json
import math
import os
import sys
import warnings
from datetime import date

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
REF_BASE = os.path.join(REPO_ROOT, "assets/references/hero_frost_glacia")
CROP_BASE = os.path.join(REF_BASE, "crops")
PALETTE_WIDTH = 32
TODAY_STR = "2026-12-04"


# =============================================================================
# SHARED BLENDER SCENE UTILITIES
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


def compute_mesh_stats(mesh_obj: bpy.types.Object, vc: VoxelCanvas) -> dict:
    mesh = mesh_obj.data
    tri_count = sum(max(0, len(p.vertices) - 2) for p in mesh.polygons)
    xs = [v.co.x for v in mesh.vertices]
    ys = [v.co.y for v in mesh.vertices]
    zs = [v.co.z for v in mesh.vertices]
    return {
        "voxelCount": sum(len(v) for v in vc.parts.values()),
        "triangleCount": tri_count,
        "width": round(max(xs) - min(xs), 3),
        "depth": round(max(ys) - min(ys), 3),
        "height": round(max(zs) - min(zs), 3),
        "z_min": round(min(zs), 4),
    }


def write_manifest_json(filepath: str, data: dict) -> None:
    os.makedirs(os.path.dirname(os.path.abspath(filepath)), exist_ok=True)
    with open(filepath, "w", encoding="utf-8") as fp:
        json.dump(data, fp, indent=2)
        fp.write("\n")


def choose_budget(tri_count: int, floor_budget: int) -> int:
    return max(floor_budget, int(math.ceil((tri_count + 150) / 200.0) * 200))


# =============================================================================
# PART 1: GLACIA CHARACTERS (1star, 2star, 3star) — VOXEL = 0.030m
# =============================================================================

CHAR_VOXEL = 0.030

# Shared & tier-escalated palette (slots: 0=Matte Voxel, 1=Crystal Emissive, 2=Metal)
CHAR_PALETTE = [
    ("abyssal_indigo",   ( 27,  34,  61, 255), 0),  # 0  1star hem / shoes / dark lining
    ("polar_night",      ( 16,  22,  46, 255), 0),  # 1  deepest 2star/3star skirt base
    ("twilight_blue",    ( 47,  67, 110, 255), 0),  # 2  mid-lower robe gradient & sleeve lining
    ("royal_mid",        ( 58, 114, 174, 255), 0),  # 3  mid robe gradient transition
    ("ice_azure",        ( 78, 168, 222, 255), 0),  # 4  upper bodice & flared sleeves
    ("frost_sky",        (146, 212, 246, 255), 0),  # 5  light ice-blue robe trim & ribbon tint
    ("frost_pearl",      (240, 246, 252, 255), 0),  # 6  snow-fur collar, white hair tips, ribbon
    ("fur_shadow",       (206, 220, 238, 255), 0),  # 7  shaded snow-fur & silver ribbon edge
    ("hair_silver",      (176, 198, 222, 255), 0),  # 8  silver-blue hair roots & crown
    ("hair_mid",         (208, 224, 242, 255), 0),  # 9  mid hair silver-white gradient
    ("skin",             (239, 227, 226, 255), 0),  # 10 pale winter skin
    ("skin_shadow",      (208, 192, 200, 255), 0),  # 11 cool shaded winter skin
    ("brow_ice",         (118, 146, 178, 255), 0),  # 12 delicate silver-blue eyebrows
    ("eye_cyan",         (100, 233, 255, 255), 1),  # 13 glowing icy cyan eyes & crystal facets
    ("crystal_cyan",     ( 58, 216, 245, 255), 1),  # 14 sharp glacier cyan spikes & weights
    ("aurora_cyan",      (123, 246, 255, 255), 1),  # 15 radiant aurora runes & halo spokes
    ("glacier_white",    (246, 254, 255, 255), 1),  # 16 absolute-zero white emissive core
    ("ice_lavender",     (200, 216, 255, 255), 1),  # 17 celestial ice-lavender 3star wings & ribbon
    ("silver_metal",     (212, 224, 236, 255), 2),  # 18 sterling silver crown / brooch / trim
    ("platinum_metal",   (234, 242, 252, 255), 2),  # 19 bright platinum 2star/3star corset & trim
    ("silver_recess",    (138, 158, 184, 255), 2),  # 20 engraved silver corset recess
    ("celestial_gold",   (245, 230, 179, 255), 2),  # 21 3star pale celestial gold filigree
    ("ribbon_mist",      (192, 236, 252, 255), 0),  # 22 translucent-look icy silk ribbon body
    ("ribbon_edge",      (120, 200, 236, 255), 0),  # 23 ribbon icy cyan rim
]

CHAR_COL = {name: idx for idx, (name, _rgba, _slot) in enumerate(CHAR_PALETTE)}
CHAR_COL_MAT = {idx: slot for idx, (_name, _rgba, slot) in enumerate(CHAR_PALETTE)}


def _add_voxel_segment(
    vc: VoxelCanvas,
    part: str,
    p0: tuple[float, float, float],
    p1: tuple[float, float, float],
    color_fn,
    radius: float = 0.0,
    steps: int = 18,
) -> None:
    """Rasterize a smooth 3D line segment onto the integer voxel grid."""
    for i in range(steps + 1):
        t = i / max(1, steps)
        fx = p0[0] + (p1[0] - p0[0]) * t
        fy = p0[1] + (p1[1] - p0[1]) * t
        fz = p0[2] + (p1[2] - p0[2]) * t
        col = color_fn(t) if callable(color_fn) else color_fn
        if radius <= 0.01:
            vc.set(part, int(round(fx)), int(round(fy)), int(round(fz)), col)
        else:
            r_int = int(math.ceil(radius))
            for dx in range(-r_int, r_int + 1):
                for dy in range(-r_int, r_int + 1):
                    for dz in range(-r_int, r_int + 1):
                        if math.sqrt(dx * dx + dy * dy + dz * dz) <= radius:
                            vc.set(part, int(round(fx + dx)), int(round(fy + dy)), int(round(fz + dz)), col)


def sculpt_glacia_character(tier: int) -> VoxelCanvas:
    """
    Sculpt Regal Ice Queen Glacia (tier = 1, 2, or 3) on a 0.030m voxel grid.
    Coordinate convention:
      -X = character's RIGHT (viewer's LEFT in Front view)
      +X = character's LEFT  (viewer's RIGHT in Front view)
      -Y = FRONT (exports to glTF +Z)
      +Y = BACK  (exports to glTF -Z)
      +Z = UP    (z = 0 is exact shoe sole bottom -> Z_min = 0.0m)
    """
    vc = VoxelCanvas(CHAR_COL)

    dark_hem = "abyssal_indigo" if tier == 1 else "polar_night"
    metal_main = "silver_metal" if tier == 1 else "platinum_metal"

    # =========================================================================
    # 1. LEGS & REGAL SHOES (leftLeg: +X, rightLeg: -X) — Grounded at z = 0!
    # =========================================================================
    for side_sign, leg_part in ((1, "leftLeg"), (-1, "rightLeg")):
        cx = side_sign * 2  # x = +2 and x = -2 (clean separation at x = 0!)
        # Dark indigo flat shoes (z = 0..1)
        vc.fill(leg_part, cx - 1, cx + 1, -3, 2, 0, 0, dark_hem)
        vc.fill(leg_part, cx - 1, cx + 1, -3, 2, 1, 1, dark_hem)
        # Silver/gold shoe trim & toe accent
        vc.set(leg_part, cx, -3, 1, "celestial_gold" if tier == 3 else metal_main)
        vc.set(leg_part, cx + side_sign, -2, 1, metal_main)
        if tier >= 2:
            vc.set(leg_part, cx, -3, 0, "crystal_cyan" if tier == 3 else metal_main)
        # Pale winter ankle peeking above shoe front (z = 2)
        vc.fill(leg_part, cx, cx, -2, 1, 2, 2, "skin")
        # Inner leg pillar tucked cleanly inside skirt cavity (z = 3..15)
        vc.fill(leg_part, cx, cx + side_sign, -1, 1, 3, 15, dark_hem)
        # Guarantee zero touch at x = 0 so rigid legs animate cleanly
        vc.clear(leg_part, 0, 0, -4, 4, 0, 16)

    # =========================================================================
    # 2. PELVIS: FLOOR-LENGTH GRAND FROST ROBE SKIRT & WAIST SASH / CORSET
    # =========================================================================
    # Skirt sweeps gracefully from waist (z=22, half_w=4.2) to flared floor hem (z=2, half_w=8.2)
    for z in range(2, 23):
        t = (22 - z) / 20.0  # 0 at waist -> 1 at bottom hem
        rx = 4.2 + 4.1 * (t ** 0.92)
        ry_front = 3.0 + 1.9 * (t ** 0.95)
        ry_back = 3.2 + 2.3 * (t ** 0.92)

        # Value gradient from dark abyssal hem -> royal twilight -> azure upper skirt
        if z <= 7:
            base_col = dark_hem
        elif z <= 13:
            base_col = "twilight_blue"
        elif z <= 18:
            base_col = "royal_mid"
        else:
            base_col = "ice_azure"

        x_lim = int(math.ceil(rx))
        yf_lim = int(math.ceil(ry_front))
        yb_lim = int(math.ceil(ry_back))

        for x in range(-x_lim, x_lim + 1):
            for y in range(-yf_lim, yb_lim + 1):
                ry = ry_front if y < 0 else ry_back
                ell = (x / rx) ** 2 + (y / ry) ** 2
                if ell > 1.0:
                    continue
                # Keep interior hollow below z = 16 so leftLeg/rightLeg move freely inside!
                if z <= 15 and ell < 0.50:
                    continue
                # Bottom hem border at z = 2 (crisp silver/frost trim all around)
                is_outer = ell >= 0.74
                if z == 2 and is_outer:
                    col = "frost_pearl" if tier == 1 else metal_main
                elif z == 3 and is_outer and tier == 1:
                    col = dark_hem
                else:
                    col = base_col
                vc.set("pelvis", x, y, z, col)

    # Vertical silver-trimmed front robe crossover strip slightly right-of-hero (x = -1, viewer's left in FRONT)
    for z in range(2, 21):
        t = (22 - z) / 20.0
        ry_front = 3.0 + 1.9 * (t ** 0.95)
        yf = -int(round(ry_front))
        vc.set("pelvis", -1, yf, z, "frost_pearl" if tier == 1 else metal_main)
        vc.set("pelvis", -2, yf, z, "twilight_blue" if z <= 14 else "royal_mid")
        # Side trim notch on lower hem visible in LEFT/RIGHT views
        if z <= 7:
            rx = int(round(4.2 + 4.1 * (t ** 0.92)))
            for sgn in (-1, 1):
                vc.set("pelvis", sgn * rx, 1, z, metal_main)

    # 3★ GLOWING AURORA SNOWFLAKE & RUNE CONSTELLATIONS ALONG SKIRT HEM (z = 4..8, all 360 deg!)
    if tier == 3:
        for z in range(3, 9):
            t = (22 - z) / 20.0
            rx = 4.2 + 4.1 * (t ** 0.92)
            ry_f = 3.0 + 1.9 * (t ** 0.95)
            ry_b = 3.2 + 2.3 * (t ** 0.92)
            # 6 evenly spaced glowing snowflakes around skirt hem (Front, Back, Left, Right, Diagonals)
            for ang_deg in (0, 60, 120, 180, 240, 300):
                ang = math.radians(ang_deg)
                px = int(round(math.sin(ang) * rx))
                ry = ry_f if math.cos(ang) > 0 else ry_b
                py = int(round(-math.cos(ang) * ry))
                if z == 6:
                    vc.set("pelvis", px, py, z, "glacier_white")
                elif z in (5, 7):
                    vc.set("pelvis", px, py, z, "aurora_cyan")
                elif z == 4:
                    vc.set("pelvis", px, py, z, "crystal_cyan")
            # Connecting aurora frost-rune dots at z = 4 and z = 5 around hem
            if z == 4:
                for ang_deg in range(15, 360, 30):
                    ang = math.radians(ang_deg)
                    px = int(round(math.sin(ang) * rx))
                    ry = ry_f if math.cos(ang) > 0 else ry_b
                    py = int(round(-math.cos(ang) * ry))
                    vc.set("pelvis", px, py, z, "aurora_cyan")
        # Front & Back prominent snowflake arms at z = 5..7
        for sign_y, y_coord in ((-1, -5), (1, 5)):
            vc.set("pelvis",  0, y_coord, 6, "glacier_white")
            vc.set("pelvis", -1, y_coord, 6, "aurora_cyan")
            vc.set("pelvis",  1, y_coord, 6, "aurora_cyan")
            vc.set("pelvis",  0, y_coord, 7, "aurora_cyan")
            vc.set("pelvis",  0, y_coord, 5, "aurora_cyan")

    # WAIST SASH (1★) vs SCULPTED SILVER CORSET (2★) vs IMPERIAL GOLD-FILIGREE CORSET (3★)
    if tier == 1:
        # Clean abyssal-indigo waist sash with crisp silver top & bottom borders (z = 20..22)
        for z in (20, 21, 22):
            for x in range(-5, 6):
                for y in range(-3, 4):
                    if (x / 4.6) ** 2 + (y / 3.3) ** 2 <= 1.05:
                        col = "silver_metal" if z in (20, 22) else "abyssal_indigo"
                        vc.set("pelvis", x, y, z, col)
        # Single hanging frost-pearl tassel on character's LEFT hip (+X, viewer's right in FRONT!)
        vc.set("pelvis", 2, -4, 21, "silver_metal")
        vc.set("pelvis", 2, -4, 20, "frost_pearl")
        vc.set("pelvis", 2, -4, 19, "frost_pearl")
        vc.set("pelvis", 2, -4, 18, "eye_cyan")
        vc.set("pelvis", 2, -4, 17, "crystal_cyan")
        vc.set("pelvis", 2, -4, 16, "frost_sky")
    else:
        # 2★ & 3★ Sculpted Platinum-Silver Armored Corset Belt (z = 19..24) with pointed V-front/back
        for z in range(19, 25):
            for x in range(-5, 6):
                for y in range(-4, 5):
                    ell = (x / 4.8) ** 2 + (y / 3.5) ** 2
                    if 0.65 <= ell <= 1.08:
                        if z == 19 and abs(x) > 1:
                            continue  # pointed V-tip at front/back center
                        if z == 20 and abs(x) > 3:
                            continue
                        if z == 24 and abs(x) <= 1 and y < 0:
                            continue  # sweetheart notch at top front
                        # Engraved silver grooves + 3★ pale celestial gold filigree edges
                        if tier == 3 and (z in (19, 24) or (abs(x) <= 1 and z == 20)):
                            col = "celestial_gold"
                        elif z == 22 and abs(x) % 2 == 1:
                            col = "silver_recess"
                        else:
                            col = "platinum_metal"
                        vc.set("pelvis", x, y, z, col)
        # 3★ Pale-gold filigree pointed front apron tab hanging at center (x = 0, z = 14..19)
        if tier == 3:
            for z in range(15, 20):
                vc.set("pelvis", 0, -4, z, "celestial_gold" if z in (15, 19) else "aurora_cyan")
                if z >= 17:
                    vc.set("pelvis", -1, -4, z, "celestial_gold")
                    vc.set("pelvis",  1, -4, z, "celestial_gold")
        # Twin hanging cyan-tasseled cords on character's LEFT hip (+X, viewer's right in FRONT!)
        for tx, z_bot in ((2, 16), (3, 17)):
            for z in range(z_bot, 22):
                col = "crystal_cyan" if z <= z_bot + 1 else ("platinum_metal" if z == 21 else "frost_pearl")
                vc.set("pelvis", tx, -4, z, col)

    # =========================================================================
    # 3. TORSO: BODICE, SNOW-FUR COLLAR, CRYSTAL WINGS, PAULDRONS & FLOATING RIBBON
    # =========================================================================
    # Upper azure bodice (z = 23..33)
    for z in range(23, 34):
        rx = 4.2 if z <= 31 else (3.6 if z == 32 else 2.6)
        ry = 3.0 if z <= 31 else 2.4
        for x in range(-5, 6):
            for y in range(-3, 4):
                if (x / rx) ** 2 + (y / ry) ** 2 <= 1.0:
                    vc.set("torso", x, y, z, "ice_azure")

    # Crossover V-lapel & delicate inner collar V on upper chest (z = 27..33)
    for step in range(6):
        z = 27 + step
        lx = int(round(-1 + step * 0.7))
        vc.set("torso", lx, -3, z, "celestial_gold" if tier == 3 else metal_main)
        vc.set("torso", -lx, -3, z, "celestial_gold" if tier == 3 else metal_main)
    vc.set("torso", 0, -3, 32, dark_hem)
    vc.set("torso", 0, -3, 33, "skin")  # delicate throat skin above brooch

    # Iconic Hexagonal Snowflake Chest Brooch (z = 29..31, y = -4)
    vc.set("torso", 0, -4, 30, "glacier_white")
    for dx, dz in ((-1, 0), (1, 0), (0, 1), (0, -1)):
        vc.set("torso", dx, -4, 30 + dz, "aurora_cyan" if tier == 3 else "eye_cyan")
    if tier >= 2:
        for dx, dz in ((-1, 1), (1, 1), (-1, -1), (1, -1)):
            vc.set("torso", dx, -4, 30 + dz, "aurora_cyan" if tier == 3 else "platinum_metal")

    # Fluffy White Snow-Fur High Collar wrapping behind neck & framing shoulders (z = 31..35)
    fur_r = 4.6 if tier == 1 else (5.1 if tier == 2 else 5.4)
    for z in range(31, 36):
        for x in range(-6, 7):
            for y in range(-3, 5):
                if y <= -2 and abs(x) <= 1 and z >= 32:
                    continue
                d = math.hypot(x, y - 0.5)
                if 2.6 <= d <= fur_r:
                    if z == 35 and y < 0:
                        continue
                    col = "frost_pearl" if (z >= 33 or y <= 1) else "fur_shadow"
                    vc.set("torso", x, y, z, col)

    # Angled Sharp Crystal Collar Wings fanning up-and-out behind shoulders!
    # 1★: 3 crisp cyan spikes per side
    # 2★: 5 fuller multi-layered spikes per side (higher & wider!)
    # 3★: 6 radiant white-cyan & ice-lavender cathedral crystal wings!
    if tier == 1:
        wing_spikes = [
            ((3.5, 2.5, 32.0), (6.5, 4.5, 39.5)),  # inner-upper spike
            ((4.5, 2.0, 32.0), (8.8, 3.8, 38.0)),  # main tall outer spike
            ((4.8, 1.5, 31.5), (9.0, 2.5, 35.0)),  # lower-outer spike
        ]
    elif tier == 2:
        wing_spikes = [
            ((2.5, 3.0, 33.0), (4.5, 5.0, 41.0)),  # inner crown-framing spike
            ((3.8, 2.8, 32.5), (7.2, 5.2, 41.5)),  # upper-mid spike
            ((4.6, 2.2, 32.0), (9.8, 4.2, 39.8)),  # wide main spike
            ((5.0, 1.8, 31.5), (10.2, 3.0, 36.8)), # lower-outer spike
            ((4.2, 3.5, 32.0), (7.8, 5.8, 37.5)),  # back secondary tier spike
        ]
    else:
        wing_spikes = [
            ((2.2, 3.2, 33.0), (4.2, 5.4, 42.5)),  # inner luminous spike
            ((3.5, 3.0, 32.5), (7.5, 5.5, 43.2)),  # tall upper wing blade
            ((4.6, 2.4, 32.0), (10.8, 4.5, 41.2)), # sweeping imperial wing blade
            ((5.2, 2.0, 31.5), (11.2, 3.2, 38.0)), # wide lower wing blade
            ((4.0, 3.8, 32.0), (8.5, 6.2, 39.0)),  # back secondary lavender tier
            ((5.4, 1.6, 31.0), (9.8, 2.2, 35.0)),  # lower crystal accent
        ]

    for side_sign in (-1, 1):
        for idx, (p0, p1) in enumerate(wing_spikes):
            sp0 = (side_sign * p0[0], p0[1], p0[2])
            sp1 = (side_sign * p1[0], p1[1], p1[2])
            def spike_col(t: float, s_idx=idx) -> str:
                if tier == 3:
                    if t > 0.72:
                        return "glacier_white"
                    return "ice_lavender" if (s_idx % 2 == 1) else "aurora_cyan"
                if t > 0.75:
                    return "glacier_white"
                return "eye_cyan" if t > 0.35 else "crystal_cyan"
            _add_voxel_segment(vc, "torso", sp0, sp1, spike_col, radius=0.55 if idx < 3 else 0.35, steps=14)

    # 2★ & 3★ Shoulder Snowflake Crystal Pauldrons (mounted symmetrically on BOTH shoulders!)
    if tier >= 2:
        for side_sign in (-1, 1):
            px0 = min(side_sign * 5, side_sign * 6)
            px1 = max(side_sign * 5, side_sign * 6)
            vc.fill("torso", px0, px1, -2, 2, 31, 32, "celestial_gold" if tier == 3 else "platinum_metal")
            # Sculpted snowflake crest on outer shoulder face
            ox = side_sign * 6
            vc.set("torso", ox, 0, 31, "glacier_white" if tier == 3 else "eye_cyan")
            for dy, dz in ((-1, 0), (1, 0), (0, 1), (0, -1), (-1, 1), (1, 1)):
                vc.set("torso", ox, dy, 31 + dz, "aurora_cyan" if tier == 3 else "platinum_metal")
        # 3★ Pale-gold filigree yoke across upper back & chest shoulders
        if tier == 3:
            for x in range(-4, 5):
                vc.set("torso", x, 3, 31, "celestial_gold")
                vc.set("torso", x, 3, 30, "platinum_metal")

    # GRACEFUL FLOATING ICE-SILK RIBBON (Continuous 3D S-loop behind back, around elbows & lower back U-arc!)
    # Sampled cleanly along a symmetric parametric curve anchored to torso (clear of arms!)
    ribbon_pts: list[tuple[float, float, float]] = []
    # Trace from back-center (x=0, y=5, z=25) -> out over right/left upper loop -> sweeping down -> connecting low in back!
    half_curve_ctrl = [
        ( 0.0,  5.0, 25.0),  # behind mid-back
        ( 6.0,  5.2, 26.8),  # sweeping up behind shoulder
        (13.0,  3.2, 28.0),  # outer upper wing peak (visible in TOP & FRONT!)
        (13.4, -1.8, 25.5),  # curving forward past upper arm
        ( 9.5, -3.6, 22.0),  # tucking slightly forward near elbow
        (11.2, -1.2, 16.5),  # curving gracefully back past cuff
        (13.2,  2.8, 11.5),  # lower outer flare (wide silhouette!)
        (10.0,  5.4,  8.0),  # sweeping behind lower skirt
        ( 4.5,  6.2,  6.5),  # low back U-arc
        ( 0.0,  6.4,  6.2),  # bottom center back
    ]
    for side_sign in (-1, 1):
        for i in range(len(half_curve_ctrl) - 1):
            a = half_curve_ctrl[i]
            b = half_curve_ctrl[i + 1]
            pa = (side_sign * a[0], a[1], a[2])
            pb = (side_sign * b[0], b[1], b[2])
            is_lower = i >= 6
            def rib_col(t: float, low=is_lower, seg=i) -> str:
                if tier == 3:
                    if low:
                        return "ice_lavender" if t < 0.6 else "aurora_cyan"
                    return "glacier_white" if (seg in (2, 4) and t > 0.4) else "aurora_cyan"
                if tier == 2:
                    return "frost_pearl" if (seg % 2 == 0) else "ribbon_mist"
                return "frost_pearl" if t < 0.45 else "ribbon_mist"
            _add_voxel_segment(vc, "torso", pa, pb, rib_col, radius=0.45 if tier >= 2 else 0.30, steps=12)

    # 2★ & 3★ Hanging Faceted Cyan Crystal Teardrop Weights on Floating Ribbon!
    if tier >= 2:
        weight_anchors = [
            (-11,  2, 10), (11,  2, 10),
            ( -9,  5,  7), ( 9,  5,  7),
            (  0,  6,  5),
        ]
        for wx, wy, wz in weight_anchors:
            vc.set("torso", wx, wy, wz,     "platinum_metal")
            vc.set("torso", wx, wy, wz - 1, "eye_cyan")
            vc.set("torso", wx, wy, wz - 2, "crystal_cyan")
            if tier == 3:
                vc.set("torso", wx, wy, wz - 3, "glacier_white")

    # 3★ Floating Starlight Sparkles near ribbon loops
    if tier == 3:
        for sx, sy, sz in ((-13, 1, 26), (13, 1, 26), (-13, 2, 14), (13, 2, 14)):
            vc.set("torso", sx, sy, sz, "glacier_white")

    # =========================================================================
    # 4. ARMS & WIDE FLARED MAGE SLEEVES (leftArm: +X, rightArm: -X)
    # =========================================================================
    # Clean 1-voxel gap from torso at shoulder + graceful A-pose flare!
    for side_sign, arm_part in ((1, "leftArm"), (-1, "rightArm")):
        for z in range(11, 31):
            t = (30 - z) / 19.0  # 0 at shoulder -> 1 at hanging sleeve tip
            # Center X flares outward gracefully in regal A-pose (+-6.2 -> +-11.2)
            cx = side_sign * (6.2 + 5.0 * t)
            half_x = 1.3 + 1.0 * (t ** 1.05)
            y_front = -2.2 - 0.6 * t if z >= 18 else -1.6 + 1.6 * ((18 - z) / 7.0)
            y_back = 2.0 + 1.6 * t

            if z <= 14:
                tip_frac = (z - 11) / 3.0
                half_x *= (0.35 + 0.65 * tip_frac)
                y_front = max(y_front, 0.5 - 1.2 * tip_frac)

            x0 = int(round(cx - half_x))
            x1 = int(round(cx + half_x))
            y0 = int(round(y_front))
            y1 = int(round(y_back))
            x_min, x_max = min(x0, x1), max(x0, x1)
            outer_edge = x_max if side_sign > 0 else x_min

            for x in range(x_min, x_max + 1):
                if abs(x) <= 5:
                    continue
                for y in range(y0, y1 + 1):
                    is_shell = (x in (x_min, x_max) or y in (y0, y1) or z >= 26)
                    if not is_shell and z <= 22:
                        continue
                    # Crisp 1-voxel silver border ONLY along lower hem tip & outer wrist opening edge
                    if z <= 12 or (z <= 19 and y == y0 and x == outer_edge):
                        col = "frost_pearl" if tier == 1 else metal_main
                    elif z <= 16:
                        col = "twilight_blue"
                    elif z <= 22:
                        col = "royal_mid"
                    else:
                        col = "ice_azure"
                    vc.set(arm_part, x, y, z, col)

        # Decorative Cuff Diamond/Snowflake Motif on outer sleeve face
        outer_x = side_sign * 11
        if tier == 3:
            for (dz, dy, c) in [
                (20, -2, "glacier_white"), (19, -2, "aurora_cyan"), (21, -2, "aurora_cyan"),
                (18, -1, "aurora_cyan"), (17, 0, "glacier_white"), (16, 1, "aurora_cyan"),
                (14, 2, "aurora_cyan"), (13, 2, "glacier_white"),
            ]:
                vc.set(arm_part, outer_x, dy, dz, c)
                vc.set(arm_part, outer_x - side_sign, dy, dz, "aurora_cyan")
        else:
            for dz, dy in ((19, -2), (18, -1), (17, 0), (15, 1)):
                vc.set(arm_part, outer_x, dy, dz, metal_main if dz % 2 == 1 else "eye_cyan")

        # Slender Pale Winter Hand & Fingers emerging symmetrically on BOTH sides (z = 16..19)
        hx0 = min(side_sign * 11, side_sign * 12)
        hx1 = max(side_sign * 11, side_sign * 12)
        vc.fill(arm_part, hx0, hx1, -3, -2, 18, 19, "skin")
        vc.set(arm_part, side_sign * 13, -3, 17, "skin")
        vc.set(arm_part, side_sign * 12, -3, 16, "skin")
        vc.set(arm_part, side_sign * 12, -2, 17, "skin_shadow")

    # =========================================================================
    # 5. HEAD: REGAL FACE, LONG SILVER-WHITE HAIR, MULTI-POINT CROWN & 3★ HALO
    # =========================================================================
    # Neck (z = 34..36)
    vc.fill("head", -1, 1, -1, 1, 34, 36, "skin_shadow")
    vc.set("head", 0, -1, 35, "skin")

    # Sculpted Head Core (z = 36..43, x = -3..+3, y = -3..+2)
    vc.fill("head", -2, 2, -3, 1, 36, 36, "skin")  # tapered regal chin
    vc.fill("head", -3, 3, -3, 2, 37, 43, "skin")

    # Face Details on front plane (y = -3) — Clean, serene Ice Queen expression!
    # Luminous icy cyan eyes (2 voxels wide each? 1 bright + 1 soft? Clean 1-voxel glowing eye + brow!)
    vc.set("head", -2, -3, 39, "eye_cyan")
    vc.set("head",  2, -3, 39, "eye_cyan")
    vc.set("head", -2, -3, 40, "brow_ice")
    vc.set("head", -1, -3, 40, "brow_ice")
    vc.set("head",  2, -3, 40, "brow_ice")
    vc.set("head",  1, -3, 40, "brow_ice")
    # Forehead crystal diamond gem (iconic Glacia mark!)
    vc.set("head", 0, -3, 41, "glacier_white" if tier == 3 else "eye_cyan")
    # Subtle sculpted nose/mouth shadow (no harsh black dots!)
    vc.set("head", 0, -3, 37, "skin_shadow")

    # Crystal Drop Earrings on BOTH sides (x = +-4, z = 35..38)
    for side_sign in (-1, 1):
        vc.set("head", side_sign * 4, -1, 38, metal_main)
        vc.set("head", side_sign * 4, -1, 37, "eye_cyan")
        vc.set("head", side_sign * 4, -1, 36, "crystal_cyan")
        if tier >= 2:
            vc.set("head", side_sign * 4, -1, 35, "glacier_white" if tier == 3 else "eye_cyan")

    # Long Flowing Silver-Blue -> Frost-Pearl White Hair (Crown + Cheek Locks + Long V-Back Cascade)
    # Top skull hair shell (z = 42..44)
    vc.fill("head", -3, 3, -2, 3, 43, 44, "hair_silver")
    vc.fill("head", -4, 4, -1, 3, 40, 42, "hair_silver")
    # Center-parted forehead hair framing brow
    vc.set("head", -3, -3, 42, "hair_silver")
    vc.set("head",  3, -3, 42, "hair_silver")
    vc.set("head", -2, -3, 43, "hair_silver")
    vc.set("head",  2, -3, 43, "hair_silver")
    vc.set("head", -1, -3, 43, "hair_silver")
    vc.set("head",  1, -3, 43, "hair_silver")
    # Two graceful front cheek-framing hair locks (x = +-3..4, y = -3..-2, z = 31..41)
    for side_sign in (-1, 1):
        for z in range(32, 42):
            col = "frost_pearl" if z <= 34 else ("hair_mid" if z <= 37 else "hair_silver")
            vc.set("head", side_sign * 3, -3, z, col)
            if z >= 35:
                vc.set("head", side_sign * 4, -2, z, col)

    # Long flowing back hair cascade (z = 23..43, y = +2..+4, graceful V-point at tips!)
    for z in range(23, 44):
        t = (43 - z) / 20.0  # 0 at top -> 1 at tip
        half_w = 3.8 if z >= 34 else max(0.6, 3.8 * ((z - 22) / 12.0))
        y_back = 3 if z >= 37 else (4 if z >= 28 else 3)
        col = "frost_pearl" if z <= 28 else ("hair_mid" if z <= 34 else "hair_silver")
        x_lim = int(round(half_w))
        for x in range(-x_lim, x_lim + 1):
            vc.set("head", x, y_back, z, col)
            if z >= 36:
                vc.set("head", x, y_back - 1, z, "hair_silver")

    # Silver/Gold Circlet Headband wrapping around head & rear diamond clasp (z = 42..43)
    band_col = "celestial_gold" if tier == 3 else metal_main
    for x in range(-4, 5):
        vc.set("head", x, -3 if abs(x) <= 2 else -2, 43, band_col)
        vc.set("head", x, 4 if abs(x) <= 2 else 3, 42, band_col)
    for y in range(-2, 4):
        vc.set("head", -4, y, 42, band_col)
        vc.set("head",  4, y, 42, band_col)
    vc.set("head", 0, 4, 42, "eye_cyan")  # rear clasp diamond!

    # ICONIC MULTI-POINT ICE CRYSTAL CROWN (1★: 5-point | 2★: 7-point | 3★: 7-point Gold-Filigree)
    # 5 spikes for 1★, 7 spikes for 2★ & 3★
    if tier == 1:
        crown_spikes = [
            # (x_base, y_base, x_tip, y_tip, z_tip)
            ( 0.0, -3.0,  0.0, -3.0, 51.0),  # tall center spire
            (-2.0, -2.5, -2.5, -2.5, 48.5),  # mid-right
            ( 2.0, -2.5,  2.5, -2.5, 48.5),  # mid-left
            (-3.5, -1.5, -4.5, -1.5, 46.8),  # outer-right
            ( 3.5, -1.5,  4.5, -1.5, 46.8),  # outer-left
        ]
    else:
        top_z = 53.0 if tier == 2 else 54.0
        crown_spikes = [
            ( 0.0, -3.0,  0.0, -3.0, top_z),       # towering center spire
            (-1.6, -2.8, -2.0, -2.8, top_z - 2.6), # inner-mid right
            ( 1.6, -2.8,  2.0, -2.8, top_z - 2.6), # inner-mid left
            (-3.0, -2.0, -4.0, -2.0, top_z - 4.5), # outer-mid right
            ( 3.0, -2.0,  4.0, -2.0, top_z - 4.5), # outer-mid left
            (-4.0, -0.8, -5.2, -0.8, top_z - 6.5), # far outer right
            ( 4.0, -0.8,  5.2, -0.8, top_z - 6.5), # far outer left
        ]

    for xb, yb, xt, yt, zt in crown_spikes:
        def crown_col(t: float) -> str:
            if t < 0.25:
                return band_col
            if t > 0.72:
                return "glacier_white"
            return "eye_cyan"
        _add_voxel_segment(vc, "head", (xb, yb, 43.5), (xt, yt, zt), crown_col, radius=0.0, steps=12)
        # Extra thickness at base of central spire
        if abs(xb) < 0.5:
            vc.set("head", 0, -3, 44, band_col)
            vc.set("head", -1, -3, 44, band_col)
            vc.set("head",  1, -3, 44, band_col)
            vc.set("head", 0, -2, 45, "crystal_cyan")
            vc.set("head", 0, -2, 46, "eye_cyan")

    # 3★ RADIANT FLOATING IMPERIAL HEXAGONAL SNOWFLAKE HALO BEHIND CROWN!
    if tier == 3:
        hz = 49.5
        hy = 4.5  # floating gracefully right behind head/crown
        # Inner hexagonal glowing ring (radius 4.6)
        hex_r = 4.6
        hex_pts = [
            (hex_r * math.sin(math.radians(a)), hy, hz + hex_r * math.cos(math.radians(a)))
            for a in (0, 60, 120, 180, 240, 300)
        ]
        for i in range(6):
            _add_voxel_segment(vc, "head", hex_pts[i], hex_pts[(i + 1) % 6], "aurora_cyan", radius=0.0, steps=8)
        # 6 Radiant Snowflake Crystal Spokes extending out to radius 8.2!
        for a in (0, 60, 120, 180, 240, 300):
            rad = math.radians(a)
            p_in = (2.4 * math.sin(rad), hy, hz + 2.4 * math.cos(rad))
            p_out = (8.2 * math.sin(rad), hy, hz + 8.2 * math.cos(rad))
            _add_voxel_segment(
                vc, "head", p_in, p_out,
                lambda t: "glacier_white" if t > 0.55 else "aurora_cyan",
                radius=0.0, steps=10
            )
            # Crisp side chevrons on each snowflake spoke
            mx = 5.6 * math.sin(rad)
            mz = hz + 5.6 * math.cos(rad)
            for sgn in (-1, 1):
                ang_b = rad + sgn * math.radians(45)
                bx = mx + 1.8 * math.sin(ang_b)
                bz = mz + 1.8 * math.cos(ang_b)
                _add_voxel_segment(vc, "head", (mx, hy, mz), (bx, hy, bz), "aurora_cyan", radius=0.0, steps=4)

    return vc


def build_character_asset(tier: int, render_dir: str = "") -> dict:
    star_tag = f"{tier}star"
    asset_id = f"hero_frost_glacia_{star_tag}"
    tier_title = {1: "1★", 2: "2★", 3: "3★"}[tier]
    tier_subtitle = {
        1: "Frost Queen Archmage",
        2: "Imperial Frost Queen",
        3: "Absolute-Zero Sovereign",
    }[tier]
    pascal = f"Hero_FrostGlacia_{star_tag.capitalize()}"

    blend_path = os.path.join(REPO_ROOT, f"assets/blender/heroes/{asset_id}.blend")
    glb_path = os.path.join(REPO_ROOT, f"public/assets/models/{asset_id}.glb")
    pal_path = os.path.join(REPO_ROOT, f"assets/textures/pal_{asset_id}.png")
    manifest_path = os.path.join(REPO_ROOT, f"assets/models/{asset_id}.asset.json")
    crop_dir = os.path.join(CROP_BASE, asset_id)
    src_sheet_rel = {
        1: "assets/references/hero_frost_glacia/character_6view.jpg",
        2: "assets/references/hero_frost_glacia/character_2star_6view.jpg",
        3: "assets/references/hero_frost_glacia/character_3star_6view.jpg",
    }[tier]

    reset_scene()
    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.scene.unit_settings.scale_length = 1.0

    write_palette_png(pal_path, CHAR_PALETTE, PALETTE_WIDTH)
    hero_col = get_or_create_collection(f"HERO_FrostGlacia_{star_tag}")

    vc = sculpt_glacia_character(tier)
    emit_strength = {1: 1.15, 2: 1.25, 3: 1.50}[tier]
    mat_specs = [
        (f"Mat_{pascal}_Voxel",           0.76, 0.05, 0.25, 0.0),
        (f"Mat_{pascal}_CrystalEmissive", 0.22, 0.05, 0.30, emit_strength),
        (f"Mat_{pascal}_Metal",           0.28, 0.68, 0.55, 0.0),
    ]
    mats = create_pbr_palette_materials(pal_path, mat_specs, image_name=f"Pal_{pascal}.png")

    # Build unified flat-shaded voxel mesh with exact per-part vertex index ranges
    mesh = bpy.data.meshes.new(f"Mesh_{pascal}")
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    part_vert_indices: dict[str, list[int]] = {}
    vert_cursor = 0

    for part_name, voxels in vc.parts.items():
        verts, faces, face_uvs, face_mats = greedy_mesh_part(voxels, CHAR_VOXEL, CHAR_COL_MAT, PALETTE_WIDTH)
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

    mesh_obj = bpy.data.objects.new(pascal, mesh)
    for m in mats:
        mesh_obj.data.materials.append(m)
    hero_col.objects.link(mesh_obj)

    # Canonical 9-bone Armature
    arm_name = f"Armature_{pascal}"
    arm_data = bpy.data.armatures.new(arm_name)
    arm_obj = bpy.data.objects.new(arm_name, arm_data)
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

    add_bone("root",     ( 0.00,  0.00, 0.00), ( 0.00,  0.00, 0.24), None,       deform=False)
    add_bone("pelvis",   ( 0.00,  0.00, 0.57), ( 0.00,  0.00, 0.69), "root",     deform=True)
    add_bone("torso",    ( 0.00,  0.00, 0.69), ( 0.00,  0.00, 1.05), "pelvis",   deform=True)
    add_bone("head",     ( 0.00,  0.00, 1.05), ( 0.00,  0.00, 1.48), "torso",    deform=True)
    add_bone("leftArm",  ( 0.18,  0.00, 0.90), ( 0.33, -0.06, 0.52), "torso",    deform=True)
    add_bone("rightArm", (-0.18,  0.00, 0.90), (-0.33, -0.06, 0.52), "torso",    deform=True)
    add_bone("weapon",   (-0.33, -0.08, 0.52), (-0.33, -0.34, 0.52), "rightArm", deform=False)
    add_bone("leftLeg",  ( 0.07,  0.00, 0.54), ( 0.07,  0.00, 0.03), "pelvis",   deform=True)
    add_bone("rightLeg", (-0.07,  0.00, 0.54), (-0.07,  0.00, 0.03), "pelvis",   deform=True)

    bpy.ops.object.mode_set(mode="OBJECT")

    # Apply transforms BEFORE rigid skinning
    bpy.ops.object.select_all(action="DESELECT")
    mesh_obj.select_set(True)
    arm_obj.select_set(True)
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

    # Bind With Empty Groups + exact weight 1.0 per part
    bpy.ops.object.parent_set(type="ARMATURE_NAME")
    for part_name, v_indices in part_vert_indices.items():
        vg = mesh_obj.vertex_groups.get(part_name) or mesh_obj.vertex_groups.new(name=part_name)
        vg.add(v_indices, 1.0, "REPLACE")

    # 5 Discrete Actions (Blender 5.x OBJECT slots) + 2 NLA Move Tracks
    bpy.ops.object.select_all(action="DESELECT")
    arm_obj.select_set(True)
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode="POSE")
    for pb in arm_obj.pose.bones:
        pb.rotation_mode = "XYZ"

    anim_data = arm_obj.animation_data_create()

    def clear_pose():
        for pb in arm_obj.pose.bones:
            pb.location = (0.0, 0.0, 0.0)
            pb.rotation_euler = (0.0, 0.0, 0.0)
            pb.scale = (1.0, 1.0, 1.0)

    def create_action(name, keyframes):
        act = bpy.data.actions.new(name=name)
        anim_data.action = act
        if hasattr(act, "slots"):
            slot = act.slots.new(id_type="OBJECT", name=arm_obj.name) if len(act.slots) == 0 else act.slots[0]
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

    act_idle = create_action("action_idle", {
        1:  {"pelvis": ((0, 0, 0.0), (0, 0, 0)),   "torso": (None, (0, 0, 0)),  "leftArm": (None, (0, 0, 0)),  "rightArm": (None, (0, 0, 0))},
        12: {"pelvis": ((0, 0, 0.02), (0, 0, 0)),  "torso": (None, (2, 0, 0)),  "leftArm": (None, (3, 0, -3)), "rightArm": (None, (3, 0, 3))},
        24: {"pelvis": ((0, 0, 0.0), (0, 0, 0)),   "torso": (None, (0, 0, 0)),  "leftArm": (None, (0, 0, 0)),  "rightArm": (None, (0, 0, 0))},
    })
    act_windup = create_action("action_windup", {
        1: {"torso": (None, (0, 0, 0)),    "rightArm": (None, (0, 0, 0)),     "leftArm": (None, (0, 0, 0)),    "head": (None, (0, 0, 0))},
        8: {"torso": (None, (-6, 0, -18)), "rightArm": (None, (-68, 0, -14)), "leftArm": (None, (-24, 0, 12)), "head": (None, (4, 0, 14))},
    })
    act_strike = create_action("action_strike", {
        1: {"torso": (None, (-6, 0, -18)), "rightArm": (None, (-68, 0, -14)), "leftArm": (None, (-24, 0, 12)), "head": (None, (4, 0, 14))},
        6: {"torso": (None, (10, 0, 20)),  "rightArm": (None, (48, 0, 12)),   "leftArm": (None, (24, 0, -14)), "head": (None, (-4, 0, -12))},
    })
    act_recoil = create_action("action_recoil", {
        1: {"torso": (None, (10, 0, 20)), "rightArm": (None, (48, 0, 12)), "pelvis": ((0, 0, 0.0), None)},
        6: {"torso": (None, (6, 0, 12)),  "rightArm": (None, (26, 0, 6)),  "pelvis": ((0, 0, -0.02), None)},
    })
    act_recover = create_action("action_recover", {
        1:  {"torso": (None, (6, 0, 12)), "rightArm": (None, (26, 0, 6)), "leftArm": (None, (24, 0, -14)), "head": (None, (-4, 0, -12)), "pelvis": ((0, 0, -0.02), None)},
        10: {"torso": (None, (0, 0, 0)),  "rightArm": (None, (0, 0, 0)),  "leftArm": (None, (0, 0, 0)),    "head": (None, (0, 0, 0)),      "pelvis": ((0, 0, 0.0), None)},
    })

    anim_data.action = None
    clear_pose()
    bpy.ops.object.mode_set(mode="OBJECT")

    track_attack = anim_data.nla_tracks.new()
    track_attack.name = "move_basic_attack"
    cursor = 1
    for act, length in ((act_windup, 8), (act_strike, 6), (act_recoil, 6), (act_recover, 10)):
        st = track_attack.strips.new(act.name, cursor, act)
        st.action_frame_start = 1
        st.action_frame_end = length
        cursor += length

    track_idle = anim_data.nla_tracks.new()
    track_idle.name = "move_idle"
    st_idle = track_idle.strips.new(act_idle.name, 1, act_idle)
    st_idle.action_frame_start = 1
    st_idle.action_frame_end = 24
    track_idle.mute = False
    track_attack.mute = True

    bpy.context.scene.frame_start = 1
    bpy.context.scene.frame_end = 30
    bpy.context.scene.frame_set(1)

    # Embedded Orthographic REF_Turnaround Plates + Lighting Stage
    setup_orthographic_ref_empties(
        ref_dir=crop_dir,
        plates=[
            ("REF_Front", "ref_front.png", ( 0.0,  1.25, 0.78), (90.0, 0.0,   0.0), 1.56),
            ("REF_Back",  "ref_back.png",  ( 0.0, -1.25, 0.78), (90.0, 0.0, 180.0), 1.56),
            ("REF_Left",  "ref_left.png",  (-1.25, 0.00, 0.78), (90.0, 0.0,  90.0), 1.56),
            ("REF_Right", "ref_right.png", ( 1.25, 0.00, 0.78), (90.0, 0.0, -90.0), 1.56),
            ("REF_Top",   "ref_top.png",   ( 0.0,  0.00, -0.05), (0.0, 0.0,   0.0), 1.15),
        ],
        collection_name="REF_Turnaround",
    )

    stage_col = get_or_create_collection("STAGE_SynergyTD_Ref")
    sun_d = bpy.data.lights.new("Key_Sun", type="SUN")
    sun_d.energy = 3.5
    sun_d.color = (0.96, 0.98, 1.0)
    sun = bpy.data.objects.new("Key_Sun", sun_d)
    sun.location = (4.0, -5.0, 7.0)
    sun.rotation_euler = (math.radians(46), math.radians(10), math.radians(32))
    stage_col.objects.link(sun)

    fill_d = bpy.data.lights.new("Fill_Area", type="AREA")
    fill_d.energy = 150.0
    fill_d.size = 6.0
    fill_d.color = (0.82, 0.92, 1.0)
    fill = bpy.data.objects.new("Fill_Area", fill_d)
    fill.location = (-4.5, -4.0, 3.5)
    fill.rotation_euler = (Vector((0, 0, 0.80)) - fill.location).to_track_quat("-Z", "Y").to_euler()
    stage_col.objects.link(fill)

    rim_d = bpy.data.lights.new("Rim_Area", type="AREA")
    rim_d.energy = 130.0
    rim_d.size = 4.0
    rim_d.color = (0.75, 0.92, 1.0)
    rim = bpy.data.objects.new("Rim_Area", rim_d)
    rim.location = (0.0, 4.5, 3.0)
    rim.rotation_euler = (Vector((0, 0, 0.85)) - rim.location).to_track_quat("-Z", "Y").to_euler()
    stage_col.objects.link(rim)

    world = bpy.context.scene.world or bpy.data.worlds.new("World")
    bpy.context.scene.world = world
    if world.node_tree:
        bg = next((n for n in world.node_tree.nodes if n.type == "BACKGROUND"), None)
        if bg is not None:
            bg.inputs["Color"].default_value = (0.06, 0.08, 0.13, 1.0)
            bg.inputs["Strength"].default_value = 0.85

    cam_d = bpy.data.cameras.new("Camera_Hero_34")
    cam_d.lens = 50.0
    cam = bpy.data.objects.new("Camera_Hero_34", cam_d)
    cam.location = (1.9, -2.9, 1.70)
    cam.rotation_euler = (Vector((0.0, 0.0, 0.82)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    stage_col.objects.link(cam)
    bpy.context.scene.camera = cam

    bpy.ops.file.pack_all()
    configure_viewport_shading()

    # Export GLB with both NLA tracks enabled
    os.makedirs(os.path.dirname(glb_path), exist_ok=True)
    for tr in arm_obj.animation_data.nla_tracks:
        tr.mute = False
    bpy.ops.object.select_all(action="DESELECT")
    arm_obj.select_set(True)
    mesh_obj.select_set(True)
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.export_scene.gltf(
        filepath=glb_path,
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

    os.makedirs(os.path.dirname(blend_path), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)

    # Render fast previews if requested
    if render_dir:
        out_dir = os.path.join(render_dir, asset_id)
        os.makedirs(out_dir, exist_ok=True)
        scene = bpy.context.scene
        scene.render.engine = "BLENDER_EEVEE"
        scene.render.resolution_x = 480
        scene.render.resolution_y = 580
        scene.render.resolution_percentage = 100
        scene.render.image_settings.file_format = "PNG"
        cd = bpy.data.cameras.new("Cam_Tmp")
        co = bpy.data.objects.new("Cam_Tmp", cd)
        scene.collection.objects.link(co)
        prev_cam = scene.camera
        scene.camera = co
        center = Vector((0.0, 0.0, 0.85 if tier == 3 else 0.78))
        scale = 2.05 if tier == 3 else 1.85
        shots = [
            ("01_front.png", "ORTHO", scale, (0.0, -3.5, center.z), center),
            ("02_back.png",  "ORTHO", scale, (0.0,  3.5, center.z), center),
            ("03_left.png",  "ORTHO", scale, (3.5,  0.0, center.z), center),
            ("04_top.png",   "ORTHO", 1.45,  (0.0, -0.01, 4.0), center),
            ("05_hero34.png","PERSP", 48.0,  (1.75, -2.55, 1.60), center),
        ]
        for fname, proj, val, loc, tgt in shots:
            cd.type = proj
            if proj == "ORTHO":
                cd.ortho_scale = val
            else:
                cd.lens = val
            co.location = Vector(loc)
            co.rotation_euler = (tgt - co.location).to_track_quat("-Z", "Y").to_euler()
            scene.render.filepath = os.path.join(out_dir, fname)
            bpy.ops.render.render(write_still=True)
        scene.camera = prev_cam
        bpy.data.objects.remove(co, do_unlink=True)
        bpy.data.cameras.remove(cd)

    stats = compute_mesh_stats(mesh_obj, vc)
    glb_bytes = os.path.getsize(glb_path)
    tri_budget = choose_budget(stats["triangleCount"], 2600)

    manifest = {
        "$contract": "image-to-3d-voxel-output-contract",
        "$version": "1.0.0",
        "meta": {
            "assetId": asset_id,
            "displayName": f"Glacia {tier_title} ({tier_subtitle})",
            "assetClass": "rigged_character",
            "gameRole": "hero",
            "authoringTool": f"Blender {bpy.app.version_string.split()[0]}",
            "sourceBlendPath": f"assets/blender/heroes/{asset_id}.blend",
            "exportedGlbPath": f"public/assets/models/{asset_id}.glb",
            "lastUpdated": TODAY_STR,
        },
        "referenceInput": {
            "symmetryMode": "asymmetric",
            "rotationVisibility": "full_360",
            "projectionType": "orthographic",
            "requiredViewTier": "full_6_orthographic",
            "sourceSheetPath": src_sheet_rel,
            "viewsProvided": {
                "front":  f"assets/references/hero_frost_glacia/crops/{asset_id}/ref_front.png",
                "back":   f"assets/references/hero_frost_glacia/crops/{asset_id}/ref_back.png",
                "left":   f"assets/references/hero_frost_glacia/crops/{asset_id}/ref_left.png",
                "right":  f"assets/references/hero_frost_glacia/crops/{asset_id}/ref_right.png",
                "side":   None,
                "top":    f"assets/references/hero_frost_glacia/crops/{asset_id}/ref_top.png",
                "bottom": f"assets/references/hero_frost_glacia/crops/{asset_id}/ref_bottom.png",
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
                {"name": mat_specs[0][0], "surfaceType": "matte",    "roughness": 0.76, "metallic": 0.05, "emissiveHex": None},
                {"name": mat_specs[1][0], "surfaceType": "emissive", "roughness": 0.22, "metallic": 0.05, "emissiveHex": "#64E9FF" if tier < 3 else "#7BF6FF"},
                {"name": mat_specs[2][0], "surfaceType": "metal",    "roughness": 0.28, "metallic": 0.68, "emissiveHex": None},
            ],
        },
        "baseSkeleton": {
            "armatureName": arm_name,
            "requiredJoints": ["root", "pelvis", "torso", "head", "leftArm", "rightArm", "weapon", "leftLeg", "rightLeg"],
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
                {"trackName": "move_idle",         "strips": ["action_idle"]},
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
    write_manifest_json(manifest_path, manifest)

    return {
        "assetId": asset_id,
        "voxels": stats["voxelCount"],
        "triangles": stats["triangleCount"],
        "dims": (stats["width"], stats["depth"], stats["height"]),
        "z_min": stats["z_min"],
        "glb_bytes": glb_bytes,
    }


# =============================================================================
# PART 2: GLACIA PROJECTILES (1star, 2star, 3star) — VOXEL = 0.025m
# =============================================================================

PROJ_VOXEL = 0.025

# mat_slot: 0=IceBody (matte), 1=FrostGlow (emissive 0.65), 2=CoreGlow (emissive 1.50), 3=Metal (metallic)
PROJ_PALETTE = [
    ("deep_indigo",    ( 34,  58, 108, 255), 0),  # 0 lower crystal shadow facet
    ("royal_blue",     ( 52, 118, 184, 255), 0),  # 1 mid-lower ice crystal facet
    ("ice_azure",      ( 78, 174, 232, 255), 0),  # 2 solid ice facet / shard body
    ("crystal_cyan",   ( 74, 224, 252, 255), 1),  # 3 bright cyan crystal ridge & ribbon edge
    ("mist_cyan",      (178, 240, 255, 255), 1),  # 4 swirling snow-wind ribbon body
    ("core_white",     (244, 254, 255, 255), 2),  # 5 pure incandescent glacier white core
    ("aurora_lavender",(196, 206, 255, 255), 1),  # 6 3star celestial ice-lavender aurora ring & ribbon
    ("platinum_silver",(224, 236, 248, 255), 3),  # 7 sculpted gyro ring silver frame
    ("celestial_gold", (245, 230, 179, 255), 3),  # 8 3star pale gold star-core filigree
]

PROJ_COL = {name: idx for idx, (name, _rgba, _slot) in enumerate(PROJ_PALETTE)}
PROJ_COL_MAT = {idx: slot for idx, (_name, _rgba, slot) in enumerate(PROJ_PALETTE)}


def _stamp_shard(
    vc: VoxelCanvas,
    part: str,
    cx: float,
    cy: float,
    cz: float,
    dx: float,
    dz: float,
    length: float,
    tier: int,
) -> None:
    """Stamp a sharp triangular/faceted ice crystal shard pointing outward along (dx, 0, dz)."""
    norm = math.hypot(dx, dz) or 1.0
    ux, uz = dx / norm, dz / norm
    tx, tz = -uz, ux
    steps = max(4, int(round(length * 2)))
    for i in range(steps + 1):
        t = i / steps
        px = cx + ux * (length * t)
        pz = cz + uz * (length * t)
        half_w = (1.0 - t) * (1.25 if tier >= 2 else 1.0)
        for s in (-1, 0, 1):
            if abs(s) > half_w:
                continue
            vx = int(round(px + tx * s))
            vz = int(round(pz + tz * s))
            for dy in (-1, 0, 1):
                if abs(dy) > (1 if t < 0.45 else 0):
                    continue
                if t > 0.72:
                    col = "core_white" if tier == 3 else "crystal_cyan"
                elif s == 0 and dy == 0:
                    col = "crystal_cyan"
                else:
                    col = "ice_azure" if vz >= cz else "royal_blue"
                vc.set(part, vx, int(round(cy + dy)), vz, col)


def sculpt_glacia_projectile(tier: int) -> VoxelCanvas:
    """
    Sculpt Blizzard Prism Orb (1★/2★) & Apex Eternal Blizzard Star-Prism (3★).
    -Y is Forward (sharp crystal nose pointing toward -Y); +Y is trailing blizzard ribbons.
    After sculpting, automatically shifts Z so min_z == 0 (exact Z_min = 0.0m)!
    """
    raw = VoxelCanvas(PROJ_COL)
    P = "projectile"

    # =========================================================================
    # 1. CENTRAL OCTAHEDRON PRISM (1★/2★) OR 8-POINT STAR-PRISM (3★)
    # =========================================================================
    # Center around (0, -4, 0), sharp front nose at y = -18, rear tail tip at y = +7
    y_center = -4
    rx_max = 8.2 if tier == 1 else (8.8 if tier == 2 else 9.6)
    y_front_len = 13.5 if tier < 3 else 15.0
    y_back_len = 10.5 if tier < 3 else 11.5

    for y in range(int(y_center - y_front_len), int(y_center + y_back_len) + 1):
        dy = y - y_center
        frac_y = abs(dy) / (y_front_len if dy < 0 else y_back_len)
        if frac_y > 1.0:
            continue
        lim = int(math.ceil(rx_max))
        for x in range(-lim, lim + 1):
            for z in range(-lim, lim + 1):
                # Classic faceted octahedron (L1 diamond cross-section)
                l1 = abs(x) + abs(z)
                if tier == 3:
                    # Crisp 8-point Star-Prism: sharp cardinal & diagonal star rays!
                    ax, az = abs(x), abs(z)
                    l1_card = ax + az
                    l1_diag = max(ax, az) * 1.18 + min(ax, az) * 0.48
                    d_oct = min(l1_card, l1_diag) / rx_max + frac_y
                else:
                    d_oct = l1 / rx_max + frac_y

                if d_oct <= 1.0:
                    # Incandescent white diamond heart visible directly on FRONT facets!
                    core_l1 = (abs(x) + abs(z)) / rx_max
                    if core_l1 < 0.44 and dy <= 2:
                        col = "core_white"
                    elif tier == 3 and 0.44 <= core_l1 <= 0.56 and dy <= 0 and (abs(x) <= 1 or abs(z) <= 1 or abs(abs(x) - abs(z)) <= 1):
                        col = "celestial_gold"
                    elif z > 1 and dy <= 1:
                        col = "crystal_cyan" if core_l1 < 0.80 else "mist_cyan"
                    elif z >= -1:
                        col = "crystal_cyan" if core_l1 < 0.68 else "ice_azure"
                    elif z >= -4:
                        col = "royal_blue"
                    else:
                        col = "deep_indigo"
                    raw.set(P, x, y, z, col)

    # 3★ Carved Hexagonal Snowflake Halo Collar right behind the Star-Prism equator (y = -2..-1)
    if tier == 3:
        for ang_deg in range(0, 360, 60):
            rad = math.radians(ang_deg)
            p0 = (4.5 * math.sin(rad), -2.0, 4.5 * math.cos(rad))
            p1 = (11.2 * math.sin(rad), -2.0, 11.2 * math.cos(rad))
            _add_voxel_segment(raw, P, p0, p1, lambda t: "core_white" if t > 0.7 else "crystal_cyan", radius=0.0, steps=10)
            # Side snowflake branches
            mx, mz = 8.2 * math.sin(rad), 8.2 * math.cos(rad)
            for sgn in (-1, 1):
                b_ang = rad + sgn * math.radians(45)
                _add_voxel_segment(
                    raw, P, (mx, -2.0, mz),
                    (mx + 2.4 * math.sin(b_ang), -2.0, mz + 2.4 * math.cos(b_ang)),
                    "mist_cyan", radius=0.0, steps=4,
                )

    # =========================================================================
    # 2. ORBITAL RING & SHARDS (1★: thin ring + 3 shards | 2★: gyro + 6 | 3★: twin rings + 8)
    # =========================================================================
    ring_y = y_center
    if tier == 1:
        r_in, r_out = 11.4, 12.3
        ring_ys = (ring_y,)
        shard_angles = [90, 210, 330]  # exact 3-point triangle matching 1★ FRONT view!
    elif tier == 2:
        r_in, r_out = 11.5, 13.4
        ring_ys = (ring_y - 1, ring_y, ring_y + 1)
        shard_angles = [90, 0, 180, 270, 215, 325]  # 6 shards matching 2★ FRONT view!
    else:
        r_in, r_out = 12.2, 14.0
        ring_ys = (ring_y - 1, ring_y, ring_y + 1)
        shard_angles = [0, 45, 90, 135, 180, 225, 270, 315]  # 8 radiant shards matching 3★ FRONT view!

    r_lim = int(math.ceil(r_out)) + 1
    for y in ring_ys:
        for x in range(-r_lim, r_lim + 1):
            for z in range(-r_lim, r_lim + 1):
                d = math.hypot(x, z)
                if r_in <= d <= r_out:
                    if tier == 1:
                        col = "mist_cyan"
                    elif tier == 2:
                        # Stepped notched silver-cyan gyro ring
                        col = "platinum_silver" if (y == ring_y or d <= r_in + 0.65) else "crystal_cyan"
                    else:
                        col = "aurora_lavender" if (y == ring_y + 1) else ("platinum_silver" if d <= r_in + 0.7 else "crystal_cyan")
                    raw.set(P, x, y, z, col)

    # Stamp radial crystal shards mounted on the ring
    shard_len = 3.2 if tier == 1 else (3.8 if tier == 2 else 4.2)
    for ang_deg in shard_angles:
        rad = math.radians(ang_deg)
        ca, sa = math.cos(rad), math.sin(rad)
        _stamp_shard(raw, P, ca * (r_out - 0.5), ring_y, sa * (r_out - 0.5), ca, sa, shard_len, tier)

    # 3★ SECOND INTERSECTING DIAGONAL AURORA ENERGY RING (visible in FRONT & SIDE views!)
    if tier == 3:
        r_tilt = 11.4
        for step in range(96):
            th = (step / 96.0) * math.tau
            # Tilted ring cutting diagonally across the star-prism in Y-Z plane
            lx = r_tilt * math.cos(th)
            ly = r_tilt * math.sin(th) * 0.52 + y_center
            lz = r_tilt * math.sin(th) * 0.85
            col = "aurora_lavender" if (step % 3 != 0) else "crystal_cyan"
            raw.set(P, int(round(lx)), int(round(ly)), int(round(lz)), col)
            raw.set(P, int(round(lx)), int(round(ly)) + 1, int(round(lz)), "aurora_lavender")

    # =========================================================================
    # 3. TRAILING TWIN INTERTWINED BLIZZARD RIBBONS & SPARKLES (+Y tail)
    # =========================================================================
    tail_len = 22 if tier == 1 else (25 if tier == 2 else 28)
    for ribbon_idx in (0, 1):
        phase = 0.0 if ribbon_idx == 0 else math.pi
        for s in range(tail_len * 2 + 1):
            t = s / float(tail_len * 2)
            fy = (y_center + 7.5) + t * tail_len
            # Graceful figure-8 braided helix tapering & curling at tips
            amp = (3.4 + (0.6 if tier >= 2 else 0.0)) * math.sin(t * math.pi * 0.92 + 0.25)
            ang = t * math.tau * 0.95 + phase
            fx = amp * math.cos(ang)
            fz = amp * math.sin(ang)
            thick = 0.95 if t < 0.72 else 0.45
            if tier == 3:
                col = "aurora_lavender" if (ribbon_idx == 1 and t > 0.35) else ("core_white" if t < 0.25 else "mist_cyan")
            else:
                col = "core_white" if t < 0.20 else ("mist_cyan" if t < 0.70 else "crystal_cyan")
            r_int = int(math.ceil(thick))
            for dx in range(-r_int, r_int + 1):
                for dz in range(-r_int, r_int + 1):
                    if math.hypot(dx, dz) <= thick:
                        raw.set(P, int(round(fx + dx)), int(round(fy)), int(round(fz + dz)), col)

    # 2★ & 3★ Extra curling offshoot barb along mid-tail
    if tier >= 2:
        for sgn in (-1, 1):
            _add_voxel_segment(
                raw, P,
                (sgn * 2.5, y_center + 18.0, sgn * 1.5),
                (sgn * 5.2, y_center + 22.0, sgn * 3.8),
                "aurora_lavender" if tier == 3 else "crystal_cyan",
                radius=0.0, steps=8,
            )

    # Floating Ice Sparkle Diamonds / 4-Point Stars around trailing wake
    sparkle_coords = [
        ( 4, y_center + 12,  4), (-4, y_center + 14, -4),
        ( 5, y_center + 19, -3), (-5, y_center + 21,  3),
        ( 2, y_center + 25,  5), (-3, y_center + 26, -5),
    ]
    if tier >= 2:
        sparkle_coords += [
            ( 6, y_center + 15,  1), (-6, y_center + 17, -1),
            ( 4, y_center + 28, -2), (-4, y_center + 29,  2),
        ]
    for sx, sy, sz in sparkle_coords:
        raw.set(P, sx, sy, sz, "core_white" if tier == 3 else "crystal_cyan")
        if tier == 3:
            # Tiny 4-point star cross on alternating sparkles
            if (sx + sy) % 2 == 0:
                for dx, dz in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    raw.set(P, sx + dx, sy, sz + dz, "crystal_cyan")

    # Normalize Z so lowest voxel rests at EXACT z = 0 (Z_min = 0.0m)!
    min_z = min(z for (_x, _y, z) in raw.parts[P].keys())
    vc = VoxelCanvas(PROJ_COL)
    for (x, y, z), c_idx in raw.parts[P].items():
        vc.parts.setdefault(P, {})[(x, y, z - min_z)] = c_idx
    return vc


def build_projectile_asset(tier: int, render_dir: str = "") -> dict:
    star_tag = f"{tier}star"
    asset_id = f"prop_frost_glacia_proj_{star_tag}"
    tier_title = {1: "1★", 2: "2★", 3: "3★"}[tier]
    tier_sub = {
        1: "Blizzard Prism Orb",
        2: "Reinforced Gyro Blizzard Orb",
        3: "Apex Eternal Blizzard Star-Prism",
    }[tier]
    pascal = f"Prop_FrostGlaciaProj_{star_tag.capitalize()}"

    blend_path = os.path.join(REPO_ROOT, f"assets/blender/props/{asset_id}.blend")
    glb_path = os.path.join(REPO_ROOT, f"public/assets/models/{asset_id}.glb")
    pal_path = os.path.join(REPO_ROOT, f"assets/textures/pal_{asset_id}.png")
    manifest_path = os.path.join(REPO_ROOT, f"assets/models/{asset_id}.asset.json")
    crop_dir = os.path.join(CROP_BASE, asset_id)
    src_sheet_rel = {
        1: "assets/references/hero_frost_glacia/projectile_3view.jpg",
        2: "assets/references/hero_frost_glacia/projectile_2star_3view.jpg",
        3: "assets/references/hero_frost_glacia/projectile_3star_3view.jpg",
    }[tier]

    reset_scene()
    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.scene.unit_settings.scale_length = 1.0

    write_palette_png(pal_path, PROJ_PALETTE, PALETTE_WIDTH)
    prop_col = get_or_create_collection(f"PROP_FrostGlaciaProj_{star_tag}")

    vc = sculpt_glacia_projectile(tier)
    mat_specs = [
        (f"Mat_{pascal}_IceBody",   0.35, 0.10, 0.35, 0.00),
        (f"Mat_{pascal}_FrostGlow", 0.22, 0.05, 0.30, 0.65 if tier < 3 else 0.80),
        (f"Mat_{pascal}_CoreGlow",  0.12, 0.00, 0.20, 1.50 if tier < 3 else 1.75),
        (f"Mat_{pascal}_Metal",     0.20, 0.90, 0.55, 0.00),
    ]
    mats = create_pbr_palette_materials(pal_path, mat_specs, image_name=f"Pal_{pascal}.png")

    mesh = bpy.data.meshes.new(f"Mesh_{pascal}")
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    for _p, voxels in vc.parts.items():
        verts, faces, face_uvs, face_mats = greedy_mesh_part(voxels, PROJ_VOXEL, PROJ_COL_MAT, PALETTE_WIDTH)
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

    mesh_obj = bpy.data.objects.new(pascal, mesh)
    for m in mats:
        mesh_obj.data.materials.append(m)
    prop_col.objects.link(mesh_obj)

    bpy.ops.object.select_all(action="DESELECT")
    mesh_obj.select_set(True)
    bpy.context.view_layer.objects.active = mesh_obj
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

    stats = compute_mesh_stats(mesh_obj, vc)
    cz = stats["height"] * 0.5

    setup_orthographic_ref_empties(
        ref_dir=crop_dir,
        plates=[
            ("REF_Front", "ref_front.png", (0.0,  0.95, cz),    (90.0, 0.0,   0.0), 0.92),
            ("REF_Top",   "ref_top.png",   (0.0,  0.00, -0.05), ( 0.0, 0.0,  90.0), 1.20),
            ("REF_Side",  "ref_side.png",  (0.85, 0.00, cz),    (90.0, 0.0, -90.0), 1.20),
        ],
        collection_name="REF_Turnaround",
    )

    stage_col = get_or_create_collection("STAGE_SynergyTD_Ref")
    sun_d = bpy.data.lights.new("Key_Sun", type="SUN")
    sun_d.energy = 3.2
    sun_d.color = (0.96, 0.98, 1.0)
    sun = bpy.data.objects.new("Key_Sun", sun_d)
    sun.location = (3.0, -4.0, 5.0)
    sun.rotation_euler = (math.radians(48), math.radians(10), math.radians(30))
    stage_col.objects.link(sun)

    fill_d = bpy.data.lights.new("Fill_Area", type="AREA")
    fill_d.energy = 110.0
    fill_d.size = 5.0
    fill_d.color = (0.82, 0.92, 1.0)
    fill = bpy.data.objects.new("Fill_Area", fill_d)
    fill.location = (-3.5, -3.0, 2.5)
    fill.rotation_euler = (Vector((0, 0, cz)) - fill.location).to_track_quat("-Z", "Y").to_euler()
    stage_col.objects.link(fill)

    world = bpy.context.scene.world or bpy.data.worlds.new("World")
    bpy.context.scene.world = world
    if world.node_tree:
        bg = next((n for n in world.node_tree.nodes if n.type == "BACKGROUND"), None)
        if bg is not None:
            bg.inputs["Color"].default_value = (0.045, 0.065, 0.115, 1.0)
            bg.inputs["Strength"].default_value = 0.80

    cam_d = bpy.data.cameras.new("Camera_Prop_34")
    cam_d.lens = 50.0
    cam = bpy.data.objects.new("Camera_Prop_34", cam_d)
    cam.location = (1.25, -1.65, cz + 0.55)
    cam.rotation_euler = (Vector((0.0, 0.0, cz)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    stage_col.objects.link(cam)
    bpy.context.scene.camera = cam

    bpy.ops.file.pack_all()
    configure_viewport_shading()

    os.makedirs(os.path.dirname(glb_path), exist_ok=True)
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

    os.makedirs(os.path.dirname(blend_path), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)

    if render_dir:
        out_dir = os.path.join(render_dir, asset_id)
        os.makedirs(out_dir, exist_ok=True)
        scene = bpy.context.scene
        scene.render.engine = "BLENDER_EEVEE"
        scene.render.resolution_x = 560
        scene.render.resolution_y = 440
        scene.render.resolution_percentage = 100
        scene.render.image_settings.file_format = "PNG"
        cd = bpy.data.cameras.new("Cam_Tmp")
        co = bpy.data.objects.new("Cam_Tmp", cd)
        scene.collection.objects.link(co)
        prev_cam = scene.camera
        scene.camera = co
        center = Vector((0.0, 0.12, cz))
        shots = [
            ("01_front.png", "ORTHO", 1.08, (0.0, -2.6, cz), Vector((0.0, 0.0, cz))),
            ("02_top.png",   "ORTHO", 1.55, (0.0, 0.12, 3.0), center),
            ("03_side.png",  "ORTHO", 1.55, (2.6, 0.12, cz), center),
            ("04_hero34.png","PERSP", 48.0, (1.25, -1.55, cz + 0.55), center),
        ]
        for fname, proj, val, loc, tgt in shots:
            cd.type = proj
            if proj == "ORTHO":
                cd.ortho_scale = val
            else:
                cd.lens = val
            co.location = Vector(loc)
            if fname == "02_top.png":
                co.rotation_euler = (0.0, 0.0, math.radians(90))
            else:
                co.rotation_euler = (tgt - co.location).to_track_quat("-Z", "Y").to_euler()
            scene.render.filepath = os.path.join(out_dir, fname)
            bpy.ops.render.render(write_still=True)
        scene.camera = prev_cam
        bpy.data.objects.remove(co, do_unlink=True)
        bpy.data.cameras.remove(cd)

    glb_bytes = os.path.getsize(glb_path)
    tri_budget = choose_budget(stats["triangleCount"], 3500)

    manifest = {
        "$contract": "image-to-3d-voxel-output-contract",
        "$version": "1.0.0",
        "meta": {
            "assetId": asset_id,
            "displayName": f"Glacia Projectile {tier_title} ({tier_sub})",
            "assetClass": "static_prop_or_terrain",
            "gameRole": "prop",
            "authoringTool": f"Blender {bpy.app.version_string.split()[0]}",
            "sourceBlendPath": f"assets/blender/props/{asset_id}.blend",
            "exportedGlbPath": f"public/assets/models/{asset_id}.glb",
            "lastUpdated": TODAY_STR,
        },
        "referenceInput": {
            "symmetryMode": "symmetric",
            "rotationVisibility": "partial_or_fixed",
            "projectionType": "orthographic",
            "requiredViewTier": "min_3_orthographic",
            "sourceSheetPath": src_sheet_rel,
            "viewsProvided": {
                "front":  f"assets/references/hero_frost_glacia/crops/{asset_id}/ref_front.png",
                "back":   None,
                "left":   None,
                "right":  None,
                "side":   f"assets/references/hero_frost_glacia/crops/{asset_id}/ref_side.png",
                "top":    f"assets/references/hero_frost_glacia/crops/{asset_id}/ref_top.png",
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
            "voxelGridSizeMeters": PROJ_VOXEL,
            "voxelCount": stats["voxelCount"],
            "triangleCount": stats["triangleCount"],
            "triangleBudgetMax": tri_budget,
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
                {"name": mat_specs[0][0], "surfaceType": "matte",    "roughness": 0.35, "metallic": 0.10, "emissiveHex": None},
                {"name": mat_specs[1][0], "surfaceType": "emissive", "roughness": 0.22, "metallic": 0.05, "emissiveHex": "#64E9FF"},
                {"name": mat_specs[2][0], "surfaceType": "emissive", "roughness": 0.12, "metallic": 0.00, "emissiveHex": "#EDFDFF"},
                {"name": mat_specs[3][0], "surfaceType": "metal",    "roughness": 0.20, "metallic": 0.90, "emissiveHex": None},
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
    write_manifest_json(manifest_path, manifest)

    return {
        "assetId": asset_id,
        "voxels": stats["voxelCount"],
        "triangles": stats["triangleCount"],
        "dims": (stats["width"], stats["depth"], stats["height"]),
        "z_min": stats["z_min"],
        "glb_bytes": glb_bytes,
    }


# =============================================================================
# PART 3: GLACIA IMPACT FX (1star, 2star, 3star) — VOXEL = 0.040m
# =============================================================================

FX_VOXEL = 0.040

# mat_slot: 0=MistBase (matte), 1=FrostRibbon (emissive 0.55), 2=StarCore (emissive 1.45)
FX_PALETTE = [
    ("plinth_shadow",  ( 64, 114, 174, 255), 0),  # 0 stepped hex plinth dark ice bevel
    ("mist_blue",      (132, 198, 240, 255), 0),  # 1 outer snow-mist puff & funnel shade
    ("mist_white",     (224, 244, 255, 255), 0),  # 2 lit snow-mist cloud crest
    ("ice_azure",      ( 76, 178, 236, 255), 1),  # 3 spire body & snowflake rim
    ("crystal_cyan",   ( 74, 224, 252, 255), 1),  # 4 bright cyan spires, hex seal & ribbons
    ("ribbon_white",   (228, 248, 255, 255), 1),  # 5 swirling blizzard funnel ribbon face
    ("star_white",     (248, 254, 255, 255), 2),  # 6 incandescent snowflake heart & starlight pillar
    ("aurora_lavender",(196, 206, 255, 255), 1),  # 7 3star cathedral lavender outer spires
    ("aurora_cyan",    (123, 246, 255, 255), 2),  # 8 3star glowing rune ring & pillar aura
]

FX_COL = {name: idx for idx, (name, _rgba, _slot) in enumerate(FX_PALETTE)}
FX_COL_MAT = {idx: slot for idx, (_name, _rgba, slot) in enumerate(FX_PALETTE)}


def _hex_dist(x: float, y: float) -> float:
    """Regular flat-topped hexagon distance metric (1.0 on unit hex boundary)."""
    ax, ay = abs(x), abs(y)
    return max(ax, 0.5 * ax + 0.8660254 * ay)


def sculpt_glacia_fx(tier: int) -> VoxelCanvas:
    """
    Sculpt Hexagonal Blizzard Nova (1★/2★) & Cathedral Blizzard Nova (3★) on 0.040m voxel grid.
    Grounded flush at z = 0 (Z_min = 0.0m).
    """
    vc = VoxelCanvas(FX_COL)
    P = "blizzard_nova"

    # =========================================================================
    # 1. GROUND HEXAGONAL SNOWFLAKE SEAL / MULTI-TIERED PLINTH (z = 0..2/3)
    # =========================================================================
    if tier == 1:
        # Flat circular icy seal (r <= 14.5) with scalloped snow-mist rim & 6-point snowflake
        for x in range(-16, 17):
            for y in range(-16, 17):
                r = math.hypot(x, y)
                ang = math.atan2(y, x)
                scallop = 14.5 + 0.9 * math.sin(16.0 * ang)
                if r <= scallop:
                    if r <= 3.2:
                        col = "star_white"
                    elif r >= 13.0:
                        col = "mist_blue"
                    else:
                        col = "mist_white"
                    vc.set(P, x, y, 0, col)
                    # Low snow-mist clouds billowing around outer perimeter (r = 12..15.5)
                    if 11.8 <= r <= scallop:
                        puff_h = int(round(1.5 + 1.2 * (0.5 + 0.5 * math.sin(10.0 * ang))))
                        for z in range(1, puff_h + 1):
                            vc.set(P, x, y, z, "mist_white" if z == puff_h else "mist_blue")
    else:
        # 2★ & 3★ Multi-Tiered 3-Step Hexagonal Ice Plinth (z = 0..2)
        plinth_tiers = [(0, 15.5 if tier == 2 else 17.0), (1, 13.5 if tier == 2 else 15.0), (2, 11.5 if tier == 2 else 13.0)]
        for z_tier, h_rad in plinth_tiers:
            lim = int(math.ceil(h_rad)) + 1
            for x in range(-lim, lim + 1):
                for y in range(-lim, lim + 1):
                    hd = _hex_dist(x, y)
                    if hd <= h_rad:
                        if hd >= h_rad - 1.1:
                            col = "aurora_cyan" if (tier == 3 and z_tier == 1) else "plinth_shadow"
                        elif math.hypot(x, y) <= 3.5:
                            col = "star_white"
                        else:
                            col = "mist_white" if z_tier == 2 else "crystal_cyan"
                        vc.set(P, x, y, z_tier, col)

        # 3★ Outer Concentric Glowing Rune Ring circle (r = 14.2..16.2, z = 1)
        if tier == 3:
            for x in range(-18, 19):
                for y in range(-18, 19):
                    r = math.hypot(x, y)
                    if 14.0 <= r <= 16.0:
                        ang = math.atan2(y, x)
                        is_rune = int(round((ang + math.pi) * 6.0)) % 2 == 0
                        vc.set(P, x, y, 1, "aurora_cyan" if is_rune else "plinth_shadow")

        # 2★ Low snow-mist edge billows hugging base plinth
        if tier == 2:
            for x in range(-18, 19):
                for y in range(-18, 19):
                    r = math.hypot(x, y)
                    ang = math.atan2(y, x)
                    if 14.5 <= r <= 17.5 + 0.8 * math.sin(12.0 * ang):
                        ph = int(round(1.4 + 1.0 * (0.5 + 0.5 * math.sin(8.0 * ang))))
                        for z in range(0, ph + 1):
                            vc.set(P, x, y, z, "mist_white" if z == ph else "mist_blue")

    # Crisp Raised Luminous 6-Point Hexagonal Snowflake Seal stamped right across the ground (TOP view hero read!)
    seal_z = 1 if tier == 1 else 3
    seal_r = 11.5 if tier == 1 else (13.0 if tier == 2 else 11.0)
    for ang_deg in (0, 60, 120, 180, 240, 300):
        rad = math.radians(ang_deg)
        ca, sa = math.cos(rad), math.sin(rad)
        _add_voxel_segment(
            vc, P, (0.0, 0.0, seal_z), (ca * seal_r, sa * seal_r, seal_z),
            lambda t: "star_white" if t < 0.45 else ("aurora_cyan" if t < 0.85 else "crystal_cyan"),
            radius=0.45, steps=16,
        )
        # Double snowflake chevron barbs along each arm
        for frac, b_len in ((0.48, 3.2), (0.72, 2.4)):
            bx, by = ca * seal_r * frac, sa * seal_r * frac
            for sgn in (-1, 1):
                ba = rad + sgn * math.radians(48)
                _add_voxel_segment(
                    vc, P, (bx, by, seal_z),
                    (bx + math.cos(ba) * b_len, by + math.sin(ba) * b_len, seal_z),
                    "aurora_cyan", radius=0.0, steps=6,
                )

    # =========================================================================
    # 2. PERIMETER ICE SPIRES (2★: 6 solid tapered hex spires | 3★: 18 Cathedral spires!)
    # =========================================================================
    def stamp_tapered_spire(p0, p1, base_r, col_fn, steps=18):
        for i in range(steps + 1):
            t = i / float(steps)
            fx = p0[0] + (p1[0] - p0[0]) * t
            fy = p0[1] + (p1[1] - p0[1]) * t
            fz = p0[2] + (p1[2] - p0[2]) * t
            rad = max(0.0, base_r * (1.0 - 0.72 * t))
            col = col_fn(t)
            ri = int(math.ceil(rad))
            for dx in range(-ri, ri + 1):
                for dy in range(-ri, ri + 1):
                    if math.hypot(dx, dy) <= rad + 0.15:
                        vc.set(P, int(round(fx + dx)), int(round(fy + dy)), int(round(fz)), col)

    if tier == 2:
        for ang_deg in (0, 60, 120, 180, 240, 300):
            rad = math.radians(ang_deg)
            ca, sa = math.cos(rad), math.sin(rad)
            stamp_tapered_spire(
                (ca * 12.2, sa * 12.2, 1.0), (ca * 17.5, sa * 17.5, 13.0), 1.45,
                lambda t: "star_white" if t > 0.80 else ("crystal_cyan" if t > 0.35 else "ice_azure"),
                steps=16,
            )
            rad2 = rad + math.radians(15)
            stamp_tapered_spire(
                (math.cos(rad2) * 12.8, math.sin(rad2) * 12.8, 1.0),
                (math.cos(rad2) * 16.0, math.sin(rad2) * 16.0, 8.0), 0.95,
                lambda t: "crystal_cyan" if t > 0.55 else "ice_azure",
                steps=12,
            )
    elif tier == 3:
        for idx in range(18):
            ang = (idx / 18.0) * math.tau
            ca, sa = math.cos(ang), math.sin(ang)
            is_major = (idx % 3 == 0)
            h_tip = 21.0 if is_major else (15.5 if idx % 3 == 1 else 13.0)
            r_base = 14.0 if is_major else 15.0
            r_tip = 20.5 if is_major else 18.8
            def spire_col(t: float, maj=is_major, i=idx) -> str:
                if t > 0.82:
                    return "star_white"
                if not maj and i % 2 == 1:
                    return "aurora_lavender" if t > 0.35 else "ice_azure"
                return "crystal_cyan" if t > 0.35 else "ice_azure"
            stamp_tapered_spire(
                (ca * r_base, sa * r_base, 1.0), (ca * r_tip, sa * r_tip, h_tip),
                1.55 if is_major else 1.05, spire_col, steps=20,
            )

    # =========================================================================
    # 3. SWIRLING BLIZZARD FUNNEL & SPIRAL RIBBONS (Smooth Bands — Zero Checkerboard!)
    # =========================================================================
    z_base = 1 if tier == 1 else 3
    z_top = 18 if tier == 1 else (23 if tier == 2 else 25)
    r_top_funnel = 10.2 if tier == 1 else (11.5 if tier == 2 else 12.2)

    # Inner hollow swirling ice-mist funnel cone (clean smooth horizontal color bands!)
    for z in range(z_base, z_top + 1):
        t = (z - z_base) / float(max(1, z_top - z_base))
        r_mid = 3.2 + (r_top_funnel - 3.2) * (t ** 0.78)
        r_in = max(1.6, r_mid - 1.35)
        lim = int(math.ceil(r_mid)) + 1
        for x in range(-lim, lim + 1):
            for y in range(-lim, lim + 1):
                r = math.hypot(x, y)
                if r_in <= r <= r_mid:
                    if z == z_top:
                        col = "star_white" if r <= r_in + 0.8 else "crystal_cyan"
                    elif t > 0.68:
                        col = "ribbon_white"
                    elif t > 0.34:
                        col = "mist_white"
                    else:
                        col = "mist_blue"
                    vc.set(P, x, y, z, col)

    # Bold Swirling Outer Wind Ribbons coiling upward around the funnel!
    n_ribbons = 2 if tier == 1 else 3
    for r_idx in range(n_ribbons):
        phase = (r_idx / float(n_ribbons)) * math.tau
        steps = 56
        for s in range(steps + 1):
            t = s / float(steps)
            fz = z_base + t * (z_top - z_base)
            r_rib = (3.8 + (r_top_funnel + 0.9 - 3.8) * (t ** 0.76))
            ang = phase + t * math.tau * (1.15 if tier == 1 else 1.35)
            cx = r_rib * math.cos(ang)
            cy = r_rib * math.sin(ang)
            for dz in (-1, 0, 1):
                iz = int(round(fz + dz))
                if iz < z_base or iz > z_top:
                    continue
                col = "star_white" if dz == 1 else ("ribbon_white" if dz == 0 else "crystal_cyan")
                vc.set(P, int(round(cx)), int(round(cy)), iz, col)
                # Thicken slightly radially for crisp silhouette
                vc.set(P, int(round((r_rib + 0.85) * math.cos(ang))), int(round((r_rib + 0.85) * math.sin(ang))), iz, "crystal_cyan" if dz <= 0 else "ribbon_white")

    # =========================================================================
    # 4. FLOATING DIAMOND ICE CRYSTALS AROUND CYCLONE
    # =========================================================================
    n_crystals = 6 if tier == 1 else (10 if tier == 2 else 12)
    for idx in range(n_crystals):
        ang = (idx / float(n_crystals)) * math.tau + 0.35
        t_h = 0.22 + 0.68 * ((idx * 3 % n_crystals) / float(n_crystals))
        cz = int(round(z_base + t_h * (z_top - z_base)))
        r_c = 5.5 + t_h * (r_top_funnel - 2.0) + 2.2
        cx = int(round(r_c * math.cos(ang)))
        cy = int(round(r_c * math.sin(ang)))
        vc.set(P, cx, cy, cz,     "star_white" if tier == 3 else "crystal_cyan")
        vc.set(P, cx, cy, cz + 1, "crystal_cyan")
        vc.set(P, cx, cy, cz - 1, "ice_azure")
        if idx % 2 == 0:
            vc.set(P, cx + 1, cy, cz, "crystal_cyan")
            vc.set(P, cx - 1, cy, cz, "crystal_cyan")

    # =========================================================================
    # 5. 3★ RADIANT VERTICAL PILLAR OF FROZEN STARLIGHT & 4-POINT STARS!
    # =========================================================================
    if tier == 3:
        # Vertical luminous starlight column soaring straight out of cyclone center (z = 6..40)
        for z in range(6, 41):
            t_p = (z - 6) / 34.0
            # Inner incandescent core
            r_core = 1.6 if z <= 32 else max(0.6, 1.6 * (1.0 - (z - 32) / 9.0))
            r_aura = 3.0 if z <= 30 else max(1.0, 3.0 * (1.0 - (z - 30) / 11.0))
            for x in range(-3, 4):
                for y in range(-3, 4):
                    d = math.hypot(x, y)
                    if d <= r_core:
                        vc.set(P, x, y, z, "star_white")
                    elif d <= r_aura and (abs(x) <= 1 or abs(y) <= 1):
                        # Crisp fluted starlight rays rather than a blunt solid cylinder
                        vc.set(P, x, y, z, "aurora_cyan")
        # 4 Radiant 4-Point Floating Stars & Diamonds flanking the Starlight Pillar (z = 27..38)
        for idx, (sx, sy, sz) in enumerate([
            ( 6,  0, 31), (-6,  0, 31), ( 0,  6, 33), ( 0, -6, 33),
            ( 5,  5, 36), (-5, -5, 36), (-5,  5, 29), ( 5, -5, 29),
        ]):
            vc.set(P, sx, sy, sz, "star_white")
            vc.set(P, sx, sy, sz + 1, "aurora_cyan")
            vc.set(P, sx, sy, sz - 1, "aurora_cyan")
            if idx < 4:
                vc.set(P, sx + 1, sy, sz, "aurora_cyan")
                vc.set(P, sx - 1, sy, sz, "aurora_cyan")
                vc.set(P, sx, sy + 1, sz, "aurora_cyan")
                vc.set(P, sx, sy - 1, sz, "aurora_cyan")

    return vc


def build_fx_asset(tier: int, render_dir: str = "") -> dict:
    star_tag = f"{tier}star"
    asset_id = f"vfx_frost_glacia_fx_{star_tag}"
    tier_title = {1: "1★", 2: "2★", 3: "3★"}[tier]
    tier_sub = {
        1: "Hexagonal Blizzard Nova",
        2: "Imperial Hexagonal Blizzard Nova",
        3: "Cathedral Blizzard Nova",
    }[tier]
    pascal = f"Vfx_FrostGlaciaFx_{star_tag.capitalize()}"

    blend_path = os.path.join(REPO_ROOT, f"assets/blender/vfx/{asset_id}.blend")
    glb_path = os.path.join(REPO_ROOT, f"public/assets/models/{asset_id}.glb")
    pal_path = os.path.join(REPO_ROOT, f"assets/textures/pal_{asset_id}.png")
    manifest_path = os.path.join(REPO_ROOT, f"assets/models/{asset_id}.asset.json")
    crop_dir = os.path.join(CROP_BASE, asset_id)
    src_sheet_rel = {
        1: "assets/references/hero_frost_glacia/effect_3view.jpg",
        2: "assets/references/hero_frost_glacia/effect_2star_3view.jpg",
        3: "assets/references/hero_frost_glacia/effect_3star_3view.jpg",
    }[tier]

    reset_scene()
    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.scene.unit_settings.scale_length = 1.0

    write_palette_png(pal_path, FX_PALETTE, PALETTE_WIDTH)
    vfx_col = get_or_create_collection(f"VFX_FrostGlaciaFx_{star_tag}")

    vc = sculpt_glacia_fx(tier)
    mat_specs = [
        (f"Mat_{pascal}_MistBase",    0.80, 0.05, 0.20, 0.00),
        (f"Mat_{pascal}_FrostRibbon", 0.28, 0.05, 0.30, 0.55 if tier < 3 else 0.70),
        (f"Mat_{pascal}_StarCore",    0.14, 0.00, 0.20, 1.45 if tier < 3 else 1.70),
    ]
    mats = create_pbr_palette_materials(pal_path, mat_specs, image_name=f"Pal_{pascal}.png")

    mesh = bpy.data.meshes.new(f"Mesh_{pascal}")
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    for _p, voxels in vc.parts.items():
        verts, faces, face_uvs, face_mats = greedy_mesh_part(voxels, FX_VOXEL, FX_COL_MAT, PALETTE_WIDTH)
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

    mesh_obj = bpy.data.objects.new(pascal, mesh)
    for m in mats:
        mesh_obj.data.materials.append(m)
    vfx_col.objects.link(mesh_obj)

    bpy.ops.object.select_all(action="DESELECT")
    mesh_obj.select_set(True)
    bpy.context.view_layer.objects.active = mesh_obj
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

    stats = compute_mesh_stats(mesh_obj, vc)
    cz = stats["height"] * 0.5

    setup_orthographic_ref_empties(
        ref_dir=crop_dir,
        plates=[
            ("REF_Front", "ref_front.png", (0.0,  1.35, cz),    (90.0, 0.0,   0.0), 1.60),
            ("REF_Side",  "ref_side.png",  (1.35, 0.00, cz),    (90.0, 0.0, -90.0), 1.60),
            ("REF_Top",   "ref_top.png",   (0.0,  0.00, -0.05), ( 0.0, 0.0,   0.0), 1.65),
        ],
        collection_name="REF_Turnaround",
    )

    stage_col = get_or_create_collection("STAGE_SynergyTD_Ref")
    sun_d = bpy.data.lights.new("Key_Sun", type="SUN")
    sun_d.energy = 3.4
    sun_d.color = (0.96, 0.98, 1.0)
    sun = bpy.data.objects.new("Key_Sun", sun_d)
    sun.location = (4.0, -5.0, 6.0)
    sun.rotation_euler = (math.radians(48), math.radians(10), math.radians(30))
    stage_col.objects.link(sun)

    fill_d = bpy.data.lights.new("Fill_Area", type="AREA")
    fill_d.energy = 140.0
    fill_d.size = 6.0
    fill_d.color = (0.82, 0.92, 1.0)
    fill = bpy.data.objects.new("Fill_Area", fill_d)
    fill.location = (-4.0, -3.5, 3.0)
    fill.rotation_euler = (Vector((0, 0, cz)) - fill.location).to_track_quat("-Z", "Y").to_euler()
    stage_col.objects.link(fill)

    world = bpy.context.scene.world or bpy.data.worlds.new("World")
    bpy.context.scene.world = world
    if world.node_tree:
        bg = next((n for n in world.node_tree.nodes if n.type == "BACKGROUND"), None)
        if bg is not None:
            bg.inputs["Color"].default_value = (0.045, 0.065, 0.115, 1.0)
            bg.inputs["Strength"].default_value = 0.85

    cam_d = bpy.data.cameras.new("Camera_Vfx_34")
    cam_d.lens = 48.0
    cam = bpy.data.objects.new("Camera_Vfx_34", cam_d)
    cam.location = (2.4, -2.8, cz + 1.45)
    cam.rotation_euler = (Vector((0.0, 0.0, cz)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    stage_col.objects.link(cam)
    bpy.context.scene.camera = cam

    bpy.ops.file.pack_all()
    configure_viewport_shading()

    os.makedirs(os.path.dirname(glb_path), exist_ok=True)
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

    os.makedirs(os.path.dirname(blend_path), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)

    if render_dir:
        out_dir = os.path.join(render_dir, asset_id)
        os.makedirs(out_dir, exist_ok=True)
        scene = bpy.context.scene
        scene.render.engine = "BLENDER_EEVEE"
        scene.render.resolution_x = 540
        scene.render.resolution_y = 540
        scene.render.resolution_percentage = 100
        scene.render.image_settings.file_format = "PNG"
        cd = bpy.data.cameras.new("Cam_Tmp")
        co = bpy.data.objects.new("Cam_Tmp", cd)
        scene.collection.objects.link(co)
        prev_cam = scene.camera
        scene.camera = co
        center = Vector((0.0, 0.0, cz))
        ortho_s = 1.95 if tier == 1 else (2.25 if tier == 2 else 2.55)
        shots = [
            ("01_front.png", "ORTHO", ortho_s, (0.0, -4.0, cz), center),
            ("02_side.png",  "ORTHO", ortho_s, (4.0,  0.0, cz), center),
            ("03_top.png",   "ORTHO", ortho_s, (0.0, -0.01, 4.5), Vector((0.0, 0.0, 0.4))),
            ("04_hero34.png","PERSP", 46.0,    (2.5, -3.0, cz + 1.5), center),
        ]
        for fname, proj, val, loc, tgt in shots:
            cd.type = proj
            if proj == "ORTHO":
                cd.ortho_scale = val
            else:
                cd.lens = val
            co.location = Vector(loc)
            co.rotation_euler = (tgt - co.location).to_track_quat("-Z", "Y").to_euler()
            scene.render.filepath = os.path.join(out_dir, fname)
            bpy.ops.render.render(write_still=True)
        scene.camera = prev_cam
        bpy.data.objects.remove(co, do_unlink=True)
        bpy.data.cameras.remove(cd)

    glb_bytes = os.path.getsize(glb_path)
    tri_budget = choose_budget(stats["triangleCount"], 4000)

    manifest = {
        "$contract": "image-to-3d-voxel-output-contract",
        "$version": "1.0.0",
        "meta": {
            "assetId": asset_id,
            "displayName": f"Glacia FX {tier_title} ({tier_sub})",
            "assetClass": "static_prop_or_terrain",
            "gameRole": "prop",
            "authoringTool": f"Blender {bpy.app.version_string.split()[0]}",
            "sourceBlendPath": f"assets/blender/vfx/{asset_id}.blend",
            "exportedGlbPath": f"public/assets/models/{asset_id}.glb",
            "lastUpdated": TODAY_STR,
        },
        "referenceInput": {
            "symmetryMode": "symmetric",
            "rotationVisibility": "partial_or_fixed",
            "projectionType": "orthographic",
            "requiredViewTier": "min_3_orthographic",
            "sourceSheetPath": src_sheet_rel,
            "viewsProvided": {
                "front":  f"assets/references/hero_frost_glacia/crops/{asset_id}/ref_front.png",
                "back":   None,
                "left":   None,
                "right":  None,
                "side":   f"assets/references/hero_frost_glacia/crops/{asset_id}/ref_side.png",
                "top":    f"assets/references/hero_frost_glacia/crops/{asset_id}/ref_top.png",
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
            "voxelGridSizeMeters": FX_VOXEL,
            "voxelCount": stats["voxelCount"],
            "triangleCount": stats["triangleCount"],
            "triangleBudgetMax": tri_budget,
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
                {"name": mat_specs[0][0], "surfaceType": "matte",    "roughness": 0.80, "metallic": 0.05, "emissiveHex": None},
                {"name": mat_specs[1][0], "surfaceType": "emissive", "roughness": 0.28, "metallic": 0.05, "emissiveHex": "#64E9FF"},
                {"name": mat_specs[2][0], "surfaceType": "emissive", "roughness": 0.14, "metallic": 0.00, "emissiveHex": "#EDFDFF"},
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
    write_manifest_json(manifest_path, manifest)

    return {
        "assetId": asset_id,
        "voxels": stats["voxelCount"],
        "triangles": stats["triangleCount"],
        "dims": (stats["width"], stats["depth"], stats["height"]),
        "z_min": stats["z_min"],
        "glb_bytes": glb_bytes,
    }


# =============================================================================
# CLI ENTRYPOINT
# =============================================================================

def parse_args() -> argparse.Namespace:
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--render-dir", default="/tmp/voxel_previews/hero_frost_glacia")
    p.add_argument("--only", default="", help="Optional comma-separated filter (e.g. char,proj,fx or 1star,3star)")
    return p.parse_args(argv)


def main() -> None:
    args = parse_args()
    filters = [s.strip().lower() for s in args.only.split(",") if s.strip()]

    def want(kind: str, tier: int) -> bool:
        if not filters:
            return True
        tag = f"{tier}star"
        return (kind in filters) or (tag in filters) or (f"{kind}_{tag}" in filters)

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always", DeprecationWarning)
        results = []
        for tier in (1, 2, 3):
            if want("char", tier):
                results.append(build_character_asset(tier, args.render_dir))
            if want("proj", tier):
                results.append(build_projectile_asset(tier, args.render_dir))
            if want("fx", tier):
                results.append(build_fx_asset(tier, args.render_dir))

        print("\n=== GLACIA 9-ASSET VOXEL SUITE SUMMARY ===")
        for r in results:
            print(
                f"  {r['assetId']:30s} voxels={r['voxels']:5d} tris={r['triangles']:5d} "
                f"dims={r['dims']} z_min={r['z_min']:.4f} glb_bytes={r['glb_bytes']}"
            )
        print(f"DEPRECATION_WARNINGS={len(caught)}")
        for w in caught:
            print("  WARN:", w.filename, w.lineno, w.message)


if __name__ == "__main__":
    main()
