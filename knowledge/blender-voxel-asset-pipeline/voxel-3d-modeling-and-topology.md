---
id: "voxel-3d-modeling-and-topology"
title: "Blender 3D Voxel Modeling, Hard-Edge Shading, and Transform Standards"
object_type: "guide"
domain: "blender-voxel-asset-pipeline"
description: "Flat-shaded voxel hard edges, pre-rig transform application, negative-scale normal safety, and glTF 2.0 +Y-up meter conventions."
when:
  - "Authoring or cleaning 3D voxel meshes in Blender before texturing, rigging, or exporting to glTF 2.0"
trust_tier: "draft"
version: "1.0.0"
source_attribution:
  - uri: "_evidence/blender-voxel-asset-261204/sources/blender-mesh-shading.txt"
    sha256: "154fd1ade7c74c5c6710e32743b45711b6bcb11bc5d68809b000dc1ce3bac2e0"
  - uri: "_evidence/blender-voxel-asset-261204/sources/blender-apply-transforms.txt"
    sha256: "afd67bbb0300179edf20ecf69edbb1559a93e5d0c0ba852152f5b5714e93f27f"
  - uri: "_evidence/blender-voxel-asset-261204/sources/khronos-gltf2-spec.txt"
    sha256: "e31b2aad161f3b457d698ad3018894aa7cf31168e5e012b7345c70b1e03b5253"
link_types:
  - link_type: "cites"
    target_id: "blender-shade-flat-voxel-hard-edges"
  - link_type: "cites"
    target_id: "gltf2-right-handed-yup-meters"
  - link_type: "cites"
    target_id: "blender-apply-transforms-before-rigging"
  - link_type: "cites"
    target_id: "blender-negative-scale-inverted-normals"
  - link_type: "about"
    target_id: "blender"
  - link_type: "about"
    target_id: "gltf-2"
---

## Purpose

Establish game-ready 3D voxel modeling, hard-edge shading, transform hygiene, and coordinate-system conventions in Blender 5.3+ before texturing, rigging, or exporting to glTF 2.0.

## When to Use / When NOT

- **Use when:** Modeling voxel characters, props, weapons, or modular terrain blocks in Blender destined for glTF 2.0 (`.glb`) and Three.js / WebGL2.
- **Do NOT use when:** Sculpting organic high-poly meshes intended for normal-map baking and smooth subdivision deformation.

## Core Knowledge Content

1. **Flat Shading for Crisp Voxel Silhouettes:** Mark voxel faces with `Shade Flat` (`Face > Shade Flat`) so every face corner normal matches its polygon normal, keeping block boundaries crisp and readable rather than smoothed across corners.
   <!-- ease:claim id=blender-shade-flat-voxel-hard-edges -->
2. **Coordinate System & Real-World Scale (`+Y` Up, Meters):** glTF 2.0 uses a right-handed coordinate system measured in meters with `+Y` up, `+Z` forward, and `-X` right — author voxel models in Blender with clean meter-scale unit proportions and forward facing cleanly aligned for export conversion.
   <!-- ease:claim id=gltf2-right-handed-yup-meters -->

## Failure Modes (Mandatory)

1. **Applying Transforms After Rigging Breaks Poses & Curves:** Applying Location/Rotation/Scale to an armature after rigging does not update pose locations, animation curves, or constraints — always run `Object > Apply > Rotation & Scale` (`Ctrl+A`) on both voxel meshes and the armature before creating bone weights or animations.
   <!-- ease:claim id=blender-apply-transforms-before-rigging -->
2. **Negative Scale Causing Inverted Shading:** Mirroring voxel limbs with negative scale (e.g., `scale.x = -1`) flips normals inside-out in WebGL2 backface culling unless normals are flipped back when applying scale (`Corrective Flip Normals`).
   <!-- ease:claim id=blender-negative-scale-inverted-normals -->
