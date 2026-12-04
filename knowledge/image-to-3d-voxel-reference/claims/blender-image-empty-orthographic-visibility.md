---
id: "blender-image-empty-orthographic-visibility"
title: "Blender Image Empties display blueprint or character reference sheets in the 3D Viewport a"
object_type: "claim"
status: "active"
statement: "Blender Image Empties display blueprint or character reference sheets in the 3D Viewport and can be restricted to show only when aligned with their local orthographic axis."
claim_type: "FACT"
confidence: "HIGH"
atom_ids: ["atom-blender-empty-reference-images", "atom-blender-empty-only-axis-aligned"]
evidence:
  - atom: "atom-blender-empty-reference-images"
    run: "image-to-3d-ref-261204"
    source: "docs-blender-org-manual-en-latest-modeling-empties-html"
    evidence_uri: "_evidence/image-to-3d-ref-261204/sources/blender-empties.txt"
    quote: "Empties can display images. This can be used to create reference images,\nincluding blueprints or character sheets to model from."
  - atom: "atom-blender-empty-only-axis-aligned"
    run: "image-to-3d-ref-261204"
    source: "docs-blender-org-manual-en-latest-modeling-empties-html"
    evidence_uri: "_evidence/image-to-3d-ref-261204/sources/blender-empties.txt"
    quote: "Only displays the image contents when the view is aligned with the object’s local axis."
link_types:
  - link_type: "supported-by"
    target_id: "docs-blender-org-manual-en-latest-modeling-empties-html"
---

## Statement

Blender Image Empties display blueprint or character reference sheets in the 3D Viewport and can be restricted to show only when aligned with their local orthographic axis.

## Evidence

Quotes and captures are recorded in the evidence list of the frontmatter, one entry per ledger atom.
