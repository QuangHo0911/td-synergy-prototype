---
id: "diorama-lighting-ao-and-color-grading"
title: "Diorama Lighting, Ambient Occlusion, and Stylized Color Grading in Three.js"
object_type: "guide"
domain: "3d-game-graphics"
description: "Warm-sun and cool-sky Hemisphere/PMREM lighting rigs, soft shadow frustum tuning, tiered baked vs GTAO contact occlusion, AgX/Neutral tone mapping, and selective HDR bloom for stylized miniature 3D dioramas."
when:
  - "Configuring Three.js WebGL2 lighting, shadow maps, tone mapping, AO, and bloom for a stylized miniature island or arena look"
  - "Diagnosing muddy ACES greens/cyans, shadow acne/banding, or excessive screen-space AO GPU cost"
trust_tier: "draft"
version: "1.0.0"
source_attribution:
  - uri: "_evidence/diorama-aesthetics-261205/sources/threejs-webglrenderer.txt"
    sha256: "064fe40933100235aecdb413e677ec3af4b8e5ea99f72aca2b3e030c5bc7de41"
  - uri: "_evidence/diorama-aesthetics-261205/sources/khronos-pbr-neutral-press.txt"
    sha256: "b651a97336edeb0408c6ca0a408c1d37346764e5683d39f793a3a7cf09612af3"
  - uri: "_evidence/diorama-aesthetics-261205/sources/discover-threejs-ambient-lighting.txt"
    sha256: "82d8e0b2e243c2ce162cab8d315d639eaf9c0d1534642bef09924b583718cee7"
  - uri: "_evidence/diorama-aesthetics-261205/sources/threejs-pmremgenerator.txt"
    sha256: "99b5d0fa4f0662f4dc25c89156b3e547cc5d4b9b2976158bb5fc96a8d42cc130"
  - uri: "_evidence/diorama-aesthetics-261205/sources/google-filament-pbr.txt"
    sha256: "9e3be560efaa516933c79da4c46d0f37873527996b4cd4b49e795c4d6faed457"
  - uri: "_evidence/diorama-aesthetics-261205/sources/threejs-lightshadow.txt"
    sha256: "9d585847c15d3aa14604fc912d860f3e1a41ee1f06f42f8b2115a34fae1c0f41"
  - uri: "_evidence/diorama-aesthetics-261205/sources/learnopengl-ssao.txt"
    sha256: "bf22f8ea60656ca0cff883f2b03dc559cba8417e9b17eb50c69998b814f80e72"
  - uri: "_evidence/diorama-aesthetics-261205/sources/learnopengl-bloom.txt"
    sha256: "470ea2974028fa5af268afce5e6f5d5915d9bbb2ba375c0b000beccc572bb9f6"
  - uri: "_evidence/diorama-aesthetics-261205/sources/threejs-gtaopass.txt"
    sha256: "31fd6e9389c1939b4dfaf56275c4d9afd870f112097483ce13502edf1bd0b740"
  - uri: "_evidence/diorama-aesthetics-261205/sources/threejs-unrealbloompass.txt"
    sha256: "ec25aa77363de505073392404d2198e6f04b1ea99a960cc6a24fbfaf32952ec9"
  - uri: "_evidence/diorama-aesthetics-261205/sources/threejs-outputpass.txt"
    sha256: "1bd761b91494ffacda70fe680df1a4e5ea1dd7338deede005c0e92fe7fd5960f"
link_types:
  - link_type: "cites"
    target_id: "threejs-agx-tonemapping-and-srgb-color"
  - link_type: "cites"
    target_id: "threejs-hemisphere-and-soft-shadow-rig"
  - link_type: "cites"
    target_id: "threejs-ao-and-selective-emissive-bloom"
  - link_type: "cites"
    target_id: "baked-and-screenspace-ao-layering"
  - link_type: "cites"
    target_id: "realtime-gtao-vs-baked-ao-contradiction"
  - link_type: "cites"
    target_id: "shadow-acne-and-radius-banding-failure"
  - link_type: "about"
    target_id: "stylized-diorama-lighting-ao"
  - link_type: "about"
    target_id: "selective-emissive-bloom"
---

## Purpose

