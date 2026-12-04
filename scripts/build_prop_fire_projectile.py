#!/usr/bin/env python3
"""
Build the 3D Voxel static projectile prop 'prop_fire_projectile' from the 3-view
orthographic sheet (FRONT, TOP, SIDE) in a brand-new Blender 5.3+ file.

Refined pass after Soft Gate visual audit:
  - Saturated layered fire palette (low-emission outer crimson/orange + bright emissive yellow/white core)
  - Crisp solid crimson halo ring with clean air gap and bold silver-rimmed obsidian cardinal diamonds
  - Sculpted teardrop flame petals around the 4 cardinal points matching FRONT view
  - Clean 100% open hollow teardrop tail eye matching TOP view
  - Lean greedy-meshed triangle count suitable for Three.js InstancedMesh batching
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

VOXEL = 0.025
PALETTE_WIDTH = 32

# Curated high-saturation fire & ornate metal palette
# mat_slot:
#   0 = FlameBody (rich saturated crimson/orange/gold, subtle glow 0.45 so AgX keeps vivid hues!)
#   1 = FlameCore (incandescent white-yellow inner core, strong glow 1.45)
#   2 = RingEnamel (satin deep crimson ring + dark obsidian diamond jewels)
#   3 = Metal (bright silver diamond frames & ring rim)
PALETTE = [
    ("core_white",     (255, 252, 205, 255), 1),  # 0 incandescent white-yellow center
    ("flame_yellow",   (255, 212,  56, 255), 1),  # 1 bright glowing yellow inner flame
    ("flame_gold",     (250, 146,  24, 255), 0),  # 2 rich amber-gold flame body
    ("flame_orange",   (228,  76,  20, 255), 0),  # 3 vivid vermilion-orange flame
    ("flame_crimson",  (164,  34,  18, 255), 0),  # 4 deep fiery crimson outer rim/tip
    ("ring_crimson",   (162,  36,  26, 255), 2),  # 5 ornate halo ring crimson enamel
    ("gem_obsidian",   ( 34,  28,  28, 255), 2),  # 6 dark obsidian diamond jewel center
    ("metal_silver",   (224, 220, 214, 255), 3),  # 7 bright silver trim & diamond frame
]

COL = {name: idx for idx, (name, _rgba, _slot) in enumerate(PALETTE)}
COL_MAT = {idx: slot for idx, (_name, _rgba, slot) in enumerate(PALETTE)}

# Vertical center voxel so lowest fin tip rests at exact z = 0 (Z_min = 0.0m)
CZ = 13


def sculpt_fire_projectile() -> VoxelCanvas:
    vc = VoxelCanvas(COL)
    P = "projectile"

    # =========================================================================
    # 1. BLAZING SPEARHEAD NOSE CONE (y = -21 .. +1)
    # =========================================================================
    nose_radii = {
        -21: 0.6,
        -20: 1.2,
        -19: 1.7,
        -18: 2.2,
        -17: 2.7,
        -16: 3.1,
        -15: 3.4,
        -14: 3.7,
        -13: 3.8,
        -12: 3.9,
        -11: 3.8,
        -10: 3.6,
        -9:  3.3,
        -8:  3.0,
        -7:  2.7,  # clean hollow gap inside halo ring (r_in = 5.6)
        -6:  2.6,
        -5:  2.7,
        -4:  3.0,
        -3:  2.8,
        -2:  2.5,
        -1:  2.2,
         0:  1.9,
         1:  1.6,
    }
    for y, r in nose_radii.items():
        lim = int(math.ceil(r))
        for x in range(-lim, lim + 1):
            for dz in range(-lim, lim + 1):
                d = math.hypot(x, dz)
                if d <= r:
                    frac = d / max(r, 0.01)
                    if y <= -19:
                        cname = "flame_crimson" if y == -21 else "flame_orange"
                    elif frac < 0.48 and -14 <= y <= -4:
                        cname = "core_white"
                    elif frac < 0.72 and -17 <= y <= -2:
                        cname = "flame_yellow"
                    elif frac < 0.88:
                        cname = "flame_gold"
                    elif frac < 0.96:
                        cname = "flame_orange"
                    else:
                        cname = "flame_crimson"
                    vc.set(P, x, y, CZ + dz, cname)

    # Front fireball wavy flame corona tongues (matching FRONT Elevation sun-fireball)
    for sx, sz in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
        vc.set(P, sx * 3, -12, CZ + sz * 3, "flame_orange")
        vc.set(P, sx * 3, -11, CZ + sz * 3, "flame_crimson")

    # =========================================================================
    # 2. SOLID CRIMSON & SILVER HALO RING + 4 CARDINAL DIAMONDS (y = -7 .. -5)
    # =========================================================================
    # Clean solid crimson ring (r = 5.6..7.3) framed by crisp silver edge on front/back rim
    for y in (-7, -6, -5):
        for x in range(-8, 9):
            for dz in range(-8, 9):
                d = math.hypot(x, dz)
                if 5.6 <= d <= 7.35:
                    if y == -6:
                        cname = "ring_crimson"
                    elif d <= 6.1 or d >= 6.95:
                        cname = "metal_silver"
                    else:
                        cname = "ring_crimson"
                    vc.set(P, x, y, CZ + dz, cname)

    # 4 Bold Cardinal Silver-Framed Dark Obsidian Diamond Studs (Top, Bottom, Left, Right)
    cardinal_studs = [
        (0,  7, 0,  1),   # Top (+Z)
        (0, -7, 0, -1),   # Bottom (-Z)
        (7,  0, 1,  0),   # Left (+X)
        (-7, 0, -1, 0),   # Right (-X)
    ]
    for cx, cdz, nx, nz in cardinal_studs:
        for y in (-7, -6, -5):
            for u in (-1, 0, 1):
                for v in (-1, 0, 1):
                    if abs(u) + abs(v) <= 1:
                        px = cx + u
                        pz = CZ + cdz + v
                        vc.set(P, px, y, pz, "gem_obsidian" if (u == 0 and v == 0) else "metal_silver")
        # Front/back crisp diamond jewel prominence
        vc.set(P, cx, -8, CZ + cdz, "gem_obsidian")
        vc.set(P, cx, -4, CZ + cdz, "gem_obsidian")
        for u, v in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            vc.set(P, cx + u, -7, CZ + cdz + v, "metal_silver")
            vc.set(P, cx + u, -5, CZ + cdz + v, "metal_silver")

    # =========================================================================
    # 3. WIDE SWEPT HORIZONTAL FLAME WINGS (+X / -X) — TOP & FRONT Views
    # =========================================================================
    # Smooth sculpted phoenix wings sweeping outward to |x|=14 with teardrop cross-section in FRONT view!
    h_wing_profile = [
        # (y, x_in, x_out, hz)
        (-4,  2,  8, 1),
        (-3,  2,  9, 1),
        (-2,  3, 10, 1),
        (-1,  4, 11, 1),
        ( 0,  5, 12, 1),
        ( 1,  6, 13, 1),
        ( 2,  7, 13, 1),
        ( 3,  8, 14, 0),
        ( 4,  9, 14, 0),
        ( 5, 11, 15, 0),
        ( 6, 12, 15, 0),
        ( 7, 14, 15, 0),
    ]
    for side in (-1, 1):
        for y, x_in, x_out, hz in h_wing_profile:
            span = max(1, x_out - x_in)
            for x_abs in range(x_in, x_out + 1):
                t = (x_abs - x_in) / span
                for dz in range(-hz, hz + 1):
                    # Teardrop taper: fuller near diamond base, razor-sharp toward tip
                    if hz > 0 and t > 0.60 and dz != 0:
                        continue
                    if y <= -1 and t < 0.38 and dz == 0:
                        cname = "flame_yellow"
                    elif t < 0.62 and y <= 2:
                        cname = "flame_gold"
                    elif t < 0.85 and y <= 4:
                        cname = "flame_orange"
                    else:
                        cname = "flame_crimson"
                    vc.set(P, side * x_abs, y, CZ + dz, cname)
        # Inner curved flame barb tucking cleanly back behind wing (TOP view)
        for y, x_abs, cname in [
            (1, 5, "flame_gold"), (2, 6, "flame_orange"),
            (3, 7, "flame_orange"), (4, 8, "flame_crimson"),
        ]:
            vc.set(P, side * x_abs, y, CZ, cname)

    # =========================================================================
    # 4. STREAMLINED VERTICAL FLAME FINS (+Z / -Z) — SIDE & FRONT Views
    # =========================================================================
    # Bottom tip reaches CZ - 13 = 0 (exact ground contact Z_min = 0.0m!)
    v_fin_profile = [
        # (y, z_in, z_out, hx)
        (-4,  2,  8, 1),
        (-3,  2,  9, 1),
        (-2,  3, 10, 1),
        (-1,  3, 10, 1),
        ( 0,  4, 11, 1),
        ( 1,  5, 11, 1),
        ( 2,  6, 12, 0),
        ( 3,  7, 12, 0),
        ( 4,  8, 13, 0),  # exact z = 0 at vdir=-1!
        ( 5,  9, 13, 0),
        ( 6, 11, 13, 0),
        ( 7, 12, 13, 0),
    ]
    for vdir in (-1, 1):
        for y, z_in, z_out, hx in v_fin_profile:
            span = max(1, z_out - z_in)
            for z_abs in range(z_in, z_out + 1):
                t = (z_abs - z_in) / span
                for dx in range(-hx, hx + 1):
                    if hx > 0 and t > 0.60 and dx != 0:
                        continue
                    if y <= -1 and t < 0.38 and dx == 0:
                        cname = "flame_yellow"
                    elif t < 0.62 and y <= 2:
                        cname = "flame_gold"
                    elif t < 0.85 and y <= 4:
                        cname = "flame_orange"
                    else:
                        cname = "flame_crimson"
                    vc.set(P, dx, y, CZ + vdir * z_abs, cname)
        # Sleek inner barb flame in SIDE view
        for y, z_abs, cname in [
            (2, 5, "flame_gold"), (3, 6, "flame_orange"),
            (4, 7, "flame_orange"), (5, 8, "flame_crimson"),
        ]:
            vc.set(P, 0, y, CZ + vdir * z_abs, cname)

    # =========================================================================
    # 5. SPLIT HOLLOW TEARDROP FLAME EYE & SPEAR TAIL (y = 2 .. +22)
    # =========================================================================
    # Keeps x = 0 completely hollow for y = 4..11 so TOP view shows the iconic open flame eye!
    tail_split = [
        # (y, x_inner_gap, x_outer, z_half)
        ( 2, 0, 2, 1),
        ( 3, 1, 3, 1),
        ( 4, 2, 4, 1),
        ( 5, 2, 4, 1),
        ( 6, 3, 5, 1),
        ( 7, 3, 5, 1),
        ( 8, 3, 5, 1),
        ( 9, 2, 4, 1),
        (10, 2, 4, 1),
        (11, 2, 3, 1),
        (12, 1, 3, 1),
        (13, 0, 2, 1),
        (14, 0, 2, 1),
        (15, 0, 1, 0),
        (16, 0, 1, 0),
        (17, 0, 1, 0),
        (18, 0, 0, 0),
        (19, 0, 0, 0),
        (20, 0, 0, 0),
        (21, 0, 0, 0),
        (22, 0, 0, 0),
    ]
    for y, x_gap, x_out, hz in tail_split:
        for side in (-1, 1):
            for x_abs in range(x_gap, x_out + 1):
                if x_abs == 0 and side == -1:
                    continue
                for dz in range(-hz, hz + 1):
                    if hz > 0 and x_abs == x_out and dz != 0:
                        continue
                    if y <= 5 and dz == 0 and x_abs == x_gap:
                        cname = "flame_yellow"
                    elif y <= 10 and dz == 0:
                        cname = "flame_gold" if x_abs <= x_gap + 1 else "flame_orange"
                    elif y <= 16:
                        cname = "flame_orange" if x_abs == x_gap else "flame_crimson"
                    else:
                        cname = "flame_crimson"
                    vc.set(P, side * x_abs, y, CZ + dz, cname)

    # Matching vertical split-flame streams in SIDE view (keeping center hollow!)
    for y, z_gap, z_out in [
        (3, 1, 2), (4, 2, 3), (5, 2, 3), (6, 2, 4), (7, 2, 4),
        (8, 2, 4), (9, 2, 3), (10, 2, 3), (11, 1, 2), (12, 1, 2),
    ]:
        for vdir in (-1, 1):
            for z_abs in range(z_gap, z_out + 1):
                cname = "flame_gold" if (y <= 6 and z_abs == z_gap) else ("flame_orange" if z_abs < z_out else "flame_crimson")
                vc.set(P, 0, y, CZ + vdir * z_abs, cname)

    # =========================================================================
    # 6. DETACHED FLOATING EMBER DROPLETS (TOP & SIDE views)
    # =========================================================================
    for side in (-1, 1):
        vc.set(P, side * 3, 16, CZ, "flame_gold")
        vc.set(P, side * 4, 17, CZ, "flame_orange")
        vc.set(P, side * 4, 18, CZ, "flame_crimson")
        vc.set(P, 0, 16, CZ + side * 3, "flame_gold")
        vc.set(P, 0, 17, CZ + side * 4, "flame_orange")
        vc.set(P, 0, 18, CZ + side * 4, "flame_crimson")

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
    mesh = bpy.data.meshes.new("Mesh_Prop_FireProjectile")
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

    obj = bpy.data.objects.new("Prop_FireProjectile", mesh)
    for m in mats:
        obj.data.materials.append(m)
    col.objects.link(obj)

    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    return obj


def build_stage_and_refs(ref_dir: str) -> None:
    center_z = (CZ + 0.5) * VOXEL
    setup_orthographic_ref_empties(
        ref_dir=ref_dir,
        plates=[
            ("REF_Front", "ref_front.png", (0.0,  0.90, center_z), (90.0, 0.0,  0.0), 0.78),
            ("REF_Top",   "ref_top.png",   (0.0,  0.00, -0.05),    (0.0,  0.0, 90.0), 1.15),
            ("REF_Side",  "ref_side.png",  (0.75, 0.00, center_z), (90.0, 0.0, -90.0), 1.15),
        ],
        collection_name="REF_Turnaround",
    )

    stage_col = bpy.data.collections.new("STAGE_SynergyTD_Ref")
    bpy.context.scene.collection.children.link(stage_col)

    sun_data = bpy.data.lights.new("Key_Sun", type="SUN")
    sun_data.energy = 3.2
    sun_data.color = (1.0, 0.97, 0.92)
    sun = bpy.data.objects.new("Key_Sun", sun_data)
    sun.location = (3.0, -4.0, 5.0)
    sun.rotation_euler = (math.radians(48), math.radians(10), math.radians(30))
    stage_col.objects.link(sun)

    fill_data = bpy.data.lights.new("Fill_Area", type="AREA")
    fill_data.energy = 110.0
    fill_data.size = 5.0
    fill_data.color = (0.82, 0.90, 1.0)
    fill = bpy.data.objects.new("Fill_Area", fill_data)
    fill.location = (-3.5, -3.0, 2.5)
    fill.rotation_euler = (Vector((0, 0, center_z)) - fill.location).to_track_quat("-Z", "Y").to_euler()
    stage_col.objects.link(fill)

    world = bpy.context.scene.world or bpy.data.worlds.new("World")
    bpy.context.scene.world = world
    if world.node_tree:
        bg = next((n for n in world.node_tree.nodes if n.type == "BACKGROUND"), None)
        if bg is not None:
            bg.inputs["Color"].default_value = (0.055, 0.075, 0.115, 1.0)
            bg.inputs["Strength"].default_value = 0.80

    cam_data = bpy.data.cameras.new("Camera_Prop_34")
    cam_data.lens = 50.0
    cam = bpy.data.objects.new("Camera_Prop_34", cam_data)
    cam.location = (1.20, -1.60, 0.95)
    cam.rotation_euler = (Vector((0.0, 0.0, center_z)) - cam.location).to_track_quat("-Z", "Y").to_euler()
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
    scene.render.resolution_x = 640
    scene.render.resolution_y = 480
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"

    cam_data = bpy.data.cameras.new("Camera_Ortho_Tmp")
    cam_obj = bpy.data.objects.new("Camera_Ortho_Tmp", cam_data)
    bpy.context.scene.collection.objects.link(cam_obj)
    prev_cam = scene.camera
    scene.camera = cam_obj

    cz = (CZ + 0.5) * VOXEL
    center = Vector((0.0, 0.0, cz))
    shots = [
        ("01_front.png", "ORTHO", 0.96, (0.0, -2.5, cz), center),
        ("02_top.png",   "ORTHO", 1.38, (0.0, 0.01, 3.0), center),
        ("03_side.png",  "ORTHO", 1.38, (2.5, 0.0, cz), center),
        ("04_hero34.png","PERSP", 48.0, (1.20, -1.50, 0.92), center),
    ]
    for fname, proj, val, loc, tgt in shots:
        cam_data.type = proj
        if proj == "ORTHO":
            cam_data.ortho_scale = val
        else:
            cam_data.lens = val
        cam_obj.location = Vector(loc)
        if fname == "02_top.png":
            cam_obj.rotation_euler = (0.0, 0.0, math.radians(90))
        else:
            cam_obj.rotation_euler = (tgt - cam_obj.location).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = os.path.join(out_dir, fname)
        bpy.ops.render.render(write_still=True)

    scene.camera = prev_cam
    bpy.data.objects.remove(cam_obj, do_unlink=True)
    bpy.data.cameras.remove(cam_data)


def parse_args() -> argparse.Namespace:
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--blend", default="/Users/apple/game-builder/assets/blender/props/prop_fire_projectile.blend")
    p.add_argument("--glb", default="/Users/apple/game-builder/public/assets/models/prop_fire_projectile.glb")
    p.add_argument("--palette", default="/Users/apple/game-builder/assets/textures/pal_prop_fire_projectile.png")
    p.add_argument("--ref-dir", default="/Users/apple/game-builder/assets/references/prop_fire_projectile")
    p.add_argument("--render-dir", default="")
    return p.parse_args(argv)


def main() -> None:
    args = parse_args()
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always", DeprecationWarning)

        reset_scene()
        bpy.context.scene.unit_settings.system = "METRIC"
        bpy.context.scene.unit_settings.scale_length = 1.0

        write_palette_png(args.palette, PALETTE, PALETTE_WIDTH)

        prop_col = bpy.data.collections.new("PROP_FireProjectile")
        bpy.context.scene.collection.children.link(prop_col)

        vc = sculpt_fire_projectile()
        mats = create_pbr_palette_materials(
            args.palette,
            specs=[
                ("Mat_Prop_FireProjectile_FlameBody",  0.55, 0.00, 0.20, 0.45),
                ("Mat_Prop_FireProjectile_FlameCore",  0.25, 0.00, 0.20, 1.45),
                ("Mat_Prop_FireProjectile_RingEnamel", 0.45, 0.15, 0.35, 0.00),
                ("Mat_Prop_FireProjectile_Metal",      0.26, 0.85, 0.55, 0.00),
            ],
            image_name="Pal_Prop_FireProjectile.png",
        )
        mesh_obj = build_static_mesh(vc, mats, prop_col)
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

        print(
            f"PROP_FIRE_PROJECTILE_BUILT voxels={total_voxels} triangles={tri_count} "
            f"dims_m={dims} z_min={min(zs):.4f} glb_bytes={glb_size} warnings={len(caught)}"
        )
        for w in caught:
            print("  WARN:", w.filename, w.lineno, w.message)


if __name__ == "__main__":
    main()
