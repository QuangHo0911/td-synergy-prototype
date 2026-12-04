---
id: "mesh-vertex-budget-optimization"
title: "Keeping mesh vertex counts minimal reduces per-frame bone skinning CPU cost and produces c"
object_type: "claim"
status: "active"
statement: "Keeping mesh vertex counts minimal reduces per-frame bone skinning CPU cost and produces cleaner, easier-to-weight deformations."
claim_type: "BENCHMARK"
confidence: "HIGH"
atom_ids: ["m18", "m19"]
evidence:
  - atom: "m18"
    run: "modular-sprite-261203"
    source: "learn-unity-com-article-how-to-animate-2d-characters"
    evidence_uri: "_evidence/modular-sprite-261203/sources/unity-learn-animate-2d.txt"
    quote: "Use as few vertices as possible. Fewer vertices helps you save on performance, since each vertex position needs to be calculated based on the bones’ rotation."
  - atom: "m19"
    run: "modular-sprite-261203"
    source: "docs-godotengine-org-en-stable-tutorials-animation-2d"
    evidence_uri: "_evidence/modular-sprite-261203/sources/godot-2d-skeletons.txt"
    quote: "Points in white have a full weight assigned, while points in black are not"
link_types:
  - link_type: "supported-by"
    target_id: "learn-unity-com-article-how-to-animate-2d-characters"
  - link_type: "supported-by"
    target_id: "docs-godotengine-org-en-stable-tutorials-animation-2d"
---

## Statement

Keeping mesh vertex counts minimal reduces per-frame bone skinning CPU cost and produces cleaner, easier-to-weight deformations.

## Evidence

Quotes and captures are recorded in the evidence list of the frontmatter, one entry per ledger atom.
