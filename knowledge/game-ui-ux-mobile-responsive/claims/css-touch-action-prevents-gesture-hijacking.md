---
id: "css-touch-action-prevents-gesture-hijacking"
title: "CSS touch-action controls browser pan/zoom gestures, with manipulation eliminating double-"
object_type: "claim"
status: "active"
statement: "CSS touch-action controls browser pan/zoom gestures, with manipulation eliminating double-tap zoom click delay and none reserving the canvas for custom pointer handling."
claim_type: "FACT"
confidence: "HIGH"
atom_ids: ["a16"]
evidence:
  - atom: "a16"
    run: "game-ui-ux-261205"
    source: "developer-mozilla-org-en-us-docs-web-css-touch-action"
    evidence_uri: "_evidence/game-ui-ux-261205/sources/mdn-touch-action.txt"
    quote: "Enable panning and pinch zoom gestures, but disable additional non-standard gestures such as double-tap to zoom. Disabling double-tap to zoom removes the need for browsers to delay the generation of click events when the user taps the screen."
link_types:
  - link_type: "supported-by"
    target_id: "developer-mozilla-org-en-us-docs-web-css-touch-action"
  - link_type: "about"
    target_id: "w3c-pointer-events-and-touch-action"
---

## Statement

CSS touch-action controls browser pan/zoom gestures, with manipulation eliminating double-tap zoom click delay and none reserving the canvas for custom pointer handling.

## Evidence

Quotes and captures are recorded in the evidence list of the frontmatter, one entry per ledger atom.
