#!/usr/bin/env python3
"""
Build the 3D Voxel VFX 'vfx_fire_impact_ring' (Hollow Fire Impact Ring) from its
3-view orthographic sheet (FRONT, SIDE, TOP) in a brand-new Blender 5.3+ file.

Refined after Soft Gate visual audit:
  - Radial white-yellow -> gold -> orange sunburst ground fire ring visible cleanly in TOP view
  - Low, wide, rounded dark charcoal smoke billows hugging the 4 cardinal outer edges (z=0..9)
    so they frame the blast cleanly without blocking the bottom fire bowl in FRONT/SIDE
  - Bold, ribbon-thick S-curved flame plumes on all 4 diagonal corners extending dramatically
    past the smoke in TOP view and forming the iconic U-shaped fiery chalice in FRONT/SIDE
  - 4 detached floating teardrop flame droplets above the 4 whip tips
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

VOXEL = 0.040
PALETTE_WIDTH = 32

# mat_slot:
#   0 = Smoke (matte dark charcoal/ash clouds)
#   1 = FlameBody (saturated crimson/orange/amber, subtle emission 0.45)
#   2 = FlameCore (incandescent yellow/white-hot inner ring & core, strong emission 1.45)
PALETTE = [
    ("smoke_dark",     ( 52,  43,  41, 255), 0),  # 0 deep charcoal smoke base
    ("smoke_mid",      ( 76,  65,  61, 255), 0),  # 1 warm dark ash smoke puff
    ("smoke_light",    (106,  92,  87, 255), 0),  # 2 lit smoke cloud crown
    ("core_white",     (255, 252, 196, 255), 2),  # 3 white-hot inner crater rim
    ("flame_yellow",   (255, 214,  52, 255), 2),  # 4 glowing bright yellow inner flame
    ("flame_gold",     (250, 146,  24, 255), 1),  # 5 rich golden-amber flame
    ("flame_orange",   (228,  76,  20, 255), 1),  # 6 vivid vermilion-orange flame
    ("flame_crimson",  (166,  34,  18, 255), 1),  # 7 deep fiery crimson outer rim & tips
]

COL = {name: idx for idx, (name, _rgba, _slot) in enumerate(PALETTE)}
COL_MAT = {idx: slot for idx, (_name, _rgba, slot) in enumerate(PALETTE)}


def add_smoke_puff(
    vc: VoxelCanvas,
    part: str,
    cx: float,
    cy: float,
    cz: float,
    rx: float,
    rz: float,
    only_outside_r: float = 10.6,
) -> None:
    """Stamp a wide, low billowing smoke cloud puff outside the inner fire crater."""
    ri = int(math.ceil(rx))
    zi = int(math.ceil(rz))
    for dx in range(-ri, ri + 1):
        for dy in range(-ri, ri + 1):
            for dz in range(-zi, zi + 1):
                x = int(round(cx + dx))
                y = int(round(cy + dy))
                z = int(round(cz + dz))
                if z < 0:
                    continue
                if math.hypot(x, y) < only_outside_r:
                    continue
                d = math.sqrt((dx / rx) ** 2 + (dy / rx) ** 2 + (dz / rz) ** 2)
                if d <= 1.0:
                    if dz >= rz * 0.45:
                        col = "smoke_light"
                    elif z <= 1 or dz <= -rz * 0.35:
                        col = "smoke_dark"
                    else:
                        col = "smoke_mid"
                    vc.set(part, x, y, z, col)


def sculpt_hollow_fire_impact_ring() -> VoxelCanvas:
    vc = VoxelCanvas(COL)
    P = "impact_ring"

    # =========================================================================
    # 1. LOW, WIDE BILLOWING SMOKE CLOUDS ON 4 CARDINAL SIDES (N, S, E, W)
    # =========================================================================
    # Hugs the ground & outer sides (z = 0..8) so TOP view shows rich dark smoke puffs
    # on all 4 sides, while FRONT/SIDE views show the low glowing fire rim cleanly!
    for ang in (0.0, math.pi * 0.5, math.pi, math.pi * 1.5):
        ca, sa = math.cos(ang), math.sin(ang)
        tx, ty = -sa, ca
        puff_specs = [
            # (radial_dist, tangent_offset, z_center, r_horiz, r_vert)
            (12.2,  0.0, 1.8, 3.0, 2.2),
            (12.0, -3.6, 2.0, 2.8, 2.4),
            (12.0,  3.6, 2.0, 2.8, 2.4),
            (13.2, -5.8, 3.4, 2.4, 2.6),
            (13.2,  5.8, 3.4, 2.4, 2.6),
            (13.8, -2.2, 4.2, 2.7, 2.4),
            (13.8,  2.2, 4.2, 2.7, 2.4),
            (14.0,  0.0, 5.8, 2.3, 2.0),
            # Slightly taller smoke curl specifically near the 4 corner flame bases
            (13.8, -6.5, 6.2, 2.1, 2.5),
            (13.8,  6.5, 6.2, 2.1, 2.5),
        ]
        for rad, tan_off, zc, rh, rv in puff_specs:
            px = ca * rad + tx * tan_off
            py = sa * rad + ty * tan_off
            add_smoke_puff(vc, P, px, py, zc, rh, rv, only_outside_r=10.5)

        # Small floating smoke droplets hovering off outer smoke shoulder
        for sgn in (-1, 1):
            px = int(round(ca * 14.5 + tx * (sgn * 7.2)))
            py = int(round(sa * 14.5 + ty * (sgn * 7.2)))
            vc.set(P, px, py, 9, "smoke_mid")
            vc.set(P, px, py, 10, "smoke_light")

    # =========================================================================
    # 2. RADIAL SUNBURST HOLLOW GROUND FIRE RING (z = 0..5, 360 deg)
    # =========================================================================
    # Colored strictly by radial distance from the hollow crater center so TOP view
    # explodes with bright white-yellow inner rim -> gold -> orange -> crimson jagged edge!
    for x in range(-13, 14):
        for y in range(-13, 14):
            r = math.hypot(x, y)
            if r < 7.2 or r > 12.0:
                continue
            ang = math.atan2(y, x)
            # Jagged starburst teeth around inner & outer edge
            tooth = 1.4 * (0.5 + 0.5 * math.sin(12.0 * ang))
            corner_boost = 1.8 * abs(math.sin(2.0 * ang))
            outer_limit = 10.6 + 0.9 * math.sin(8.0 * ang) + 0.7 * abs(math.sin(2.0 * ang))
            if r > outer_limit:
                continue
            inner_limit = 7.4 + 0.45 * math.sin(16.0 * ang)
            if r < inner_limit:
                continue

            max_z = int(round(1.8 + corner_boost + tooth))
            for z in range(0, max_z + 1):
                # Radial sunburst color gradient (vivid from TOP AND FRONT/SIDE!)
                if r <= 8.5:
                    cname = "core_white"
                elif r <= 9.5:
                    cname = "flame_yellow"
                elif r <= 10.3:
                    cname = "flame_gold" if z < max_z else "flame_orange"
                elif r <= 11.0:
                    cname = "flame_orange"
                else:
                    cname = "flame_crimson"
                vc.set(P, x, y, z, cname)

    # =========================================================================
    # 3. FOUR BOLD S-CURVED CORNER FLAME WHIPS (45, 135, 225, 315 deg)
    # =========================================================================
    # Thick ribbon-like flame plumes curving boldly outward in TOP view (reaching r=18.5)
    # and arching upward in a dramatic fiery chalice in FRONT & SIDE views!
    corner_angles = [math.pi * 0.25, math.pi * 0.75, math.pi * 1.25, math.pi * 1.75]
    for idx, base_ang in enumerate(corner_angles):
        # Mirror-paired S-wave curl matching TOP (Plan) reference sheet!
        curl_sign = 1.0 if (idx in (0, 2)) else -1.0
        ca, sa = math.cos(base_ang), math.sin(base_ang)
        tx, ty = -sa, ca

        for z in range(1, 31):
            t = (z - 1) / 29.0  # 0 at ring base -> 1 at upper whip tip

            # Radial sweep: starts inside sunburst ring (r=9.2) and flares dramatically
            # into the 4 diagonal corners (r -> 22.5) so TOP view shows long S-curved flame whips!
            r_spine = (
                9.2
                + 13.3 * (t ** 0.90)
                + 1.8 * math.sin(t * math.pi * 1.4)
            )
            # Bold S-curve wiggle visible from TOP view
            tan_wave = curl_sign * (3.2 * math.sin(t * math.pi * 2.0))

            cx = ca * r_spine + tx * tan_wave
            cy = sa * r_spine + ty * tan_wave

            # Bold ribbon thickness tapering smoothly into a razor-sharp whip tip
            thick = max(0.75, 3.0 * ((1.0 - 0.80 * t) ** 0.70))
            lim = int(math.ceil(thick))

            for dx in range(-lim, lim + 1):
                for dy in range(-lim, lim + 1):
                    d = math.hypot(dx, dy)
                    if d <= thick:
                        vx = int(round(cx + dx))
                        vy = int(round(cy + dy))
                        if math.hypot(vx, vy) < 7.8:
                            continue
                        frac = d / max(thick, 0.01)
                        inward_dot = (dx * (-ca) + dy * (-sa)) / max(thick, 0.01)
                        if t > 0.92:
                            cname = "flame_crimson"
                        elif t > 0.78:
                            cname = "flame_gold" if frac < 0.35 else ("flame_orange" if frac < 0.70 else "flame_crimson")
                        elif t < 0.28 and (frac < 0.55 or inward_dot > 0.25):
                            cname = "core_white" if t < 0.14 else "flame_yellow"
                        elif frac < 0.50:
                            cname = "flame_yellow" if (t < 0.52 or inward_dot > 0.35) else "flame_gold"
                        elif frac < 0.78:
                            cname = "flame_gold" if t < 0.65 else "flame_orange"
                        else:
                            cname = "flame_crimson" if (t > 0.45 or frac > 0.88) else "flame_orange"
                        vc.set(P, vx, vy, z, cname)

        # Bold mid-height flame forks/licks matching FRONT & SIDE silhouettes
        # Inner flame lick curling upward inside the chalice (z = 6..13)
        for step in range(7):
            rad = 10.4 + 0.2 * step
            z_b = 6 + step
            for off in (0, 1):
                bx = int(round(ca * (rad + off * 0.6)))
                by = int(round(sa * (rad + off * 0.6)))
                if math.hypot(bx, by) >= 8.0:
                    col = "flame_yellow" if step < 2 else ("flame_gold" if step < 4 else ("flame_orange" if step < 6 else "flame_crimson"))
                    vc.set(P, bx, by, z_b, col)

        # Outer flame spur jutting out at mid-height (z = 12..19)
        for step in range(7):
            rad = 15.2 + 0.55 * step
            z_b = 12 + step
            bx = int(round(ca * rad + tx * curl_sign * 1.4))
            by = int(round(sa * rad + ty * curl_sign * 1.4))
            col = "flame_gold" if step < 2 else ("flame_orange" if step < 5 else "flame_crimson")
            vc.set(P, bx, by, z_b, col)
            if step < 4:
                vc.set(P, int(round(ca * (rad - 0.8) + tx * curl_sign * 1.2)), int(round(sa * (rad - 0.8) + ty * curl_sign * 1.2)), z_b, "flame_orange")

        # =====================================================================
        # 4. DETACHED FLOATING FLAME DROPLET AT EACH OF THE 4 CORNERS (z = 32..35)
        # =====================================================================
        tip_r = 23.8
        tip_tan = 0.0
        tx0 = int(round(ca * tip_r + tx * tip_tan))
        ty0 = int(round(sa * tip_r + ty * tip_tan))
        vc.set(P, tx0, ty0, 32, "flame_yellow")
        vc.set(P, tx0, ty0, 33, "flame_gold")
        vc.set(P, tx0, ty0, 34, "flame_orange")
        vc.set(P, tx0, ty0, 35, "flame_crimson")
        # Give teardrop body width at z=32..33
        vc.set(P, int(round(ca * (tip_r - 0.8) + tx * tip_tan)), int(round(sa * (tip_r - 0.8) + ty * tip_tan)), 32, "flame_orange")
        vc.set(P, int(round(ca * (tip_r - 0.8) + tx * tip_tan)), int(round(sa * (tip_r - 0.8) + ty * tip_tan)), 33, "flame_crimson")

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
    mesh = bpy.data.meshes.new("Mesh_Vfx_FireImpactRing")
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

    obj = bpy.data.objects.new("Vfx_FireImpactRing", mesh)
    for m in mats:
        obj.data.materials.append(m)
    col.objects.link(obj)

    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    return obj


def build_stage_and_refs(ref_dir: str) -> None:
    setup_orthographic_ref_empties(
        ref_dir=ref_dir,
        plates=[
            ("REF_Front", "ref_front.png", (0.0,  1.25, 0.72), (90.0, 0.0,   0.0), 1.50),
            ("REF_Side",  "ref_side.png",  (1.25, 0.00, 0.72), (90.0, 0.0, -90.0), 1.50),
            ("REF_Top",   "ref_top.png",   (0.0,  0.00, -0.04), (0.0, 0.0,   0.0), 1.65),
        ],
        collection_name="REF_Turnaround",
    )

    stage_col = bpy.data.collections.new("STAGE_SynergyTD_Ref")
    bpy.context.scene.collection.children.link(stage_col)

    sun_data = bpy.data.lights.new("Key_Sun", type="SUN")
    sun_data.energy = 3.4
    sun_data.color = (1.0, 0.97, 0.92)
    sun = bpy.data.objects.new("Key_Sun", sun_data)
    sun.location = (4.0, -5.0, 6.0)
    sun.rotation_euler = (math.radians(48), math.radians(10), math.radians(30))
    stage_col.objects.link(sun)

    fill_data = bpy.data.lights.new("Fill_Area", type="AREA")
    fill_data.energy = 140.0
    fill_data.size = 6.0
    fill_data.color = (0.82, 0.90, 1.0)
    fill = bpy.data.objects.new("Fill_Area", fill_data)
    fill.location = (-4.0, -3.5, 3.0)
    fill.rotation_euler = (Vector((0, 0, 0.6)) - fill.location).to_track_quat("-Z", "Y").to_euler()
    stage_col.objects.link(fill)

    world = bpy.context.scene.world or bpy.data.worlds.new("World")
    bpy.context.scene.world = world
    if world.node_tree:
        bg = next((n for n in world.node_tree.nodes if n.type == "BACKGROUND"), None)
        if bg is not None:
            bg.inputs["Color"].default_value = (0.055, 0.075, 0.115, 1.0)
            bg.inputs["Strength"].default_value = 0.85

    cam_data = bpy.data.cameras.new("Camera_Vfx_34")
    cam_data.lens = 48.0
    cam = bpy.data.objects.new("Camera_Vfx_34", cam_data)
    cam.location = (2.3, -2.7, 2.2)
    cam.rotation_euler = (Vector((0.0, 0.0, 0.62)) - cam.location).to_track_quat("-Z", "Y").to_euler()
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
    scene.render.resolution_x = 600
    scene.render.resolution_y = 600
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"

    cam_data = bpy.data.cameras.new("Camera_Ortho_Tmp")
    cam_obj = bpy.data.objects.new("Camera_Ortho_Tmp", cam_data)
    bpy.context.scene.collection.objects.link(cam_obj)
    prev_cam = scene.camera
    scene.camera = cam_obj

    center = Vector((0.0, 0.0, 0.72))
    shots = [
        ("01_front.png", "ORTHO", 2.25, (0.0, -4.0, 0.72), center),
        ("02_side.png",  "ORTHO", 2.25, (4.0,  0.0, 0.72), center),
        ("03_top.png",   "ORTHO", 2.40, (0.0, -0.01, 4.5), Vector((0.0, 0.0, 0.5))),
        ("04_hero34.png","PERSP", 46.0, (2.6, -3.1, 2.50), Vector((0.0, 0.0, 0.62))),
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


def parse_args() -> argparse.Namespace:
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--blend", default="/Users/apple/game-builder/assets/blender/vfx/vfx_fire_impact_ring.blend")
    p.add_argument("--glb", default="/Users/apple/game-builder/public/assets/models/vfx_fire_impact_ring.glb")
    p.add_argument("--palette", default="/Users/apple/game-builder/assets/textures/pal_vfx_fire_impact_ring.png")
    p.add_argument("--ref-dir", default="/Users/apple/game-builder/assets/references/vfx_fire_impact_ring")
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

        vfx_col = bpy.data.collections.new("VFX_FireImpactRing")
        bpy.context.scene.collection.children.link(vfx_col)

        vc = sculpt_hollow_fire_impact_ring()
        mats = create_pbr_palette_materials(
            args.palette,
            specs=[
                ("Mat_Vfx_FireImpact_Smoke",     0.92, 0.00, 0.15, 0.00),
                ("Mat_Vfx_FireImpact_FlameBody", 0.55, 0.00, 0.20, 0.45),
                ("Mat_Vfx_FireImpact_FlameCore", 0.25, 0.00, 0.20, 1.45),
            ],
            image_name="Pal_Vfx_FireImpactRing.png",
        )
        mesh_obj = build_static_mesh(vc, mats, vfx_col)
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
            f"VFX_FIRE_IMPACT_RING_BUILT voxels={total_voxels} triangles={tri_count} "
            f"dims_m={dims} z_min={min(zs):.4f} glb_bytes={glb_size} warnings={len(caught)}"
        )
        for w in caught:
            print("  WARN:", w.filename, w.lineno, w.message)


if __name__ == "__main__":
    main()
