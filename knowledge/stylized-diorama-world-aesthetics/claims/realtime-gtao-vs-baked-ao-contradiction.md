---
id: "realtime-gtao-vs-baked-ao-contradiction"
title: "Real-time screen-space GTAOPass produces higher-quality crevice occlusion than SSAOPass bu"
object_type: "claim"
status: "active"
statement: "Real-time screen-space GTAOPass produces higher-quality crevice occlusion than SSAOPass but incurs higher fullscreen GPU cost that conflicts with strict mobile 60 FPS budgets."
claim_type: "CONTRADICTION"
confidence: "HIGH"
atom_ids: ["a15"]
evidence:
  - atom: "a15"
    run: "diorama-aesthetics-261205"
    source: "threejs-org-docs-pages-gtaopass-html"
    evidence_uri: "_evidence/diorama-aesthetics-261205/sources/threejs-gtaopass.txt"
    quote: "GTAOPass provides better quality than SSAOPass but is also more expensive."
link_types:
  - link_type: "supported-by"
    target_id: "threejs-org-docs-pages-gtaopass-html"
  - link_type: "contradicts"
    target_id: "threejs-ao-and-selective-emissive-bloom"
  - link_type: "about"
    target_id: "stylized-diorama-lighting-ao"
resolution: "Tiered hybrid AO resolves the conflict: pre-bake medium-scale crevice/vertex AO onto static diorama terrain across all devices for near-zero mobile cost, add soft radial contact shadows under moving units, and enable denoised GTAOPass exclusively on high-tier desktop GPU profiles."
---

## Statement

Real-time screen-space GTAOPass produces higher-quality crevice occlusion than SSAOPass but incurs higher fullscreen GPU cost that conflicts with strict mobile 60 FPS budgets.

## Evidence

Quotes and captures are recorded in the evidence list of the frontmatter, one entry per ledger atom.
