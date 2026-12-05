---
id: "dynamic-viewport-dvh-throttling-reflow-hazard"
title: "Dynamic viewport units (dvh) are throttled below 60fps or debounced during browser toolbar"
object_type: "claim"
status: "active"
statement: "Dynamic viewport units (dvh) are throttled below 60fps or debounced during browser toolbar transitions, risking layout jitter if bound to continuous full-screen WebGL resizes."
claim_type: "FAILURE_MODE"
confidence: "HIGH"
atom_ids: ["a21"]
evidence:
  - atom: "a21"
    run: "game-ui-ux-261205"
    source: "web-dev-blog-viewport-units"
    evidence_uri: "_evidence/game-ui-ux-261205/sources/webdev-viewport-units.txt"
    quote: "The values for the dynamic viewport do not update at 60fps. In all browsers updating is throttled as the UA UI expands or retracts."
link_types:
  - link_type: "supported-by"
    target_id: "web-dev-blog-viewport-units"
  - link_type: "about"
    target_id: "css-responsive-viewport-and-safe-area"
---

## Statement

Dynamic viewport units (dvh) are throttled below 60fps or debounced during browser toolbar transitions, risking layout jitter if bound to continuous full-screen WebGL resizes.

## Evidence

Quotes and captures are recorded in the evidence list of the frontmatter, one entry per ledger atom.
