---
id: "simulation-proxies-cannot-replace-human-px-validation"
title: "Automated RL level-balancing pipelines assess balance strictly through computational heuri"
object_type: "claim"
status: "active"
statement: "Automated RL level-balancing pipelines assess balance strictly through computational heuristics and neglect actual human perception unless paired with empirical human playtesting."
claim_type: "FAILURE_MODE"
confidence: "HIGH"
atom_ids: ["a8", "a24"]
evidence:
  - atom: "a8"
    run: "game-sim-flow-261205"
    source: "arxiv-org-abs-2407-11396"
    evidence_uri: "_evidence/game-sim-flow-261205/sources/rupp-balanced-vs-good.txt"
    quote: "To facilitate this process, the Procedural Content Generation via Reinforcement Learning (PCGRL) framework has recently been effectively used to improve the balance of existing game levels. This approach, however, only assesses balance heuristically, neglecting actual human perception."
  - atom: "a24"
    run: "game-sim-flow-261205"
    source: "gamebalanceconcepts-wordpress-com-2010-08-25-level-8-metrics"
    evidence_uri: "_evidence/game-sim-flow-261205/sources/schreiber-metrics-statistics.txt"
    quote: "Most of the things that you want to know about your game, you can’t actually measure directly, so instead you have to figure out some kind of thing that you can measure that correlates strongly with what you’re actually trying to learn."
link_types:
  - link_type: "supported-by"
    target_id: "arxiv-org-abs-2407-11396"
  - link_type: "supported-by"
    target_id: "gamebalanceconcepts-wordpress-com-2010-08-25-level-8-metrics"
---

## Statement

Automated RL level-balancing pipelines assess balance strictly through computational heuristics and neglect actual human perception unless paired with empirical human playtesting.

## Evidence

Quotes and captures are recorded in the evidence list of the frontmatter, one entry per ledger atom.
