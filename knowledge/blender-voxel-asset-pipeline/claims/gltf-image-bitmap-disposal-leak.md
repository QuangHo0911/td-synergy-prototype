---
id: "gltf-image-bitmap-disposal-leak"
title: "Three.js GLTFLoader image bitmaps are not automatically reclaimed by JavaScript garbage co"
object_type: "claim"
status: "active"
statement: "Three.js GLTFLoader image bitmaps are not automatically reclaimed by JavaScript garbage collection and require explicit disposal."
claim_type: "FAILURE_MODE"
confidence: "HIGH"
atom_ids: ["atom-three-gltfloader-bitmap-gc"]
evidence:
  - atom: "atom-three-gltfloader-bitmap-gc"
    run: "blender-voxel-asset-261204"
    source: "threejs-org-docs-pages-gltfloader-html"
    evidence_uri: "_evidence/blender-voxel-asset-261204/sources/threejs-gltfloader.txt"
    quote: "Be advised that image bitmaps are not\nautomatically GC-collected when they are no longer referenced, and they require special handling during\nthe disposal process."
link_types:
  - link_type: "supported-by"
    target_id: "threejs-org-docs-pages-gltfloader-html"
---

## Statement

Three.js GLTFLoader image bitmaps are not automatically reclaimed by JavaScript garbage collection and require explicit disposal.

## Evidence

Quotes and captures are recorded in the evidence list of the frontmatter, one entry per ledger atom.
