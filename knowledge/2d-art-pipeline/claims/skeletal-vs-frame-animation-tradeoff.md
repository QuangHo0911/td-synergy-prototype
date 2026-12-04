---
id: "skeletal-vs-frame-animation-tradeoff"
title: "Frame-by-frame animation stores a separate image per frame, whereas Spine skeletal animati"
object_type: "claim"
status: "active"
statement: "Frame-by-frame animation stores a separate image per frame, whereas Spine skeletal animation stores compact bone data to pack more animations in less space."
claim_type: "FACT"
confidence: "HIGH"
atom_ids: ["a7", "a8"]
evidence:
  - atom: "a7"
    run: "art-pipeline-261203"
    source: "esotericsoftware-com-spine-in-depth"
    evidence_uri: "_evidence/art-pipeline-261203/sources/esoteric-spine-in-depth.txt"
    quote: "Traditional animation requires an image for each frame of animation. Spine animations store only the bone data, which is very small, allowing you to pack your game full of unique animations."
  - atom: "a8"
    run: "art-pipeline-261203"
    source: "docs-unity3d-com-packages-com-unity-2d-animation-9-0-manual"
    evidence_uri: "_evidence/art-pipeline-261203/sources/unity-2d-animation-manual.txt"
    quote: "The 2D Animation package includes features and tools that allow you to quickly rig and animate 2D characters in Unity in a variety of ways."
link_types:
  - link_type: "supported-by"
    target_id: "esotericsoftware-com-spine-in-depth"
  - link_type: "supported-by"
    target_id: "docs-unity3d-com-packages-com-unity-2d-animation-9-0-manual"
---

## Statement

Frame-by-frame animation stores a separate image per frame, whereas Spine skeletal animation stores compact bone data to pack more animations in less space.

## Evidence

Quotes and captures are recorded in the evidence list of the frontmatter, one entry per ledger atom.
