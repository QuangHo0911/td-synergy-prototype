---
id: "phaser-nested-container-overhead-failure-mode"
title: "Deeply nesting Phaser Containers for multi-jointed characters escalates per-child transfor"
object_type: "claim"
status: "active"
statement: "Deeply nesting Phaser Containers for multi-jointed characters escalates per-child transform and input overhead and breaks flexible depth sorting and child masking."
claim_type: "FAILURE_MODE"
confidence: "HIGH"
atom_ids: ["m23", "m24"]
evidence:
  - atom: "m23"
    run: "modular-sprite-261203"
    source: "docs-phaser-io-phaser-concepts-gameobjects-container"
    evidence_uri: "_evidence/modular-sprite-261203/sources/phaser-docs-container.txt"
    quote: "They add additional processing overhead into every one of their children. The deeper you nest them, the more the cost escalates."
  - atom: "m24"
    run: "modular-sprite-261203"
    source: "docs-unity3d-com-packages-com-unity-2d-psdimporter-8-0"
    evidence_uri: "_evidence/modular-sprite-261203/sources/unity-psd-importer.txt"
    quote: "The PSD Importer does not support all of Photoshop’s layer and visual effects or features."
link_types:
  - link_type: "supported-by"
    target_id: "docs-phaser-io-phaser-concepts-gameobjects-container"
  - link_type: "supported-by"
    target_id: "docs-unity3d-com-packages-com-unity-2d-psdimporter-8-0"
---

## Statement

Deeply nesting Phaser Containers for multi-jointed characters escalates per-child transform and input overhead and breaks flexible depth sorting and child masking.

## Evidence

Quotes and captures are recorded in the evidence list of the frontmatter, one entry per ledger atom.
