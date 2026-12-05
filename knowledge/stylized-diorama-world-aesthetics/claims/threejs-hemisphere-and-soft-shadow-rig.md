---
id: "threejs-hemisphere-and-soft-shadow-rig"
title: "HemisphereLight blends between a sky color and a ground color to approximate outdoor bounc"
object_type: "claim"
status: "active"
statement: "HemisphereLight blends between a sky color and a ground color to approximate outdoor bounced illumination when paired with DirectionalLight."
claim_type: "FACT"
confidence: "HIGH"
atom_ids: ["a02", "a11", "a12"]
evidence:
  - atom: "a02"
    run: "diorama-aesthetics-261205"
    source: "discoverthreejs-com-book-first-steps-ambient-lighting"
    evidence_uri: "_evidence/diorama-aesthetics-261205/sources/discover-threejs-ambient-lighting.txt"
    quote: "HemisphereLight fades between a sky color and a ground color and can be used to simulate many common lighting scenarios."
  - atom: "a11"
    run: "diorama-aesthetics-261205"
    source: "threejs-org-docs-pages-pmremgenerator-html"
    evidence_uri: "_evidence/diorama-aesthetics-261205/sources/threejs-pmremgenerator.txt"
    quote: "Generates a Prefiltered, Mipmapped Radiance Environment Map (PMREM) for"
  - atom: "a12"
    run: "diorama-aesthetics-261205"
    source: "raw-githubusercontent-com-google-filament-main-docs-filament"
    evidence_uri: "_evidence/diorama-aesthetics-261205/sources/google-filament-pbr.txt"
    quote: "represents the reflected color and should be an sRGB value in the range 50-240 (strict range) or 30-240 (tolerant range)."
link_types:
  - link_type: "supported-by"
    target_id: "discoverthreejs-com-book-first-steps-ambient-lighting"
  - link_type: "supported-by"
    target_id: "threejs-org-docs-pages-pmremgenerator-html"
  - link_type: "supported-by"
    target_id: "raw-githubusercontent-com-google-filament-main-docs-filament"
  - link_type: "about"
    target_id: "stylized-diorama-lighting-ao"
---

## Statement

HemisphereLight blends between a sky color and a ground color to approximate outdoor bounced illumination when paired with DirectionalLight.

## Evidence

Quotes and captures are recorded in the evidence list of the frontmatter, one entry per ledger atom.
