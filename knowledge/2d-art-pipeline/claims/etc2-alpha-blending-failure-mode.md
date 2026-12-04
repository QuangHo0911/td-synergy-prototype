---
id: "etc2-alpha-blending-failure-mode"
title: "ETC2 compressed textures exhibit semi-transparent pixel artifacts in Phaser because WebGL "
object_type: "claim"
status: "active"
statement: "ETC2 compressed textures exhibit semi-transparent pixel artifacts in Phaser because WebGL ignores premultiplied alpha flags on compressed textures."
claim_type: "FAILURE_MODE"
confidence: "HIGH"
atom_ids: ["a17"]
evidence:
  - atom: "a17"
    run: "art-pipeline-261203"
    source: "www-codeandweb-com-texturepacker-tutorials-how-to-create"
    evidence_uri: "_evidence/art-pipeline-261203/sources/codeandweb-phaser-spritesheets.txt"
    quote: "ETC2 compressed textures have an issue with semi-transparent pixels in Phaser."
link_types:
  - link_type: "supported-by"
    target_id: "www-codeandweb-com-texturepacker-tutorials-how-to-create"
---

## Statement

ETC2 compressed textures exhibit semi-transparent pixel artifacts in Phaser because WebGL ignores premultiplied alpha flags on compressed textures.

## Evidence

Quotes and captures are recorded in the evidence list of the frontmatter, one entry per ledger atom.
