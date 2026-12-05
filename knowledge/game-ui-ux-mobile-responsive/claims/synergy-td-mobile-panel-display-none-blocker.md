---
id: "synergy-td-mobile-panel-display-none-blocker"
title: "Synergy TD's src/style.css hides #synergy-panel and #inspector-panel with display: none be"
object_type: "claim"
status: "active"
statement: "Synergy TD's src/style.css hides #synergy-panel and #inspector-panel with display: none below 920px, making hero inspection and the sell button unreachable on mobile viewports."
claim_type: "FAILURE_MODE"
confidence: "HIGH"
atom_ids: ["a27"]
evidence:
  - atom: "a27"
    run: "game-ui-ux-261205"
    source: "local-evidence-game-ui-ux-261205-sources-synergy-td-hud"
    evidence_uri: "_evidence/game-ui-ux-261205/sources/synergy-td-hud-audit.txt"
    quote: "Responsive Layout & IA: src/style.css uses 0 mobile-first min-width queries and 2 desktop-first max-width queries (1120px, 920px), and hides #synergy-panel and #inspector-panel with display: none below 920px (hidesPanelsOnMobile=true), making hero inspection and the sell button unreachable on mobile."
link_types:
  - link_type: "supported-by"
    target_id: "local-evidence-game-ui-ux-261205-sources-synergy-td-hud"
---

## Statement

Synergy TD's src/style.css hides #synergy-panel and #inspector-panel with display: none below 920px, making hero inspection and the sell button unreachable on mobile viewports.

## Evidence

Quotes and captures are recorded in the evidence list of the frontmatter, one entry per ledger atom.
