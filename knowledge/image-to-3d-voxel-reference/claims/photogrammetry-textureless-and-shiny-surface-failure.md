---
id: "photogrammetry-textureless-and-shiny-surface-failure"
title: "Photogrammetry fails or degrades on texture-less matte regions, varying lighting, and spec"
object_type: "claim"
status: "active"
statement: "Photogrammetry fails or degrades on texture-less matte regions, varying lighting, and specular reflections on shiny surfaces."
claim_type: "FAILURE_MODE"
confidence: "HIGH"
atom_ids: ["atom-colmap-textureless-shiny-failure", "atom-colmap-specular-lighting-failure"]
evidence:
  - atom: "atom-colmap-textureless-shiny-failure"
    run: "image-to-3d-ref-261204"
    source: "colmap-github-io-tutorial-html"
    evidence_uri: "_evidence/image-to-3d-ref-261204/sources/colmap-tutorial.txt"
    quote: "Capture images with good texture. Avoid completely texture-less images\n(e.g., a white wall or empty desk)."
  - atom: "atom-colmap-specular-lighting-failure"
    run: "image-to-3d-ref-261204"
    source: "colmap-github-io-tutorial-html"
    evidence_uri: "_evidence/image-to-3d-ref-261204/sources/colmap-tutorial.txt"
    quote: "Capture images at similar illumination conditions. Avoid high dynamic\nrange scenes (e.g., pictures against the sun with shadows or pictures\nthrough doors/windows). Avoid specularities on shiny surfaces."
link_types:
  - link_type: "supported-by"
    target_id: "colmap-github-io-tutorial-html"
---

## Statement

Photogrammetry fails or degrades on texture-less matte regions, varying lighting, and specular reflections on shiny surfaces.

## Evidence

Quotes and captures are recorded in the evidence list of the frontmatter, one entry per ledger atom.
