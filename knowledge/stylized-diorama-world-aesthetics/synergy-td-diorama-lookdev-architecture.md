---
id: "synergy-td-diorama-lookdev-architecture"
title: "Synergy TD Stylized Miniature Diorama Look-Dev Architecture (Battle Stages & World Map)"
object_type: "decision-record"
domain: "3d-game-graphics"
description: "Owner-approved architectural decisions applying Clash-style stylized clay/low-poly diorama terrain, shoreline water shaders, tiered AO/bloom, and chunky beveled hero silhouettes to Synergy TD's 4-Biome 10-Map battle stages and multi-biome World Map selector."
when:
  - "Implementing the stylized miniature diorama visual upgrade in Synergy TD src/render/WebGL2Engine.ts, src/render/VoxelStage.ts, src/render/VoxelAssetLibrary.ts, and World Map selector"
  - "Verifying Three.js ^0.187.0 capabilities and renderer upgrade deltas before editing Synergy TD graphics code"
trust_tier: "draft"
version: "1.0.0"
source_attribution:
  - uri: "_evidence/diorama-aesthetics-261205/sources/local-threejs-187-api-audit.txt"
    sha256: "dc99b2ac6af837ead1689da802867225f0ef860de8be6e8c8582f805b02c7af7"
  - uri: "_evidence/diorama-aesthetics-261205/sources/local-synergy-td-render-audit.txt"
    sha256: "ea058369e03ad9a6a54086e25ffbb1511700dd6ce2c9d012cdbe4b975c716e62"
  - uri: "_evidence/diorama-aesthetics-261205/sources/threejs-webglrenderer.txt"
    sha256: "064fe40933100235aecdb413e677ec3af4b8e5ea99f72aca2b3e030c5bc7de41"
  - uri: "_evidence/diorama-aesthetics-261205/sources/google-filament-pbr.txt"
    sha256: "9e3be560efaa516933c79da4c46d0f37873527996b4cd4b49e795c4d6faed457"
  - uri: "_evidence/diorama-aesthetics-261205/sources/roystan-toon-water.txt"
    sha256: "b275838599b7441498ee694dbf68fa607f8b0ce2fe6491d094a63f9346c9c8a0"
  - uri: "_evidence/diorama-aesthetics-261205/sources/mdn-webgl-best-practices.txt"
    sha256: "0df21b430a60470b548c2d76d2ce62602b2f793f00c739a53dbea54fa4d36706"
link_types:
  - link_type: "cites"
    target_id: "synergy-td-threejs-187-postprocessing-baseline"
  - link_type: "cites"
    target_id: "synergy-td-current-renderer-gap-audit"
  - link_type: "cites"
    target_id: "threejs-agx-tonemapping-and-srgb-color"
  - link_type: "cites"
    target_id: "threejs-hemisphere-and-soft-shadow-rig"
  - link_type: "cites"
    target_id: "threejs-ao-and-selective-emissive-bloom"
  - link_type: "cites"
    target_id: "baked-and-screenspace-ao-layering"
  - link_type: "cites"
    target_id: "webgl2-depth-faded-water-and-shore-foam"
  - link_type: "cites"
    target_id: "stylized-silhouette-value-hierarchy-and-instancing"
  - link_type: "cites"
    target_id: "webgl2-draw-call-batching-and-mobile-bandwidth"
  - link_type: "about"
    target_id: "stylized-diorama-lighting-ao"
  - link_type: "about"
    target_id: "selective-emissive-bloom"
  - link_type: "about"
    target_id: "depth-faded-stylized-water"
  - link_type: "about"
    target_id: "chunky-multi-biome-composition"
  - link_type: "about"
    target_id: "telephoto-tilt-shift-framing"
  - link_type: "depends-on"
    target_id: "diorama-lighting-ao-and-color-grading"
  - link_type: "depends-on"
    target_id: "stylized-water-shoreline-and-waterfall-shaders"
  - link_type: "depends-on"
    target_id: "chunky-silhouette-biomes-and-landmark-composition"
  - link_type: "depends-on"
    target_id: "isometric-camera-tilt-shift-and-mobile-60fps-budget"
---

## Purpose

Record the concrete, owner-approved architectural and look-development decisions to transform **Synergy TD** (`td-synergy-prototype`) into a cohesive Clash-style stylized miniature 3D island diorama across **both** the 4-Biome playable battle stages (10 Maps) and a new multi-biome World Map Island Selector, while preserving high-readability chunky/beveled Hero & Tower silhouettes and locked 60 FPS WebGL2 performance.

## When to Use / When NOT

- **Use when:** Implementing visual upgrades in `src/render/WebGL2Engine.ts`, `src/render/VoxelStage.ts`, `src/render/VoxelAssetLibrary.ts`, and a new `src/render/WorldMapDiorama.ts` island map selector.
- **Do NOT use when:** Altering simulation balance, economy rules, or wave pacing (governed by `knowledge/tower-defense-flow-design/` and `docs/level-design-10-maps.md`).

## Core Knowledge Content

