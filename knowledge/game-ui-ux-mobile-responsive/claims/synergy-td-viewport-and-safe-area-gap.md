---
id: "synergy-td-viewport-and-safe-area-gap"
title: "Synergy TD lacks viewport-fit=cover in index.html and uses static height: 100vh with zero "
object_type: "claim"
status: "active"
statement: "Synergy TD lacks viewport-fit=cover in index.html and uses static height: 100vh with zero dvh/svh units and zero env(safe-area-inset-*) rules in src/style.css."
claim_type: "FAILURE_MODE"
confidence: "HIGH"
atom_ids: ["a28"]
evidence:
  - atom: "a28"
    run: "game-ui-ux-261205"
    source: "local-evidence-game-ui-ux-261205-sources-synergy-td-hud"
    evidence_uri: "_evidence/game-ui-ux-261205/sources/synergy-td-hud-audit.txt"
    quote: "Viewport & Safe Area: index.html defines viewport \"width=device-width, initial-scale=1.0\" without viewport-fit=cover, and src/style.css uses height: 100vh on #app with 0 dynamic viewport units (dvh/svh) and 0 env(safe-area-inset-*) declarations."
link_types:
  - link_type: "supported-by"
    target_id: "local-evidence-game-ui-ux-261205-sources-synergy-td-hud"
---

## Statement

Synergy TD lacks viewport-fit=cover in index.html and uses static height: 100vh with zero dvh/svh units and zero env(safe-area-inset-*) rules in src/style.css.

## Evidence

Quotes and captures are recorded in the evidence list of the frontmatter, one entry per ledger atom.
