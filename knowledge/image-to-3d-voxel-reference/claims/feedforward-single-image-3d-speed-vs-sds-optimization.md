---
id: "feedforward-single-image-3d-speed-vs-sds-optimization"
title: "Feed-forward single-image reconstruction in TripoSR produces a 3D mesh in roughly 0.5 seco"
object_type: "claim"
status: "active"
statement: "Feed-forward single-image reconstruction in TripoSR produces a 3D mesh in roughly 0.5 seconds on an NVIDIA A100 GPU, far faster than per-shape SDS optimization."
claim_type: "BENCHMARK"
confidence: "HIGH"
atom_ids: ["atom-triposr-speed-benchmark"]
evidence:
  - atom: "atom-triposr-speed-benchmark"
    run: "image-to-3d-ref-261204"
    source: "arxiv-org-html-2403-02151v1"
    evidence_uri: "_evidence/image-to-3d-ref-261204/sources/triposr-paper-html.txt"
    quote: "Another key advantage of TripoSR is its inference speed. It takes around 0.5 seconds to produce a 3D mesh from a single image on an NVIDIA A100 GPU."
link_types:
  - link_type: "supported-by"
    target_id: "arxiv-org-html-2403-02151v1"
---

## Statement

Feed-forward single-image reconstruction in TripoSR produces a 3D mesh in roughly 0.5 seconds on an NVIDIA A100 GPU, far faster than per-shape SDS optimization.

## Evidence

Quotes and captures are recorded in the evidence list of the frontmatter, one entry per ledger atom.
