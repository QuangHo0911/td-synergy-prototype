#!/usr/bin/env python3
"""
Blender 5.3+ headless inspector for voxel-3d-model-output-contract v1.0.0.
Inspects a .blend file directly and prints a single JSON report between markers:
  CONTRACT_BLEND_JSON_START
  { ... }
  CONTRACT_BLEND_JSON_END

Usage:
  /Applications/Blender.app/Contents/MacOS/Blender --background --python-exit-code 1 \
      <file.blend> --python scripts/inspect_blend_contract.py -- \
      --asset-class rigged_character [--collection ASSETS_WIP]
"""

from __future__ import annotations

import argparse
import json
import math
import sys

import bpy
from mathutils import Vector

REQUIRED_BONES = [
    "root",
    "pelvis",
    "torso",
    "head",
    "leftArm",
    "rightArm",
    "leftLeg",
    "rightLeg",
]

REQUIRED_BONE_EDGES = [
    ("root", "pelvis"),
    ("pelvis", "torso"),
    ("pelvis", "leftLeg"),
    ("pelvis", "rightLeg"),
    ("torso", "head"),
    ("torso", "leftArm"),
    ("torso", "rightArm"),
]

FORBIDDEN_CYCLES_NODE_TYPES = {
    "SHADERTORGB",
    "SCRIPT",
    "TEX_NOISE",
    "TEX_VORONOI",
    "TEX_WAVE",
    "TEX_MUSGRAVE",
    "TEX_MAGIC",
}

EPS = 1e-3


def parse_args() -> argparse.Namespace:
    argv = sys.argv
    if "--" in argv:
        argv = argv[argv.index("--") + 1 :]
    else:
        argv = []
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--asset-class",
        required=True,
        choices=["rigged_character", "static_prop_or_terrain", "rigid_weapon_prop"],
    )
    parser.add_argument("--collection", default="")
    return parser.parse_args(argv)


def vec_close(v, target, eps=EPS) -> bool:
    return all(abs(float(a) - float(b)) <= eps for a, b in zip(v, target))


def collect_objects(collection_name: str) -> list[bpy.types.Object]:
    if collection_name:
        col = bpy.data.collections.get(collection_name)
        if col is None:
            return []
        return list(col.all_objects)
    # Exclude stage/ref helper collections if present when inspecting full asset file
    out = []
    for obj in bpy.context.scene.objects:
        col_names = {c.name for c in obj.users_collection}
        if any(n.startswith("STAGE_") or n.startswith("REF_") for n in col_names):
            continue
        out.append(obj)
    return out


