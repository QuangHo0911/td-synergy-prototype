---
id: "dynamic-viewport-and-safe-area-prevent-hud-clipping"
title: "Static 100vh elements bleed out of mobile viewports when browser toolbars are visible, whe"
object_type: "claim"
status: "active"
statement: "Static 100vh elements bleed out of mobile viewports when browser toolbars are visible, whereas small (svh) and dynamic (dvh) viewport units prevent toolbar clipping."
claim_type: "FACT"
confidence: "HIGH"
atom_ids: ["a9", "a10"]
evidence:
  - atom: "a9"
    run: "game-ui-ux-261205"
    source: "web-dev-blog-viewport-units"
    evidence_uri: "_evidence/game-ui-ux-261205/sources/webdev-viewport-units.txt"
    quote: "Although the viewport size can change, the vw and vh sizes do not. As a result, elements sized to be 100vh tall will bleed out of the viewport."
  - atom: "a10"
    run: "game-ui-ux-261205"
    source: "developer-mozilla-org-en-us-docs-web-css-env"
    evidence_uri: "_evidence/game-ui-ux-261205/sources/mdn-css-env.txt"
    quote: "The safe distance from the top, right, bottom, or left inset edge of the viewport, defining where it is safe to place content into without risking it being cut off by the shape of a non‑rectangular display."
link_types:
  - link_type: "supported-by"
    target_id: "web-dev-blog-viewport-units"
  - link_type: "supported-by"
    target_id: "developer-mozilla-org-en-us-docs-web-css-env"
  - link_type: "about"
    target_id: "css-responsive-viewport-and-safe-area"
---

## Statement

Static 100vh elements bleed out of mobile viewports when browser toolbars are visible, whereas small (svh) and dynamic (dvh) viewport units prevent toolbar clipping.

## Evidence

Quotes and captures are recorded in the evidence list of the frontmatter, one entry per ledger atom.
