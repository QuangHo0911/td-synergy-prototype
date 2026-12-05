#!/usr/bin/env python3
"""
Synergy TD — Enemy Swarm (Bầy Đàn — Voxel Thorn Crawler / Imp Runner) 3D Voxel Asset Builder
Target: Blender 5.3+ headless -> .blend + glTF 2.0 .glb + 32x1 palette PNG + 6-view Eevee renders.
Contract: image-to-3d-voxel-output-contract v1.0.0 (rigged_character, gameRole="enemy").

Coordinate Convention (Strictly Bilaterally Symmetric):
  -Y = Front (exports to glTF +Z) — forward-pointing wedge snout
  +Y = Back  (exports to glTF -Z) — upturned jagged spiked tail
  +Z = Up    (Z_min = 0.0m grounded)
  +X = Character LEFT  / -X = Character RIGHT (exact mirror across X=0)
"""

from __future__ import annotations

import argparse
import math
import os
import sys
import warnings

import bpy
import bmesh
from mathutils import Vector

SKILL_SCRIPTS_DIR = "/Users/apple/.gemini/config/skills/image-to-3d-voxel-blender/scripts"
if SKILL_SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SKILL_SCRIPTS_DIR)

from voxel_builder_lib import (
    VoxelCanvas,
    create_pbr_palette_materials,
    greedy_mesh_part,
    setup_orthographic_ref_empties,
    write_palette_png,
)

VOXEL = 0.025  # 0.025m/voxel -> height ~0.925m, length ~1.25m
PALETTE_WIDTH = 32

# Material slot indices: 0 = Matte Voxel, 1 = Emissive Lime Eye
PALETTE: list[tuple[str, tuple[int, int, int, int], int]] = [
    ("hide_emerald",  ( 42, 210, 102, 255), 0),  # Vivid Acid Emerald Hide (richer under AgX!)
    ("hide_moss",     ( 20, 134,  62, 255), 0),  # Verdant Moss Facet (side shading)
    ("hide_bright",   ( 84, 232, 134, 255), 0),  # Upper Ridge Emerald Highlight
    ("slate_deep",    ( 24,  48,  36, 255), 0),  # Deep Forest Slate (belly, paws, recesses)
    ("slate_pine",    ( 38,  74,  56, 255), 0),  # Pine Shadow Scale (ribs, horns, shins)
    ("mint_thorn",    (196, 250, 214, 255), 0),  # Pale Mint Thorn (5 dorsal spines, claws, fangs)
    ("mint_shade",    (132, 214, 164, 255), 0),  # Spine Side Facet Shade
    ("eye_glow",      (228, 255, 132, 255), 1),  # Luminous Lime Eye (Emissive!)
]

COLOR_INDEX = {name: idx for idx, (name, _, _) in enumerate(PALETTE)}
COL_TO_MAT = {idx: mat_slot for idx, (_, _, mat_slot) in enumerate(PALETTE)}


def sym_fill(vc: VoxelCanvas, part: str, x0: int, x1: int, y0: int, y1: int, z0: int, z1: int, col: str) -> None:
    """Fill mirrored across X=0 for guaranteed bilateral symmetry."""
    vc.fill(part, x0, x1, y0, y1, z0, z1, col)
    vc.fill(part, -x1, -x0, y0, y1, z0, z1, col)


def sym_set(vc: VoxelCanvas, part: str, x: int, y: int, z: int, col: str) -> None:
    vc.set(part, x, y, z, col)
    vc.set(part, -x, y, z, col)


