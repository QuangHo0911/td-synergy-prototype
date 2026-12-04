---
id: "orthographic-multiview-eliminates-perspective-distortion"
title: "Orthographic projection keeps objects the same size regardless of distance, providing a te"
object_type: "claim"
status: "active"
statement: "Orthographic projection keeps objects the same size regardless of distance, providing a technical view that makes it easier to model and judge proportions."
claim_type: "FACT"
confidence: "HIGH"
atom_ids: ["atom-blender-ortho-size-invariant", "atom-wiki-ortho-parallel-affine"]
evidence:
  - atom: "atom-blender-ortho-size-invariant"
    run: "image-to-3d-ref-261204"
    source: "docs-blender-org-manual-en-latest-editors-3dview-navigate"
    evidence_uri: "_evidence/image-to-3d-ref-261204/sources/blender-projections.txt"
    quote: "Orthographic projection often seems a bit odd at first,\nbecause objects stay the same size regardless of their distance.\nIt is like viewing the scene from an infinitely distant point.\nNevertheless, orthographic viewing can be very useful,\nbecause it provides a more “technical” insight into the scene,\nmaking it easier to model and judge proportions."
  - atom: "atom-wiki-ortho-parallel-affine"
    run: "image-to-3d-ref-261204"
    source: "en-wikipedia-org-wiki-orthographic-projection"
    evidence_uri: "_evidence/image-to-3d-ref-261204/sources/wiki-orthographic-projection.txt"
    quote: "Orthographic projection is a form of parallel projection in which all the projection lines are orthogonal to the projection plane,[2] resulting in every plane of the scene appearing in affine transformation on the viewing surface."
link_types:
  - link_type: "supported-by"
    target_id: "docs-blender-org-manual-en-latest-editors-3dview-navigate"
  - link_type: "supported-by"
    target_id: "en-wikipedia-org-wiki-orthographic-projection"
---

## Statement

Orthographic projection keeps objects the same size regardless of distance, providing a technical view that makes it easier to model and judge proportions.

## Evidence

Quotes and captures are recorded in the evidence list of the frontmatter, one entry per ledger atom.
