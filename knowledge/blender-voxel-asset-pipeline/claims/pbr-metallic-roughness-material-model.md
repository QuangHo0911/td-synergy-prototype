---
id: "pbr-metallic-roughness-material-model"
title: "Blender's Principled BSDF implements a standard PBR shader compatible with metallic-roughn"
object_type: "claim"
status: "active"
statement: "Blender's Principled BSDF implements a standard PBR shader compatible with metallic-roughness workflows across external 3D engines."
claim_type: "FACT"
confidence: "HIGH"
atom_ids: ["atom-blender-principled-pbr", "atom-gltf-pbr-metallic-roughness"]
evidence:
  - atom: "atom-blender-principled-pbr"
    run: "blender-voxel-asset-261204"
    source: "docs-blender-org-manual-en-latest-render-shader-nodes-shader"
    evidence_uri: "_evidence/blender-voxel-asset-261204/sources/blender-principled-bsdf.txt"
    quote: "It is based on the OpenPBR Surface shading model, and provides parameters\ncompatible with similar PBR shaders found in other software,\nsuch as the Disney and Standard Surface models."
  - atom: "atom-gltf-pbr-metallic-roughness"
    run: "blender-voxel-asset-261204"
    source: "registry-khronos-org-gltf-specs-2-0-gltf-2-0-html"
    evidence_uri: "_evidence/blender-voxel-asset-261204/sources/khronos-gltf2-spec.txt"
    quote: "All parameters related to the metallic-roughness material model are defined under the pbrMetallicRoughness property of material object."
link_types:
  - link_type: "supported-by"
    target_id: "docs-blender-org-manual-en-latest-render-shader-nodes-shader"
  - link_type: "supported-by"
    target_id: "registry-khronos-org-gltf-specs-2-0-gltf-2-0-html"
---

## Statement

Blender's Principled BSDF implements a standard PBR shader compatible with metallic-roughness workflows across external 3D engines.

## Evidence

Quotes and captures are recorded in the evidence list of the frontmatter, one entry per ledger atom.
