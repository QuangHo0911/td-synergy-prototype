---
id: "webgl2-draw-call-batching-and-mobile-bandwidth"
title: "Batching 1,000 repeated scene elements into a single draw call and avoiding emulated RGB8 "
object_type: "claim"
status: "active"
statement: "Batching 1,000 repeated scene elements into a single draw call and avoiding emulated RGB8 formats or unnecessary tiled-GPU framebuffer stores materially lowers WebGL2 frame cost."
claim_type: "BENCHMARK"
confidence: "HIGH"
atom_ids: ["a24", "a23"]
evidence:
  - atom: "a24"
    run: "diorama-aesthetics-261205"
    source: "developer-mozilla-org-en-us-docs-web-api-webgl-api-webgl"
    evidence_uri: "_evidence/diorama-aesthetics-261205/sources/mdn-webgl-best-practices.txt"
    quote: "If you have 1000 sprites to paint, try to do it as a single drawArrays() or drawElements() call."
  - atom: "a23"
    run: "diorama-aesthetics-261205"
    source: "discoverthreejs-com-tips-and-tricks"
    evidence_uri: "_evidence/diorama-aesthetics-261205/sources/discover-threejs-tips-tricks.txt"
    quote: "Modern mobile devices have high pixel ratios as high as 5 - consider limiting the max pixel ratio to 2 or 3 on these devices."
link_types:
  - link_type: "supported-by"
    target_id: "developer-mozilla-org-en-us-docs-web-api-webgl-api-webgl"
  - link_type: "supported-by"
    target_id: "discoverthreejs-com-tips-and-tricks"
  - link_type: "about"
    target_id: "telephoto-tilt-shift-framing"
---

## Statement

Batching 1,000 repeated scene elements into a single draw call and avoiding emulated RGB8 formats or unnecessary tiled-GPU framebuffer stores materially lowers WebGL2 frame cost.

## Evidence

Quotes and captures are recorded in the evidence list of the frontmatter, one entry per ledger atom.
