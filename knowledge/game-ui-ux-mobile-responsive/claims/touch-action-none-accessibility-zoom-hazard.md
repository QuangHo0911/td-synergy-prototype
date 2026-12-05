---
id: "touch-action-none-accessibility-zoom-hazard"
title: "Applying touch-action: none globally blocks pinch-zoom for low-vision users, so it must be"
object_type: "claim"
status: "active"
statement: "Applying touch-action: none globally blocks pinch-zoom for low-vision users, so it must be restricted to custom interactive canvas or drag surfaces."
claim_type: "FAILURE_MODE"
confidence: "HIGH"
atom_ids: ["a22"]
evidence:
  - atom: "a22"
    run: "game-ui-ux-261205"
    source: "developer-mozilla-org-en-us-docs-web-css-touch-action"
    evidence_uri: "_evidence/game-ui-ux-261205/sources/mdn-touch-action.txt"
    quote: "A declaration of touch-action: none; may inhibit operating a browser's zooming capabilities. This will prevent people experiencing low vision conditions from being able to read and understand page content."
link_types:
  - link_type: "supported-by"
    target_id: "developer-mozilla-org-en-us-docs-web-css-touch-action"
  - link_type: "about"
    target_id: "w3c-pointer-events-and-touch-action"
---

## Statement

Applying touch-action: none globally blocks pinch-zoom for low-vision users, so it must be restricted to custom interactive canvas or drag surfaces.

## Evidence

Quotes and captures are recorded in the evidence list of the frontmatter, one entry per ledger atom.
