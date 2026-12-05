---
id: "responsive-game-hud-and-layout"
title: "Responsive Web Game HUD & Layout Architecture"
object_type: "guide"
domain: "game-ui-ux"
description: "Engineering guide for responsive WebGL + HTML overlay game HUDs across mobile portrait, mobile landscape, and desktop using viewport meta, svh/dvh units, env(safe-area-inset-*), and mobile bottom sheets."
when:
  - "Architecting cross-device WebGL + HTML HUD layouts, fixing mobile 100vh toolbar clipping or notch overlap, or converting desktop sidebars into mobile drawers/bottom sheets."
trust_tier: "draft"
version: "1.0.0"
source_attribution:
  - uri: "_evidence/game-ui-ux-261205/sources/webdev-viewport-units.txt"
    sha256: "7586273fb2205adbf49070fa08f1a20ba7fa2fd1f1680f230f1ad027c76022c2"
  - uri: "_evidence/game-ui-ux-261205/sources/webdev-responsive-basics.txt"
    sha256: "b7eb4addd7b6f2f45847fbd7e3165e8b1ccb54d8be26caccdff192eb2b532780"
  - uri: "_evidence/game-ui-ux-261205/sources/mdn-css-env.txt"
    sha256: "a7572ec15380c31c1eeabe83b84ebf2aacb04c9d3c0746141f2c0e3d741c5d17"
  - uri: "_evidence/game-ui-ux-261205/sources/nng-bottom-sheet.txt"
    sha256: "78174c30a62d6cc9e8882940f1b644a34356e19ad83660da34adf8b05dbbb31f"
link_types:
  - link_type: "cites"
    target_id: "bottom-sheet-failure-modes-and-explicit-close"
  - link_type: "cites"
    target_id: "bottom-sheets-preserve-context-for-secondary-hud"
  - link_type: "cites"
    target_id: "dynamic-viewport-and-safe-area-prevent-hud-clipping"
  - link_type: "cites"
    target_id: "dynamic-viewport-dvh-throttling-reflow-hazard"
  - link_type: "cites"
    target_id: "viewport-meta-and-reflow-enable-cross-device-layout"
  - link_type: "depends-on"
    target_id: "game-ui-information-architecture"
  - link_type: "depends-on"
    target_id: "mobile-first-touch-interaction-design"
  - link_type: "about"
    target_id: "css-responsive-viewport-and-safe-area"
  - link_type: "about"
    target_id: "progressive-disclosure-hud"
---

## Purpose

Define the responsive layout, viewport sizing, safe-area protection, and collapsible drawer/bottom-sheet architecture required to run a hybrid WebGL2 Canvas + HTML/CSS overlay game cleanly across mobile portrait, mobile landscape, tablet, and desktop viewports.

## When to Use / When NOT

- **Use** when building or refactoring full-viewport web game layouts (`#app`), adapting desktop multi-column HUDs to mobile viewports (`< 1024px`), preventing iOS/Android notch or toolbar clipping, or introducing mobile bottom sheets for secondary panels.
- **Do NOT use** static `100vh` sizing for full-screen mobile game HUDs or hide essential secondary panels via `display: none` without providing a mobile disclosure trigger.

## Core Knowledge Content

### 1. Mobile-First Viewport Meta & Responsive Reflow

Every responsive web game must declare `<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">` so mobile browsers match CSS pixels to device width instead of rendering a zoomed-out desktop layout, while allowing content to reflow cleanly across breakpoints and unlocking hardware safe-area insets.
<!-- ease:claim id=viewport-meta-and-reflow-enable-cross-device-layout -->

### 2. Fixing `100vh` Clipping & Notch Overlap with `svh`/`dvh` and `env(safe-area-inset-*)`

Classic `height: 100vh` tracks the **large viewport** (toolbars retracted) and therefore bleeds beneath mobile browser address/navigation bars when toolbars are visible—clipping bottom HUD docks (Bench and Shop). Using modern viewport units (`svh` / `dvh`) together with `env(safe-area-inset-top/right/bottom/left)` padding ensures the entire game stage and bottom controls remain unobstructed inside the visible safe rectangle across notched phones and system home indicators.
<!-- ease:claim id=dynamic-viewport-and-safe-area-prevent-hud-clipping -->

| Viewport Unit / Token | Behavior on Mobile Browsers | Recommended Role in WebGL Game HUD |
| --- | --- | --- |
| `100vh` | Static large viewport; clips under expanded browser toolbars | **Avoid** as sole height on `#app` (fallback only) |
| `100svh` | Stable small viewport (toolbars expanded); zero mid-gesture reflow | **Preferred** default for fixed-stage game shell `#app` |
| `100dvh` | Dynamically resizes as browser toolbars expand/retract (throttled < 60fps) | Use only when toolbar collapse is actively desired and canvas resize is debounced |
| `env(safe-area-inset-*)` | Dynamic inset distance from notches, Dynamic Island, and home indicator | Apply to `#app` / `#top-bar` / `#bottom-bar` padding with `viewport-fit=cover` |
<!-- ease:claim id=dynamic-viewport-and-safe-area-prevent-hud-clipping -->
<!-- ease:claim id=dynamic-viewport-dvh-throttling-reflow-hazard -->

### 3. Mobile Progressive Disclosure via Bottom Sheets & Drawers

On small screens where persistent left/right desktop sidebars (Synergy panel and Hero Inspector) cannot sit beside the 3D canvas, **bottom sheets** provide mobile-native progressive disclosure anchored to the lower reach zone: they reveal contextual details or controls while preserving spatial awareness of the game board—and **nonmodal** sheets let players keep interacting with the 3D map in parallel.
<!-- ease:claim id=bottom-sheets-preserve-context-for-secondary-hud -->

## Failure Modes (Mandatory)

1. **`100dvh` Throttled Reflow Jitter During Play:** Because browsers throttle `dvh` updates below 60fps (or debounce them until gesture end), binding a full-screen WebGL2 canvas solely to `100dvh` can trigger jerky canvas resizes and raycaster coordinate shifts; prefer `height: 100svh` (or `min-height: 100svh; height: 100dvh` with rAF-coalesced ResizeObserver) and keep `overflow: hidden` on the stage root.
<!-- ease:claim id=dynamic-viewport-dvh-throttling-reflow-hazard -->
2. **Undiscoverable or Ambiguous Bottom Sheet Dismissal:** Relying solely on a swipe-down grab handle fails because users miss the handle or collide with OS pull-down/home-bar gestures, and stacking multiple bottom sheets causes Back-button disorientation; always include a visible Close (`✕`) button (`≥ 44×44px`), support Escape/Back dismissal, and never stack sheets more than one level deep.
<!-- ease:claim id=bottom-sheet-failure-modes-and-explicit-close -->
3. **`display: none` Feature Deletion on Mobile Breakpoints:** Simply hiding desktop sidebars via CSS media queries without wiring mobile toggle pills or bottom sheets silently deletes core gameplay mechanics (such as selling placed units or checking trait breakpoints) for mobile players.
