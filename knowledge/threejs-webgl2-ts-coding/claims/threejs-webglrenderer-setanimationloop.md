---
id: "threejs-webglrenderer-setanimationloop"
title: "Applications should define their Three.js animation loop with WebGLRenderer.setAnimationLo"
object_type: "claim"
status: "active"
statement: "Applications should define their Three.js animation loop with WebGLRenderer.setAnimationLoop instead of manual requestAnimationFrame."
claim_type: "FACT"
confidence: "HIGH"
atom_ids: ["atom-r2-three-setanimationloop"]
evidence:
  - atom: "atom-r2-three-setanimationloop"
    run: "threejs-webgl2-ts-261204"
    source: "threejs-org-docs-pages-webglrenderer-html"
    evidence_uri: "_evidence/threejs-webgl2-ts-261204/sources/threejs-webglrenderer.txt"
    quote: "Applications are advised to always define the animation loop\nwith this method and not manually with requestAnimationFrame()\nfor best compatibility."
link_types:
  - link_type: "supported-by"
    target_id: "threejs-org-docs-pages-webglrenderer-html"
---

## Statement

Applications should define their Three.js animation loop with WebGLRenderer.setAnimationLoop instead of manual requestAnimationFrame.

## Evidence

Quotes and captures are recorded in the evidence list of the frontmatter, one entry per ledger atom.
