---
id: "pivot-placement-controls-natural-rotation"
title: "In 2D cutout rigging, placing the skeleton root at the hip and setting each sprite's rotat"
object_type: "claim"
status: "active"
statement: "In 2D cutout rigging, placing the skeleton root at the hip and setting each sprite's rotation pivot on its anatomical joint is required for natural limb rotation."
claim_type: "FACT"
confidence: "HIGH"
atom_ids: ["m11", "m12"]
evidence:
  - atom: "m11"
    run: "modular-sprite-261203"
    source: "docs-godotengine-org-en-stable-tutorials-animation-cutout"
    evidence_uri: "_evidence/modular-sprite-261203/sources/godot-cutout-animation.txt"
    quote: "Generally, both in 2D and 3D, the hip is the root of the skeleton. This"
  - atom: "m12"
    run: "modular-sprite-261203"
    source: "docs-phaser-io-phaser-concepts-gameobjects-container"
    evidence_uri: "_evidence/modular-sprite-261203/sources/phaser-docs-container.txt"
    quote: "The transform point of a Container is [0, 0] (local space) and that cannot be changed. The children you add to the Container should be positioned with this value in mind."
link_types:
  - link_type: "supported-by"
    target_id: "docs-godotengine-org-en-stable-tutorials-animation-cutout"
  - link_type: "supported-by"
    target_id: "docs-phaser-io-phaser-concepts-gameobjects-container"
---

## Statement

In 2D cutout rigging, placing the skeleton root at the hip and setting each sprite's rotation pivot on its anatomical joint is required for natural limb rotation.

## Evidence

Quotes and captures are recorded in the evidence list of the frontmatter, one entry per ledger atom.
