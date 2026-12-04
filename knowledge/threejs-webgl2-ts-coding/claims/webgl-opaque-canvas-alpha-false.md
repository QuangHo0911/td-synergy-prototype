---
id: "webgl-opaque-canvas-alpha-false"
title: "Setting alpha:false during WebGL context creation makes the browser composite the canvas a"
object_type: "claim"
status: "active"
statement: "Setting alpha:false during WebGL context creation makes the browser composite the canvas as opaque, avoiding alpha blending overhead."
claim_type: "FACT"
confidence: "HIGH"
atom_ids: ["atom-webgl-alpha-false"]
evidence:
  - atom: "atom-webgl-alpha-false"
    run: "threejs-webgl2-ts-261204"
    source: "developer-mozilla-org-en-us-docs-web-api-webgl-api-webgl"
    evidence_uri: "_evidence/threejs-webgl2-ts-261204/sources/mdn-webgl-best-practices.txt"
    quote: "Specifying alpha:false during context creation causes the browser to composite the WebGL-rendered canvas as though it were opaque"
link_types:
  - link_type: "supported-by"
    target_id: "developer-mozilla-org-en-us-docs-web-api-webgl-api-webgl"
---

## Statement

Setting alpha:false during WebGL context creation makes the browser composite the canvas as opaque, avoiding alpha blending overhead.

## Evidence

Quotes and captures are recorded in the evidence list of the frontmatter, one entry per ledger atom.
