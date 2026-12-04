---
id: "webgl-context-lost-handling"
title: "WebGL applications must handle webglcontextlost events which occur when the GPU runs out o"
object_type: "claim"
status: "active"
statement: "WebGL applications must handle webglcontextlost events which occur when the GPU runs out of memory or resets."
claim_type: "FAILURE_MODE"
confidence: "HIGH"
atom_ids: ["atom-webgl-context-lost"]
evidence:
  - atom: "atom-webgl-context-lost"
    run: "threejs-webgl2-ts-261204"
    source: "developer-mozilla-org-en-us-docs-web-api-webgl-api-webgl"
    evidence_uri: "_evidence/threejs-webgl2-ts-261204/sources/mdn-webgl-best-practices.txt"
    quote: "Handle webglcontextlost events, which can be emitted when the GPU runs out of memory, among other reasons."
link_types:
  - link_type: "supported-by"
    target_id: "developer-mozilla-org-en-us-docs-web-api-webgl-api-webgl"
---

## Statement

WebGL applications must handle webglcontextlost events which occur when the GPU runs out of memory or resets.

## Evidence

Quotes and captures are recorded in the evidence list of the frontmatter, one entry per ledger atom.
