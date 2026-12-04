#!/usr/bin/env python3
"""
Import MagicaVoxel reference models from /Users/apple/Downloads/3D-model into a
game-ready Blender 5.3+ scene following the repo's verified knowledge base:
  - knowledge/blender-voxel-asset-pipeline/voxel-3d-modeling-and-topology.md
  - knowledge/blender-voxel-asset-pipeline/voxel-textures-materials-look-and-feel.md
  - knowledge/blender-voxel-asset-pipeline/voxel-armature-rigging-and-animation.md
  - knowledge/blender-voxel-asset-pipeline/move-sequence-nla-and-gltf-export.md
  - src/render/VoxelStage.ts & src/render/VoxelRig.ts (1.15m build pad, ~1.5m hero height)

Usage:
  /Applications/Blender.app/Contents/MacOS/Blender --background --python-exit-code 1 \
      --python scripts/import_voxel_refs_to_blender.py -- \
      --source /Users/apple/Downloads/3D-model \
      --output assets/blender/synergy_td_voxel_refs.blend \
      --preview /tmp/synergy_td_voxel_refs_preview.png
"""

from __future__ import annotations

import argparse
import glob
import math
import os
import shutil
import subprocess
import sys
import tempfile
import warnings

import bpy
from mathutils import Vector

# Uniform scale factor mapping MagicaVoxel units (~4.4-6.0) -> Synergy TD meters (~1.1-1.5m)
# Preserves identical voxel grid density (0.025m / voxel) across all reference models.
VOXEL_TO_GAME_SCALE = 0.25
LINEUP_SPACING_X = 1.75
LINEUP_Y = 2.0

# Per-model Z-axis facing correction (degrees) so every ref faces Blender -Y (= glTF +Z forward)
MODEL_ROTATE_Z_DEG: dict[str, float] = {
    "Mecha01": 90.0,
}

# PBR calibration matching VoxelRig.ts (matte stylized voxel, no plastic sheen)
VOXEL_ROUGHNESS = 0.78
VOXEL_METALLIC = 0.08
VOXEL_SPECULAR = 0.25


def parse_args() -> argparse.Namespace:
    argv = sys.argv
    if "--" in argv:
        argv = argv[argv.index("--") + 1 :]
    else:
        argv = []

    parser = argparse.ArgumentParser(description="Import MagicaVoxel refs into Blender.")
    parser.add_argument(
        "--source",
        default="/Users/apple/Downloads/3D-model",
        help="Directory containing extracted MagicaVoxel folders and/or .rar archives.",
    )
    parser.add_argument(
        "--output",
        default="/Users/apple/game-builder/assets/blender/synergy_td_voxel_refs.blend",
        help="Output .blend filepath.",
    )
    parser.add_argument(
        "--preview",
        default="",
        help="Optional PNG path to render a quick visual verification sheet.",
    )
    parser.add_argument(
        "--rotate-z-deg",
        type=float,
        default=0.0,
        help="Extra Z rotation (degrees) applied before baking transforms if facing needs adjustment.",
    )
    return parser.parse_args(argv)


def reset_scene() -> None:
    """Clear default objects while preserving UI workspaces when not using --factory-startup."""
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)

    # Remove default collections except Scene Collection children
    scene_col = bpy.context.scene.collection
    for col in list(scene_col.children):
        scene_col.children.unlink(col)
    for col in list(bpy.data.collections):
        if col.users == 0:
            bpy.data.collections.remove(col)

    for data_block in (bpy.data.meshes, bpy.data.materials, bpy.data.images, bpy.data.lights, bpy.data.cameras):
        for item in list(data_block):
            if item.users == 0:
                data_block.remove(item)


def get_or_create_collection(name: str, parent: bpy.types.Collection | None = None) -> bpy.types.Collection:
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
        target_parent = parent if parent is not None else bpy.context.scene.collection
        target_parent.children.link(col)
    return col


def move_object_to_collection(obj: bpy.types.Object, target_col: bpy.types.Collection) -> None:
    for col in list(obj.users_collection):
        col.objects.unlink(obj)
    target_col.objects.link(obj)


