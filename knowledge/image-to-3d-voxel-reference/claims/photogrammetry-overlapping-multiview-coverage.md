---
id: "photogrammetry-overlapping-multiview-coverage"
title: "Photogrammetry requires high visual overlap across distinct camera viewpoints so every par"
object_type: "claim"
status: "active"
statement: "Photogrammetry requires high visual overlap across distinct camera viewpoints so every part of an object is observed in at least 3 images."
claim_type: "FACT"
confidence: "HIGH"
atom_ids: ["atom-colmap-high-overlap-3-views", "atom-colmap-different-viewpoints"]
evidence:
  - atom: "atom-colmap-high-overlap-3-views"
    run: "image-to-3d-ref-261204"
    source: "colmap-github-io-tutorial-html"
    evidence_uri: "_evidence/image-to-3d-ref-261204/sources/colmap-tutorial.txt"
    quote: "Capture images with high visual overlap. Make sure that each object is\nseen in at least 3 images – the more images the better."
  - atom: "atom-colmap-different-viewpoints"
    run: "image-to-3d-ref-261204"
    source: "colmap-github-io-tutorial-html"
    evidence_uri: "_evidence/image-to-3d-ref-261204/sources/colmap-tutorial.txt"
    quote: "Capture images from different viewpoints. Do not take images from the\nsame location by only rotating the camera, e.g., make a few steps after each\nshot."
link_types:
  - link_type: "supported-by"
    target_id: "colmap-github-io-tutorial-html"
---

## Statement

Photogrammetry requires high visual overlap across distinct camera viewpoints so every part of an object is observed in at least 3 images.

## Evidence

Quotes and captures are recorded in the evidence list of the frontmatter, one entry per ledger atom.
