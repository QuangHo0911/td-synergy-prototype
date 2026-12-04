#!/usr/bin/env python3
"""
Build the 3D Voxel Hero 'hero_pyro_ignis' from the 6-view orthographic turnaround sheet
in a brand-new Blender 5.3+ file, strictly complying with:
  - contracts/voxel-3d-model/voxel-3d-model-output-contract.json (v1.0.0)
  - knowledge/blender-voxel-asset-pipeline (Shade Flat, Closest palette, Principled BSDF,
    applied transforms, Empty Groups rigid weight=1.0, discrete Actions + NLA Moves, GLB 2.0)
  - knowledge/image-to-3d-voxel-reference (orthographic Image Empty reference plates)

Outputs:
  - assets/blender/heroes/hero_pyro_ignis.blend
  - public/assets/models/hero_pyro_ignis.glb
  - assets/textures/pal_hero_pyro_ignis.png
  - optional 6-view + 3/4 preview render sheet
"""

from __future__ import annotations

import argparse
import math
import os
import struct
import sys
import warnings
import zlib

import bpy
import bmesh
from mathutils import Vector

# Voxel unit in meters (50 voxels tall -> 1.50m, fits 1.15m Synergy TD build pad)
VOXEL = 0.030
PALETTE_WIDTH = 32

# Curated color palette sampled directly from the 6-view turnaround sheet (sRGB 0..255)
# Index -> (name, (R, G, B, A), material_slot)
# material_slot: 0 = Matte Voxel, 1 = Flame Emissive, 2 = Silver Metal
PALETTE = [
    ("skin",           (189, 130,  93, 255), 0),  # 0  warm tanned skin
    ("skin_shadow",    (158, 102,  69, 255), 0),  # 1  shaded skin
    ("hair_dark",      ( 38,  32,  30, 255), 0),  # 2  spiky charcoal-brown hair
    ("hair_hi",        ( 58,  48,  45, 255), 0),  # 3  hair highlight tuft
    ("suit_dark",      ( 43,  39,  38, 255), 0),  # 4  charcoal bodysuit / obi / arm wrap
    ("pants_dark",     ( 48,  43,  42, 255), 0),  # 5  hakama pants base
    ("pants_swirl",    (108,  88,  76, 255), 0),  # 6  taupe/bronze pants pattern
    ("robe_white",     (242, 234, 224, 255), 0),  # 7  cream-white diagonal kimono sash
    ("robe_cream_sh",  (214, 202, 189, 255), 0),  # 8  shaded white sash
    ("coat_vermilion", (200,  72,  43, 255), 0),  # 9  vermilion-red draped coat & sleeves
    ("coat_dark",      (152,  46,  28, 255), 0),  # 10 inner coat / shadow red
    ("trim_red",       (190,  54,  34, 255), 0),  # 11 kimono trim / collar / tassel / earring
    ("medallion_red",  (162,  40,  32, 255), 0),  # 12 crimson waist medallion
    ("flame_orange",   (242, 138,  34, 255), 0),  # 13 coat & sleeve flame pattern (base)
    ("flame_gold",     (255, 186,  52, 255), 0),  # 14 coat & sleeve flame tip
    ("tattoo_orange",  (222,  86,  34, 255), 0),  # 15 arm/shoulder flame tattoo
    ("sandal_cream",   (212, 205, 194, 255), 0),  # 16 sandal soles
    ("eye_gold",       (246, 166,  42, 255), 1),  # 17 glowing amber eyes (emissive)
    ("horn_base",      (236,  86,  26, 255), 1),  # 18 flame horn base (emissive)
    ("horn_mid",       (255, 158,  28, 255), 1),  # 19 flame horn mid (emissive)
    ("horn_tip",       (255, 242, 128, 255), 1),  # 20 flame horn glowing tip (emissive)
    ("metal_silver",   (192, 187, 179, 255), 2),  # 21 silver pauldron / belt clasp (metallic)
    ("metal_recess",   (116, 111, 104, 255), 2),  # 22 spiral pauldron groove (metallic)
    ("brow_black",     ( 24,  20,  19, 255), 0),  # 23 eye lash / brow / mouth dark
]

COL = {name: idx for idx, (name, _rgba, _slot) in enumerate(PALETTE)}
COL_MAT = {idx: slot for idx, (_name, _rgba, slot) in enumerate(PALETTE)}


def write_palette_png(filepath: str) -> None:
    """Write a crisp 32x1 RGBA PNG palette with zero external dependencies."""
    os.makedirs(os.path.dirname(os.path.abspath(filepath)), exist_ok=True)
    row = bytearray([0])  # PNG filter type 0
    for i in range(PALETTE_WIDTH):
        if i < len(PALETTE):
            r, g, b, a = PALETTE[i][1]
        else:
            r, g, b, a = (0, 0, 0, 255)
        row.extend((r, g, b, a))

    def chunk(tag: bytes, data: bytes) -> bytes:
        crc = zlib.crc32(tag + data) & 0xFFFFFFFF
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", crc)

    ihdr = struct.pack(">IIBBBBB", PALETTE_WIDTH, 1, 8, 6, 0, 0, 0)
    idat = zlib.compress(bytes(row), level=9)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", idat) + chunk(b"IEND", b"")
    with open(filepath, "wb") as fp:
        fp.write(png)


class VoxelCanvas:
    """Stores voxels partitioned by rigid bone part on a shared integer 3D grid."""

    def __init__(self) -> None:
        self.parts: dict[str, dict[tuple[int, int, int], int]] = {}

    def set(self, part: str, x: int, y: int, z: int, color_name: str) -> None:
        self.parts.setdefault(part, {})[(int(x), int(y), int(z))] = COL[color_name]

    def fill(
        self,
        part: str,
        x0: int,
        x1: int,
        y0: int,
        y1: int,
        z0: int,
        z1: int,
        color_name: str,
    ) -> None:
        c = COL[color_name]
        p = self.parts.setdefault(part, {})
        for x in range(x0, x1 + 1):
            for y in range(y0, y1 + 1):
                for z in range(z0, z1 + 1):
                    p[(x, y, z)] = c

    def clear(self, part: str, x0: int, x1: int, y0: int, y1: int, z0: int, z1: int) -> None:
        p = self.parts.get(part)
        if not p:
            return
        for x in range(x0, x1 + 1):
            for y in range(y0, y1 + 1):
                for z in range(z0, z1 + 1):
                    p.pop((x, y, z), None)


