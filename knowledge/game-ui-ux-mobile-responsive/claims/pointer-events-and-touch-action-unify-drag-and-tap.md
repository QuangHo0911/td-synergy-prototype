---
id: "pointer-events-and-touch-action-unify-drag-and-tap"
title: "W3C Pointer Events provides a unified hardware-agnostic event model (pointerdown, pointerm"
object_type: "claim"
status: "active"
statement: "W3C Pointer Events provides a unified hardware-agnostic event model (pointerdown, pointermove, pointerup) across mouse, touch, and pen inputs."
claim_type: "FACT"
confidence: "HIGH"
atom_ids: ["a7", "a8"]
evidence:
  - atom: "a7"
    run: "game-ui-ux-261205"
    source: "w3c-github-io-pointerevents"
    evidence_uri: "_evidence/game-ui-ux-261205/sources/w3c-pointer-events.txt"
    quote: "The Pointer Events specification defines a unified hardware-agnostic framework for handling input from various devices, including mice, touchscreens, and pens/styluses. By providing a single set of events (e.g., pointerdown, pointermove, pointerup), it allows developers to support diverse input methods without writing device-specific logic for each."
  - atom: "a8"
    run: "game-ui-ux-261205"
    source: "developer-mozilla-org-en-us-docs-web-api-pointer-events"
    evidence_uri: "_evidence/game-ui-ux-261205/sources/mdn-pointer-events.txt"
    quote: "Pointer events are DOM events that are fired for a pointing device. They are designed to create a single DOM event model to handle pointing input devices such as a mouse, pen/stylus or touch (such as one or more fingers)."
link_types:
  - link_type: "supported-by"
    target_id: "w3c-github-io-pointerevents"
  - link_type: "supported-by"
    target_id: "developer-mozilla-org-en-us-docs-web-api-pointer-events"
  - link_type: "about"
    target_id: "w3c-pointer-events-and-touch-action"
---

## Statement

W3C Pointer Events provides a unified hardware-agnostic event model (pointerdown, pointermove, pointerup) across mouse, touch, and pen inputs.

## Evidence

Quotes and captures are recorded in the evidence list of the frontmatter, one entry per ledger atom.