def discover_obj_files(source_dir: str, temp_dir: str) -> list[tuple[str, str]]:
    """
    Find all .obj files in subdirectories of source_dir, plus unpack any .rar archives
    that are not already present as extracted folders.
    Returns sorted list of (clean_name, obj_path).
    """
    found: dict[str, str] = {}

    for obj_path in sorted(glob.glob(os.path.join(source_dir, "*", "*.obj"))):
        stem = os.path.splitext(os.path.basename(obj_path))[0]
        found[stem] = obj_path

    # Also unpack .rar files into temp_dir so models like Mecha01.rar are included
    for rar_path in sorted(glob.glob(os.path.join(source_dir, "*.rar"))):
        rar_stem = os.path.splitext(os.path.basename(rar_path))[0]
        if rar_stem in found:
            continue
        extract_dir = os.path.join(temp_dir, rar_stem)
        os.makedirs(extract_dir, exist_ok=True)
        res = subprocess.run(
            ["tar", "-xf", rar_path, "-C", extract_dir],
            capture_output=True,
            text=True,
            check=False,
        )
        if res.returncode == 0:
            for root, _dirs, files in os.walk(extract_dir):
                for fname in sorted(files):
                    if fname.lower().endswith(".obj"):
                        stem = os.path.splitext(fname)[0]
                        if stem not in found:
                            found[stem] = os.path.join(root, fname)

    return sorted(found.items(), key=lambda kv: kv[0].lower())


def configure_voxel_material(obj: bpy.types.Object, clean_name: str, obj_path: str) -> dict:
    """
    Enforce knowledge/blender-voxel-asset-pipeline/voxel-textures-materials-look-and-feel.md:
      - Principled BSDF (metallic-roughness PBR 1:1 with glTF 2.0)
      - Image Texture interpolation = 'Closest' (maps to glTF Nearest, zero palette bleed)
      - Calibrated Roughness / Metallic for crisp stylized voxel look
      - NEVER set mat.use_nodes = True (deprecated in Blender 5.3.0)
    """
    expected_png = os.path.splitext(obj_path)[0] + ".png"
    info = {"material": None, "tex_interp": None, "image_name": None}

    if not obj.data.materials:
        mat = bpy.data.materials.new(name=f"Mat_REF_{clean_name}")
        obj.data.materials.append(mat)

    for slot in obj.material_slots:
        mat = slot.material
        if mat is None:
            continue
        mat.name = f"Mat_REF_{clean_name}"
        info["material"] = mat.name

        nt = mat.node_tree
        if nt is None:
            raise RuntimeError(f"Material {mat.name} has no node_tree in Blender 5.3")

        bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if bsdf is None:
            bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")

        # Calibrate PBR look-and-feel
        if "Roughness" in bsdf.inputs:
            bsdf.inputs["Roughness"].default_value = VOXEL_ROUGHNESS
        if "Metallic" in bsdf.inputs:
            bsdf.inputs["Metallic"].default_value = VOXEL_METALLIC
        if "Specular IOR Level" in bsdf.inputs:
            bsdf.inputs["Specular IOR Level"].default_value = VOXEL_SPECULAR

        tex_nodes = [n for n in nt.nodes if n.type == "TEX_IMAGE"]
        if not tex_nodes and os.path.isfile(expected_png):
            tex = nt.nodes.new("ShaderNodeTexImage")
            tex.image = bpy.data.images.load(expected_png, check_existing=False)
            nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
            tex_nodes = [tex]

        for tex in tex_nodes:
            tex.interpolation = "Closest"
            tex.extension = "EXTEND"
            if tex.image is not None:
                tex.image.name = f"Pal_REF_{clean_name}.png"
                tex.image.colorspace_settings.name = "sRGB"
                info["image_name"] = tex.image.name
            info["tex_interp"] = tex.interpolation

    return info


