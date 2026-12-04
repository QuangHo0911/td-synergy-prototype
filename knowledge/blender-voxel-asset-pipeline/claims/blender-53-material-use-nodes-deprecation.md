---
id: "blender-53-material-use-nodes-deprecation"
title: "Setting Material.use_nodes = True in Blender 5.3.0 Python scripts triggers a DeprecationWa"
object_type: "claim"
status: "active"
statement: "Setting Material.use_nodes = True in Blender 5.3.0 Python scripts triggers a DeprecationWarning because Material.use_nodes is scheduled for removal in Blender 6.0."
claim_type: "FAILURE_MODE"
confidence: "HIGH"
atom_ids: ["atom-local-blender53-use-nodes-deprecation"]
evidence:
  - atom: "atom-local-blender53-use-nodes-deprecation"
    run: "blender-voxel-asset-261204"
    source: "local-evidence-blender-voxel-asset-261204-sources-local"
    evidence_uri: "_evidence/blender-voxel-asset-261204/sources/local-blender-voxel-move-proof.txt"
    quote: "DeprecationWarning: 'Material.use_nodes' is expected to be removed in Blender 6.0"
link_types:
  - link_type: "supported-by"
    target_id: "local-evidence-blender-voxel-asset-261204-sources-local"
---

## Statement

Setting Material.use_nodes = True in Blender 5.3.0 Python scripts triggers a DeprecationWarning because Material.use_nodes is scheduled for removal in Blender 6.0.

## Evidence

Quotes and captures are recorded in the evidence list of the frontmatter, one entry per ledger atom.
