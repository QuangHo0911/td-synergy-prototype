---
id: "voxel-armature-rigging-and-animation"
title: "Blender Armature Rigging and Skinning for 3D Voxel Characters"
object_type: "guide"
domain: "blender-voxel-asset-pipeline"
description: "Rigid voxel vertex-group weighting via Empty Groups, joint-attached props, glTF Linear Blend Skinning, and SkinnedMesh runtime hazards."
when:
  - "Building hero or enemy armatures, binding rigid voxel limbs/weapons, or debugging skinned meshes in Three.js"
trust_tier: "draft"
version: "1.0.0"
source_attribution:
  - uri: "_evidence/blender-voxel-asset-261204/sources/blender-armature-parenting.txt"
    sha256: "3af3e910cd235205ad005845a752347ca7c41a2927708ba8ea420dcc0cf49394"
  - uri: "_evidence/blender-voxel-asset-261204/sources/khronos-gltf2-spec.txt"
    sha256: "e31b2aad161f3b457d698ad3018894aa7cf31168e5e012b7345c70b1e03b5253"
  - uri: "_evidence/blender-voxel-asset-261204/sources/threejs-skinnedmesh.txt"
    sha256: "ba05cab0600f07cf8f4725f45809b62112b2e118406fb624a0a845c33bc209be"
link_types:
  - link_type: "cites"
    target_id: "blender-armature-empty-groups-explicit-assignment"
  - link_type: "cites"
    target_id: "gltf-threejs-skinned-mesh-joints-weights"
  - link_type: "cites"
    target_id: "gltf-rigid-prop-attached-to-joint-node"
  - link_type: "cites"
    target_id: "rigid-voxel-empty-groups-vs-automatic-weights"
  - link_type: "cites"
    target_id: "gltf-skinned-mesh-node-transform-ignored"
  - link_type: "cites"
    target_id: "threejs-skinnedmesh-bounding-sphere-culling-drift"
  - link_type: "about"
    target_id: "blender"
  - link_type: "about"
    target_id: "gltf-2"
  - link_type: "about"
    target_id: "three-js"
  - link_type: "depends-on"
    target_id: "voxel-3d-modeling-and-topology"
---

## Purpose

Specify how to rig 3D voxel characters with Blender Armatures, bind rigid voxel limbs and weapons cleanly without organic mesh stretching, and avoid glTF 2.0 / Three.js `SkinnedMesh` deformation and culling bugs.

## When to Use / When NOT

- **Use when:** Constructing hero/enemy Armatures (`root -> pelvis -> torso -> limbs -> weapon`), assigning rigid per-bone voxel weights, or attaching modular weapon props.
- **Do NOT use when:** Building static, non-animated voxel environment props or terrain tiles (export as static meshes or render with `InstancedMesh`).

## Core Knowledge Content

1. **Rigid Voxel Weighting via `Armature Deform > With Empty Groups`:** Parent voxel character meshes to the Armature using `With Empty Groups` so Blender creates empty vertex groups named after each deforming bone; then assign every vertex of each rigid voxel limb (head, torso, arm, leg) to its exact bone group with weight `1.0`.
   <!-- ease:claim id=blender-armature-empty-groups-explicit-assignment -->
2. **glTF 2.0 Linear Blend Skinning & Three.js `SkinnedMesh`:** Exported rigged voxel characters use glTF 2.0 Linear Blend Skinning (`skins`, joint hierarchies, `JOINTS_0`/`WEIGHTS_0`), which Three.js binds as a `SkinnedMesh` driven by a `Skeleton` and per-vertex skin index/weight attributes.
   <!-- ease:claim id=gltf-threejs-skinned-mesh-joints-weights -->
3. **Rigid Weapon / Prop Attachment on Joint Nodes:** For modular weapons, shields, or hats that do not need vertex deformation, attach the unskinned voxel prop mesh directly under the hand/head joint node rather than adding extra skin weights.
   <!-- ease:claim id=gltf-rigid-prop-attached-to-joint-node -->

## Failure Modes (Mandatory)

1. **Warped Voxel Limbs from `With Automatic Weights`:** Using Blender's `With Automatic Weights` (bone heat) on blocky voxel characters creates overlapping bone influences across adjacent limbs, bending and shearing rigid cubes during Pose Mode and playback.
   <!-- ease:claim id=rigid-voxel-empty-groups-vs-automatic-weights -->
2. **Unexpected Offset from Non-Identity Skinned Mesh Node Transform:** Under glTF 2.0, only joint transforms affect a skinned mesh and the skinned mesh node's own transform MUST be ignored — keep the mesh object's transform zeroed/applied at the Armature origin.
   <!-- ease:claim id=gltf-skinned-mesh-node-transform-ignored -->
3. **Animated Voxel Hero Disappearing Due to Stale Bounding Sphere:** Three.js computes a `SkinnedMesh` bounding sphere once on demand, so wide lunges or leap animations can push vertices outside the rest-pose frustum and cause premature culling or missed raycasts unless the bounding sphere is recomputed per frame (or padded/managed explicitly).
   <!-- ease:claim id=threejs-skinnedmesh-bounding-sphere-culling-drift -->