def inspect_blend(asset_class: str, collection_name: str) -> dict:
    errors: list[dict] = []
    warnings_out: list[dict] = []

    def fail(gate: str, message: str) -> None:
        errors.append({"gate": gate, "message": message})

    def warn(gate: str, message: str) -> None:
        warnings_out.append({"gate": gate, "message": message})

    objects = collect_objects(collection_name)
    meshes = [o for o in objects if o.type == "MESH"]
    armatures = [o for o in objects if o.type == "ARMATURE"]

    if not meshes:
        fail("G1.0", f"No mesh objects found in .blend (collection={collection_name or '<scene>'})")

    # 1) Mesh, Shading & Transform Hygiene
    total_tris = 0
    for obj in meshes:
        mesh: bpy.types.Mesh = obj.data
        tri_count = sum(max(0, len(p.vertices) - 2) for p in mesh.polygons)
        total_tris += tri_count

        if tri_count == 0:
            fail("G1.0", f"Mesh '{obj.name}' has 0 triangles")

        # G1.1: Shade Flat
        smooth_count = sum(1 for p in mesh.polygons if p.use_smooth)
        if smooth_count > 0:
            fail("G1.1", f"Mesh '{obj.name}' has {smooth_count} smooth-shaded faces; all voxel faces must use Shade Flat")

        # G1.4: Negative scale check
        if any(s < 0.0 for s in obj.scale):
            fail("G1.4", f"Mesh '{obj.name}' has negative scale {tuple(round(s, 4) for s in obj.scale)}")

        # G1.3: Applied Rotation & Scale
        if not vec_close(obj.scale, (1.0, 1.0, 1.0)):
            fail("G1.3", f"Mesh '{obj.name}' has unapplied scale {tuple(round(s, 4) for s in obj.scale)} (expected 1,1,1)")
        if not vec_close(obj.rotation_euler, (0.0, 0.0, 0.0)):
            fail("G1.3", f"Mesh '{obj.name}' has unapplied rotation {tuple(round(math.degrees(r), 2) for r in obj.rotation_euler)} deg")

        # G1.2: Grounded Z_min (for standalone/root character or static prop)
        if asset_class != "rigid_weapon_prop" and len(mesh.vertices) > 0:
            world_z = [(obj.matrix_world @ v.co).z for v in mesh.vertices]
            z_min = min(world_z)
            if abs(z_min) > 0.05:
                warn("G1.2", f"Mesh '{obj.name}' world Z_min={z_min:.4f}m (expected ~0.0m grounded)")

        # 2 & 3) Materials & Textures
        if not obj.material_slots:
            fail("G3.1", f"Mesh '{obj.name}' has no material assigned")
        for slot in obj.material_slots:
            mat = slot.material
            if mat is None:
                fail("G3.1", f"Mesh '{obj.name}' has an empty material slot")
                continue
            nt = mat.node_tree
            if nt is None:
                fail("G3.1", f"Material '{mat.name}' has no shader node tree")
                continue

            bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
            if bsdf is None:
                fail("G3.1", f"Material '{mat.name}' is missing Principled BSDF (required for glTF pbrMetallicRoughness)")
            else:
                rough = float(bsdf.inputs["Roughness"].default_value) if "Roughness" in bsdf.inputs else -1.0
                metal = float(bsdf.inputs["Metallic"].default_value) if "Metallic" in bsdf.inputs else -1.0
                if not (0.0 <= rough <= 1.0):
                    fail("G3.2", f"Material '{mat.name}' Roughness={rough} outside [0,1]")
                if not (0.0 <= metal <= 1.0):
                    fail("G3.2", f"Material '{mat.name}' Metallic={metal} outside [0,1]")

            for node in nt.nodes:
                if node.type in FORBIDDEN_CYCLES_NODE_TYPES:
                    fail("G3.1", f"Material '{mat.name}' contains Cycles-only node '{node.name}' ({node.type})")
                if node.type == "TEX_IMAGE":
                    if node.interpolation != "Closest":
                        fail("G2.1", f"Material '{mat.name}' texture node '{node.name}' interpolation is '{node.interpolation}' (must be 'Closest')")
                    if node.image is not None and node.image.source == "FILE" and node.image.packed_file is None:
                        warn("G2.1", f"Image '{node.image.name}' in material '{mat.name}' is not packed into .blend")

    # 4, 5, 6) Asset-class specific skeleton, rigid rigging & animation checks
    if asset_class in ("static_prop_or_terrain", "rigid_weapon_prop"):
        if armatures:
            fail("G4.0", f"Asset class '{asset_class}' must NOT contain Armatures (found {[a.name for a in armatures]})")
        for obj in meshes:
            if any(m.type == "ARMATURE" for m in obj.modifiers):
                fail("G5.0", f"Asset class '{asset_class}' mesh '{obj.name}' must NOT have Armature modifier")
            if obj.animation_data and (obj.animation_data.action or len(obj.animation_data.nla_tracks) > 0):
                fail("G6.0", f"Asset class '{asset_class}' mesh '{obj.name}' must NOT have keyframe/NLA animations")
    else:
        # rigged_character
        if len(armatures) == 0:
            fail("G4.1", "Asset class 'rigged_character' requires an Armature")
        elif len(armatures) > 1:
            warn("G4.1", f"Multiple Armatures found: {[a.name for a in armatures]}; validating first")

        if armatures:
            arm_obj = armatures[0]
            arm_data: bpy.types.Armature = arm_obj.data

            # G4.1: Applied transforms on Armature
            if not vec_close(arm_obj.scale, (1.0, 1.0, 1.0)):
                fail("G1.3", f"Armature '{arm_obj.name}' has unapplied scale {tuple(round(s, 4) for s in arm_obj.scale)}")
            if not vec_close(arm_obj.rotation_euler, (0.0, 0.0, 0.0)):
                fail("G1.3", f"Armature '{arm_obj.name}' has unapplied rotation")

            # G4.1: Required bones & hierarchy edges
            bone_map = {b.name: b for b in arm_data.bones}
            missing_bones = [b for b in REQUIRED_BONES if b not in bone_map]
            if missing_bones:
                fail("G4.1", f"Armature '{arm_obj.name}' missing required Synergy TD bones: {missing_bones}")

            for parent_name, child_name in REQUIRED_BONE_EDGES:
                if parent_name in bone_map and child_name in bone_map:
                    child_bone = bone_map[child_name]
                    actual_parent = child_bone.parent.name if child_bone.parent else None
                    if actual_parent != parent_name:
                        fail(
                            "G4.1",
                            f"Bone hierarchy mismatch: '{child_name}' parent is '{actual_parent}' (expected '{parent_name}')",
                        )

            # G4.2 & G5.1: Skinned meshes identity transform & rigid weight = 1.0
            skinned_meshes = [
                m for m in meshes
                if any(mod.type == "ARMATURE" and mod.object == arm_obj for mod in m.modifiers)
                or m.parent == arm_obj and m.parent_type == "OBJECT"
            ]
            if not skinned_meshes:
                fail("G5.1", f"No skinned mesh bound to Armature '{arm_obj.name}'")

            deform_bone_names = {b.name for b in arm_data.bones if b.use_deform}
            for sm in skinned_meshes:
                # G4.2: Identity transform relative to armature origin
                if not vec_close(sm.location, (0.0, 0.0, 0.0)):
                    fail("G4.2", f"Skinned mesh '{sm.name}' location {tuple(round(x, 4) for x in sm.location)} must be (0,0,0) at Armature origin")

                # G5.1: Rigid voxel weights (each vertex has exactly 1 deforming bone with weight == 1.0)
                vg_names = {vg.index: vg.name for vg in sm.vertex_groups}
                blended_verts = 0
                unweighted_verts = 0
                non_unit_verts = 0
                for v in sm.data.vertices:
                    deform_groups = [
                        g for g in v.groups
                        if g.weight > 1e-4 and vg_names.get(g.group) in deform_bone_names
                    ]
                    if len(deform_groups) == 0:
                        unweighted_verts += 1
                    elif len(deform_groups) > 1:
                        blended_verts += 1
                    elif abs(deform_groups[0].weight - 1.0) > 1e-3:
                        non_unit_verts += 1

                if blended_verts > 0:
                    fail(
                        "G5.1",
                        f"Skinned mesh '{sm.name}' has {blended_verts} vertices influenced by >1 bone (likely Automatic Weights; must be rigid Empty Groups weight=1.0)",
                    )
                if unweighted_verts > 0:
                    fail("G5.1", f"Skinned mesh '{sm.name}' has {unweighted_verts} unweighted vertices")
                if non_unit_verts > 0:
                    fail("G5.1", f"Skinned mesh '{sm.name}' has {non_unit_verts} vertices with weight != 1.0")

            # G6.1 & G6.2: Discrete Actions + NLA Tracks + Blender 5.x Action Slots
            anim_data = arm_obj.animation_data
            if anim_data is None:
                fail("G6.1", f"Armature '{arm_obj.name}' has no animation_data (missing Actions & NLA Move tracks)")
            else:
                nla_tracks = list(anim_data.nla_tracks)
                actions_used: dict[str, bpy.types.Action] = {}
                if anim_data.action is not None:
                    actions_used[anim_data.action.name] = anim_data.action
                strip_count = 0
                for track in nla_tracks:
                    for strip in track.strips:
                        strip_count += 1
                        if strip.action is not None:
                            actions_used[strip.action.name] = strip.action

                if len(actions_used) == 0:
                    fail("G6.1", f"Armature '{arm_obj.name}' has 0 Actions")
                if len(nla_tracks) == 0 or strip_count == 0:
                    fail("G6.1", f"Armature '{arm_obj.name}' has no NLA Move tracks with Action strips")

                # Blender 5.x Slotted Actions check (target_id_type == 'OBJECT')
                for act_name, act in actions_used.items():
                    if hasattr(act, "slots") and len(act.slots) > 0:
                        for slot in act.slots:
                            if getattr(slot, "target_id_type", "OBJECT") != "OBJECT":
                                fail(
                                    "G6.2",
                                    f"Action '{act_name}' slot '{slot.name}' has target_id_type='{slot.target_id_type}' (expected 'OBJECT')",
                                )

    return {
        "blenderVersion": bpy.app.version_string.split()[0],
        "assetClass": asset_class,
        "meshCount": len(meshes),
        "armatureCount": len(armatures),
        "totalTriangles": total_tris,
        "passed": len(errors) == 0,
        "errors": errors,
        "warnings": warnings_out,
    }


def main() -> None:
    args = parse_args()
    report = inspect_blend(args.asset_class, args.collection)
    print("CONTRACT_BLEND_JSON_START")
    print(json.dumps(report, indent=2))
    print("CONTRACT_BLEND_JSON_END")


if __name__ == "__main__":
    main()