def sculpt_enemy_swarm() -> VoxelCanvas:
    """
    Sculpt Voxel Thorn Crawler / Imp Runner directly matching enemy_swarm/character_6view.jpg.
    7 rigid deformable parts: head, torso, pelvis, leftArm, rightArm, leftLeg, rightLeg.
    """
    vc = VoxelCanvas(COLOR_INDEX)

    # =========================================================================
    # 1. HEAD (part="head", y = -24..-11, z = 12..27)
    # =========================================================================
    # Wedge-shaped cranial block (y = -18..-11, x = -5..+5, z = 14..21)
    vc.fill("head", -5, 5, -18, -11, 14, 20, "hide_emerald")
    vc.fill("head", -4, 4, -18, -12, 21, 21, "hide_emerald")  # crowned brow ridge
    vc.fill("head", -3, 3, -16, -12, 22, 22, "hide_bright")   # angular crown peak
    # Shaded cheek & side facets
    sym_fill(vc, "head", 5, 5, -17, -12, 14, 18, "hide_moss")
    # Dark forest-slate lower jaw underside
    vc.fill("head", -4, 4, -22, -12, 12, 13, "slate_deep")
    vc.fill("head", -3, 3, -24, -23, 12, 13, "slate_deep")

    # Forward-pointing angular feral snout (LOW enough at z=14..16 so slanted eyes at z=17..19 are 100% OPEN!)
    vc.fill("head", -3, 3, -22, -19, 14, 16, "hide_emerald")
    vc.fill("head", -2, 2, -24, -23, 14, 16, "hide_emerald")
    # Narrow raised snout bridge between eyes (x=-1..+1 only -> never blocks eyes!)
    vc.fill("head", -1, 1, -22, -19, 17, 17, "hide_bright")
    vc.fill("head", -1, 1, -20, -19, 18, 18, "hide_emerald")
    # Tiny dark nostril pits at tip of snout
    sym_set(vc, "head", 1, -24, 16, "slate_deep")

    # Wide grinning mouth interior (dark slate recess) + 4 crisp pale mint fangs!
    vc.fill("head", -2, 2, -24, -24, 14, 14, "slate_deep")
    sym_fill(vc, "head", 3, 3, -22, -19, 14, 14, "slate_deep")
    sym_fill(vc, "head", 4, 4, -19, -17, 14, 15, "slate_deep")
    vc.fill("head", -3, 3, -23, -21, 13, 13, "hide_moss")
    # 4 crisp pale mint fangs (#BBF7D0): 2 big jagged canines + 2 front fangs
    sym_fill(vc, "head", 3, 3, -21, -21, 14, 15, "mint_thorn")
    sym_set(vc, "head",  1, -24, 14, "mint_thorn")

    # Oversized glowing slanted yellow-mint predatory eyes (#E4FF84, EMISSIVE!)
    # Completely unobstructed on front brow plane (y = -19) AND wrapping cleanly to side profile!
    # Angry slanted dark brow overhang above eyes
    sym_fill(vc, "head", 2, 4, -19, -18, 20, 20, "slate_deep")
    sym_set(vc, "head",  2, -19, 19, "slate_deep")  # inner angry slant!
    # Slanted V-shaped glowing predatory eye blocks (proud & crystal-clear from Front, Side & 3/4!)
    sym_set(vc, "head",  2, -19, 17, "eye_glow")
    sym_set(vc, "head",  2, -19, 18, "eye_glow")
    sym_set(vc, "head",  3, -19, 18, "eye_glow")
    sym_set(vc, "head",  3, -19, 19, "eye_glow")
    sym_set(vc, "head",  4, -19, 19, "eye_glow")
    sym_set(vc, "head",  4, -18, 19, "eye_glow")
    sym_set(vc, "head",  5, -18, 18, "eye_glow")
    sym_set(vc, "head",  5, -18, 19, "eye_glow")
    # Crisp dark lower-eye rim for huge contrast
    sym_fill(vc, "head", 3, 4, -19, -19, 17, 17, "slate_deep")

    # Twin sleek swept-back dark-green horn-ears tipped in pale mint (clean delta sweep, no hook!)
    sym_fill(vc, "head", 5, 6, -15, -13, 20, 21, "slate_pine")
    sym_fill(vc, "head", 6, 7, -14, -12, 22, 23, "slate_deep")
    sym_fill(vc, "head", 7, 8, -13, -11, 24, 24, "slate_pine")
    sym_fill(vc, "head", 8, 8, -12, -10, 25, 26, "mint_thorn")
    sym_set(vc, "head",  8, -10, 27, "mint_thorn")

    # =========================================================================
    # 2. TORSO (part="torso", y = -10..+6, z = 11..36 — hunched spine + 4 dorsal spines)
    # =========================================================================
    # Hunched upper back & chest (broad diamond wedge tapering toward waist!)
    # Shoulder / neck transition (y = -10..-6, x = -6..+6, z = 15..25)
    vc.fill("torso", -6, 6, -10, -4, 16, 23, "hide_emerald")
    vc.fill("torso", -5, 5, -10, -4, 24, 25, "hide_emerald")
    vc.fill("torso", -3, 3, -9,  -3, 26, 26, "hide_bright")  # sharp dorsal ridge peak

    # Mid-back arch tapering toward hips (y = -3..+6)
    vc.fill("torso", -5, 5, -3, 2, 16, 24, "hide_emerald")
    vc.fill("torso", -3, 3, -3, 2, 25, 25, "hide_bright")
    vc.fill("torso", -4, 4,  3, 6, 16, 23, "hide_emerald")
    vc.fill("torso", -2, 2,  3, 6, 24, 24, "hide_bright")

    # Moss-shaded side flank facets (clean areas of rest)
    sym_fill(vc, "torso", 6, 6, -9, -4, 16, 21, "hide_moss")
    sym_fill(vc, "torso", 5, 5, -3,  2, 16, 21, "hide_moss")
    sym_fill(vc, "torso", 4, 4,  3,  6, 16, 20, "hide_moss")

    # Recessed dark forest-slate ribbed belly & chest plate (z = 11..15)
    vc.fill("torso", -4, 4, -10, -2, 12, 15, "slate_deep")
    vc.fill("torso", -3, 3,  -1,  6, 13, 15, "slate_deep")
    vc.fill("torso", -3, 3, -10, -6, 11, 11, "slate_deep")  # deep chest keel
    # Alternating horizontal pine-slate belly ribs (clean bands matching LEFT/RIGHT/BOTTOM views!)
    for ry in (-9, -7, -5, -3, -1, 1, 3, 5):
        z_rib = 12 if ry <= -2 else 13
        w_rib = 4 if ry <= -2 else 3
        vc.fill("torso", -w_rib, w_rib, ry, ry, z_rib, 14, "slate_pine")

    # Iconic Row of 5 Chunky Swept-Back Shark-Fin Pale Mint-Lime Dorsal Spines along X=0
    def add_dorsal_spine(part: str, y_base: int, z_base: int, height: int, base_len: int, sweep_y: int) -> None:
        """Sculpt a chunky triangular swept-back faceted crystal-bone dorsal thorn along X=0."""
        for step in range(height):
            t = step / max(1, height - 1)
            z = z_base + step
            y_shift = round(t * sweep_y)
            y_thick = max(1, round((1.0 - t * 0.78) * base_len))
            x_half = 1 if t < 0.55 else 0
            col_main = "mint_thorn" if t >= 0.2 else "mint_shade"
            vc.fill(part, -x_half, x_half, y_base + y_shift, y_base + y_shift + y_thick - 1, z, z, col_main)
            vc.set(part, 0, y_base + y_shift, z, "mint_thorn")

    # Spine 1 (neck crest)
    add_dorsal_spine("torso", y_base=-11, z_base=24, height=6, base_len=4, sweep_y=2)
    # Spine 2 (largest hero peak right behind hunched shoulders -> peaks at z=35 = 0.90m!)
    add_dorsal_spine("torso", y_base=-7,  z_base=26, height=10, base_len=5, sweep_y=4)
    # Spine 3 (tall mid-back spine)
    add_dorsal_spine("torso", y_base=-2,  z_base=25, height=8, base_len=5, sweep_y=3)
    # Spine 4 (lower-back spine)
    add_dorsal_spine("torso", y_base=3,   z_base=24, height=6, base_len=4, sweep_y=2)

    # =========================================================================
    # 3. PELVIS & JAGGED UPTURNED TAIL (part="pelvis", y = +7..+25, z = 13..27)
    # =========================================================================
    # Rear hips / rump block (cleanly behind torso y = +7..+13)
    vc.fill("pelvis", -4, 4, 7, 11, 15, 22, "hide_emerald")
    vc.fill("pelvis", -3, 3, 12, 13, 15, 20, "hide_emerald")
    sym_fill(vc, "pelvis", 4, 4, 7, 11, 15, 19, "hide_moss")
    # Dark slate under-pelvis
    vc.fill("pelvis", -3, 3, 7, 12, 13, 14, "slate_deep")
    vc.fill("pelvis", -3, 3, 9, 9,  13, 14, "slate_pine")
    vc.fill("pelvis", -2, 2, 11, 11, 13, 14, "slate_pine")

    # Spine 5 (5th major dorsal thorn over rump!)
    add_dorsal_spine("pelvis", y_base=7, z_base=22, height=5, base_len=4, sweep_y=2)

    # Short jagged upward-tilted voxel tail (y = +14..+25, rising from z=15 to z=24)
    tail_segments = [
        # (y0, y1, x_half, z_bot, z_top)
        (14, 15, 2, 14, 18),
        (16, 17, 2, 15, 19),
        (18, 19, 1, 16, 19),
        (20, 21, 1, 17, 20),
        (22, 23, 1, 19, 22),
        (24, 24, 0, 21, 24),
        (25, 25, 0, 23, 25),
    ]
    for y0, y1, xh, zb, zt in tail_segments:
        vc.fill("pelvis", -xh, xh, y0, y1, zb + 1, zt, "hide_emerald")
        vc.fill("pelvis", -xh, xh, y0, y1, zb, zb, "slate_deep")
        if xh >= 1:
            sym_fill(vc, "pelvis", xh, xh, y0, y1, zb + 1, zb + 1, "hide_moss")
    # 3 crisp small pale-mint tail thorns along upturned tail spine
    vc.fill("pelvis", 0, 0, 15, 16, 19, 20, "mint_thorn")
    vc.fill("pelvis", 0, 0, 18, 19, 20, 21, "mint_thorn")
    vc.fill("pelvis", 0, 0, 21, 22, 21, 23, "mint_thorn")

    # =========================================================================
    # 4. FORELEGS (leftArm at +X, rightArm at -X — clean gap from torso!)
    # =========================================================================
    for side_name, sx in (("leftArm", 1), ("rightArm", -1)):
        def fill_f(lx0: int, lx1: int, y0: int, y1: int, z0: int, z1: int, col: str) -> None:
            x0, x1 = sorted((lx0 * sx, lx1 * sx))
            vc.fill(side_name, x0, x1, y0, y1, z0, z1, col)

        # Hunched muscular emerald upper fore-shoulder (x = ±7..±11, clean separation from torso x<=6!)
        fill_f(7, 10, -11, -5, 15, 21, "hide_emerald")
        fill_f(8, 11, -10, -6, 13, 19, "hide_emerald")
        fill_f(11, 11, -10, -6, 13, 18, "hide_moss")  # outer deltoid facet
        fill_f(7,  7,  -10, -6, 14, 19, "hide_moss")  # inner arm facet

        # Forearm angling forward-outward in dark forest-slate (#1F3B2C / #2E523F)
        fill_f(9, 12, -11, -7, 8, 13, "slate_pine")
        fill_f(9, 12, -12, -8, 4,  8, "slate_deep")
        fill_f(10, 13, -13, -9, 2,  5, "slate_deep")
        # Crisp pine accent on outer forearm edge
        fill_f(12, 12, -11, -8, 6, 11, "slate_pine")

        # Wide splayed 3-clawed forepaw grounded flat at z = 0..2 (Z_min = 0.000m!)
        fill_f(9, 14, -15, -10, 0, 2, "slate_deep")
        fill_f(10, 13, -14, -11, 2, 2, "slate_pine")
        # 3 crisp pale mint-lime claws (#BBF7D0) pointing forward-outward
        fill_f(9,  9,  -17, -16, 0, 1, "mint_thorn")  # inner claw
        fill_f(11, 12, -18, -16, 0, 1, "mint_thorn")  # center claw (longest!)
        fill_f(14, 14, -17, -15, 0, 1, "mint_thorn")  # outer claw

    # =========================================================================
    # 5. HIND LEGS (leftLeg at +X, rightLeg at -X — coiled digitigrade haunches!)
    # =========================================================================
    for side_name, sx in (("leftLeg", 1), ("rightLeg", -1)):
        def fill_h(lx0: int, lx1: int, y0: int, y1: int, z0: int, z1: int, col: str) -> None:
            x0, x1 = sorted((lx0 * sx, lx1 * sx))
            vc.fill(side_name, x0, x1, y0, y1, z0, z1, col)

        # Clean air gap from pelvis (x<=4) -> hind legs start at x = ±5..±9 (and y = +3..+14, clean gap from forelegs!)
        # Muscular angular emerald thigh/haunch block (z = 10..20, y = +4..+12)
        fill_h(5, 9,  4, 11, 12, 19, "hide_emerald")
        fill_h(6, 9,  5, 10, 19, 20, "hide_bright")  # hip crest
        fill_h(6, 10, 6, 12, 10, 16, "hide_emerald")
        fill_h(10, 10, 6, 11, 10, 15, "hide_moss")   # outer thigh shade
        fill_h(5,  5,  5, 10, 11, 17, "hide_moss")   # inner thigh shade

        # Coiled digitigrade lower leg: bends BACK to hock (y=+10..+14, z=7..10) then FORWARD to ankle (y=+6..+10, z=2..7)
        fill_h(7, 10, 10, 14, 7, 11, "slate_pine")   # backward hock joint
        fill_h(7, 10,  8, 12, 4,  7, "slate_deep")   # lower shin angling forward
        fill_h(7, 10,  6, 10, 2,  4, "slate_deep")   # ankle transition

        # Spring-loaded 3-clawed hind paw grounded flat at z = 0..2 (Z_min = 0.000m!)
        fill_h(6, 11, 3, 9, 0, 2, "slate_deep")
        fill_h(7, 10, 4, 8, 2, 2, "slate_pine")
        # 3 crisp pale mint-lime claws pointing forward
        fill_h(6,  6,  1, 2, 0, 1, "mint_thorn")     # inner hind claw
        fill_h(8,  9,  0, 2, 0, 1, "mint_thorn")     # center hind claw
        fill_h(11, 11, 1, 2, 0, 1, "mint_thorn")     # outer hind claw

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


