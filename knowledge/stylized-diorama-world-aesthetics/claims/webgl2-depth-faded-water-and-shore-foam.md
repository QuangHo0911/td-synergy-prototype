---
id: "webgl2-depth-faded-water-and-shore-foam"
title: "Stylized water shaders sample the depth buffer to drive shallow-to-deep color absorption g"
object_type: "claim"
status: "active"
statement: "Stylized water shaders sample the depth buffer to drive shallow-to-deep color absorption gradients and modulate shoreline foam cutoff where geometry intersects the surface."
claim_type: "FACT"
confidence: "HIGH"
atom_ids: ["a05", "a16"]
evidence:
  - atom: "a05"
    run: "diorama-aesthetics-261205"
    source: "roystan-net-articles-toon-water-html"
    evidence_uri: "_evidence/diorama-aesthetics-261205/sources/roystan-toon-water.txt"
    quote: "Water changes color depending on how deep it is, due to it absorbing light that passes through it. To reflect this, we will use a gradient to control our water's color."
  - atom: "a16"
    run: "diorama-aesthetics-261205"
    source: "catlikecoding-com-unity-tutorials-flow-looking-through-water"
    evidence_uri: "_evidence/diorama-aesthetics-261205/sources/catlikecoding-looking-through-water.txt"
    quote: "The underwater light absorption and scattering behaves somewhat like fog. Although a fog effect is a poor approximation of what really goes on, it is a cheap and easy-to-control way of having underwater depth affect the color of what we see."
link_types:
  - link_type: "supported-by"
    target_id: "roystan-net-articles-toon-water-html"
  - link_type: "supported-by"
    target_id: "catlikecoding-com-unity-tutorials-flow-looking-through-water"
  - link_type: "about"
    target_id: "depth-faded-stylized-water"
---

## Statement

Stylized water shaders sample the depth buffer to drive shallow-to-deep color absorption gradients and modulate shoreline foam cutoff where geometry intersects the surface.

## Evidence

Quotes and captures are recorded in the evidence list of the frontmatter, one entry per ledger atom.
