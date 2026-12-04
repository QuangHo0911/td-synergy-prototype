---
id: "blender-apply-transforms-before-rigging"
title: "Applying object transforms to an armature after rigging does not update pose locations, an"
object_type: "claim"
status: "active"
statement: "Applying object transforms to an armature after rigging does not update pose locations, animation curves, or constraints, so transforms must be applied before rigging."
claim_type: "FAILURE_MODE"
confidence: "HIGH"
atom_ids: ["atom-blender-apply-before-rig"]
evidence:
  - atom: "atom-blender-apply-before-rig"
    run: "blender-voxel-asset-261204"
    source: "docs-blender-org-manual-en-latest-scene-layout-object"
    evidence_uri: "_evidence/blender-voxel-asset-261204/sources/blender-apply-transforms.txt"
    quote: "Applying transforms to armatures is supported, but it does not affect pose locations,\nanimation curves, or constraints.\nIt is recommended to apply transforms before rigging and animation."
link_types:
  - link_type: "supported-by"
    target_id: "docs-blender-org-manual-en-latest-scene-layout-object"
---

## Statement

Applying object transforms to an armature after rigging does not update pose locations, animation curves, or constraints, so transforms must be applied before rigging.

## Evidence

Quotes and captures are recorded in the evidence list of the frontmatter, one entry per ledger atom.