Define the lighting, shadow filtering, ambient occlusion (AO), tone-mapping, and selective emissive bloom pipeline needed to achieve a tactile, sunlit, miniature tabletop diorama aesthetic (smooth clay/matte PBR surfaces, colored sky-bounce shadows, strong crevice depth, and crisp glowing focal points such as lava, crystals, and magic cauldrons) in Three.js WebGL2.

## When to Use / When NOT

- **Use when:** Upgrading flat or overly dark WebGL2 3D scenes into warm, high-readability stylized miniature islands or tower-defense arenas using `Three.js ^0.187.0`.
- **Use when:** Choosing between `AgXToneMapping`, `NeutralToneMapping`, and `ACESFilmicToneMapping`, or balancing desktop `GTAOPass` against mobile baked AO.
- **Do NOT use when:** Targeting unlit 2D sprites, photorealistic ray-traced interiors, or low-resolution quantized pixel-art shaders (`RenderPixelatedPass`), which belong in a separate pixel-art rendering pipeline.

## Core Knowledge Content

1. **AgX & Neutral Tone Mapping with `OutputPass`:** Three.js `WebGLRenderer` provides `AgXToneMapping`, `NeutralToneMapping`, and `ACESFilmicToneMapping` alongside `SRGBColorSpace` output; because traditional `ACESFilmicToneMapping` restricts reachable bright yellow, green, and cyan sRGB hues on sunlit meadow and turquoise shore palettes, stylized miniature dioramas should use `AgXToneMapping` for scenes with bright HDR emissive bloom (lava, crystals, magic pools) or `NeutralToneMapping` for pure sRGB palette fidelity, always terminating `EffectComposer` with `OutputPass` so renderer tone mapping and sRGB conversion run cleanly at the end of the pipeline.
   <!-- ease:claim id=threejs-agx-tonemapping-and-srgb-color -->
2. **Warm Sun Key + Cool Sky Bounce + PMREM IBL Calibration:** Pairing a warm sunlit `DirectionalLight` with a cool-sky / warm-earth `HemisphereLight`, a prefiltered `PMREMGenerator` environment map (`RoomEnvironment` or stylized sky dome), and matte dielectric sRGB base colors kept inside `50–240` (tolerant `30–240`) prevents muddy black shadows and produces luminous clay-like diorama shading with cool atmospheric bounce.
   <!-- ease:claim id=threejs-hemisphere-and-soft-shadow-rig -->
3. **Contact Crevice AO & Selective HDR Emissive Bloom:** Ambient occlusion darkens tight contact crevices around rocks, tree clusters, cliff ledges, and castle battlements to sell miniature tabletop depth, while selective HDR bloom via `UnrealBloomPass`'s multi-radius mipmap chain extracts only high-luminance emissive fragments (`threshold >= 0.95`) so glowing lava veins, magenta crystals, and spell cauldrons pop without washing out matte terrain.
   <!-- ease:claim id=threejs-ao-and-selective-emissive-bloom -->
4. **Tiered Medium-Scale Baked AO + Optional Large-Scale Screen-Space AO:** Pre-baking medium-scale ambient occlusion into material `aoMap` or static terrain vertex colors delivers near-zero runtime overhead across every device while reserving large-scale screen-space occlusion for higher-tier GPUs.
   <!-- ease:claim id=baked-and-screenspace-ao-layering -->
5. **Architectural Tension Resolved (`GTAOPass` vs Baked Mobile AO):** Although `GTAOPass` produces higher-quality dynamic crevice occlusion than `SSAOPass`, its higher fullscreen GPU cost conflicts with strict mobile 60 FPS budgets; resolving this via tiered hybrid AO (baked vertex/map AO on static terrain + radial unit contact-shadow discs everywhere, plus denoised `GTAOPass` strictly on high-tier desktop profiles) preserves both tactile miniature depth and mobile framerate.
   <!-- ease:claim id=realtime-gtao-vs-baked-ao-contradiction -->

## Failure Modes (Mandatory)

1. **Shadow Acne, Radius Banding & Oversized Frustums:** Setting `shadow.radius` too high for the configured `mapSize` causes visible shadow banding, leaving `normalBias` uncalibrated triggers shallow-angle shadow acne on stepped cliffs, and updating static terrain shadow maps every frame or leaving the shadow camera frustum oversized wastes GPU work and blurs contact shadows; always tighten the orthographic frustum to visible diorama bounds and tune `PCFSoftShadowMap` with `normalBias`.
   <!-- ease:claim id=shadow-acne-and-radius-banding-failure -->
