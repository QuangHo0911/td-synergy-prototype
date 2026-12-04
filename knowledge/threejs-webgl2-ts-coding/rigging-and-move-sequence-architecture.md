---
id: "rigging-and-move-sequence-architecture"
title: "Hierarchical Voxel Rigging and Move Sequence Architecture"
object_type: "guide"
domain: "threejs-webgl2-ts-coding"
description: "Parent-child Object3D world matrix hierarchies and lookAt scale constraints for rigged voxel characters and Move sequences."
when:
  - "Implementing voxel character rigs, joint pivots, or multi-action Move sequences"
trust_tier: "draft"
version: "1.0.0"
source_attribution:
  - uri: "_evidence/threejs-webgl2-ts-261204/sources/threejs-object3d.txt"
    sha256: "699d3027ecf57612523f2a3a93a76110fed94c4b724ebcec3deab4249610d86f"
link_types:
  - link_type: "cites"
    target_id: "threejs-object3d-world-matrix-hierarchy"
  - link_type: "cites"
    target_id: "threejs-lookat-nonuniform-scale-failure"
  - link_type: "about"
    target_id: "three-js"
---

## Purpose

Specify how Synergy TD builds hierarchical 3D Voxel character rigs and executes multi-action Move sequences on top of Three.js `Object3D` transforms.

## When to Use / When NOT

- **Use when:** Constructing hero/enemy joint hierarchies (`root -> pelvis -> torso/head/arms/weapon/legs`) and authoring `ActionSequencer` Moves (`aim -> windup -> strike -> recoil -> recover`).
- **Do NOT use when:** Rendering static voxel terrain (use batched/instanced static geometry instead).

## Core Knowledge Content

1. **Parent-Child World Matrix Hierarchy:** Three.js `Object3D` automatically computes each joint's world matrix from its local transform and parent-child hierarchy, enabling clean modular limb and weapon rigging where each Move action animates local joint rotations/positions.
   <!-- ease:claim id=threejs-object3d-world-matrix-hierarchy -->

## Failure Modes (Mandatory)

1. **`lookAt` Under Non-Uniformly Scaled Parents:** Calling `Object3D.lookAt()` to aim a hero or weapon toward a target enemy fails when any ancestor in the rig hierarchy has non-uniform scale — always keep rig parent scales uniform (`1, 1, 1` or uniform star-level scale like `1.12, 1.12, 1.12`).
   <!-- ease:claim id=threejs-lookat-nonuniform-scale-failure -->
