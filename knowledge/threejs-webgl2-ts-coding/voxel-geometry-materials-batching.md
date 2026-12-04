---
id: "voxel-geometry-materials-batching"
title: "3D Pixel / Voxel Batching, InstancedMesh, and Texture Lifecycle"
object_type: "guide"
domain: "threejs-webgl2-ts-coding"
description: "Draw-call batching with InstancedMesh and immutable Texture disposal rules for 3D Pixel / Voxel rendering."
when:
  - "Building voxel terrain, hero/enemy meshes, or pixel textures in Three.js"
trust_tier: "draft"
version: "1.0.0"
source_attribution:
  - uri: "_evidence/threejs-webgl2-ts-261204/sources/threejs-instancedmesh.txt"
    sha256: "26867872b40ead93480dc57a952a748ce89207afe2edb79618f82a7deb6e7450"
  - uri: "_evidence/threejs-webgl2-ts-261204/sources/threejs-texture.txt"
    sha256: "4795eafe65becdb922f40252bebed9f3d23d6a52e5688f269d14cfc7892c33a4"
  - uri: "_evidence/threejs-webgl2-ts-261204/sources/mdn-webgl-best-practices.txt"
    sha256: "e294c94c34e3ee9f82d6272c3a28c9309b76e634d74614cf3f3d5c6ea729b0d9"
  - uri: "_evidence/threejs-webgl2-ts-261204/sources/threejs-buffergeometry.txt"
    sha256: "b67a68ed2cd0a3b08fb262e795110a31b1492ff60d4837f17891d6af91191f2d"
  - uri: "_evidence/threejs-webgl2-ts-261204/sources/webgl2fundamentals-instancing.txt"
    sha256: "92f9feaaa761a297fc35ffb6bf1e9f5b79798875003280af2e08f31af6a9ae0e"
link_types:
  - link_type: "cites"
    target_id: "webgl-batching-draw-calls"
  - link_type: "cites"
    target_id: "threejs-instancedmesh-batching"
  - link_type: "cites"
    target_id: "threejs-texture-immutable-after-use"
  - link_type: "about"
    target_id: "three-js"
  - link_type: "about"
    target_id: "webgl2"
  - link_type: "cites"
    target_id: "threejs-texture-magfilter-linear-default"
  - link_type: "cites"
    target_id: "threejs-buffergeometry-morph-immutable"
---

## Purpose

Define draw-call batching and texture lifecycle rules for Synergy TD's 3D Pixel / Voxel terrain, units, and VFX in Three.js + WebGL2.

## When to Use / When NOT

- **Use when:** Rendering repeated voxel blocks, projectiles, particle bursts, or managing pixel-art palette textures.
- **Do NOT use when:** Animating a single unique hero rig with independent per-joint transforms (use hierarchical `Object3D` rigs instead).

## Core Knowledge Content

1. **Batching Draw Calls:** Combining many small draws into fewer, larger WebGL draw calls is the primary lever for maintaining 60 FPS across Desktop and Mobile WebGL2.
   <!-- ease:claim id=webgl-batching-draw-calls -->
2. **InstancedMesh for Repeated Voxels:** Use `THREE.InstancedMesh` (backed by WebGL2 instanced drawing) whenever rendering many voxel tiles, projectiles, or particles that share the same geometry and material with different world transforms.
   <!-- ease:claim id=threejs-instancedmesh-batching -->
3. **Explicit `NearestFilter` for Crisp 3D Pixel Textures:** Because `THREE.Texture` defaults `magFilter` to `LinearFilter` when a texel covers more than one screen pixel, always override `magFilter = THREE.NearestFilter` on pixel-art voxel palettes to prevent blurry texel interpolation.
   <!-- ease:claim id=threejs-texture-magfilter-linear-default -->

## Failure Modes (Mandatory)

1. **Mutating a Texture After First Render:** After a `THREE.Texture` is used for the first time, its dimensions, format, and type cannot be changed in place — you must call `texture.dispose()` and instantiate a new texture.
   <!-- ease:claim id=threejs-texture-immutable-after-use -->
2. **Mutating `BufferGeometry` Morph Attributes After First Render:** Once a `BufferGeometry` has been rendered, its morph attribute data cannot be mutated in place; you must call `geometry.dispose()` and create a new `BufferGeometry` instance.
   <!-- ease:claim id=threejs-buffergeometry-morph-immutable -->
