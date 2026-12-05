---
id: "shadow-acne-and-radius-banding-failure"
title: "Setting shadow radius too high relative to shadow map resolution introduces banding, while"
object_type: "claim"
status: "active"
statement: "Setting shadow radius too high relative to shadow map resolution introduces banding, while increasing normalBias reduces shallow-angle shadow acne at the cost of slight shadow distortion."
claim_type: "FAILURE_MODE"
confidence: "HIGH"
atom_ids: ["a03", "a13"]
evidence:
  - atom: "a03"
    run: "diorama-aesthetics-261205"
    source: "threejs-org-docs-pages-lightshadow-html"
    evidence_uri: "_evidence/diorama-aesthetics-261205/sources/threejs-lightshadow.txt"
    quote: "High values will cause unwanted banding effects in the shadows - a greater\nmap size will allow for a higher value to be used here before these effects\nbecome visible."
  - atom: "a13"
    run: "diorama-aesthetics-261205"
    source: "discoverthreejs-com-tips-and-tricks"
    evidence_uri: "_evidence/diorama-aesthetics-261205/sources/discover-threejs-tips-tricks.txt"
    quote: "If your scene is static, only update the shadow map when something changes, rather than every frame."
link_types:
  - link_type: "supported-by"
    target_id: "threejs-org-docs-pages-lightshadow-html"
  - link_type: "supported-by"
    target_id: "discoverthreejs-com-tips-and-tricks"
  - link_type: "about"
    target_id: "stylized-diorama-lighting-ao"
---

## Statement

Setting shadow radius too high relative to shadow map resolution introduces banding, while increasing normalBias reduces shallow-angle shadow acne at the cost of slight shadow distortion.

## Evidence

Quotes and captures are recorded in the evidence list of the frontmatter, one entry per ledger atom.
