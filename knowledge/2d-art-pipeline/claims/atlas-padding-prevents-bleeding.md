---
id: "atlas-padding-prevents-bleeding"
title: "Setting shape padding to at least 2 pixels between sprites prevents neighbor pixel bleedin"
object_type: "claim"
status: "active"
statement: "Setting shape padding to at least 2 pixels between sprites prevents neighbor pixel bleeding during OpenGL and WebGL rendering."
claim_type: "FACT"
confidence: "HIGH"
atom_ids: ["a12", "a13"]
evidence:
  - atom: "a12"
    run: "art-pipeline-261203"
    source: "www-codeandweb-com-texturepacker-documentation-texture"
    evidence_uri: "_evidence/art-pipeline-261203/sources/codeandweb-texture-settings.txt"
    quote: "Use a value of at least 2 to avoid dragging in pixels from neighbor sprites when"
  - atom: "a13"
    run: "art-pipeline-261203"
    source: "www-codeandweb-com-texturepacker-documentation-texture"
    evidence_uri: "_evidence/art-pipeline-261203/sources/codeandweb-texture-settings.txt"
    quote: "Extrude repeats the sprite's pixels at the border. Sprite's size is not changed."
link_types:
  - link_type: "supported-by"
    target_id: "www-codeandweb-com-texturepacker-documentation-texture"
---

## Statement

Setting shape padding to at least 2 pixels between sprites prevents neighbor pixel bleeding during OpenGL and WebGL rendering.

## Evidence

Quotes and captures are recorded in the evidence list of the frontmatter, one entry per ledger atom.
