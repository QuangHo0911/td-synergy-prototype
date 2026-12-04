---
id: "voxel-textures-materials-look-and-feel"
title: "3D Voxel Textures, Principled BSDF Materials, and Look-and-Feel"
object_type: "guide"
domain: "blender-voxel-asset-pipeline"
description: "Principled BSDF metallic-roughness PBR calibration, Closest/Nearest pixel-palette filtering, and glTF texture disposal rules."
when:
  - "Authoring pixel-art voxel palettes, PBR materials, or Blender Python material scripts for glTF 2.0 and Three.js"
trust_tier: "draft"
version: "1.0.0"
source_attribution:
  - uri: "_evidence/blender-voxel-asset-261204/sources/blender-principled-bsdf.txt"
    sha256: "1a2c346d4e90f84c6cbf94068adb955c27bb6db3a3993e3564f6f65fc390452b"
  - uri: "_evidence/blender-voxel-asset-261204/sources/blender-image-texture.txt"
    sha256: "1343828bcf4246d214d0f082f0a3b0b93b1de4fc32f84e1dd1bb8a48ffc3a9fd"
  - uri: "_evidence/blender-voxel-asset-261204/sources/khronos-gltf2-spec.txt"
    sha256: "e31b2aad161f3b457d698ad3018894aa7cf31168e5e012b7345c70b1e03b5253"
  - uri: "_evidence/blender-voxel-asset-261204/sources/threejs-gltfloader.txt"
    sha256: "d235f8d37ce9cc382721d1145826b7a24139d32c201ecbc51dabb0de11b71477"
  - uri: "_evidence/blender-voxel-asset-261204/sources/local-blender-voxel-move-proof.txt"
    sha256: "62d95a17f08769a072916e39eab487c7dd68ca62f436369d6f0c3b5d2e6a36a0"
link_types:
  - link_type: "cites"
    target_id: "pbr-metallic-roughness-material-model"
  - link_type: "cites"
    target_id: "voxel-nearest-neighbor-texture-sampling"
  - link_type: "cites"
    target_id: "blender-principled-roughness-metallic-range"
  - link_type: "cites"
    target_id: "gltf-image-bitmap-disposal-leak"
  - link_type: "cites"
    target_id: "blender-53-material-use-nodes-deprecation"
  - link_type: "about"
    target_id: "blender"
  - link_type: "about"
    target_id: "gltf-2"
  - link_type: "about"
    target_id: "three-js"
---

## Purpose

Define Blender Principled BSDF PBR material setup, pixel-art palette texture sampling, and runtime GPU texture cleanup so 3D voxel assets preserve their crisp look-and-feel from Blender viewport to Three.js / WebGL2.

## When to Use / When NOT

- **Use when:** Creating palette textures, dialing metallic/roughness material look-and-feel in Blender, or loading `.glb` voxel assets via `GLTFLoader`.
- **Do NOT use when:** Authoring Cycles-only procedural shaders (`Shader To RGB`, custom OSL nodes, or procedural noise trees) that cannot map to glTF 2.0 `pbrMetallicRoughness`.

## Core Knowledge Content

1. **Standard PBR Metallic-Roughness Pipeline:** Author voxel shaders on Blender's `Principled BSDF` (OpenPBR-aligned) so base color, metallic, and roughness parameters translate 1:1 into glTF 2.0's `pbrMetallicRoughness` material model in Three.js.
   <!-- ease:claim id=pbr-metallic-roughness-material-model -->
2. **Crisp Pixel-Art / Voxel Palette Sampling (`Closest` → `Nearest`):** Set the Blender `Image Texture` node interpolation to `Closest` (nearest neighbor) so pixel-art palette atlases stay sharp with zero bilinear bleeding; this maps directly to glTF 2.0's `Nearest` texture sampler mode.
   <!-- ease:claim id=voxel-nearest-neighbor-texture-sampling -->
3. **Roughness Calibration for Voxel Look-and-Feel:** Dial `Principled BSDF` `Roughness` deliberately between `0.0` (mirror-sharp specular highlights for gems/metal trim) and `1.0` (fully diffuse matte look for cloth/stone/wood voxels) to separate material silhouettes cleanly under game lighting.
   <!-- ease:claim id=blender-principled-roughness-metallic-range -->

## Failure Modes (Mandatory)

1. **Image Bitmap VRAM Leaks on glTF Unload:** Image bitmaps created by Three.js `GLTFLoader` are not automatically reclaimed by JavaScript garbage collection — explicitly close/dispose textures and bitmaps whenever unloading a voxel hero or stage `.glb`.
   <!-- ease:claim id=gltf-image-bitmap-disposal-leak -->
2. **`Material.use_nodes` Deprecation in Blender 5.3+ Automation:** Setting `mat.use_nodes = True` in Blender 5.3.0 `bpy` scripts emits a `DeprecationWarning` slated for removal in Blender 6.0; guard or remove deprecated `use_nodes` assignments in automated asset-generation pipelines.
   <!-- ease:claim id=blender-53-material-use-nodes-deprecation -->
