---
id: "blender-viewport-ortho-does-not-change-render-camera"
title: "Toggling a Blender 3D Viewport to Orthographic (Numpad 5) does not change the active rende"
object_type: "claim"
status: "active"
statement: "Toggling a Blender 3D Viewport to Orthographic (Numpad 5) does not change the active render camera, which remains Perspective by default unless the Camera Lens Type is switched explicitly."
claim_type: "FAILURE_MODE"
confidence: "HIGH"
atom_ids: ["atom-blender-viewport-ortho-render-mismatch"]
evidence:
  - atom: "atom-blender-viewport-ortho-render-mismatch"
    run: "image-to-3d-ref-261204"
    source: "docs-blender-org-manual-en-latest-editors-3dview-navigate"
    evidence_uri: "_evidence/image-to-3d-ref-261204/sources/blender-projections.txt"
    quote: "Changing the projection for a 3D Viewport does not affect\nthe way the scene will be rendered. Rendering is in perspective by default."
link_types:
  - link_type: "supported-by"
    target_id: "docs-blender-org-manual-en-latest-editors-3dview-navigate"
---

## Statement

Toggling a Blender 3D Viewport to Orthographic (Numpad 5) does not change the active render camera, which remains Perspective by default unless the Camera Lens Type is switched explicitly.

## Evidence

Quotes and captures are recorded in the evidence list of the frontmatter, one entry per ledger atom.
