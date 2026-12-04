---
id: "phaser-safe-atlas-limits"
title: "Phaser documentation recommends keeping texture atlas dimensions within 2048px for mobile "
object_type: "claim"
status: "active"
statement: "Phaser documentation recommends keeping texture atlas dimensions within 2048px for mobile devices and 4096px for desktop GPUs."
claim_type: "BENCHMARK"
confidence: "HIGH"
atom_ids: ["a14", "a15"]
evidence:
  - atom: "a14"
    run: "art-pipeline-261203"
    source: "docs-phaser-io-phaser-concepts-textures"
    evidence_uri: "_evidence/art-pipeline-261203/sources/phaser-docs-textures.txt"
    quote: "The maximum texture dimensions depend on the device; you can check renderer.getMaxTextureSize(). 2048px for mobile and 4096px for desktop should be safe."
  - atom: "a15"
    run: "art-pipeline-261203"
    source: "www-codeandweb-com-texturepacker-tutorials-how-to-create"
    evidence_uri: "_evidence/art-pipeline-261203/sources/codeandweb-phaser-spritesheets.txt"
    quote: "Here's the optimized sheet: 115kb - that is 70% less!"
link_types:
  - link_type: "supported-by"
    target_id: "docs-phaser-io-phaser-concepts-textures"
  - link_type: "supported-by"
    target_id: "www-codeandweb-com-texturepacker-tutorials-how-to-create"
---

## Statement

Phaser documentation recommends keeping texture atlas dimensions within 2048px for mobile devices and 4096px for desktop GPUs.

## Evidence

Quotes and captures are recorded in the evidence list of the frontmatter, one entry per ledger atom.
