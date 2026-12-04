---
id: "rigid-voxel-empty-groups-vs-automatic-weights"
title: "Automatic Weights (bone heat) can assign overlapping unintended bone influences across par"
object_type: "claim"
status: "active"
statement: "Automatic Weights (bone heat) can assign overlapping unintended bone influences across parts, causing unwanted mesh distortion on rigid voxel rigs."
claim_type: "FAILURE_MODE"
confidence: "HIGH"
atom_ids: ["atom-blender-auto-weights-overlap"]
evidence:
  - atom: "atom-blender-auto-weights-overlap"
    run: "blender-voxel-asset-261204"
    source: "docs-blender-org-manual-en-latest-animation-armatures"
    evidence_uri: "_evidence/blender-voxel-asset-261204/sources/blender-armature-parenting.txt"
    quote: "This method of parenting is certainly easier to setup, but it can often lead to armatures which do not deform child\nobjects in ways you would want. Overlaps can occur when it comes to determining which bones should\ninfluence certain vertices when calculating influences for more complex armatures and child objects."
link_types:
  - link_type: "supported-by"
    target_id: "docs-blender-org-manual-en-latest-animation-armatures"
---

## Statement

Automatic Weights (bone heat) can assign overlapping unintended bone influences across parts, causing unwanted mesh distortion on rigid voxel rigs.

## Evidence

Quotes and captures are recorded in the evidence list of the frontmatter, one entry per ledger atom.