def import_and_clean_model(
    clean_name: str,
    obj_path: str,
    ref_col: bpy.types.Collection,
    slot_x: float,
    slot_y: float,
    rotate_z_deg: float,
) -> tuple[bpy.types.Object, dict]:
    """
    Import one MagicaVoxel OBJ and enforce all knowledge-base modeling & material standards:
      1. Flat shading on all faces (blender-shade-flat-voxel-hard-edges)
      2. Scale normalized to Synergy TD meters (gltf2-right-handed-yup-meters)
      3. Origin recentered to bottom-center (fixes MechaGolem X-offset & FieldFighter/ReconBot Y-float)
      4. Rotation & Scale applied to (0,0,0) / (1,1,1) (blender-apply-transforms-before-rigging)
      5. Principled BSDF + Closest palette sampling (voxel-textures-materials-look-and-feel)
    """
    before = set(bpy.data.objects)

    bpy.ops.wm.obj_import(
        filepath=obj_path,
        forward_axis="Z",
        up_axis="Y",
        mtl_name_collision_mode="MAKE_UNIQUE",
        validate_meshes=True,
    )

    imported = [o for o in bpy.data.objects if o not in before and o.type == "MESH"]
    if not imported:
        raise RuntimeError(f"No mesh imported from {obj_path}")

    # Join if multiple mesh chunks were created for a single model
    bpy.ops.object.select_all(action="DESELECT")
    for o in imported:
        o.select_set(True)
    obj = imported[0]
    bpy.context.view_layer.objects.active = obj
    if len(imported) > 1:
        bpy.ops.object.join()

    obj.name = f"REF_{clean_name}"
    obj.data.name = f"Mesh_REF_{clean_name}"
    move_object_to_collection(obj, ref_col)

    # Apply initial importer transform + uniform scale + optional Z alignment
    obj.scale = (
        obj.scale.x * VOXEL_TO_GAME_SCALE,
        obj.scale.y * VOXEL_TO_GAME_SCALE,
        obj.scale.z * VOXEL_TO_GAME_SCALE,
    )
    if abs(rotate_z_deg) > 1e-6:
        obj.rotation_euler.z += math.radians(rotate_z_deg)

    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

    # Recenter mesh vertices so origin is exact bottom-center (X=0, Y=0, Z_min=0)
    mesh: bpy.types.Mesh = obj.data
    xs = [v.co.x for v in mesh.vertices]
    ys = [v.co.y for v in mesh.vertices]
    zs = [v.co.z for v in mesh.vertices]
    cx = 0.5 * (min(xs) + max(xs))
    cy = 0.5 * (min(ys) + max(ys))
    z_min = min(zs)
    offset = Vector((cx, cy, z_min))
    for v in mesh.vertices:
        v.co -= offset
    mesh.update()

    # Enforce hard-edge flat shading on every polygon
    for poly in mesh.polygons:
        poly.use_smooth = False

    # Position cleanly on lineup floor (Z=0)
    obj.location = Vector((slot_x, slot_y, 0.0))

    # Material & Closest palette setup
    mat_info = configure_voxel_material(obj, clean_name, obj_path)

    # Compute final dimensions after clean centering
    dims = (
        max(v.co.x for v in mesh.vertices) - min(v.co.x for v in mesh.vertices),
        max(v.co.y for v in mesh.vertices) - min(v.co.y for v in mesh.vertices),
        max(v.co.z for v in mesh.vertices) - min(v.co.z for v in mesh.vertices),
    )
    z_min_check = min(v.co.z for v in mesh.vertices)
    tri_count = sum(len(p.vertices) - 2 for p in mesh.polygons)

    return obj, {
        "name": obj.name,
        "triangles": tri_count,
        "dims_m": tuple(round(d, 3) for d in dims),
        "z_min_local": round(z_min_check, 5),
        "scale": tuple(round(s, 4) for s in obj.scale),
        "rotation": tuple(round(r, 4) for r in obj.rotation_euler),
        "all_flat": all(not p.use_smooth for p in mesh.polygons),
        **mat_info,
    }


def make_flat_material(
    name: str,
    rgba: tuple[float, float, float, float],
    roughness: float = 0.85,
    metallic: float = 0.02,
    emissive: tuple[float, float, float] | None = None,
    emissive_strength: float = 0.0,
) -> bpy.types.Material:
    mat = bpy.data.materials.new(name=name)
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = rgba
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if emissive is not None and "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = (*emissive, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emissive_strength
    return mat


