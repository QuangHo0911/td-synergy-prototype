---
id: "physical-vs-pixel-touch-target-contradiction"
title: "Steven Hoober challenges uniform pixel-based touch target standards, arguing that screen-d"
object_type: "claim"
status: "active"
statement: "Steven Hoober challenges uniform pixel-based touch target standards, arguing that screen-dependent pixels ignore human dimensions and that center targets can be 7mm while corner targets need 12mm."
claim_type: "CONTRADICTION"
confidence: "HIGH"
atom_ids: ["a19"]
evidence:
  - atom: "a19"
    run: "game-ui-ux-261205"
    source: "www-uxmatters-com-mt-archives-2017-03-design-for-fingers"
    evidence_uri: "_evidence/game-ui-ux-261205/sources/uxmatters-fingers-touch.txt"
    quote: "Any standard that uses pixels instead of physical dimensions is useless because even device-independent pixels vary a lot from screen to screen, and they bear no relationship to human dimensions."
link_types:
  - link_type: "supported-by"
    target_id: "www-uxmatters-com-mt-archives-2017-03-design-for-fingers"
  - link_type: "contradicts"
    target_id: "google-48px-touch-target-benchmark"
  - link_type: "about"
    target_id: "mobile-ergonomics-and-thumb-zones"
resolution: "Both stand under a layered responsive system: enforce 44-48 CSS px (>=8px gap) as the deterministic browser/WCAG implementation floor because CSS cannot reliably read physical screen millimeters, while applying Hoober's spatial ergonomics by placing high-frequency controls in the center/lower reach zone and giving edge/corner buttons wider hitboxes."
---

## Statement

Steven Hoober challenges uniform pixel-based touch target standards, arguing that screen-dependent pixels ignore human dimensions and that center targets can be 7mm while corner targets need 12mm.

## Evidence

Quotes and captures are recorded in the evidence list of the frontmatter, one entry per ledger atom.