def sculpt_hero_pyro_ignis() -> VoxelCanvas:
    """
    Sculpt the Pyro Warrior from the 6-view turnaround on a 0.030m voxel grid.
    Coordinate convention in Blender:
      -X = character's RIGHT (viewer's LEFT in Front view): bare shoulder with flame tattoo
      +X = character's LEFT  (viewer's RIGHT in Front view): white kimono shoulder + silver pauldron + red earring
      -Y = FRONT (exports to glTF +Z)
      +Y = BACK  (exports to glTF -Z)
      +Z = UP    (z=0 is exact sandal bottom -> Z_min = 0.0m)
    """
    vc = VoxelCanvas()

    # =========================================================================
    # 1. LEGS, BAGGY HAKAMA PANTS & SANDALS (leftLeg: +X, rightLeg: -X)
    # =========================================================================
    for side_sign, leg_part in ((1, "leftLeg"), (-1, "rightLeg")):
        cx = side_sign * 3  # centers at x = +3 and x = -3

        # Sandals (z = 0..1): cream soles (visible in BOTTOM view) + dark straps + tan toes/heel
        vc.fill(leg_part, cx - 1, cx + 1, -3, 2, 0, 0, "sandal_cream")
        vc.fill(leg_part, cx - 1, cx + 1, -2, 1, 1, 1, "suit_dark")
        # Bare tan toes at front & heel peek at back
        vc.fill(leg_part, cx - 1, cx + 1, -3, -3, 1, 1, "skin")
        vc.set(leg_part, cx, -2, 1, "suit_dark")  # sandal thong strap
        vc.fill(leg_part, cx - 1, cx + 1, 2, 2, 1, 1, "skin")

        # Tapered dark ankle wraps (z = 2..4)
        vc.fill(leg_part, cx - 1, cx + 1, -1, 1, 2, 4, "suit_dark")
        # Slight skin peek at lower heel back
        vc.set(leg_part, cx, 1, 2, "skin_shadow")

        # Baggy hakama trousers (z = 5..18): wide puff at calves/knees, taper top & bottom
        vc.fill(leg_part, cx - 2, cx + 2, -2, 2, 5, 6, "pants_dark")
        vc.fill(leg_part, cx - 2, cx + 2, -3, 3, 7, 13, "pants_dark")
        # Extra outer puff on shin/calf silhouette
        outer_x = cx + side_sign * 3
        vc.fill(leg_part, outer_x, outer_x, -2, 2, 7, 12, "pants_dark")
        # Upper thigh tapering gently toward pelvis (keeping 1-voxel gap at x=0)
        vc.fill(leg_part, cx - 2, cx + 2, -2, 2, 14, 18, "pants_dark")
        # Ensure clean gap at x = 0 below z = 16 so legs never touch
        vc.clear(leg_part, 0, 0, -4, 4, 0, 15)

        # Taupe/bronze swirling pattern accents on hakama pants (front & outer side)
        for z in (7, 8, 9):
            vc.set(leg_part, cx, -3, z, "pants_swirl")
            vc.set(leg_part, cx + side_sign * 1, -3, z + 1, "pants_swirl")
        for z in (11, 12, 13):
            vc.set(leg_part, cx + side_sign * 2, -3, z, "pants_swirl")
            vc.set(leg_part, outer_x, -1, z - 1, "pants_swirl")
            vc.set(leg_part, outer_x, 0, z - 2, "pants_swirl")
        for z in (14, 15):
            vc.set(leg_part, cx + side_sign * 1, -2, z, "pants_swirl")

    # =========================================================================
    # 2. PELVIS: OBI BELT, MEDALLION, WHITE FRONT LAPEL & FLAME COAT TAILS
    # =========================================================================
    # Core pelvis & dark obi waist belt (z = 19..22)
    vc.fill("pelvis", -5, 5, -3, 3, 19, 22, "suit_dark")
    # Fill crotch bridge under pelvis (z = 17..18)
    vc.fill("pelvis", -2, 2, -2, 2, 17, 18, "pants_dark")

    # Silver belt buckle rings on front waist (z = 19..21, y = -4)
    vc.fill("pelvis", -1, 1, -4, -4, 20, 21, "metal_silver")
    vc.set("pelvis", 0, -4, 20, "suit_dark")  # ring hole

    # Ornate crimson circular medallion with silver rim on front-left hip (+X)
    vc.fill("pelvis", 2, 4, -4, -4, 18, 20, "metal_silver")
    vc.set("pelvis", 3, -4, 19, "medallion_red")
    vc.set("pelvis", 3, -5, 19, "medallion_red")
    # Hanging red tassel below medallion (z = 14..17)
    for z in range(14, 18):
        vc.set("pelvis", 3, -4, z, "trim_red")
    vc.set("pelvis", 3, -4, 14, "flame_orange")

    # Long Vermilion Coat Tails sweeping down BACK & SIDES (z = 6..21)
    # Back curtain flares slightly from waist (width +-5) down to hem (width +-8)
    for z in range(6, 22):
        # Flare amount increases near hem
        flare = max(0, (19 - z) // 4)
        half_w = min(8, 5 + flare)
        back_y = 4 if z > 11 else 5
        # Outer back vermilion coat
        for x in range(-half_w, half_w + 1):
            # Subtle twin-tip notch at very bottom hem (z=6)
            if z == 6 and abs(x) <= 2:
                continue
            vc.set("pelvis", x, back_y, z, "coat_vermilion")
            # Inner lining depth along edges
            if abs(x) >= half_w - 1:
                vc.set("pelvis", x, back_y - 1, z, "coat_dark")

        # Side coat panels flanking hips & thighs (opening into inverted-V at front!)
        side_front_y = -2 if z >= 15 else (-1 if z >= 10 else 1)
        for side_sign in (-1, 1):
            sx = side_sign * half_w
            for y in range(side_front_y, back_y):
                vc.set("pelvis", sx, y, z, "coat_vermilion")
                # Red inner shadow lining visible in front-V opening
                if y == side_front_y and z <= 18:
                    vc.set("pelvis", sx - side_sign, y, z, "coat_dark")

    # Bold Rising Golden-Orange Flame Pattern across BACK coat hem (z = 7..16)
    back_flame_heights = {
        -7: 11, -6: 13, -5: 10, -4: 12, -3: 15, -2: 11, -1: 13,
         0: 16,  1: 14,  2: 11,  3: 15,  4: 12,  5: 10,  6: 13,  7: 11,
    }
    for x, top_z in back_flame_heights.items():
        for z in range(7, top_z + 1):
            back_y = 4 if z > 11 else 5
            if (x, back_y, z) in vc.parts["pelvis"]:
                col = "flame_gold" if z >= top_z - 1 else "flame_orange"
                vc.set("pelvis", x, back_y, z, col)
    # Side coat organic rising flame tongues
    for side_sign in (-1, 1):
        for y, top_z in ((1, 12), (2, 14), (3, 11)):
            for z in range(7, top_z + 1):
                flare = max(0, (19 - z) // 4)
                sx = side_sign * min(8, 5 + flare)
                if (sx, y, z) in vc.parts["pelvis"]:
                    vc.set("pelvis", sx, y, z, "flame_gold" if z >= top_z - 1 else "flame_orange")

    # Diagonal White Kimono Front-Left Lapel with Vermilion-Red Border (z = 9..20, +X front)
    for z in range(9, 21):
        t = (20 - z) / 11.0  # 0 at waist, 1 at hem
        x_start = int(round(0 + t * 5))
        x_end = int(round(4 + t * 3))
        y_front = -4 if z >= 16 else -3
        for x in range(x_start, min(8, x_end + 1)):
            if x == x_start or x == min(8, x_end):
                vc.set("pelvis", x, y_front, z, "trim_red")
            else:
                vc.set("pelvis", x, y_front, z, "robe_white")

    # =========================================================================
    # 3. TORSO: DARK HALTER, DIAGONAL WHITE KIMONO SASH & SILVER PAULDRON
    # =========================================================================
    # Core dark charcoal bodysuit chest & back (z = 23..33)
    vc.fill("torso", -4, 4, -3, 3, 23, 32, "suit_dark")
    # Tapered upper shoulders (z = 33)
    vc.fill("torso", -3, 3, -2, 2, 33, 33, "suit_dark")

    # Thin white diagonal chest inner strap (visible above diagonal kimono on front)
    for step in range(5):
        vc.set("torso", -3 + step, -3, 29 + (step * 3) // 4, "robe_cream_sh")

    # Red collar ring + silver clasp at throat (z = 33..34)
    vc.fill("torso", -2, 2, -2, 2, 34, 34, "suit_dark")
    for x in (-2, -1, 0, 1, 2):
        vc.set("torso", x, -3, 33, "trim_red")
        vc.set("torso", x, 3, 33, "trim_red")
    vc.set("torso", 0, -3, 33, "metal_silver")  # collar stud

    # Asymmetric Diagonal White Kimono Wrap with Vermilion-Red Trim
    # Wraps from character's LEFT shoulder (+X, z=32..33) diagonally down to RIGHT waist (-X, z=23)
    # on BOTH Front (-Y) and Back (+Y)
    for z in range(23, 34):
        t = (z - 23) / 10.0  # 0 at waist, 1 at shoulder
        diag_min_x = int(round(-3 + t * 4))  # -3 at waist -> +1 at shoulder
        for x in range(diag_min_x, 6):
            # Front panel (y = -4..-3)
            if x <= 5:
                y_f = -4 if (z <= 31 and x >= diag_min_x) else -3
                col_f = "trim_red" if x == diag_min_x else ("robe_cream_sh" if x == 5 else "robe_white")
                vc.set("torso", x, y_f, z, col_f)
                if y_f == -4:
                    vc.set("torso", x, -3, z, "robe_white")
            # Back panel (y = +3..+4)
            if x <= 5:
                y_b = 4 if (z <= 31 and x >= diag_min_x) else 3
                col_b = "trim_red" if x == diag_min_x else ("robe_cream_sh" if x == 5 else "robe_white")
                vc.set("torso", x, y_b, z, col_b)
                if y_b == 4:
                    vc.set("torso", x, 3, z, "robe_white")
        # Wrap over character's LEFT shoulder top (z = 32..33, x = +2..+5)
        if z >= 32:
            vc.fill("torso", 2, 5, -3, 3, z, z, "robe_white")
            vc.fill("torso", 2, 2, -3, 3, z, z, "trim_red")

    # Left side white wrap connecting front & back under left arm (x = +5, z = 23..31)
    vc.fill("torso", 5, 5, -3, 3, 23, 31, "robe_white")

    # Chunky Silver Spiral Pauldron perched on character's LEFT shoulder (+X, z = 30..34)
    vc.fill("torso", 4, 7, -3, 3, 32, 33, "metal_silver")
    vc.fill("torso", 5, 6, -2, 2, 34, 34, "metal_silver")
    vc.fill("torso", 6, 7, -2, 2, 30, 31, "metal_silver")
    # Carved dark spiral detail on outer face of pauldron (x = 7)
    vc.set("torso", 7, 0, 32, "metal_recess")
    vc.set("torso", 7, -1, 32, "metal_recess")
    vc.set("torso", 7, -1, 31, "metal_recess")
    vc.set("torso", 7, 0, 31, "metal_recess")
    vc.set("torso", 7, 1, 31, "metal_recess")
    vc.set("torso", 7, 1, 32, "metal_recess")
    vc.set("torso", 7, 1, 33, "metal_recess")
    vc.set("torso", 6, -3, 32, "metal_recess")
    vc.set("torso", 6, 3, 32, "metal_recess")

    # =========================================================================
    # 4. ARMS & OFF-SHOULDER FLAME SLEEVES (leftArm: +X, rightArm: -X)
    # =========================================================================
    # --- RIGHT ARM (-X): BARE tanned shoulder with flame tattoo + draped flame sleeve ---
    # Bare upper shoulder & bicep (z = 29..32, x = -7..-5)
    vc.fill("rightArm", -7, -5, -2, 2, 29, 32, "skin")
    vc.fill("rightArm", -6, -5, -2, 2, 33, 33, "skin")
    # Orange-red flame tattoo on bare right shoulder (visible in FRONT, RIGHT, BACK)
    for (tx, ty, tz) in [
        (-7, -1, 30), (-7, 0, 31), (-7, 1, 30), (-7, 0, 32),
        (-6, -2, 30), (-6, -2, 31), (-6, 2, 30), (-6, 2, 31),
    ]:
        vc.set("rightArm", tx, ty, tz, "tattoo_orange")

    # Off-shoulder billowing vermilion sleeve draping down right arm (z = 16..28)
    for z in range(16, 29):
        # Sleeve angles gently outward in A-pose and flares wide toward lower elbow cuff
        out_shift = (28 - z) // 3
        x_in = -6 - max(0, (26 - z) // 4)
        x_out = -8 - out_shift
        y_f = -3 if z >= 20 else -2
        y_b = 3 if z >= 19 else 4
        vc.fill("rightArm", x_out, x_in, y_f, y_b, z, z, "coat_vermilion")
        # Dark hollow underside shadow at cuff
        if z <= 18:
            vc.fill("rightArm", x_out + 1, x_in - 1, y_f + 1, y_b - 1, z, z, "coat_dark")
        # Organic rising golden-orange flame tongues on lower sleeve (cleaner silhouette + lower polycount)
        if z <= 22:
            for x in range(x_out, x_in + 1):
                tongue_h = 22 if (x - x_out) % 2 == 0 else 19
                if z <= tongue_h:
                    col = "flame_gold" if z <= 18 else "flame_orange"
                    vc.set("rightArm", x, y_f, z, col)
                    vc.set("rightArm", x, y_b, z, col)
            for y in range(y_f, y_b + 1):
                tongue_h = 22 if (y - y_f) % 2 == 0 else 19
                if z <= tongue_h:
                    col = "flame_gold" if z <= 18 else "flame_orange"
                    vc.set("rightArm", x_out, y, z, col)

    # Dark flame-wrapped forearm & tanned hand emerging at front-outer end of right sleeve
    vc.fill("rightArm", -11, -9, -3, -1, 20, 24, "suit_dark")
    vc.set("rightArm", -11, -2, 22, "tattoo_orange")
    vc.set("rightArm", -10, -3, 21, "tattoo_orange")
    vc.set("rightArm", -11, -2, 23, "flame_orange")
    # Hand & spread fingers (z = 17..19)
    vc.fill("rightArm", -12, -10, -3, -1, 18, 19, "skin")
    vc.set("rightArm", -12, -2, 17, "skin")
    vc.set("rightArm", -11, -3, 17, "skin")
    vc.set("rightArm", -10, -1, 17, "skin_shadow")

    # --- LEFT ARM (+X): White upper kimono sleeve fold + draped vermilion flame sleeve ---
    vc.fill("leftArm", 6, 7, -2, 2, 29, 31, "robe_white")
    vc.fill("leftArm", 6, 7, -2, 2, 28, 28, "trim_red")
    for z in range(16, 28):
        out_shift = (28 - z) // 3
        x_in = 6 + max(0, (26 - z) // 4)
        x_out = 8 + out_shift
        y_f = -3 if z >= 20 else -2
        y_b = 3 if z >= 19 else 4
        vc.fill("leftArm", x_in, x_out, y_f, y_b, z, z, "coat_vermilion")
        if z <= 18:
            vc.fill("leftArm", x_in + 1, x_out - 1, y_f + 1, y_b - 1, z, z, "coat_dark")
        if z <= 22:
            for x in range(x_in, x_out + 1):
                tongue_h = 22 if (x_out - x) % 2 == 0 else 19
                if z <= tongue_h:
                    col = "flame_gold" if z <= 18 else "flame_orange"
                    vc.set("leftArm", x, y_f, z, col)
                    vc.set("leftArm", x, y_b, z, col)
            for y in range(y_f, y_b + 1):
                tongue_h = 22 if (y - y_f) % 2 == 0 else 19
                if z <= tongue_h:
                    col = "flame_gold" if z <= 18 else "flame_orange"
                    vc.set("leftArm", x_out, y, z, col)

    # Dark flame-wrapped forearm & tanned hand on left arm
    vc.fill("leftArm", 9, 11, -3, -1, 20, 24, "suit_dark")
    vc.set("leftArm", 11, -2, 22, "tattoo_orange")
    vc.set("leftArm", 10, -3, 21, "tattoo_orange")
    vc.set("leftArm", 11, -2, 23, "flame_orange")
    vc.fill("leftArm", 10, 12, -3, -1, 18, 19, "skin")
    vc.set("leftArm", 12, -2, 17, "skin")
    vc.set("leftArm", 11, -3, 17, "skin")
    vc.set("leftArm", 10, -1, 17, "skin_shadow")

    # =========================================================================
    # 5. HEAD: FACE, AMBER EYES, RED EARRING, SPIKY HAIR & GLOWING FLAME HORNS
    # =========================================================================
    # Neck (z = 35..36)
    vc.fill("head", -1, 1, -1, 1, 35, 36, "skin_shadow")
    vc.set("head", 0, -1, 35, "skin")

    # Head core (z = 36..43, x = -3..+3, y = -3..+3) with subtle chin taper at z=36
    vc.fill("head", -2, 2, -3, 2, 36, 36, "skin")
    vc.fill("head", -3, 3, -3, 3, 37, 43, "skin")
    # Ears (x = +-4, y = 0, z = 38..39)
    vc.fill("head", -4, -4, -1, 0, 38, 39, "skin_shadow")
    vc.fill("head", 4, 4, -1, 0, 38, 39, "skin_shadow")

    # Red Tassel Earring on character's LEFT ear ONLY (+X, z = 34..37)
    vc.set("head", 4, -1, 37, "metal_silver")
    vc.set("head", 4, -1, 36, "trim_red")
    vc.set("head", 4, -1, 35, "trim_red")
    vc.set("head", 4, -1, 34, "flame_orange")

    # Face details on front plane (y = -3)
    # Sharp golden-amber eyes (emissive!) with dark lashes/brows
    vc.set("head", -2, -3, 39, "eye_gold")
    vc.set("head", 2, -3, 39, "eye_gold")
    vc.set("head", -2, -3, 40, "brow_black")
    vc.set("head", -1, -3, 40, "brow_black")
    vc.set("head", 2, -3, 40, "brow_black")
    vc.set("head", 1, -3, 40, "brow_black")
    # Subtle calm face shading (clean voxel nose/mouth without dark dot)
    vc.set("head", 0, -3, 37, "skin_shadow")

    # Wild Spiky Dark Charcoal-Brown Hair (crown, side bangs, flared back spikes)
    # Top cap & back hair shell
    vc.fill("head", -4, 4, -2, 4, 42, 44, "hair_dark")
    vc.fill("head", -3, 3, -2, 3, 45, 45, "hair_dark")
    vc.fill("head", -4, 4, 1, 4, 37, 42, "hair_dark")
    vc.fill("head", -2, 2, 2, 3, 35, 36, "hair_dark")  # nape hair
    # Forehead jagged bangs framing face & nose bridge
    vc.fill("head", -4, 4, -4, -3, 41, 43, "hair_dark")
    vc.set("head", 0, -4, 40, "hair_dark")
    vc.set("head", 0, -4, 39, "hair_dark")  # center bang spike
    vc.set("head", -3, -4, 40, "hair_dark")
    vc.set("head", 3, -4, 40, "hair_dark")
    vc.set("head", -4, -3, 39, "hair_dark")
    vc.set("head", 4, -3, 39, "hair_dark")
    vc.set("head", -4, -2, 38, "hair_dark")
    vc.set("head", 4, -2, 38, "hair_dark")

    # Iconic flared side hair spikes (visible in FRONT, BACK, TOP)
    for side_sign in (-1, 1):
        # Upper-side spike
        vc.fill("head", side_sign * 5, side_sign * 5, -1, 3, 41, 43, "hair_dark")
        vc.fill("head", side_sign * 6, side_sign * 6, 0, 2, 41, 42, "hair_dark")
        vc.set("head", side_sign * 7, 1, 42, "hair_hi")
        # Lower-side jaw spike
        vc.fill("head", side_sign * 5, side_sign * 5, 0, 2, 38, 39, "hair_dark")
        vc.set("head", side_sign * 6, 1, 38, "hair_dark")

    # Sweeping back spiky tufts (iconic silhouette in LEFT, RIGHT, TOP views!)
    vc.fill("head", -3, 3, 5, 5, 39, 44, "hair_dark")
    vc.fill("head", -2, 2, 6, 6, 40, 44, "hair_dark")
    vc.set("head", 0, 7, 44, "hair_hi")
    vc.set("head", 0, 7, 43, "hair_dark")
    vc.set("head", -2, 7, 42, "hair_dark")
    vc.set("head", 2, 7, 42, "hair_dark")
    vc.set("head", 0, 6, 39, "hair_dark")
    vc.set("head", 0, 5, 45, "hair_hi")
    vc.set("head", -1, 4, 46, "hair_dark")
    vc.set("head", 1, 4, 46, "hair_dark")
    # Hair highlight ridges on top crown
    for x in (-2, 0, 2):
        vc.set("head", x, 0, 45, "hair_hi")
        vc.set("head", x, 2, 45, "hair_hi")

    # 2 Iconic Glowing Flame Horns sweeping upward & outward like flickering flames (Emissive!)
    for side_sign in (-1, 1):
        # Broad fiery base anchored in forehead temples (z = 43..44)
        vc.set("head", side_sign * 2, -3, 43, "horn_base")
        vc.set("head", side_sign * 3, -3, 43, "horn_base")
        vc.set("head", side_sign * 2, -2, 43, "horn_base")
        vc.set("head", side_sign * 2, -3, 44, "horn_base")
        vc.set("head", side_sign * 3, -2, 44, "horn_mid")
        vc.set("head", side_sign * 2, -2, 44, "horn_mid")
        # Rising fiery mid-section curving smoothly outward (z = 45..46)
        vc.set("head", side_sign * 2, -2, 45, "horn_mid")
        vc.set("head", side_sign * 3, -2, 45, "horn_mid")
        vc.set("head", side_sign * 3, -1, 45, "horn_mid")
        vc.set("head", side_sign * 3, -2, 46, "horn_mid")
        vc.set("head", side_sign * 3, -1, 46, "horn_tip")
        # Tapered bright yellow flame tips (z = 47..49)
        vc.set("head", side_sign * 3, -1, 47, "horn_tip")
        vc.set("head", side_sign * 4, -1, 47, "horn_tip")
        vc.set("head", side_sign * 4, -1, 48, "horn_tip")
        vc.set("head", side_sign * 4,  0, 49, "horn_tip")

    return vc


def greedy_mesh_part(
    voxels: dict[tuple[int, int, int], int],
    voxel_size: float,
) -> tuple[list[tuple[float, float, float]], list[tuple[int, int, int, int]], list[tuple[float, float]], list[int]]:
    """
    2D greedy face mesher over a voxel dict {(x,y,z): color_idx}.
    Merges adjacent coplanar same-color faces into minimal quads while keeping
    100% crisp flat-shaded voxel geometry and drastically reducing triangle count.
    Returns (verts, faces, face_uv_centers, face_mat_slots).
    """
    verts: list[tuple[float, float, float]] = []
    faces: list[tuple[int, int, int, int]] = []
    face_uvs: list[tuple[float, float]] = []
    face_mats: list[int] = []

    # 6 axis directions: (axis_idx, sign, u_axis, v_axis)
    # Winding ordered for outward counter-clockwise normals!
    dirs = [
        (0,  1, 1, 2),  # +X
        (0, -1, 1, 2),  # -X
        (1,  1, 0, 2),  # +Y
        (1, -1, 0, 2),  # -Y
        (2,  1, 0, 1),  # +Z
        (2, -1, 0, 1),  # -Z
    ]

    for axis, sign, u_ax, v_ax in dirs:
        # Collect exposed faces grouped by slice coordinate along `axis`
        slices: dict[int, dict[tuple[int, int], int]] = {}
        for (x, y, z), c_idx in voxels.items():
            coord = [x, y, z]
            nb = list(coord)
            nb[axis] += sign
            if tuple(nb) in voxels:
                continue  # interior face culled
            s_val = coord[axis] + (1 if sign > 0 else 0)
            slices.setdefault(s_val, {})[(coord[u_ax], coord[v_ax])] = c_idx

        for s_val, grid in slices.items():
            visited: set[tuple[int, int]] = set()
            for (u0, v0) in sorted(grid.keys()):
                if (u0, v0) in visited:
                    continue
                c_idx = grid[(u0, v0)]
                # Grow width along u
                w = 1
                while (u0 + w, v0) in grid and (u0 + w, v0) not in visited and grid[(u0 + w, v0)] == c_idx:
                    w += 1
                # Grow height along v
                h = 1
                can_grow = True
                while can_grow:
                    for du in range(w):
                        key = (u0 + du, v0 + h)
                        if key not in grid or key in visited or grid[key] != c_idx:
                            can_grow = False
                            break
                    if can_grow:
                        h += 1

                for du in range(w):
                    for dv in range(h):
                        visited.add((u0 + du, v0 + dv))

                # Build 4 quad corners in voxel coordinates, shifted so x=0,y=0 center is at 0 and z=0 bottom is at 0
                def to_world(u_val: int, v_val: int) -> tuple[float, float, float]:
                    p = [0.0, 0.0, 0.0]
                    p[axis] = float(s_val)
                    p[u_ax] = float(u_val)
                    p[v_ax] = float(v_val)
                    # Center X and Y around voxel 0 (so voxel x occupies [x-0.5, x+0.5])
                    # Keep Z starting at exact 0.0 (so voxel z=0 occupies [0.0, 1.0])
                    return (
                        (p[0] - 0.5) * voxel_size,
                        (p[1] - 0.5) * voxel_size,
                        p[2] * voxel_size,
                    )

                c00 = to_world(u0, v0)
                c10 = to_world(u0 + w, v0)
                c11 = to_world(u0 + w, v0 + h)
                c01 = to_world(u0, v0 + h)

                # Verify outward normal via cross product
                v00, v10, v11, v01 = Vector(c00), Vector(c10), Vector(c11), Vector(c01)
                n_vec = (v10 - v00).cross(v11 - v00)
                desired = [0.0, 0.0, 0.0]
                desired[axis] = float(sign)
                base_i = len(verts)
                if n_vec.dot(Vector(desired)) >= 0:
                    verts.extend([c00, c10, c11, c01])
                else:
                    verts.extend([c00, c01, c11, c10])
                faces.append((base_i, base_i + 1, base_i + 2, base_i + 3))
                face_uvs.append(((c_idx + 0.5) / PALETTE_WIDTH, 0.5))
                face_mats.append(COL_MAT[c_idx])

    return verts, faces, face_uvs, face_mats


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


def create_voxel_materials(palette_png_path: str) -> list[bpy.types.Material]:
    """
    Create 3 glTF-compliant Principled BSDF materials sharing the Closest-sampled palette PNG.
    NEVER calls mat.use_nodes = True (deprecated in Blender 5.3.0).
    """
    pal_img = bpy.data.images.load(palette_png_path, check_existing=False)
    pal_img.name = "Pal_Hero_PyroIgnis.png"
    pal_img.colorspace_settings.name = "sRGB"

    specs = [
        ("Mat_Hero_PyroIgnis_Voxel", 0.78, 0.06, 0.25, 0.0),
        ("Mat_Hero_PyroIgnis_FlameEmissive", 0.35, 0.05, 0.25, 1.8),
        ("Mat_Hero_PyroIgnis_Metal", 0.32, 0.78, 0.50, 0.0),
    ]
    mats = []
    for name, rough, metal, spec, emit_strength in specs:
        mat = bpy.data.materials.new(name=name)
        nt = mat.node_tree
        bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
        bsdf.inputs["Roughness"].default_value = rough
        bsdf.inputs["Metallic"].default_value = metal
        if "Specular IOR Level" in bsdf.inputs:
            bsdf.inputs["Specular IOR Level"].default_value = spec

        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = pal_img
        tex.interpolation = "Closest"
        tex.extension = "EXTEND"
        tex.location = (-360, 220)
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])

        if emit_strength > 0.0 and "Emission Color" in bsdf.inputs:
            nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
            bsdf.inputs["Emission Strength"].default_value = emit_strength

        mats.append(mat)
    return mats


def build_skinned_mesh(
    vc: VoxelCanvas,
    mats: list[bpy.types.Material],
    hero_col: bpy.types.Collection,
) -> tuple[bpy.types.Object, dict[str, list[int]]]:
    """Build single unified flat-shaded voxel mesh with exact per-part vertex index ranges."""
    mesh = bpy.data.meshes.new("Mesh_Hero_PyroIgnis")
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")

    part_vert_indices: dict[str, list[int]] = {}
    vert_cursor = 0

    for part_name, voxels in vc.parts.items():
        verts, faces, face_uvs, face_mats = greedy_mesh_part(voxels, VOXEL)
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

    # Enforce Shade Flat on every polygon
    for poly in mesh.polygons:
        poly.use_smooth = False
    mesh.update()

    obj = bpy.data.objects.new("Hero_PyroIgnis", mesh)
    for mat in mats:
        obj.data.materials.append(mat)
    hero_col.objects.link(obj)
    return obj, part_vert_indices


def build_armature_and_rigid_skin(
    mesh_obj: bpy.types.Object,
    part_vert_indices: dict[str, list[int]],
    hero_col: bpy.types.Collection,
) -> bpy.types.Object:
    """
    Create Synergy TD canonical Armature (`root -> pelvis -> torso -> head/leftArm/rightArm -> weapon`,
    `pelvis -> leftLeg/rightLeg`), bind via With Empty Groups, and assign exact weight 1.0 per part.
    """
    arm_data = bpy.data.armatures.new("Armature_Hero_PyroIgnis")
    arm_obj = bpy.data.objects.new("Armature_Hero_PyroIgnis", arm_data)
    hero_col.objects.link(arm_obj)

    bpy.ops.object.select_all(action="DESELECT")
    arm_obj.select_set(True)
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode="EDIT")

    eb = arm_data.edit_bones

    def add_bone(
        name: str,
        head: tuple[float, float, float],
        tail: tuple[float, float, float],
        parent_name: str | None = None,
        deform: bool = True,
    ):
        b = eb.new(name)
        b.head = Vector(head)
        b.tail = Vector(tail)
        b.use_deform = deform
        if parent_name:
            b.parent = eb[parent_name]
            b.use_connect = False
        return b

    # Bone coordinates aligned precisely to VOXEL = 0.030m joints
    add_bone("root",     (0.0,    0.0, 0.00), (0.0,    0.0, 0.24), None, deform=False)
    add_bone("pelvis",   (0.0,    0.0, 0.57), (0.0,    0.0, 0.69), "root", deform=True)
    add_bone("torso",    (0.0,    0.0, 0.69), (0.0,    0.0, 1.05), "pelvis", deform=True)
    add_bone("head",     (0.0,    0.0, 1.05), (0.0,    0.0, 1.44), "torso", deform=True)
    add_bone("leftArm",  (0.18,   0.0, 0.93), (0.33,  -0.05, 0.54), "torso", deform=True)
    add_bone("rightArm", (-0.18,  0.0, 0.93), (-0.33, -0.05, 0.54), "torso", deform=True)
    add_bone("weapon",   (-0.33, -0.06, 0.54), (-0.33, -0.32, 0.54), "rightArm", deform=False)
    add_bone("leftLeg",  (0.09,   0.0, 0.57), (0.09,   0.0, 0.03), "pelvis", deform=True)
    add_bone("rightLeg", (-0.09,  0.0, 0.57), (-0.09,  0.0, 0.03), "pelvis", deform=True)

    bpy.ops.object.mode_set(mode="OBJECT")

    # Apply transforms on both Mesh and Armature BEFORE skinning (G1.3 & G4.2)
    bpy.ops.object.select_all(action="DESELECT")
    mesh_obj.select_set(True)
    arm_obj.select_set(True)
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

    # Parent mesh to armature With Empty Groups (G5.1 — NEVER Automatic Weights)
    bpy.ops.object.parent_set(type="ARMATURE_NAME")

    # Assign exact weight 1.0 per rigid voxel limb
    for part_name, v_indices in part_vert_indices.items():
        vg = mesh_obj.vertex_groups.get(part_name)
        if vg is None:
            vg = mesh_obj.vertex_groups.new(name=part_name)
        vg.add(v_indices, 1.0, "REPLACE")

    return arm_obj


def build_actions_and_nla_moves(arm_obj: bpy.types.Object) -> None:
    """
    Create 5 discrete reusable Actions + 2 NLA Move tracks (move_idle, move_basic_attack)
    using only TRS pose-bone keyframes with Blender 5.3 Slotted Actions (target_id_type='OBJECT').
    """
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

    def create_action(
        name: str,
        keyframes: dict[int, dict[str, tuple[tuple[float, float, float] | None, tuple[float, float, float] | None]]],
    ) -> bpy.types.Action:
        act = bpy.data.actions.new(name=name)
        anim_data.action = act
        # Ensure Blender 5.x slot is bound to OBJECT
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

    # 1) action_idle (frames 1..24, subtle breathing & stance sway)
    act_idle = create_action(
        "action_idle",
        {
            1:  {"pelvis": ((0, 0, 0.0), (0, 0, 0)), "torso": (None, (0, 0, 0)), "leftArm": (None, (0, 0, 0)), "rightArm": (None, (0, 0, 0))},
            12: {"pelvis": ((0, 0, 0.025), (0, 0, 0)), "torso": (None, (3, 0, 0)), "leftArm": (None, (4, 0, -4)), "rightArm": (None, (4, 0, 4))},
            24: {"pelvis": ((0, 0, 0.0), (0, 0, 0)), "torso": (None, (0, 0, 0)), "leftArm": (None, (0, 0, 0)), "rightArm": (None, (0, 0, 0))},
        },
    )

    # 2) action_windup (frames 1..8, coil torso & raise right flame arm)
    act_windup = create_action(
        "action_windup",
        {
            1: {"torso": (None, (0, 0, 0)), "rightArm": (None, (0, 0, 0)), "leftArm": (None, (0, 0, 0)), "head": (None, (0, 0, 0))},
            8: {"torso": (None, (-8, 0, -24)), "rightArm": (None, (-72, 0, -18)), "leftArm": (None, (18, 0, 14)), "head": (None, (4, 0, 18))},
        },
    )

    # 3) action_strike (frames 1..6, snap torso forward & launch pyro strike)
    act_strike = create_action(
        "action_strike",
        {
            1: {"torso": (None, (-8, 0, -24)), "rightArm": (None, (-72, 0, -18)), "leftArm": (None, (18, 0, 14)), "head": (None, (4, 0, 18))},
            6: {"torso": (None, (14, 0, 28)), "rightArm": (None, (55, 0, 16)), "leftArm": (None, (-28, 0, -16)), "head": (None, (-6, 0, -18))},
        },
    )

    # 4) action_recoil (frames 1..6, absorb impact)
    act_recoil = create_action(
        "action_recoil",
        {
            1: {"torso": (None, (14, 0, 28)), "rightArm": (None, (55, 0, 16)), "pelvis": ((0, 0, 0.0), None)},
            6: {"torso": (None, (8, 0, 18)), "rightArm": (None, (32, 0, 8)), "pelvis": ((0, 0, -0.03), None)},
        },
    )

    # 5) action_recover (frames 1..10, return to neutral ready stance)
    act_recover = create_action(
        "action_recover",
        {
            1:  {"torso": (None, (8, 0, 18)), "rightArm": (None, (32, 0, 8)), "leftArm": (None, (-28, 0, -16)), "head": (None, (-6, 0, -18)), "pelvis": ((0, 0, -0.03), None)},
            10: {"torso": (None, (0, 0, 0)), "rightArm": (None, (0, 0, 0)), "leftArm": (None, (0, 0, 0)), "head": (None, (0, 0, 0)), "pelvis": ((0, 0, 0.0), None)},
        },
    )

    # Clear active action so NLA tracks drive cleanly and viewport shows neutral A-pose at rest
    anim_data.action = None
    clear_pose()
    bpy.ops.object.mode_set(mode="OBJECT")

    # Assemble NLA Move Tracks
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
    track_attack.mute = True  # mute attack track in rest viewport so neutral A-pose stays crisp

    bpy.context.scene.frame_start = 1
    bpy.context.scene.frame_end = 30
    bpy.context.scene.frame_set(1)


def build_reference_plates_and_stage(ref_dir: str) -> None:
    """
    Add cropped orthographic Image Empty reference plates in REF_Turnaround
    (following knowledge/image-to-3d-voxel-reference) + Synergy TD 1.15m build pad & lighting
    in STAGE_SynergyTD_Ref. Both REF_* and STAGE_* collections are excluded from asset export.
    """
    ref_col = get_or_create_collection("REF_Turnaround")
    stage_col = get_or_create_collection("STAGE_SynergyTD_Ref")

    plate_specs = [
        ("REF_Front", "ref_front.png", (0.0,  1.2, 0.75), (math.radians(90), 0.0, 0.0),                1.50),
        ("REF_Back",  "ref_back.png",  (0.0, -1.2, 0.75), (math.radians(90), 0.0, math.radians(180)),  1.50),
        ("REF_Left",  "ref_left.png",  (-1.2, 0.0, 0.75), (math.radians(90), 0.0, math.radians(90)),   1.50),
        ("REF_Right", "ref_right.png", (1.2,  0.0, 0.75), (math.radians(90), 0.0, math.radians(-90)),  1.50),
        ("REF_Top",   "ref_top.png",   (0.0,  0.0, -0.05), (0.0, 0.0, 0.0),                             1.15),
    ]
    for name, fname, loc, rot, size in plate_specs:
        fpath = os.path.join(ref_dir, fname)
        if not os.path.isfile(fpath):
            continue
        img = bpy.data.images.load(fpath, check_existing=False)
        img.name = f"Img_{name}.png"
        emp = bpy.data.objects.new(name=name, object_data=None)
        emp.empty_display_type = "IMAGE"
        emp.empty_display_size = size
        emp.data = img
        emp.location = loc
        emp.rotation_euler = rot
        emp.show_empty_image_orthographic = True
        emp.show_empty_image_perspective = False
        emp.show_empty_image_only_axis_aligned = True
        emp.empty_image_depth = "BACK"
        emp.empty_image_side = "FRONT"
        emp.use_empty_image_alpha = True
        emp.color = (1.0, 1.0, 1.0, 0.40)
        ref_col.objects.link(emp)

    # Synergy TD BuildPad (1.15m x 1.15m x 0.16m, top flush at Z=0)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, -0.08))
    pad = bpy.context.active_object
    pad.name = "SynergyTD_BuildPad_115cm"
    pad.scale = (1.15, 1.15, 0.16)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    for p in pad.data.polygons:
        p.use_smooth = False
    pad_mat = bpy.data.materials.new("Mat_Stage_BuildPad")
    bsdf = next(n for n in pad_mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (0.09, 0.13, 0.20, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.75
    bsdf.inputs["Metallic"].default_value = 0.05
    if "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = (0.06, 0.45, 0.42, 1.0)
        bsdf.inputs["Emission Strength"].default_value = 0.2
    pad.data.materials.append(pad_mat)
    for c in list(pad.users_collection):
        c.objects.unlink(pad)
    stage_col.objects.link(pad)

    # Lighting
    sun_data = bpy.data.lights.new("Key_Sun", type="SUN")
    sun_data.energy = 3.8
    sun_data.color = (1.0, 0.97, 0.92)
    sun = bpy.data.objects.new("Key_Sun", sun_data)
    sun.location = (4.0, -5.0, 7.0)
    sun.rotation_euler = (math.radians(46), math.radians(10), math.radians(32))
    stage_col.objects.link(sun)

    fill_data = bpy.data.lights.new("Fill_Area", type="AREA")
    fill_data.energy = 160.0
    fill_data.size = 6.0
    fill_data.color = (0.84, 0.91, 1.0)
    fill = bpy.data.objects.new("Fill_Area", fill_data)
    fill.location = (-4.5, -4.0, 3.5)
    fill.rotation_euler = (Vector((0, 0, 0.75)) - fill.location).to_track_quat("-Z", "Y").to_euler()
    stage_col.objects.link(fill)

    rim_data = bpy.data.lights.new("Rim_Area", type="AREA")
    rim_data.energy = 130.0
    rim_data.size = 4.0
    rim_data.color = (1.0, 0.85, 0.72)
    rim = bpy.data.objects.new("Rim_Area", rim_data)
    rim.location = (0.0, 4.5, 3.0)
    rim.rotation_euler = (Vector((0, 0, 0.80)) - rim.location).to_track_quat("-Z", "Y").to_euler()
    stage_col.objects.link(rim)

    world = bpy.context.scene.world
    if world is None:
        world = bpy.data.worlds.new("World")
        bpy.context.scene.world = world
    if world.node_tree:
        bg = next((n for n in world.node_tree.nodes if n.type == "BACKGROUND"), None)
        if bg is not None:
            bg.inputs["Color"].default_value = (0.10, 0.13, 0.19, 1.0)
            bg.inputs["Strength"].default_value = 0.9

    # Default hero camera (3/4 isometric perspective)
    cam_data = bpy.data.cameras.new("Camera_Hero_34")
    cam_data.lens = 50.0
    cam = bpy.data.objects.new("Camera_Hero_34", cam_data)
    cam.location = (1.8, -2.8, 1.65)
    cam.rotation_euler = (Vector((0.0, 0.0, 0.75)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    stage_col.objects.link(cam)
    bpy.context.scene.camera = cam


def configure_viewport_shading() -> None:
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                for space in area.spaces:
                    if space.type == "VIEW_3D":
                        space.shading.type = "MATERIAL"


def export_hero_glb(arm_obj: bpy.types.Object, mesh_obj: bpy.types.Object, glb_path: str) -> None:
    """Export ONLY the hero Armature + SkinnedMesh + NLA animations to glTF 2.0 binary (.glb)."""
    os.makedirs(os.path.dirname(os.path.abspath(glb_path)), exist_ok=True)
    # Unmute both NLA tracks so both move_idle and move_basic_attack export cleanly into GLB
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

    # Mute attack track again so opening .blend shows clean neutral A-pose
    for tr in arm_obj.animation_data.nla_tracks:
        tr.mute = tr.name != "move_idle"


def render_turnaround_sheet(out_dir: str) -> list[str]:
    """Render 5 orthographic views (Front, Left, Back, Right, Top) + 3/4 Hero view for visual audit."""
    os.makedirs(out_dir, exist_ok=True)
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = 560
    scene.render.resolution_y = 680
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"

    # Hide BuildPad during clean ortho turnaround shots? Keep subtle or hide REF_Turnaround (empties don't render)
    pad = bpy.data.objects.get("SynergyTD_BuildPad_115cm")
    if pad:
        pad.hide_render = True

    cam_data = bpy.data.cameras.new("Camera_Turnaround_Tmp")
    cam_obj = bpy.data.objects.new("Camera_Turnaround_Tmp", cam_data)
    bpy.context.scene.collection.objects.link(cam_obj)
    prev_cam = scene.camera
    scene.camera = cam_obj

    center = Vector((0.0, 0.0, 0.76))
    shots = [
        ("01_front.png", "ORTHO", 1.85, (0.0, -3.5, 0.76), center),
        ("02_left.png",  "ORTHO", 1.85, (3.5,  0.0, 0.76), center),
        ("03_back.png",  "ORTHO", 1.85, (0.0,  3.5, 0.76), center),
        ("04_right.png", "ORTHO", 1.85, (-3.5, 0.0, 0.76), center),
        ("05_top.png",   "ORTHO", 1.50, (0.0, -0.01, 4.0), Vector((0.0, 0.0, 0.76))),
        ("06_hero34.png","PERSP", 48.0, (1.65, -2.45, 1.55), Vector((0.0, 0.0, 0.75))),
    ]

    paths = []
    for fname, proj, scale_or_lens, loc, target in shots:
        cam_data.type = proj
        if proj == "ORTHO":
            cam_data.ortho_scale = scale_or_lens
        else:
            cam_data.lens = scale_or_lens
        cam_obj.location = Vector(loc)
        cam_obj.rotation_euler = (target - cam_obj.location).to_track_quat("-Z", "Y").to_euler()
        out_p = os.path.join(out_dir, fname)
        scene.render.filepath = out_p
        bpy.ops.render.render(write_still=True)
        paths.append(out_p)

    # Restore stage camera & pad visibility
    scene.camera = prev_cam
    bpy.data.objects.remove(cam_obj, do_unlink=True)
    bpy.data.cameras.remove(cam_data)
    if pad:
        pad.hide_render = False
    return paths


def parse_args() -> argparse.Namespace:
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--blend", default="/Users/apple/game-builder/assets/blender/heroes/hero_pyro_ignis.blend")
    p.add_argument("--glb", default="/Users/apple/game-builder/public/assets/models/hero_pyro_ignis.glb")
    p.add_argument("--palette", default="/Users/apple/game-builder/assets/textures/pal_hero_pyro_ignis.png")
    p.add_argument("--ref-dir", default="/Users/apple/game-builder/assets/references/hero_pyro_ignis")
    p.add_argument("--render-dir", default="")
    return p.parse_args(argv)


def main() -> None:
    args = parse_args()
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always", DeprecationWarning)

        reset_scene()
        bpy.context.scene.unit_settings.system = "METRIC"
        bpy.context.scene.unit_settings.scale_length = 1.0

        write_palette_png(args.palette)
        hero_col = get_or_create_collection("HERO_PyroIgnis")

        vc = sculpt_hero_pyro_ignis()
        mats = create_voxel_materials(args.palette)
        mesh_obj, part_vert_indices = build_skinned_mesh(vc, mats, hero_col)
        arm_obj = build_armature_and_rigid_skin(mesh_obj, part_vert_indices, hero_col)
        build_actions_and_nla_moves(arm_obj)
        build_reference_plates_and_stage(args.ref_dir)

        bpy.ops.file.pack_all()
        configure_viewport_shading()

        # Export GLB 2.0
        export_hero_glb(arm_obj, mesh_obj, args.glb)

        # Save .blend
        os.makedirs(os.path.dirname(os.path.abspath(args.blend)), exist_ok=True)
        bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(args.blend))

        if args.render_dir:
            render_turnaround_sheet(args.render_dir)

        # Report metrics
        mesh = mesh_obj.data
        tri_count = sum(len(p.vertices) - 2 for p in mesh.polygons)
        xs = [v.co.x for v in mesh.vertices]
        ys = [v.co.y for v in mesh.vertices]
        zs = [v.co.z for v in mesh.vertices]
        dims = (round(max(xs) - min(xs), 3), round(max(ys) - min(ys), 3), round(max(zs) - min(zs), 3))
        total_voxels = sum(len(v) for v in vc.parts.values())
        glb_size = os.path.getsize(args.glb)

        print(
            f"HERO_PYRO_IGNIS_BUILT voxels={total_voxels} triangles={tri_count} "
            f"dims_m={dims} z_min={min(zs):.4f} glb_bytes={glb_size} warnings={len(caught)}"
        )
        for w in caught:
            print("  WARN:", w.filename, w.lineno, w.message)


if __name__ == "__main__":
    main()
