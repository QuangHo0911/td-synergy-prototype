---
id: "blender-53-orthographic-reference-rig-benchmark"
title: "Headless Blender 5.3.0 programmatically constructs a 4-view orthographic Image Empty rig ("
object_type: "claim"
status: "active"
statement: "Headless Blender 5.3.0 programmatically constructs a 4-view orthographic Image Empty rig (Front/Back/Right/Top, 1.5m scale, orthographic-only, Back depth, 0.35 alpha) in 2ms."
claim_type: "BENCHMARK"
confidence: "HIGH"
atom_ids: ["atom-local-blender53-ortho-ref-proof"]
evidence:
  - atom: "atom-local-blender53-ortho-ref-proof"
    run: "image-to-3d-ref-261204"
    source: "local-evidence-image-to-3d-ref-261204-sources-local-blender"
    evidence_uri: "_evidence/image-to-3d-ref-261204/sources/local-blender-ortho-ref-proof.txt"
    quote: "BLENDER_ORTHO_REF_PROOF_OK version=5.3.0 views=4 ortho_only=True depth=BACK side=FRONT size_m=1.50 alpha=0.35 elapsed_ms=2"
link_types:
  - link_type: "supported-by"
    target_id: "local-evidence-image-to-3d-ref-261204-sources-local-blender"
---

## Statement

Headless Blender 5.3.0 programmatically constructs a 4-view orthographic Image Empty rig (Front/Back/Right/Top, 1.5m scale, orthographic-only, Back depth, 0.35 alpha) in 2ms.

## Evidence

Quotes and captures are recorded in the evidence list of the frontmatter, one entry per ledger atom.
