---
id: "isometric-camera-tilt-shift-and-mobile-60fps-budget"
title: "Telephoto Isometric Framing, Tilt-Shift Depth of Field, and 60 FPS WebGL2 Budgets"
object_type: "guide"
domain: "3d-game-graphics"
description: "Miniature telephoto camera framing, BokehPass tilt-shift trade-offs, hardware MSAA vs post-process AA, WebGL2 draw-call batching, DPR capping, and tiled-GPU bandwidth guardrails."
when:
  - "Configuring miniature isometric camera projection, tilt-shift DoF passes, or mobile/desktop 60 FPS performance tiers in WebGL2"
  - "Preventing far-plane z-fighting, mobile thermal throttling from uncapped DPR, or costly FXAA/SMAA fallback drops"
trust_tier: "draft"
version: "1.0.0"
source_attribution:
  - uri: "_evidence/diorama-aesthetics-261205/sources/threejs-bokehpass.txt"
    sha256: "220290571857a2b9492ba761b13936c2f1554dc08dc2ba84df4a2f62aec47a88"
  - uri: "_evidence/diorama-aesthetics-261205/sources/discover-threejs-tips-tricks.txt"
    sha256: "eb8c112992b45557deee4e1080586279e7c395abb340da5dab8304d072689e83"
  - uri: "_evidence/diorama-aesthetics-261205/sources/mdn-webgl-best-practices.txt"
    sha256: "0df21b430a60470b548c2d76d2ce62602b2f793f00c739a53dbea54fa4d36706"
  - uri: "_evidence/diorama-aesthetics-261205/sources/webgl2fundamentals-instancing.txt"
    sha256: "b383ee10b6f145c1d453fdac1459d7216117ce096371499da5920d384c1aa437"
link_types:
  - link_type: "cites"
    target_id: "tilt-shift-dof-and-postprocess-pass-overhead"
  - link_type: "cites"
    target_id: "webgl2-draw-call-batching-and-mobile-bandwidth"
  - link_type: "cites"
    target_id: "far-plane-zfighting-and-postprocess-aa-failure"
  - link_type: "about"
    target_id: "telephoto-tilt-shift-framing"
  - link_type: "about"
    target_id: "chunky-multi-biome-composition"
---

## Purpose

Define the telephoto isometric camera framing, optional tilt-shift Depth of Field (`BokehPass`) controls, WebGL2 draw-call batching targets, and mobile/desktop 60 FPS performance guardrails for stylized miniature 3D games.

## When to Use / When NOT

- **Use when:** Tuning camera FOV/pitch/clipping planes for miniature toy-scale perception, deciding whether to enable tilt-shift DoF, or setting desktop vs mobile render budgets in Three.js WebGL2.
- **Do NOT use when:** Building first-person wide-FOV (`75°–100°`) games where perspective foreshortening is desirable rather than miniature compression.

## Core Knowledge Content

1. **Telephoto Isometric Framing & Optional Tilt-Shift Depth of Field:** Pairing elevated low-FOV telephoto framing (`28°–38°` vertical FOV, `45°–55°` pitch) with optional `BokehPass` shallow depth-of-field (`focus`, `aperture`, small `maxblur`) reinforces physical miniature toy scale on World Map overview screens while keeping `BokehPass` gated off on mobile tiers and active combat waves so fullscreen pass cost never degrades frame pacing.
   <!-- ease:claim id=tilt-shift-dof-and-postprocess-pass-overhead -->
2. **WebGL2 Draw-Call Batching, DPR Caps & Tiled-GPU Bandwidth Guardrails:** Batching hundreds or thousands of repeated trees, rocks, and props into single `drawArrays`/`drawElements` calls (`InstancedMesh` / `mergeGeometries` + texture atlasing), capping `renderer.setPixelRatio` at `<= 2` on high-DPR mobile displays (which reach DPR `3–5`), and preferring native `RGBA8` textures while minimizing redundant tiled-GPU framebuffer stores enables a two-tier 60 FPS budget (High Desktop tier with `PCFSoftShadowMap`, `UnrealBloomPass`, optional denoised `GTAOPass`, and depth-buffer water; Mobile Performance tier with `PCFShadowMap`, baked AO, direct MSAA, and SDF/heightfield shore water).
   <!-- ease:claim id=webgl2-draw-call-batching-and-mobile-bandwidth -->

## Failure Modes (Mandatory)

1. **Far-Plane Z-Fighting & Costly Post-Process AA Fallbacks:** Leaving `camera.far` excessively large causes depth-buffer flickering on terraced cliffs and coastlines, while disabling cheap hardware MSAA in favor of fullscreen FXAA/SMAA post-processing passes causes measurable framerate drops and lower edge quality on mobile; tightly bracket `near`/`far` around the diorama (e.g., `near: 2`, `far: 120–180`) and use WebGL2 multisampled composer targets (`samples: 4`) or direct canvas MSAA.
   <!-- ease:claim id=far-plane-zfighting-and-postprocess-aa-failure -->
