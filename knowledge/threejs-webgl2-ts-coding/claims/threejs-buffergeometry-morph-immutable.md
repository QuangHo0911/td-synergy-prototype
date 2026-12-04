---
id: "threejs-buffergeometry-morph-immutable"
title: "Once a BufferGeometry has been rendered, its morph attribute data cannot be changed and re"
object_type: "claim"
status: "active"
statement: "Once a BufferGeometry has been rendered, its morph attribute data cannot be changed and requires dispose() and a new geometry instance."
claim_type: "FAILURE_MODE"
confidence: "HIGH"
atom_ids: ["atom-r2-three-geometry-morph-immutable"]
evidence:
  - atom: "atom-r2-three-geometry-morph-immutable"
    run: "threejs-webgl2-ts-261204"
    source: "threejs-org-docs-pages-buffergeometry-html"
    evidence_uri: "_evidence/threejs-webgl2-ts-261204/sources/threejs-buffergeometry.txt"
    quote: "Note: Once the geometry has been rendered, the morph attribute data cannot\nbe changed. You will have to call dispose(), and create a new geometry instance."
link_types:
  - link_type: "supported-by"
    target_id: "threejs-org-docs-pages-buffergeometry-html"
---

## Statement

Once a BufferGeometry has been rendered, its morph attribute data cannot be changed and requires dispose() and a new geometry instance.

## Evidence

Quotes and captures are recorded in the evidence list of the frontmatter, one entry per ledger atom.
