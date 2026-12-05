---
id: "synergy-td-touch-target-and-drag-gap"
title: "Synergy TD buttons lack 44px min-height targets, src/style.css has zero touch-action decla"
object_type: "claim"
status: "active"
statement: "Synergy TD buttons lack 44px min-height targets, src/style.css has zero touch-action declarations, and HudController/VoxelStage have no pointermove/pointerup drag capture."
claim_type: "FAILURE_MODE"
confidence: "HIGH"
atom_ids: ["a29"]
evidence:
  - atom: "a29"
    run: "game-ui-ux-261205"
    source: "local-evidence-game-ui-ux-261205-sources-synergy-td-hud"
    evidence_uri: "_evidence/game-ui-ux-261205/sources/synergy-td-hud-audit.txt"
    quote: "Pointer & Drag Input: HudController.ts binds 15 click listeners and 0 pointer listeners, while VoxelStage.ts binds 1 pointerdown listener and 0 pointermove/pointerup listeners with setPointerCapture=false."
link_types:
  - link_type: "supported-by"
    target_id: "local-evidence-game-ui-ux-261205-sources-synergy-td-hud"
---

## Statement

Synergy TD buttons lack 44px min-height targets, src/style.css has zero touch-action declarations, and HudController/VoxelStage have no pointermove/pointerup drag capture.

## Evidence

Quotes and captures are recorded in the evidence list of the frontmatter, one entry per ledger atom.
