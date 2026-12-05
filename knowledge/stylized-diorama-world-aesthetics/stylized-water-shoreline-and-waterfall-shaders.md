---
id: "stylized-water-shoreline-and-waterfall-shaders"
title: "Stylized Coastal Water, Shoreline Foam, and Waterfall Shaders in WebGL2"
object_type: "guide"
domain: "3d-game-graphics"
description: "Depth-buffer shallow-to-deep color gradients, exponential underwater sand absorption, shoreline intersection foam masks, and transparent-queue sorting rules for stylized miniature island water."
when:
  - "Building stylized ocean, river, shoreline foam, or waterfall/lava cascade ShaderMaterials around 3D diorama islands"
  - "Fixing opaque-queue seabed hiding or transparent overdraw bottlenecks on stylized water planes"
trust_tier: "draft"
version: "1.0.0"
source_attribution:
  - uri: "_evidence/diorama-aesthetics-261205/sources/roystan-toon-water.txt"
    sha256: "b275838599b7441498ee694dbf68fa607f8b0ce2fe6491d094a63f9346c9c8a0"
  - uri: "_evidence/diorama-aesthetics-261205/sources/catlikecoding-looking-through-water.txt"
    sha256: "fc87305d8beafc4e19ca764a30eeeb9a9c1157871274f62c2f82574fbbed0d34"
  - uri: "_evidence/diorama-aesthetics-261205/sources/discover-threejs-tips-tricks.txt"
    sha256: "eb8c112992b45557deee4e1080586279e7c395abb340da5dab8304d072689e83"
link_types:
  - link_type: "cites"
    target_id: "webgl2-depth-faded-water-and-shore-foam"
  - link_type: "cites"
    target_id: "water-depth-sorting-and-transparency-failure"
  - link_type: "about"
    target_id: "depth-faded-stylized-water"
---

## Purpose

Specify the WebGL2 `ShaderMaterial` water architecture that recreates a Clash-style miniature island ocean, shallow glowing sandy beaches, soft animated shoreline foam rings, and continuous rivers/waterfalls connecting multi-biome terraces.

## When to Use / When NOT

- **Use when:** Implementing coastal oceans, shallow beach gradients, rivers, or animated waterfalls/lava falls around 3D stylized island dioramas in Three.js WebGL2.
- **Do NOT use when:** Rendering physically accurate open-ocean FFT Gerstner swells or heavy planar-reflection mirrors (`Reflector`) on low-end mobile GPUs where an extra full-scene mirrored render pass breaks the 60 FPS budget.

## Core Knowledge Content

1. **Depth-Driven Shallow-to-Deep Absorption, Sand Glow & Shoreline Foam:** Stylized island water computes `depthDifference = backgroundDepth - surfaceDepth` against gently sloped submerged sandy skirts (via a WebGL2 `DepthTexture` pre-pass on desktop or an analytic island heightfield/SDF on mobile), blending exponential underwater light absorption from bright shallow turquoise-amber beaches into rich deep teal ocean while raising scrolling-noise foam cutoffs where coastal rocks, piers, and cliffs intersect the surface and pairing layered ripple normals with UV-scrolled waterfall/lava ribbons.
   <!-- ease:claim id=webgl2-depth-faded-water-and-shore-foam -->

## Failure Modes (Mandatory)

1. **Opaque-Queue Seabed Occlusion & Transparent Layer Overdraw:** Rendering water in the opaque queue hides all submerged sandy beach slopes and destroys shallow-shore gradients, whereas stacking multiple full-alpha transparent meshes slows down frame pacing and causes depth-sorting glitches; render stylized ocean water as a single clean transparent-queue mesh after opaque terrain and use `alphaTest` for foliage or splash cards wherever possible.
   <!-- ease:claim id=water-depth-sorting-and-transparency-failure -->
