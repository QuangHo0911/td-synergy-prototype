---
id: "parent-child-hierarchy-drives-limbs"
title: "A 2D skeletal rig is structured as a tree of parent-child bones rooted at a single root bo"
object_type: "claim"
status: "active"
statement: "A 2D skeletal rig is structured as a tree of parent-child bones rooted at a single root bone so parent transforms propagate automatically to child limbs."
claim_type: "FACT"
confidence: "HIGH"
atom_ids: ["m9", "m10"]
evidence:
  - atom: "m9"
    run: "modular-sprite-261203"
    source: "esotericsoftware-com-spine-bones"
    evidence_uri: "_evidence/modular-sprite-261203/sources/spine-bones-guide.txt"
    quote: "A skeleton has a hierarchy of bones and there is always a single root bone. The root bone may have child bones under it, which themselves may have child bones, etc."
  - atom: "m10"
    run: "modular-sprite-261203"
    source: "docs-phaser-io-phaser-concepts-gameobjects-container"
    evidence_uri: "_evidence/modular-sprite-261203/sources/phaser-docs-container.txt"
    quote: "If you modify a transform property of the Container, such as Container.x or Container.rotation then it will automatically influence all children as well."
link_types:
  - link_type: "supported-by"
    target_id: "esotericsoftware-com-spine-bones"
  - link_type: "supported-by"
    target_id: "docs-phaser-io-phaser-concepts-gameobjects-container"
---

## Statement

A 2D skeletal rig is structured as a tree of parent-child bones rooted at a single root bone so parent transforms propagate automatically to child limbs.

## Evidence

Quotes and captures are recorded in the evidence list of the frontmatter, one entry per ledger atom.
