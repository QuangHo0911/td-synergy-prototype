---
id: "move-sequence-nla-and-gltf-export"
title: "Composing Moves as Multi-Action Sequences via Blender Actions, NLA, and glTF 2.0"
object_type: "decision-record"
domain: "blender-voxel-asset-pipeline"
description: "Architecture decision for authoring discrete reusable Actions, assembling Move sequences on NLA tracks, exporting .glb, and sequencing playback in Three.js."
when:
  - "Designing combat Moves made of chained Actions (windup -> strike -> recoil -> recover) from Blender 5.3+ to Three.js"
trust_tier: "draft"
version: "1.0.0"
source_attribution:
  - uri: "_evidence/blender-voxel-asset-261204/sources/blender-actions.txt"
    sha256: "0cbb32c2ea847415aef36af42b6b34cb4602190c24e7c78adeb3648cc368728d"
  - uri: "_evidence/blender-voxel-asset-261204/sources/blender-nla-intro.txt"
    sha256: "911b2db9a294d7bcf1673ddf717cfa9e862ff6812b245ee78acc12320f6371c3"
  - uri: "_evidence/blender-voxel-asset-261204/sources/khronos-gltf2-spec.txt"
    sha256: "e31b2aad161f3b457d698ad3018894aa7cf31168e5e012b7345c70b1e03b5253"
  - uri: "_evidence/blender-voxel-asset-261204/sources/threejs-animationmixer.txt"
    sha256: "bb45c69446f7d4dd2b55ae268e68a6ce06db7087ee3839ba0e0d542cb64c625f"
  - uri: "_evidence/blender-voxel-asset-261204/sources/threejs-animationaction.txt"
    sha256: "ff421f84acced5c5685113ae2f08fbb1618d0db50c53097dd94967dd5816b131"
  - uri: "_evidence/blender-voxel-asset-261204/sources/local-blender-voxel-move-proof.txt"
    sha256: "62d95a17f08769a072916e39eab487c7dd68ca62f436369d6f0c3b5d2e6a36a0"
link_types:
  - link_type: "cites"
    target_id: "reusable-action-segments-for-move-composition"
  - link_type: "cites"
    target_id: "blender-nla-tracks-compose-action-strips"
  - link_type: "cites"
    target_id: "gltf2-runtime-owns-move-playback-sequencing"
  - link_type: "cites"
    target_id: "threejs-animationaction-crossfade-and-schedule"
  - link_type: "cites"
    target_id: "blender-53-headless-voxel-move-glb-benchmark"
  - link_type: "cites"
    target_id: "blender-slotted-action-type-mismatch"
  - link_type: "cites"
    target_id: "gltf2-animation-transform-and-morph-scope"
  - link_type: "about"
    target_id: "blender"
  - link_type: "about"
    target_id: "gltf-2"
  - link_type: "about"
    target_id: "three-js"
  - link_type: "depends-on"
    target_id: "voxel-armature-rigging-and-animation"
  - link_type: "depends-on"
    target_id: "voxel-textures-materials-look-and-feel"
---

## Purpose

Lock down the authoring and runtime architecture for building a combat **Move** as a sequence of discrete reusable **Actions** (e.g., `windup -> strike -> recoil -> recover`) in Blender 5.3+, exporting via glTF 2.0 (`.glb`), and sequencing playback in Three.js.

## When to Use / When NOT

- **Use when:** Authoring modular character Actions, composing multi-phase Moves in Blender's NLA Editor, exporting `.glb` animation packs, or wiring Three.js `AnimationMixer` / `AnimationAction` sequences.
- **Do NOT use when:** Authoring one-off static poses or camera cutscenes that do not reuse discrete combat actions across multiple Moves.

## Core Knowledge Content

1. **Author Discrete Reusable Actions First:** Store each atomic phase (`action_windup`, `action_strike`, `action_recoil`, `action_recover`) as its own self-contained Blender Action data-block so actions can be reused across multiple Moves and exported cleanly as distinct glTF 2.0 animations.
   <!-- ease:claim id=reusable-action-segments-for-move-composition -->
2. **Compose Composite Moves on Blender NLA Tracks:** Use Blender's Non-Linear Animation (NLA) Editor to arrange named Action Strips sequentially on a Move track (e.g., `move_heavy_slash = windup -> strike -> recover`), allowing timing, layering, and blending at the Move level without duplicating raw keyframes.
   <!-- ease:claim id=blender-nla-tracks-compose-action-strips -->
3. **Runtime Sequencing Ownership (`AnimationMixer`):** Because glTF 2.0 stores only keyframe data and defines no runtime playback order or state-machine rules, Three.js owns Move execution via one `AnimationMixer` per independently animated voxel unit.
   <!-- ease:claim id=gltf2-runtime-owns-move-playback-sequencing -->
4. **Smooth Action-to-Action Chaining (`crossFadeTo`):** Use `AnimationAction.crossFadeTo()` in Three.js to blend cleanly from one discrete Action clip into the next phase of a Move sequence over an explicit transition duration.
   <!-- ease:claim id=threejs-animationaction-crossfade-and-schedule -->
5. **Verified Blender 5.3.0 End-to-End Pipeline Benchmark:** Headless Blender 5.3.0 verified the full pipeline — constructing a 3-mesh (36-triangle) flat-shaded voxel character with a `Closest`-filtered palette material, 4-bone armature, and 3-strip NLA Move track (`move_heavy_slash`) and exporting a `12,320`-byte `.glb` in `298ms`.
   <!-- ease:claim id=blender-53-headless-voxel-move-glb-benchmark -->

## Failure Modes (Mandatory)

1. **Silent No-Op from Blender 5.x Action Slot Type Mismatch:** In Blender's Slotted Actions architecture, assigning a slot created for one data-block type (e.g., Material) to a different data-block type (e.g., Object/Armature) throws no error but silently fails to animate because its F-Curves do not match.
   <!-- ease:claim id=blender-slotted-action-type-mismatch -->
2. **Dropped Material / Custom Property Keyframes on glTF 2.0 Export:** Core glTF 2.0 only animates node transforms (TRS) and morph target weights — keyframing shader colors, emission flashes, or custom Blender properties directly inside an Action will be silently lost on export unless driven by runtime code or supported extensions.
   <!-- ease:claim id=gltf2-animation-transform-and-morph-scope -->
