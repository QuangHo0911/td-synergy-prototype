---
id: "blender-negative-scale-inverted-normals"
title: "Negative object scaling causes inverted shading unless surface normals are flipped when ap"
object_type: "claim"
status: "active"
statement: "Negative object scaling causes inverted shading unless surface normals are flipped when applying scale."
claim_type: "FAILURE_MODE"
confidence: "HIGH"
atom_ids: ["atom-blender-neg-scale-normals"]
evidence:
  - atom: "atom-blender-neg-scale-normals"
    run: "blender-voxel-asset-261204"
    source: "docs-blender-org-manual-en-latest-scene-layout-object"
    evidence_uri: "_evidence/blender-voxel-asset-261204/sources/blender-apply-transforms.txt"
    quote: "Flips surface normals when applying a negative scale.\nThis prevents inverted shading that can occur when objects have negative scaling."
link_types:
  - link_type: "supported-by"
    target_id: "docs-blender-org-manual-en-latest-scene-layout-object"
---

## Statement

Negative object scaling causes inverted shading unless surface normals are flipped when applying scale.

## Evidence

Quotes and captures are recorded in the evidence list of the frontmatter, one entry per ledger atom.
