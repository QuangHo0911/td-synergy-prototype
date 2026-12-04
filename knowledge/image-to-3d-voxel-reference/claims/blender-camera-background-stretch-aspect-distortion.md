---
id: "blender-camera-background-stretch-aspect-distortion"
title: "Using Stretch frame mode on a Blender Camera Background Image forces the reference to matc"
object_type: "claim"
status: "active"
statement: "Using Stretch frame mode on a Blender Camera Background Image forces the reference to match camera bounds and can distort the object's aspect ratio."
claim_type: "FAILURE_MODE"
confidence: "HIGH"
atom_ids: ["atom-blender-camera-bg-stretch-distortion"]
evidence:
  - atom: "atom-blender-camera-bg-stretch-distortion"
    run: "image-to-3d-ref-261204"
    source: "docs-blender-org-manual-en-latest-render-cameras-html"
    evidence_uri: "_evidence/image-to-3d-ref-261204/sources/blender-cameras.txt"
    quote: "Forces the image dimensions to match the camera bounds (may alter the aspect ratio)."
link_types:
  - link_type: "supported-by"
    target_id: "docs-blender-org-manual-en-latest-render-cameras-html"
---

## Statement

Using Stretch frame mode on a Blender Camera Background Image forces the reference to match camera bounds and can distort the object's aspect ratio.

## Evidence

Quotes and captures are recorded in the evidence list of the frontmatter, one entry per ledger atom.
