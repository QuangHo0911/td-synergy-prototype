---
id: "threejs-texture-magfilter-linear-default"
title: "Three.js Texture defaults magFilter to LinearFilter when a texel covers more than one pixe"
object_type: "claim"
status: "active"
statement: "Three.js Texture defaults magFilter to LinearFilter when a texel covers more than one pixel, so crisp pixel/voxel textures must override it to NearestFilter."
claim_type: "FACT"
confidence: "HIGH"
atom_ids: ["atom-r2-three-texture-magfilter-default"]
evidence:
  - atom: "atom-r2-three-texture-magfilter-default"
    run: "threejs-webgl2-ts-261204"
    source: "threejs-org-docs-pages-texture-html"
    evidence_uri: "_evidence/threejs-webgl2-ts-261204/sources/threejs-texture.txt"
    quote: "How the texture is sampled when a texel covers more than one pixel.\nDefault is LinearFilter."
link_types:
  - link_type: "supported-by"
    target_id: "threejs-org-docs-pages-texture-html"
---

## Statement

Three.js Texture defaults magFilter to LinearFilter when a texel covers more than one pixel, so crisp pixel/voxel textures must override it to NearestFilter.

## Evidence

Quotes and captures are recorded in the evidence list of the frontmatter, one entry per ledger atom.
