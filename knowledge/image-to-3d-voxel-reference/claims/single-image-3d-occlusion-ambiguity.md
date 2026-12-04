---
id: "single-image-3d-occlusion-ambiguity"
title: "Fast single-image feed-forward 3D inference models often suffer from low quality and missi"
object_type: "claim"
status: "active"
statement: "Fast single-image feed-forward 3D inference models often suffer from low quality and missing geometric detail on unseen or ambiguous regions compared to multi-view reconstruction."
claim_type: "FAILURE_MODE"
confidence: "HIGH"
atom_ids: ["atom-wonder3d-single-image-quality-limit", "atom-triposr-camera-parameter-guess"]
evidence:
  - atom: "atom-wonder3d-single-image-quality-limit"
    run: "image-to-3d-ref-261204"
    source: "arxiv-org-abs-2310-15008"
    evidence_uri: "_evidence/image-to-3d-ref-261204/sources/wonder3d-arxiv-abs.txt"
    quote: "In contrast, certain works directly produce 3D information via fast network inferences, but their results are often of low quality and lack geometric details."
  - atom: "atom-triposr-camera-parameter-guess"
    run: "image-to-3d-ref-261204"
    source: "arxiv-org-html-2403-02151v1"
    evidence_uri: "_evidence/image-to-3d-ref-261204/sources/triposr-paper-html.txt"
    quote: "Instead of conditioning the image-to-triplane projection on camera parameters, we have opted to allow the model to “guess” the camera parameters (both extrinsics and intrinsics) during training and inference."
link_types:
  - link_type: "supported-by"
    target_id: "arxiv-org-abs-2310-15008"
  - link_type: "supported-by"
    target_id: "arxiv-org-html-2403-02151v1"
---

## Statement

Fast single-image feed-forward 3D inference models often suffer from low quality and missing geometric detail on unseen or ambiguous regions compared to multi-view reconstruction.

## Evidence

Quotes and captures are recorded in the evidence list of the frontmatter, one entry per ledger atom.
