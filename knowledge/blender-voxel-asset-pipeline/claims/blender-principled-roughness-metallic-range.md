---
id: "blender-principled-roughness-metallic-range"
title: "Principled BSDF Roughness controls microfacet reflection from 0.0 (perfectly sharp specula"
object_type: "claim"
status: "active"
statement: "Principled BSDF Roughness controls microfacet reflection from 0.0 (perfectly sharp specular) to 1.0 (fully diffuse matte look)."
claim_type: "FACT"
confidence: "HIGH"
atom_ids: ["atom-blender-roughness-range"]
evidence:
  - atom: "atom-blender-roughness-range"
    run: "blender-voxel-asset-261204"
    source: "docs-blender-org-manual-en-latest-render-shader-nodes-shader"
    evidence_uri: "_evidence/blender-voxel-asset-261204/sources/blender-principled-bsdf.txt"
    quote: "Specifies microfacet roughness of the surface for specular reflection and transmission.\nA value of 0.0 gives a perfectly sharp reflection, while 1.0 gives a diffuse reflection."
link_types:
  - link_type: "supported-by"
    target_id: "docs-blender-org-manual-en-latest-render-shader-nodes-shader"
---

## Statement

Principled BSDF Roughness controls microfacet reflection from 0.0 (perfectly sharp specular) to 1.0 (fully diffuse matte look).

## Evidence

Quotes and captures are recorded in the evidence list of the frontmatter, one entry per ledger atom.
