---
id: "webgl-explicit-vram-disposal"
title: "Waiting for JavaScript garbage collection to free WebGL GPU objects causes VRAM leaks; res"
object_type: "claim"
status: "active"
statement: "Waiting for JavaScript garbage collection to free WebGL GPU objects causes VRAM leaks; resources must be explicitly deleted."
claim_type: "FAILURE_MODE"
confidence: "HIGH"
atom_ids: ["atom-webgl-explicit-delete", "atom-r2-three-dispose-gpu"]
evidence:
  - atom: "atom-webgl-explicit-delete"
    run: "threejs-webgl2-ts-261204"
    source: "developer-mozilla-org-en-us-docs-web-api-webgl-api-webgl"
    evidence_uri: "_evidence/threejs-webgl2-ts-261204/sources/mdn-webgl-best-practices.txt"
    quote: "Don't wait for the garbage collector/cycle collector to realize objects are orphaned and destroy them."
  - atom: "atom-r2-three-dispose-gpu"
    run: "threejs-webgl2-ts-261204"
    source: "threejs-org-docs-pages-webglrenderer-html"
    evidence_uri: "_evidence/threejs-webgl2-ts-261204/sources/threejs-webglrenderer.txt"
    quote: "Frees the GPU-related resources allocated by this instance. Call this\nmethod whenever this instance is no longer used in your app."
link_types:
  - link_type: "supported-by"
    target_id: "developer-mozilla-org-en-us-docs-web-api-webgl-api-webgl"
  - link_type: "supported-by"
    target_id: "threejs-org-docs-pages-webglrenderer-html"
---

## Statement

Waiting for JavaScript garbage collection to free WebGL GPU objects causes VRAM leaks; resources must be explicitly deleted.

## Evidence

Quotes and captures are recorded in the evidence list of the frontmatter, one entry per ledger atom.
