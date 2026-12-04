---
id: "modular-parts-require-joint-overpaint"
title: "Modular 2D body parts must overpaint areas normally hidden beneath overlapping layers so r"
object_type: "claim"
status: "active"
statement: "Modular 2D body parts must overpaint areas normally hidden beneath overlapping layers so rotations do not expose empty gaps."
claim_type: "FACT"
confidence: "HIGH"
atom_ids: ["m1", "m2", "m3"]
evidence:
  - atom: "m1"
    run: "modular-sprite-261203"
    source: "en-esotericsoftware-com-blog-how-to-cut-your-assets-for"
    evidence_uri: "_evidence/modular-sprite-261203/sources/spine-cut-assets-blog.txt"
    quote: "When creating assets, it's crucial to draw even the parts that are usually covered by other assets."
  - atom: "m2"
    run: "modular-sprite-261203"
    source: "en-esotericsoftware-com-blog-how-to-cut-your-assets-for"
    evidence_uri: "_evidence/modular-sprite-261203/sources/spine-cut-assets-blog.txt"
    quote: "Ending overlapping parts in a round way ensures no gaps are shown and maximizes the usable rotation."
  - atom: "m3"
    run: "modular-sprite-261203"
    source: "learn-unity-com-article-how-to-animate-2d-characters"
    evidence_uri: "_evidence/modular-sprite-261203/sources/unity-learn-animate-2d.txt"
    quote: "Draw the character in a neutral position with arms and legs straight. If parts of the body are bent, it can cause issues when you’re animating."
link_types:
  - link_type: "supported-by"
    target_id: "en-esotericsoftware-com-blog-how-to-cut-your-assets-for"
  - link_type: "supported-by"
    target_id: "learn-unity-com-article-how-to-animate-2d-characters"
---

## Statement

Modular 2D body parts must overpaint areas normally hidden beneath overlapping layers so rotations do not expose empty gaps.

## Evidence

Quotes and captures are recorded in the evidence list of the frontmatter, one entry per ledger atom.
