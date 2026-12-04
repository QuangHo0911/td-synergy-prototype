---
id: "threejs-texture-immutable-after-use"
title: "After initial use, a Three.js Texture cannot change dimensions, format, or type; it must b"
object_type: "claim"
status: "active"
statement: "After initial use, a Three.js Texture cannot change dimensions, format, or type; it must be disposed and recreated."
claim_type: "FAILURE_MODE"
confidence: "HIGH"
atom_ids: ["atom-three-texture-immutable"]
evidence:
  - atom: "atom-three-texture-immutable"
    run: "threejs-webgl2-ts-261204"
    source: "threejs-org-docs-pages-texture-html"
    evidence_uri: "_evidence/threejs-webgl2-ts-261204/sources/threejs-texture.txt"
    quote: "Note: After the initial use of a texture, its dimensions, format, and type\ncannot be changed. Instead, call Texture#dispose on the texture and instantiate a new one."
link_types:
  - link_type: "supported-by"
    target_id: "threejs-org-docs-pages-texture-html"
---

## Statement

After initial use, a Three.js Texture cannot change dimensions, format, or type; it must be disposed and recreated.

## Evidence

Quotes and captures are recorded in the evidence list of the frontmatter, one entry per ledger atom.
