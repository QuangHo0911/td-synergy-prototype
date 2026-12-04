---
id: "gltf-skinned-mesh-node-transform-ignored"
title: "In glTF 2.0, only joint transforms deform a skinned mesh while the skinned mesh node's own"
object_type: "claim"
status: "active"
statement: "In glTF 2.0, only joint transforms deform a skinned mesh while the skinned mesh node's own transform must be ignored."
claim_type: "FAILURE_MODE"
confidence: "HIGH"
atom_ids: ["atom-gltf-skinned-mesh-transform-ignored"]
evidence:
  - atom: "atom-gltf-skinned-mesh-transform-ignored"
    run: "blender-voxel-asset-261204"
    source: "registry-khronos-org-gltf-specs-2-0-gltf-2-0-html"
    evidence_uri: "_evidence/blender-voxel-asset-261204/sources/khronos-gltf2-spec.txt"
    quote: "Only the joint transforms are applied to the skinned mesh; the transform of the skinned mesh node MUST be ignored."
link_types:
  - link_type: "supported-by"
    target_id: "registry-khronos-org-gltf-specs-2-0-gltf-2-0-html"
---

## Statement

In glTF 2.0, only joint transforms deform a skinned mesh while the skinned mesh node's own transform must be ignored.

## Evidence

Quotes and captures are recorded in the evidence list of the frontmatter, one entry per ledger atom.
