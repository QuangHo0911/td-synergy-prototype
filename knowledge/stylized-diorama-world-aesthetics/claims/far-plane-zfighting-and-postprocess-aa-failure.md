---
id: "far-plane-zfighting-and-postprocess-aa-failure"
title: "Disabling hardware MSAA in favor of fullscreen FXAA or SMAA post-processing passes reduces"
object_type: "claim"
status: "active"
statement: "Disabling hardware MSAA in favor of fullscreen FXAA or SMAA post-processing passes reduces frame rates and edge quality on mobile, while placing meshes near an oversized far plane causes depth flickering."
claim_type: "FAILURE_MODE"
confidence: "HIGH"
atom_ids: ["a26"]
evidence:
  - atom: "a26"
    run: "diorama-aesthetics-261205"
    source: "discoverthreejs-com-tips-and-tricks"
    evidence_uri: "_evidence/diorama-aesthetics-261205/sources/discover-threejs-tips-tricks.txt"
    quote: "On modern hardware built-in MSAA seems to be extremely cheap even on low-power mobile devices, while the post-processing FXAA or SMAA passes cause a considerable frame rate drop on every scene"
link_types:
  - link_type: "supported-by"
    target_id: "discoverthreejs-com-tips-and-tricks"
  - link_type: "about"
    target_id: "telephoto-tilt-shift-framing"
---

## Statement

Disabling hardware MSAA in favor of fullscreen FXAA or SMAA post-processing passes reduces frame rates and edge quality on mobile, while placing meshes near an oversized far plane causes depth flickering.

## Evidence

Quotes and captures are recorded in the evidence list of the frontmatter, one entry per ledger atom.
