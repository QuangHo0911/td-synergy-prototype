---
id: "blender-slotted-action-type-mismatch"
title: "Assigning an Action Slot intended for one data-block type to a different data-block type s"
object_type: "claim"
status: "active"
statement: "Assigning an Action Slot intended for one data-block type to a different data-block type silently fails to animate because its F-Curves do not match."
claim_type: "FAILURE_MODE"
confidence: "HIGH"
atom_ids: ["atom-blender-slot-mismatch"]
evidence:
  - atom: "atom-blender-slot-mismatch"
    run: "blender-voxel-asset-261204"
    source: "docs-blender-org-manual-en-latest-animation-actions-html"
    evidence_uri: "_evidence/blender-voxel-asset-261204/sources/blender-actions.txt"
    quote: "Nothing bad happens if you manage to do this, but the F-Curves of\nthat slot are unlikely to match any properties on the mismatched data-block,\nand therefore won’t animate anything."
link_types:
  - link_type: "supported-by"
    target_id: "docs-blender-org-manual-en-latest-animation-actions-html"
---

## Statement

Assigning an Action Slot intended for one data-block type to a different data-block type silently fails to animate because its F-Curves do not match.

## Evidence

Quotes and captures are recorded in the evidence list of the frontmatter, one entry per ledger atom.