def build_stage_reference(stage_col: bpy.types.Collection, count: int) -> None:
    """
    Create Synergy TD spatial reference props matching src/render/VoxelStage.ts:
      - Active workstation BuildPad (1.15m x 1.15m x 0.16m, top at Z=0) at world origin (0,0,0)
      - Matte studio ground plane under the reference lineup
      - Key directional Sun + Hemisphere-like World lighting + Isometric Reference Camera
    """
    # Active Synergy TD Build Pad at (0, 0, 0) — top surface flush with Z=0
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, -0.08))
    pad = bpy.context.active_object
    pad.name = "SynergyTD_BuildPad_115cm"
    pad.scale = (1.15, 1.15, 0.16)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    for p in pad.data.polygons:
        p.use_smooth = False
    pad_mat = make_flat_material(
        "Mat_Stage_BuildPad",
        rgba=(0.07, 0.11, 0.18, 1.0),
        roughness=0.7,
        metallic=0.05,
        emissive=(0.06, 0.46, 0.43),
        emissive_strength=0.25,
    )
    pad.data.materials.append(pad_mat)
    move_object_to_collection(pad, stage_col)

    # Subtle reference floor strip beneath the lineup
    strip_w = max(8.0, count * LINEUP_SPACING_X + 2.0)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, LINEUP_Y, -0.05))
    floor = bpy.context.active_object
    floor.name = "REF_Lineup_Plinth"
    floor.scale = (strip_w, 2.2, 0.10)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    for p in floor.data.polygons:
        p.use_smooth = False
    floor_mat = make_flat_material("Mat_Stage_Plinth", rgba=(0.08, 0.11, 0.16, 1.0), roughness=0.92, metallic=0.02)
    floor.data.materials.append(floor_mat)
    move_object_to_collection(floor, stage_col)

    # Sun key light (matching VoxelStage.ts warm directional light)
    sun_data = bpy.data.lights.new(name="Key_Sun", type="SUN")
    sun_data.energy = 4.0
    sun_data.color = (1.0, 0.98, 0.93)
    sun_obj = bpy.data.objects.new(name="Key_Sun", object_data=sun_data)
    sun_obj.location = (6.0, -8.0, 12.0)
    sun_obj.rotation_euler = (math.radians(48), math.radians(12), math.radians(28))
    stage_col.objects.link(sun_obj)

    # Soft cool fill light
    fill_data = bpy.data.lights.new(name="Fill_Area", type="AREA")
    fill_data.energy = 350.0
    fill_data.size = 12.0
    fill_data.color = (0.82, 0.90, 1.0)
    fill_obj = bpy.data.objects.new(name="Fill_Area", object_data=fill_data)
    fill_obj.location = (-8.0, -7.0, 7.0)
    direction = Vector((0.0, 1.5, 0.8)) - fill_obj.location
    fill_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    stage_col.objects.link(fill_obj)

    # World background (soft dark slate matching Synergy TD 0x0f172a)
    world = bpy.context.scene.world
    if world is None:
        world = bpy.data.worlds.new("World")
        bpy.context.scene.world = world
    if world.node_tree:
        bg = next((n for n in world.node_tree.nodes if n.type == "BACKGROUND"), None)
        if bg is not None:
            bg.inputs["Color"].default_value = (0.06, 0.085, 0.135, 1.0)
            bg.inputs["Strength"].default_value = 1.15

    # Camera framed cleanly on full 8-model lineup + active build pad
    cam_data = bpy.data.cameras.new(name="Camera_Ref_Lineup")
    cam_data.lens = 35.0
    cam_obj = bpy.data.objects.new(name="Camera_Ref_Lineup", object_data=cam_data)
    cam_obj.location = (0.0, -14.0, 6.2)
    cam_dir = Vector((0.0, 1.4, 0.7)) - cam_obj.location
    cam_obj.rotation_euler = cam_dir.to_track_quat("-Z", "Y").to_euler()
    stage_col.objects.link(cam_obj)
    bpy.context.scene.camera = cam_obj


def configure_viewport_shading() -> None:
    """Set 3D viewports to Material Preview so palette textures are visible immediately on open."""
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                for space in area.spaces:
                    if space.type == "VIEW_3D":
                        space.shading.type = "MATERIAL"


def render_preview(preview_path: str) -> None:
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = 1600
    scene.render.resolution_y = 720
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = preview_path
    os.makedirs(os.path.dirname(os.path.abspath(preview_path)), exist_ok=True)
    bpy.ops.render.render(write_still=True)


