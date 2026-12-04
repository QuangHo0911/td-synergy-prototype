---
id: "texture-atlas-reduces-draw-calls"
title: "Packing multiple sprites into a single sprite atlas reduces GPU draw calls to a single dra"
object_type: "claim"
status: "active"
statement: "Packing multiple sprites into a single sprite atlas reduces GPU draw calls to a single draw call for all sprites in that atlas."
claim_type: "FACT"
confidence: "HIGH"
atom_ids: ["a10", "a11"]
evidence:
  - atom: "a10"
    run: "art-pipeline-261203"
    source: "docs-unity3d-com-manual-sprite-atlas-atlas-landing-html"
    evidence_uri: "_evidence/art-pipeline-261203/sources/unity-sprite-atlas.txt"
    quote: "To reduce the number of draw calls Unity sends to the GPU, create a sprite atlas. A sprite atlas combines multiple textures into a single texture. Unity only needs to create one draw call for all the sprites in a sprite atlas."
  - atom: "a11"
    run: "art-pipeline-261203"
    source: "www-codeandweb-com-texturepacker-tutorials-how-to-create"
    evidence_uri: "_evidence/art-pipeline-261203/sources/codeandweb-phaser-spritesheets.txt"
    quote: "Using a sprite atlas enhances the game's performance. With WebGL, textures only need to be set once"
link_types:
  - link_type: "supported-by"
    target_id: "docs-unity3d-com-manual-sprite-atlas-atlas-landing-html"
  - link_type: "supported-by"
    target_id: "www-codeandweb-com-texturepacker-tutorials-how-to-create"
---

## Statement

Packing multiple sprites into a single sprite atlas reduces GPU draw calls to a single draw call for all sprites in that atlas.

## Evidence

Quotes and captures are recorded in the evidence list of the frontmatter, one entry per ledger atom.
