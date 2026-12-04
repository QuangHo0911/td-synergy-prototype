---
id: "mesh-weights-prevent-rigid-cutout-seams"
title: "Mesh attachments define textured polygons inside part images so vertices can bend smoothly"
object_type: "claim"
status: "active"
statement: "Mesh attachments define textured polygons inside part images so vertices can bend smoothly with bones instead of pivoting like rigid paper cutouts."
claim_type: "FACT"
confidence: "HIGH"
atom_ids: ["m16", "m17"]
evidence:
  - atom: "m16"
    run: "modular-sprite-261203"
    source: "esotericsoftware-com-spine-meshes"
    evidence_uri: "_evidence/modular-sprite-261203/sources/spine-meshes-guide.txt"
    quote: "A mesh attachment is a polygon that is textured with an image. A polygon is defined inside the image, then its vertices can be manipulated to bend and deform the image."
  - atom: "m17"
    run: "modular-sprite-261203"
    source: "learn-unity-com-article-how-to-animate-2d-characters"
    evidence_uri: "_evidence/modular-sprite-261203/sources/unity-learn-animate-2d.txt"
    quote: "Weights define bone influence on each vertex from zero to one. Zero means that a bone has no influence over the vertex, and one means that the vertex will move like it’s glued to the bone."
link_types:
  - link_type: "supported-by"
    target_id: "esotericsoftware-com-spine-meshes"
  - link_type: "supported-by"
    target_id: "learn-unity-com-article-how-to-animate-2d-characters"
---

## Statement

Mesh attachments define textured polygons inside part images so vertices can bend smoothly with bones instead of pivoting like rigid paper cutouts.

## Evidence

Quotes and captures are recorded in the evidence list of the frontmatter, one entry per ledger atom.