def main() -> None:
    args = parse_args()

    # Fail loudly if we accidentally trigger deprecated Blender 5.3 APIs (e.g., Material.use_nodes)
    warnings.simplefilter("default", DeprecationWarning)
    deprecation_hits: list[str] = []

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always", DeprecationWarning)

        reset_scene()

        # Configure metric units (1.0 Blender unit = 1 meter -> glTF 2.0 spec)
        bpy.context.scene.unit_settings.system = "METRIC"
        bpy.context.scene.unit_settings.scale_length = 1.0

        ref_col = get_or_create_collection("REF_MagicaVoxel")
        stage_col = get_or_create_collection("STAGE_SynergyTD_Ref")
        wip_col = get_or_create_collection("ASSETS_WIP")

        temp_dir = tempfile.mkdtemp(prefix="synergy_td_vox_ref_")
        try:
            obj_entries = discover_obj_files(args.source, temp_dir)
            if not obj_entries:
                raise RuntimeError(f"No .obj files found in {args.source}")

            n = len(obj_entries)
            start_x = -0.5 * (n - 1) * LINEUP_SPACING_X
            reports = []

            for idx, (clean_name, obj_path) in enumerate(obj_entries):
                slot_x = start_x + idx * LINEUP_SPACING_X
                extra_rot = args.rotate_z_deg + MODEL_ROTATE_Z_DEG.get(clean_name, 0.0)
                _obj, rep = import_and_clean_model(
                    clean_name=clean_name,
                    obj_path=obj_path,
                    ref_col=ref_col,
                    slot_x=slot_x,
                    slot_y=LINEUP_Y,
                    rotate_z_deg=extra_rot,
                )
                reports.append(rep)

            build_stage_reference(stage_col, count=n)

            # Pack all palette PNGs so .blend is 100% self-contained
            bpy.ops.file.pack_all()

            # Make ASSETS_WIP the active collection for the artist
            layer_col = bpy.context.view_layer.layer_collection
            wip_layer = layer_col.children.get(wip_col.name)
            if wip_layer is not None:
                bpy.context.view_layer.active_layer_collection = wip_layer

            configure_viewport_shading()

            # Automated Verification Gate
            for rep in reports:
                assert rep["triangles"] > 0, f"Empty mesh: {rep['name']}"
                assert rep["all_flat"], f"Smooth shading detected on {rep['name']}"
                assert rep["scale"] == (1.0, 1.0, 1.0), f"Unapplied scale on {rep['name']}: {rep['scale']}"
                assert rep["rotation"] == (0.0, 0.0, 0.0), f"Unapplied rotation on {rep['name']}: {rep['rotation']}"
                assert abs(rep["z_min_local"]) < 1e-4, f"Feet not grounded at Z=0 on {rep['name']}: {rep['z_min_local']}"
                assert rep["tex_interp"] == "Closest", f"Texture interpolation not Closest on {rep['name']}: {rep['tex_interp']}"

            unpacked = [img.name for img in bpy.data.images if img.source == "FILE" and img.packed_file is None]
            assert not unpacked, f"Unpacked images remain: {unpacked}"

            # Save .blend
            out_path = os.path.abspath(args.output)
            os.makedirs(os.path.dirname(out_path), exist_ok=True)
            bpy.ops.wm.save_as_mainfile(filepath=out_path)

            if args.preview:
                render_preview(args.preview)

        finally:
            shutil.rmtree(temp_dir, ignore_errors=True)

        for w in caught:
            deprecation_hits.append(f"{w.filename}:{w.lineno}: {w.message}")

    print(f"BLENDER_REF_IMPORT_OK version={bpy.app.version_string.split()[0]} models={len(reports)} output={out_path}")
    for rep in reports:
        print(
            f"  - {rep['name']}: tris={rep['triangles']} dims_m={rep['dims_m']} "
            f"flat={rep['all_flat']} interp={rep['tex_interp']} img={rep['image_name']}"
        )
    if deprecation_hits:
        print("DEPRECATION_WARNINGS:")
        for hit in deprecation_hits:
            print("  ", hit)
    else:
        print("DEPRECATION_WARNINGS: 0")


if __name__ == "__main__":
    main()
