---
id: "water-depth-sorting-and-transparency-failure"
title: "Rendering a water surface in the opaque queue hides all underwater seabed geometry, so sty"
object_type: "claim"
status: "active"
statement: "Rendering a water surface in the opaque queue hides all underwater seabed geometry, so stylized water must render in the transparent queue after opaque terrain."
claim_type: "FAILURE_MODE"
confidence: "HIGH"
atom_ids: ["a06", "a20"]
evidence:
  - atom: "a06"
    run: "diorama-aesthetics-261205"
    source: "catlikecoding-com-unity-tutorials-flow-looking-through-water"
    evidence_uri: "_evidence/diorama-aesthetics-261205/sources/catlikecoding-looking-through-water.txt"
    quote: "moves the shader to the transparent rendering queue, now being drawn after all"
  - atom: "a20"
    run: "diorama-aesthetics-261205"
    source: "discoverthreejs-com-tips-and-tricks"
    evidence_uri: "_evidence/diorama-aesthetics-261205/sources/discover-threejs-tips-tricks.txt"
    quote: "Transparent objects are slow. Use as few transparent objects as possible in your scenes."
link_types:
  - link_type: "supported-by"
    target_id: "catlikecoding-com-unity-tutorials-flow-looking-through-water"
  - link_type: "supported-by"
    target_id: "discoverthreejs-com-tips-and-tricks"
  - link_type: "about"
    target_id: "depth-faded-stylized-water"
---

## Statement

Rendering a water surface in the opaque queue hides all underwater seabed geometry, so stylized water must render in the transparent queue after opaque terrain.

## Evidence

Quotes and captures are recorded in the evidence list of the frontmatter, one entry per ledger atom.
