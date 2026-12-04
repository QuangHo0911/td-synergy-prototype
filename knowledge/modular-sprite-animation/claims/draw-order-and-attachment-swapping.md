---
id: "draw-order-and-attachment-swapping"
title: "Runtime sprite swapping lets teams switch modular parts (weapons, faces, hands, skins) on "
object_type: "claim"
status: "active"
statement: "Runtime sprite swapping lets teams switch modular parts (weapons, faces, hands, skins) on a shared rig without duplicating skeletons."
claim_type: "FACT"
confidence: "HIGH"
atom_ids: ["m13", "m14", "m15"]
evidence:
  - atom: "m13"
    run: "modular-sprite-261203"
    source: "docs-unity3d-com-packages-com-unity-2d-animation-9-0-manual"
    evidence_uri: "_evidence/modular-sprite-261203/sources/unity-2d-sprite-swap.txt"
    quote: "Sprite Swap refers to changing the rendered Sprite of a GameObject at runtime, which is useful when animating the Sprites that make up a 2D actor or other GameObjects."
  - atom: "m14"
    run: "modular-sprite-261203"
    source: "docs-godotengine-org-en-stable-tutorials-animation-cutout"
    evidence_uri: "_evidence/modular-sprite-261203/sources/godot-cutout-animation.txt"
    quote: "This allows us to correct the visibility order of our elements, independently of"
  - atom: "m15"
    run: "modular-sprite-261203"
    source: "esotericsoftware-com-spine-bones"
    evidence_uri: "_evidence/modular-sprite-261203/sources/spine-bones-guide.txt"
    quote: "The slot controls which attachment is visible and the attachment's color."
link_types:
  - link_type: "supported-by"
    target_id: "docs-unity3d-com-packages-com-unity-2d-animation-9-0-manual"
  - link_type: "supported-by"
    target_id: "docs-godotengine-org-en-stable-tutorials-animation-cutout"
  - link_type: "supported-by"
    target_id: "esotericsoftware-com-spine-bones"
---

## Statement

Runtime sprite swapping lets teams switch modular parts (weapons, faces, hands, skins) on a shared rig without duplicating skeletons.

## Evidence

Quotes and captures are recorded in the evidence list of the frontmatter, one entry per ledger atom.