def build_skinned_mesh(
    vc: VoxelCanvas,
    mats: list[bpy.types.Material],
    asset_col: bpy.types.Collection,
) -> tuple[bpy.types.Object, dict[str, list[int]]]:
    """Build single unified flat-shaded voxel mesh with exact per-part vertex index ranges."""
    mesh = bpy.data.meshes.new("Mesh_Enemy_Swarm")
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")

    part_vert_indices: dict[str, list[int]] = {}
    vert_cursor = 0

    for part_name, voxels in vc.parts.items():
        verts, faces, face_uvs, face_mats = greedy_mesh_part(voxels, VOXEL, COL_TO_MAT, PALETTE_WIDTH)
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

    obj = bpy.data.objects.new("Enemy_Swarm", mesh)
    for mat in mats:
        obj.data.materials.append(mat)
    asset_col.objects.link(obj)
    return obj, part_vert_indices


def build_armature_and_rigid_skin(
    mesh_obj: bpy.types.Object,
    part_vert_indices: dict[str, list[int]],
    asset_col: bpy.types.Collection,
) -> bpy.types.Object:
    """
    Create canonical 8-bone quadruped Armature:
      root (deform=False) -> pelvis (rear hips + tail) -> torso (arched spine + spines)
      -> (head, leftArm [front-left], rightArm [front-right])
      pelvis -> (leftLeg [hind-left], rightLeg [hind-right])
    Bind via ARMATURE_NAME (Empty Groups) with exact weight 1.0 per part.
    """
    arm_data = bpy.data.armatures.new("Armature_Enemy_Swarm")
    arm_obj = bpy.data.objects.new("Armature_Enemy_Swarm", arm_data)
    asset_col.objects.link(arm_obj)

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

    add_bone("root",     (0.0,   0.00, 0.00), (0.0,   0.00, 0.20), None, deform=False)
    add_bone("pelvis",   (0.0,   0.20, 0.42), (0.0,   0.62, 0.60), "root", deform=True)
    add_bone("torso",    (0.0,   0.16, 0.44), (0.0,  -0.26, 0.48), "pelvis", deform=True)
    add_bone("head",     (0.0,  -0.28, 0.44), (0.0,  -0.60, 0.40), "torso", deform=True)
    add_bone("leftArm",  (0.22, -0.20, 0.44), (0.29, -0.35, 0.04), "torso", deform=True)
    add_bone("rightArm", (-0.22,-0.20, 0.44), (-0.29,-0.35, 0.04), "torso", deform=True)
    add_bone("leftLeg",  (0.18,  0.20, 0.40), (0.21,  0.14, 0.04), "pelvis", deform=True)
    add_bone("rightLeg", (-0.18, 0.20, 0.40), (-0.21, 0.14, 0.04), "pelvis", deform=True)

    bpy.ops.object.mode_set(mode="OBJECT")

    # Apply transforms before skinning
    bpy.ops.object.select_all(action="DESELECT")
    mesh_obj.select_set(True)
    arm_obj.select_set(True)
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

    # Bind With Empty Groups (NEVER Automatic Weights)
    bpy.ops.object.parent_set(type="ARMATURE_NAME")

    for part_name, v_indices in part_vert_indices.items():
        vg = mesh_obj.vertex_groups.get(part_name)
        if vg is None:
            vg = mesh_obj.vertex_groups.new(name=part_name)
        vg.add(v_indices, 1.0, "REPLACE")

    return arm_obj


