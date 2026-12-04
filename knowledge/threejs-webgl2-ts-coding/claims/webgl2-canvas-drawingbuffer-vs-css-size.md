---
id: "webgl2-canvas-drawingbuffer-vs-css-size"
title: "Every WebGL2 canvas has separate drawingbuffer pixel dimensions and CSS display dimensions"
object_type: "claim"
status: "active"
statement: "Every WebGL2 canvas has separate drawingbuffer pixel dimensions and CSS display dimensions; mismatched sizes cause stretching and blur."
claim_type: "FAILURE_MODE"
confidence: "HIGH"
atom_ids: ["atom-r2-webgl2f-canvas-two-sizes"]
evidence:
  - atom: "atom-r2-webgl2f-canvas-two-sizes"
    run: "threejs-webgl2-ts-261204"
    source: "webgl2fundamentals-org-webgl-lessons-webgl-resizing-the"
    evidence_uri: "_evidence/threejs-webgl2-ts-261204/sources/webgl2fundamentals-resizing.txt"
    quote: "Every canvas has 2 sizes. The size of its drawingbuffer. This is how many pixels are in the canvas.\nThe second size is the size the canvas is displayed."
link_types:
  - link_type: "supported-by"
    target_id: "webgl2fundamentals-org-webgl-lessons-webgl-resizing-the"
---

## Statement

Every WebGL2 canvas has separate drawingbuffer pixel dimensions and CSS display dimensions; mismatched sizes cause stretching and blur.

## Evidence

Quotes and captures are recorded in the evidence list of the frontmatter, one entry per ledger atom.