1. **Verified Three.js r187 Baseline & Production Build:** Local execution verification against `td-synergy-prototype`'s installed `three@^0.187.0` and `npm run build` (`tsc --noEmit && vite build`) confirms the project compiles cleanly and natively exports `AgXToneMapping`, `NeutralToneMapping`, `PCFSoftShadowMap`, `EffectComposer`, `RenderPass`, `UnrealBloomPass`, `GTAOPass`, `BokehPass`, `OutputPass`, `RoomEnvironment`, and `mergeGeometries` with zero extra dependencies.
   <!-- ease:claim id=synergy-td-threejs-187-postprocessing-baseline -->
2. **Verified Synergy TD Renderer Delta:** Local inspection of `src/render/WebGL2Engine.ts` and `src/render/VoxelStage.ts` confirms the renderer currently runs `ACESFilmicToneMapping` + `PCFShadowMap` without `EffectComposer` or `PMREMGenerator`, while `VoxelStage` already frames at `36°` telephoto FOV with `HemisphereLight`, `DirectionalLight`, and `InstancedMesh` but has zero `ShaderMaterial` shoreline water or lava shaders.
   <!-- ease:claim id=synergy-td-current-renderer-gap-audit -->
3. **Decision 1 — Switch to `AgXToneMapping` + `OutputPass` (`WebGL2Engine.ts`):** Replace `ACESFilmicToneMapping` with `THREE.AgXToneMapping` (`toneMappingExposure = 1.05`, with `NeutralToneMapping` option for pure-color daylight biomes) terminated by `OutputPass` inside `EffectComposer` so vibrant meadow greens, golden beaches, and turquoise water no longer clip or desaturate.
   <!-- ease:claim id=threejs-agx-tonemapping-and-srgb-color -->
4. **Decision 2 — Add PMREM IBL & Colored Shadow Bounce (`WebGL2Engine.ts` & `VoxelStage.ts`):** Add a prefiltered `PMREMGenerator` environment (`RoomEnvironment`, `environmentIntensity: 0.45`), upgrade shadows to `PCFSoftShadowMap` (`2048×2048` tightened frustum, `normalBias: 0.03`), and calibrate each of the 4 Biomes' `HemisphereLight` sky/ground bounce tints and dielectric matte albedos (`sRGB 50–240`, roughness `0.80–0.90`).
   <!-- ease:claim id=threejs-hemisphere-and-soft-shadow-rig -->
5. **Decision 3 — Selective HDR Emissive Bloom:** Add `UnrealBloomPass` (`threshold: 0.95`, `strength: 0.35`, `radius: 0.4`) so Biome 3 magma falls, Biome 4 lightning coils, Biome 2 ice crystals, and Hero spell VFX emit clean localized halos while sunlit clay terrain stays crisp.
   <!-- ease:claim id=threejs-ao-and-selective-emissive-bloom -->
6. **Decision 4 — Hybrid Baked/Contact AO Across Device Tiers:** Bake crevice vertex-color AO onto static terrain/cliff chunks and place soft radial contact-shadow discs under Heroes/Enemies across all tiers, gating denoised `GTAOPass` exclusively to desktop High-tier profiles.
   <!-- ease:claim id=baked-and-screenspace-ao-layering -->
7. **Decision 5 — Depth-Faded Coastal Ocean & Biome Waterfalls:** Surround every battle stage island (Maps 1–10) and the unified 4-Biome World Map island with a custom WebGL2 `ShaderMaterial` water surface driving shallow sandy beach glow, deep teal absorption, animated shoreline foam rings, and UV-scrolled waterfall/lava cascades.
   <!-- ease:claim id=webgl2-depth-faded-water-and-shore-foam -->
8. **Decision 6 — Dual-Scope Clay Terrain + Chunky Beveled Heroes (`VoxelStage.ts` & `WorldMapDiorama.ts`):** Per owner approval, apply smooth stylized clay/low-poly terraced island terrain, instanced puff-cluster trees (`InstancedMesh`), and heroic landmarks across **both** the 4-Biome 10-Map battle stages and a new Clash-style interactive 3D World Map Island Selector (*Thung Lũng Cỏ*, *Đỉnh Băng Giá*, *Hầm Mỏ Dung Nham*, *Thành Cổ Sấm Sét*), while retaining chunky beveled high-contrast silhouettes for Heroes and Towers so combat clarity remains paramount.
   <!-- ease:claim id=stylized-silhouette-value-hierarchy-and-instancing -->
9. **Decision 7 — 60 FPS WebGL2 Budget Guardrails:** Enforce `maxPixelRatio <= 2`, merge static biome cliff chunks (`mergeGeometries`), instance repeated foliage/rocks (`<= 60` draw calls in battle stages, `<= 90` on the full World Map), and use WebGL2 multisampled composer targets (`samples: 4`) instead of FXAA/SMAA passes.
   <!-- ease:claim id=webgl2-draw-call-batching-and-mobile-bandwidth -->

## Failure Modes (Mandatory)

1. **Multi-Pass Post-Processing Overhead & Combat Clutter:** Enabling simultaneous `GTAOPass + UnrealBloomPass + BokehPass` at uncapped mobile DPR collapses framerate and blurs combat lanes; restrict subtle tilt-shift `BokehPass` exclusively to the World Map overview on High tier, enforce automatic High vs Mobile/Performance tiering, and dispose all `EffectComposer`, `PMREMGenerator`, and `ShaderMaterial` GPU resources cleanly when switching between World Map and battle stages.
   <!-- ease:claim id=webgl2-draw-call-batching-and-mobile-bandwidth -->
