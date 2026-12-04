---
id: "threejs-lookat-nonuniform-scale-failure"
title: "Object3D.lookAt does not support objects whose parent hierarchy has non-uniform scaling."
object_type: "claim"
status: "active"
statement: "Object3D.lookAt does not support objects whose parent hierarchy has non-uniform scaling."
claim_type: "FAILURE_MODE"
confidence: "HIGH"
atom_ids: ["atom-three-lookat-nonuniform-scale"]
evidence:
  - atom: "atom-three-lookat-nonuniform-scale"
    run: "threejs-webgl2-ts-261204"
    source: "threejs-org-docs-pages-object3d-html"
    evidence_uri: "_evidence/threejs-webgl2-ts-261204/sources/threejs-object3d.txt"
    quote: "Rotates the object to face a point in world space.\nThis method does not support objects having non-uniformly-scaled parent(s)."
link_types:
  - link_type: "supported-by"
    target_id: "threejs-org-docs-pages-object3d-html"
---

## Statement

Object3D.lookAt does not support objects whose parent hierarchy has non-uniform scaling.

## Evidence

Quotes and captures are recorded in the evidence list of the frontmatter, one entry per ledger atom.