def build_actions_and_nla_moves(arm_obj: bpy.types.Object) -> None:
    """
    Build 7 discrete Actions (id_type='OBJECT') & 4 NLA Move tracks:
    move_idle, move_walk (fast quadruped bounding gallop), move_basic_attack (lunge bite), move_hit.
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

    # 1) action_idle (1..24, alert crouched panting & feral head bob — keys ALL bones at rest on frame 1 & 24!)
    act_idle = create_action(
        "action_idle",
        {
            1:  {"pelvis": ((0, 0, 0.0), (0, 0, 0)),   "torso": (None, (0, 0, 0)),  "head": (None, (0, 0, 0)),  "leftArm": (None, (0, 0, 0)), "rightArm": (None, (0, 0, 0)), "leftLeg": (None, (0, 0, 0)), "rightLeg": (None, (0, 0, 0))},
            12: {"pelvis": ((0, 0, -0.02), (3, 0, 0)), "torso": (None, (-5, 0, 0)), "head": (None, (6, 0, 4)),  "leftArm": (None, (0, 0, 0)), "rightArm": (None, (0, 0, 0)), "leftLeg": (None, (0, 0, 0)), "rightLeg": (None, (0, 0, 0))},
            24: {"pelvis": ((0, 0, 0.0), (0, 0, 0)),   "torso": (None, (0, 0, 0)),  "head": (None, (0, 0, 0)),  "leftArm": (None, (0, 0, 0)), "rightArm": (None, (0, 0, 0)), "leftLeg": (None, (0, 0, 0)), "rightLeg": (None, (0, 0, 0))},
        },
    )

    # 2) action_walk (1..16, fast bounding / scuttling quadruped gallop!)
    act_walk = create_action(
        "action_walk",
        {
            1:  {"pelvis": ((0, 0, 0.05), (-12, 0, 0)), "torso": (None, (16, 0, 0)),  "head": (None, (-8, 0, 0)),  "leftArm": (None, (-34, 0, 0)), "rightArm": (None, (-30, 0, 0)), "leftLeg": (None, (32, 0, 0)),  "rightLeg": (None, (28, 0, 0))},
            5:  {"pelvis": ((0, 0, 0.0),  (0, 0, 0)),   "torso": (None, (0, 0, 0)),   "head": (None, (0, 0, 0)),   "leftArm": (None, (8, 0, 0)),   "rightArm": (None, (10, 0, 0)),  "leftLeg": (None, (-10, 0, 0)), "rightLeg": (None, (-8, 0, 0))},
            9:  {"pelvis": ((0, 0, -0.02),(14, 0, 0)),  "torso": (None, (-18, 0, 0)), "head": (None, (10, 0, 0)),  "leftArm": (None, (32, 0, 0)),  "rightArm": (None, (34, 0, 0)),  "leftLeg": (None, (-34, 0, 0)), "rightLeg": (None, (-32, 0, 0))},
            13: {"pelvis": ((0, 0, 0.02), (-4, 0, 0)),  "torso": (None, (6, 0, 0)),   "head": (None, (-4, 0, 0)),  "leftArm": (None, (-12, 0, 0)), "rightArm": (None, (-10, 0, 0)), "leftLeg": (None, (12, 0, 0)),  "rightLeg": (None, (10, 0, 0))},
            16: {"pelvis": ((0, 0, 0.05), (-12, 0, 0)), "torso": (None, (16, 0, 0)),  "head": (None, (-8, 0, 0)),  "leftArm": (None, (-34, 0, 0)), "rightArm": (None, (-30, 0, 0)), "leftLeg": (None, (32, 0, 0)),  "rightLeg": (None, (28, 0, 0))},
        },
    )

    # 3) action_windup (1..6, coil low back onto haunches ready to spring)
    act_windup = create_action(
        "action_windup",
        {
            1: {"pelvis": ((0, 0, 0.0), (0, 0, 0)),      "torso": (None, (0, 0, 0)),   "head": (None, (0, 0, 0)),   "leftArm": (None, (0, 0, 0)),   "rightArm": (None, (0, 0, 0))},
            6: {"pelvis": ((0, 0.08, -0.06), (16, 0, 0)), "torso": (None, (-16, 0, 0)), "head": (None, (12, 0, 0)), "leftArm": (None, (24, 0, -10)), "rightArm": (None, (24, 0, 10))},
        },
    )

    # 4) action_strike (1..6, explosive forward lunge bite!)
    act_strike = create_action(
        "action_strike",
        {
            1: {"pelvis": ((0, 0.08, -0.06), (16, 0, 0)),  "torso": (None, (-16, 0, 0)), "head": (None, (12, 0, 0)),  "leftArm": (None, (24, 0, -10)),  "rightArm": (None, (24, 0, 10))},
            6: {"pelvis": ((0, -0.14, 0.08), (-18, 0, 0)), "torso": (None, (22, 0, 0)),  "head": (None, (-18, 0, 0)), "leftArm": (None, (-42, 0, 12)),  "rightArm": (None, (-42, 0, -12))},
        },
    )

    # 5) action_recoil (1..6, snap back & plant claws on landing)
    act_recoil = create_action(
        "action_recoil",
        {
            1: {"pelvis": ((0, -0.14, 0.08), (-18, 0, 0)), "torso": (None, (22, 0, 0)), "head": (None, (-18, 0, 0))},
            6: {"pelvis": ((0, -0.05, -0.03), (6, 0, 0)),  "torso": (None, (-6, 0, 0)), "head": (None, (6, 0, 0))},
        },
    )

    # 6) action_recover (1..8, return to neutral ready crouch)
    act_recover = create_action(
        "action_recover",
        {
            1: {"pelvis": ((0, -0.05, -0.03), (6, 0, 0)), "torso": (None, (-6, 0, 0)), "head": (None, (6, 0, 0)), "leftArm": (None, (-42, 0, 12)), "rightArm": (None, (-42, 0, -12))},
            8: {"pelvis": ((0, 0, 0.0), (0, 0, 0)),       "torso": (None, (0, 0, 0)),  "head": (None, (0, 0, 0)), "leftArm": (None, (0, 0, 0)),    "rightArm": (None, (0, 0, 0))},
        },
    )

    # 7) action_hit (1..8, sharp flinch back)
    act_hit = create_action(
        "action_hit",
        {
            1: {"pelvis": ((0, 0, 0.0), (0, 0, 0)),       "torso": (None, (0, 0, 0)),   "head": (None, (0, 0, 0))},
            3: {"pelvis": ((0, 0.06, 0.03), (14, 0, 0)),  "torso": (None, (-18, 0, 8)), "head": (None, (-16, 0, -10))},
            8: {"pelvis": ((0, 0, 0.0), (0, 0, 0)),       "torso": (None, (0, 0, 0)),   "head": (None, (0, 0, 0))},
        },
    )

    anim_data.action = None
    clear_pose()
    bpy.ops.object.mode_set(mode="OBJECT")

    track_hit = anim_data.nla_tracks.new()
    track_hit.name = "move_hit"
    st_hit = track_hit.strips.new(act_hit.name, 1, act_hit)
    st_hit.action_frame_start = 1
    st_hit.action_frame_end = 8

    track_attack = anim_data.nla_tracks.new()
    track_attack.name = "move_basic_attack"
    cursor = 1
    for act, length in ((act_windup, 6), (act_strike, 6), (act_recoil, 6), (act_recover, 8)):
        strip = track_attack.strips.new(act.name, cursor, act)
        strip.action_frame_start = 1
        strip.action_frame_end = length
        cursor += length

    track_walk = anim_data.nla_tracks.new()
    track_walk.name = "move_walk"
    st_walk = track_walk.strips.new(act_walk.name, 1, act_walk)
    st_walk.action_frame_start = 1
    st_walk.action_frame_end = 16

    track_idle = anim_data.nla_tracks.new()
    track_idle.name = "move_idle"
    st_idle = track_idle.strips.new(act_idle.name, 1, act_idle)
    st_idle.action_frame_start = 1
    st_idle.action_frame_end = 24

    for tr in anim_data.nla_tracks:
        tr.mute = tr.name != "move_idle"

    bpy.context.scene.frame_start = 1
    bpy.context.scene.frame_end = 26
    bpy.context.scene.frame_set(1)


def build_reference_plates_and_stage(ref_dir: str) -> None:
    """Embed cropped orthographic Image Empties in REF_Turnaround + Synergy TD lighting stage."""
    plates = [
        ("REF_Front", "ref_front.png", (0.0,  1.2, 0.46), (90.0, 0.0,    0.0), 1.05),
        ("REF_Back",  "ref_back.png",  (0.0, -1.2, 0.46), (90.0, 0.0,  180.0), 1.05),
        ("REF_Left",  "ref_left.png",  (-1.2, 0.0, 0.46), (90.0, 0.0,   90.0), 1.30),
        ("REF_Right", "ref_right.png", (1.2,  0.0, 0.46), (90.0, 0.0,  -90.0), 1.30),
        ("REF_Top",   "ref_top.png",   (0.0,  0.0, -0.05), (0.0, 0.0,    0.0), 1.30),
    ]
    setup_orthographic_ref_empties(ref_dir, plates, collection_name="REF_Turnaround")

    stage_col = get_or_create_collection("STAGE_SynergyTD_Ref")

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
    pad.data.materials.append(pad_mat)
    for c in list(pad.users_collection):
        c.objects.unlink(pad)
    stage_col.objects.link(pad)

    # Studio 3-point lighting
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
    fill_data.color = (0.85, 0.95, 1.0)
    fill = bpy.data.objects.new("Fill_Area", fill_data)
    fill.location = (-4.5, -4.0, 3.5)
    fill.rotation_euler = (Vector((0, 0, 0.45)) - fill.location).to_track_quat("-Z", "Y").to_euler()
    stage_col.objects.link(fill)

    rim_data = bpy.data.lights.new("Rim_Area", type="AREA")
    rim_data.energy = 120.0
    rim_data.size = 4.0
    rim_data.color = (0.82, 1.0, 0.88)
    rim = bpy.data.objects.new("Rim_Area", rim_data)
    rim.location = (0.0, 4.5, 3.0)
    rim.rotation_euler = (Vector((0, 0, 0.50)) - rim.location).to_track_quat("-Z", "Y").to_euler()
    stage_col.objects.link(rim)

    world = bpy.context.scene.world
    if world is None:
        world = bpy.data.worlds.new("World")
        bpy.context.scene.world = world
    if world.node_tree:
        bg = next((n for n in world.node_tree.nodes if n.type == "BACKGROUND"), None)
        if bg is not None:
            bg.inputs["Color"].default_value = (0.11, 0.14, 0.19, 1.0)
            bg.inputs["Strength"].default_value = 0.90

    cam_data = bpy.data.cameras.new("Camera_Hero_34")
    cam_data.lens = 50.0
    cam = bpy.data.objects.new("Camera_Hero_34", cam_data)
    cam.location = (1.65, -2.15, 1.20)
    cam.rotation_euler = (Vector((0.0, 0.0, 0.42)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    stage_col.objects.link(cam)
    bpy.context.scene.camera = cam


def configure_viewport_shading() -> None:
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                for space in area.spaces:
                    if space.type == "VIEW_3D":
                        space.shading.type = "MATERIAL"


def export_asset_glb(arm_obj: bpy.types.Object, mesh_obj: bpy.types.Object, glb_path: str) -> None:
    """Export Armature + SkinnedMesh + all NLA tracks to glTF 2.0 binary (.glb)."""
    os.makedirs(os.path.dirname(os.path.abspath(glb_path)), exist_ok=True)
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
        export_def_bones=False,
        export_animations=True,
        export_animation_mode="NLA_TRACKS",
    )

    for tr in arm_obj.animation_data.nla_tracks:
        tr.mute = tr.name != "move_idle"
    for pb in arm_obj.pose.bones:
        pb.location = (0.0, 0.0, 0.0)
        pb.rotation_euler = (0.0, 0.0, 0.0)
        pb.scale = (1.0, 1.0, 1.0)
    bpy.context.scene.frame_set(1)
    bpy.context.view_layer.update()


def render_turnaround_sheet(out_dir: str) -> list[str]:
    """Render 5 orthographic views (Front, Left, Back, Right, Top) + 3/4 Hero view via Eevee."""
    os.makedirs(out_dir, exist_ok=True)
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = 640
    scene.render.resolution_y = 560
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

    center = Vector((0.0, 0.0, 0.44))
    shots = [
        ("01_front.png", "ORTHO", 1.35, (0.0, -3.2, 0.44), center),
        ("02_left.png",  "ORTHO", 1.55, (3.2,  0.0, 0.44), center),
        ("03_back.png",  "ORTHO", 1.35, (0.0,  3.2, 0.44), center),
        ("04_right.png", "ORTHO", 1.55, (-3.2, 0.0, 0.44), center),
        ("05_top.png",   "ORTHO", 1.55, (0.0, -0.01, 3.5), center),
        ("06_hero34.png","PERSP", 48.0, (1.55, -2.00, 1.15), Vector((0.0, 0.0, 0.40))),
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

    scene.camera = prev_cam
    bpy.data.objects.remove(cam_obj, do_unlink=True)
    bpy.data.cameras.remove(cam_data)
    if pad:
        pad.hide_render = False
    return paths


def parse_args() -> argparse.Namespace:
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--blend", default="/Users/apple/game-builder/assets/blender/enemies/enemy_swarm.blend")
    p.add_argument("--glb", default="/Users/apple/game-builder/public/assets/models/enemy_swarm.glb")
    p.add_argument("--palette", default="/Users/apple/game-builder/assets/textures/pal_enemy_swarm.png")
    p.add_argument("--ref-dir", default="/Users/apple/game-builder/assets/references/enemy_swarm")
    p.add_argument("--render-dir", default="/Users/apple/game-builder/assets/references/enemy_swarm/renders_3d")
    return p.parse_args(argv)


def main() -> None:
    args = parse_args()
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always", DeprecationWarning)

        reset_scene()
        bpy.context.scene.unit_settings.system = "METRIC"
        bpy.context.scene.unit_settings.scale_length = 1.0

        write_palette_png(args.palette, PALETTE, PALETTE_WIDTH)
        asset_col = get_or_create_collection("ENEMY_Swarm")

        vc = sculpt_enemy_swarm()
        mats = create_pbr_palette_materials(
            args.palette,
            [
                ("Mat_Enemy_Swarm_Voxel",    0.78, 0.05, 0.25, 0.0),
                ("Mat_Enemy_Swarm_Emissive", 0.28, 0.04, 0.25, 3.0),
            ],
            image_name="Pal_Enemy_Swarm.png",
        )

        mesh_obj, part_vert_indices = build_skinned_mesh(vc, mats, asset_col)
        arm_obj = build_armature_and_rigid_skin(mesh_obj, part_vert_indices, asset_col)
        build_actions_and_nla_moves(arm_obj)
        build_reference_plates_and_stage(args.ref_dir)

        bpy.ops.file.pack_all()
        configure_viewport_shading()

        export_asset_glb(arm_obj, mesh_obj, args.glb)

        os.makedirs(os.path.dirname(os.path.abspath(args.blend)), exist_ok=True)
        bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(args.blend))

        if args.render_dir:
            render_turnaround_sheet(args.render_dir)

        mesh = mesh_obj.data
        tri_count = sum(len(p.vertices) - 2 for p in mesh.polygons)
        xs = [v.co.x for v in mesh.vertices]
        ys = [v.co.y for v in mesh.vertices]
        zs = [v.co.z for v in mesh.vertices]
        dims = (round(max(xs) - min(xs), 3), round(max(ys) - min(ys), 3), round(max(zs) - min(zs), 3))
        total_voxels = sum(len(v) for v in vc.parts.values())
        glb_size = os.path.getsize(args.glb)

        print(
            f"ENEMY_SWARM_BUILT voxels={total_voxels} triangles={tri_count} "
            f"dims_m={dims} z_min={min(zs):.4f} glb_bytes={glb_size} warnings={len(caught)}"
        )
        for w in caught:
            print("  WARN:", w.filename, w.lineno, w.message)


if __name__ == "__main__":
    main()
