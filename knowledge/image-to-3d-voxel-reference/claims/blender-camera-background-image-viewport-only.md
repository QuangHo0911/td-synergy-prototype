---
id: "blender-camera-background-image-viewport-only"
title: "Blender Camera Background Images serve as viewport reference overlays for modeling, textur"
object_type: "claim"
status: "active"
statement: "Blender Camera Background Images serve as viewport reference overlays for modeling, texture painting, or camera matching without adding renderable scene geometry."
claim_type: "FACT"
confidence: "HIGH"
atom_ids: ["atom-blender-camera-bg-images", "atom-blender-empty-not-rendered"]
evidence:
  - atom: "atom-blender-camera-bg-images"
    run: "image-to-3d-ref-261204"
    source: "docs-blender-org-manual-en-latest-render-cameras-html"
    evidence_uri: "_evidence/image-to-3d-ref-261204/sources/blender-cameras.txt"
    quote: "A background picture in your camera can be very helpful in many situations:\nmodeling is obviously one, but it is also useful when painting\n(e.g. you can have reference pictures of faces when painting textures directly on your model…),\nor animation (when using a video as background), etc."
  - atom: "atom-blender-empty-not-rendered"
    run: "image-to-3d-ref-261204"
    source: "docs-blender-org-manual-en-latest-modeling-empties-html"
    evidence_uri: "_evidence/image-to-3d-ref-261204/sources/blender-empties.txt"
    quote: "Because an empty has no volume and surface, it cannot be rendered."
link_types:
  - link_type: "supported-by"
    target_id: "docs-blender-org-manual-en-latest-render-cameras-html"
  - link_type: "supported-by"
    target_id: "docs-blender-org-manual-en-latest-modeling-empties-html"
---

## Statement

Blender Camera Background Images serve as viewport reference overlays for modeling, texture painting, or camera matching without adding renderable scene geometry.

## Evidence

Quotes and captures are recorded in the evidence list of the frontmatter, one entry per ledger atom.
