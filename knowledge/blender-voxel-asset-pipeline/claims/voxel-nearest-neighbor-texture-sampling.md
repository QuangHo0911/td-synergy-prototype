---
id: "voxel-nearest-neighbor-texture-sampling"
title: "Setting Blender's Image Texture node interpolation to Closest disables filtering for crisp"
object_type: "claim"
status: "active"
statement: "Setting Blender's Image Texture node interpolation to Closest disables filtering for crisp nearest-neighbor pixel art and voxel palettes."
claim_type: "FACT"
confidence: "HIGH"
atom_ids: ["atom-blender-closest-pixel-art", "atom-gltf-nearest-sampler"]
evidence:
  - atom: "atom-blender-closest-pixel-art"
    run: "blender-voxel-asset-261204"
    source: "docs-blender-org-manual-en-latest-render-shader-nodes"
    evidence_uri: "_evidence/blender-voxel-asset-261204/sources/blender-image-texture.txt"
    quote: "Closest:\nNo interpolation (nearest neighbor). Useful for rendering pixel art."
  - atom: "atom-gltf-nearest-sampler"
    run: "blender-voxel-asset-261204"
    source: "registry-khronos-org-gltf-specs-2-0-gltf-2-0-html"
    evidence_uri: "_evidence/blender-voxel-asset-261204/sources/khronos-gltf2-spec.txt"
    quote: "Nearest. For each requested texel coordinate, the sampler selects a texel with the nearest coordinates. This process is sometimes called “nearest neighbor”."
link_types:
  - link_type: "supported-by"
    target_id: "docs-blender-org-manual-en-latest-render-shader-nodes"
  - link_type: "supported-by"
    target_id: "registry-khronos-org-gltf-specs-2-0-gltf-2-0-html"
---

## Statement

Setting Blender's Image Texture node interpolation to Closest disables filtering for crisp nearest-neighbor pixel art and voxel palettes.

## Evidence

Quotes and captures are recorded in the evidence list of the frontmatter, one entry per ledger atom.
