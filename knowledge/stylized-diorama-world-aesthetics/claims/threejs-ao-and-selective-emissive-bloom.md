---
id: "threejs-ao-and-selective-emissive-bloom"
title: "Screen-space ambient occlusion calculates a per-fragment occlusion factor from surrounding"
object_type: "claim"
status: "active"
statement: "Screen-space ambient occlusion calculates a per-fragment occlusion factor from surrounding depth samples to darken creases and boost perceived scene depth."
claim_type: "FACT"
confidence: "HIGH"
atom_ids: ["a04", "a14", "a18"]
evidence:
  - atom: "a04"
    run: "diorama-aesthetics-261205"
    source: "learnopengl-com-advanced-lighting-ssao"
    evidence_uri: "_evidence/diorama-aesthetics-261205/sources/learnopengl-ssao.txt"
    quote: "for each fragment on a screen-filled quad we calculate an occlusion factor based on the fragment's surrounding depth values. The occlusion factor is then used to reduce or nullify the fragment's ambient lighting component."
  - atom: "a14"
    run: "diorama-aesthetics-261205"
    source: "learnopengl-com-advanced-lighting-bloom"
    evidence_uri: "_evidence/diorama-aesthetics-261205/sources/learnopengl-bloom.txt"
    quote: "extract both the scene's HDR color buffer and an image of the scene with only its bright regions visible. This extracted brightness image is then blurred and the result added on top of the original HDR scene image."
  - atom: "a18"
    run: "diorama-aesthetics-261205"
    source: "threejs-org-docs-pages-unrealbloompass-html"
    evidence_uri: "_evidence/diorama-aesthetics-261205/sources/threejs-unrealbloompass.txt"
    quote: "It creates a\nmip map chain of bloom textures and blurs them with different radii."
link_types:
  - link_type: "supported-by"
    target_id: "learnopengl-com-advanced-lighting-ssao"
  - link_type: "supported-by"
    target_id: "learnopengl-com-advanced-lighting-bloom"
  - link_type: "supported-by"
    target_id: "threejs-org-docs-pages-unrealbloompass-html"
  - link_type: "about"
    target_id: "selective-emissive-bloom"
---

## Statement

Screen-space ambient occlusion calculates a per-fragment occlusion factor from surrounding depth samples to darken creases and boost perceived scene depth.

## Evidence

Quotes and captures are recorded in the evidence list of the frontmatter, one entry per ledger atom.
