---
id: "threejs-agx-tonemapping-and-srgb-color"
title: "Three.js WebGLRenderer supports AgXToneMapping, NeutralToneMapping, and ACESFilmicToneMapp"
object_type: "claim"
status: "active"
statement: "Three.js WebGLRenderer supports AgXToneMapping, NeutralToneMapping, and ACESFilmicToneMapping alongside SRGBColorSpace output."
claim_type: "FACT"
confidence: "HIGH"
atom_ids: ["a01", "a10", "a17"]
evidence:
  - atom: "a01"
    run: "diorama-aesthetics-261205"
    source: "threejs-org-docs-pages-webglrenderer-html"
    evidence_uri: "_evidence/diorama-aesthetics-261205/sources/threejs-webglrenderer.txt"
    quote: ".toneMapping : NoToneMapping | LinearToneMapping | ReinhardToneMapping | CineonToneMapping | ACESFilmicToneMapping | CustomToneMapping | AgXToneMapping | NeutralToneMapping"
  - atom: "a10"
    run: "diorama-aesthetics-261205"
    source: "www-khronos-org-news-press-khronos-pbr-neutral-tone-mapper"
    evidence_uri: "_evidence/diorama-aesthetics-261205/sources/khronos-pbr-neutral-press.txt"
    quote: "One of the challenges of displaying true-to-life assets using traditional filmic tone mappers such as ACES is the limited range of reachable colors, especially when outputting bright yellow, green, or cyan hues to an sRGB screen"
  - atom: "a17"
    run: "diorama-aesthetics-261205"
    source: "threejs-org-docs-pages-outputpass-html"
    evidence_uri: "_evidence/diorama-aesthetics-261205/sources/threejs-outputpass.txt"
    quote: "This pass is responsible for including tone mapping and color space conversion"
link_types:
  - link_type: "supported-by"
    target_id: "threejs-org-docs-pages-webglrenderer-html"
  - link_type: "supported-by"
    target_id: "www-khronos-org-news-press-khronos-pbr-neutral-tone-mapper"
  - link_type: "supported-by"
    target_id: "threejs-org-docs-pages-outputpass-html"
  - link_type: "about"
    target_id: "selective-emissive-bloom"
---

## Statement

Three.js WebGLRenderer supports AgXToneMapping, NeutralToneMapping, and ACESFilmicToneMapping alongside SRGBColorSpace output.

## Evidence

Quotes and captures are recorded in the evidence list of the frontmatter, one entry per ledger atom.
