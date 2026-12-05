---
id: "synergy-td-responsive-ui-architecture"
title: "Synergy TD Responsive Mobile-First UI/UX Architecture Decision Record"
object_type: "decision-record"
domain: "synergy-td"
description: "Audits Synergy TD's current HUD baseline (0/8 checks passing) and locks concrete mobile-first IA, touch target, dual tap/drag Pointer Events, svh/safe-area, and bottom-sheet architecture decisions."
when:
  - "Implementing or reviewing responsive HUD changes in Synergy TD (index.html, src/style.css, src/ui/HudController.ts, src/render/VoxelStage.ts)."
trust_tier: "draft"
version: "1.0.0"
source_attribution:
  - uri: "_evidence/game-ui-ux-261205/sources/synergy-td-hud-audit.txt"
    sha256: "5f3279a5bee7ea66e7e8a2a999451ae23ed99fa8fcaddf61e00635cd23415edc"
  - uri: "_evidence/game-ui-ux-261205/sources/webdev-viewport-units.txt"
    sha256: "7586273fb2205adbf49070fa08f1a20ba7fa2fd1f1680f230f1ad027c76022c2"
  - uri: "_evidence/game-ui-ux-261205/sources/mdn-css-env.txt"
    sha256: "a7572ec15380c31c1eeabe83b84ebf2aacb04c9d3c0746141f2c0e3d741c5d17"
  - uri: "_evidence/game-ui-ux-261205/sources/w3c-pointer-events.txt"
    sha256: "1e74a5a38c04f9297797e0ec2721071f7e058ea636a0b035fab1fce2416343bb"
  - uri: "_evidence/game-ui-ux-261205/sources/nng-bottom-sheet.txt"
    sha256: "78174c30a62d6cc9e8882940f1b644a34356e19ad83660da34adf8b05dbbb31f"
link_types:
  - link_type: "cites"
    target_id: "bottom-sheet-failure-modes-and-explicit-close"
  - link_type: "cites"
    target_id: "bottom-sheets-preserve-context-for-secondary-hud"
  - link_type: "cites"
    target_id: "dragging-must-have-single-pointer-tap-alternative"
  - link_type: "cites"
    target_id: "dynamic-viewport-and-safe-area-prevent-hud-clipping"
  - link_type: "cites"
    target_id: "dynamic-viewport-dvh-throttling-reflow-hazard"
  - link_type: "cites"
    target_id: "mobile-touch-targets-require-44-to-48px-minimum"
  - link_type: "cites"
    target_id: "pointer-events-and-touch-action-unify-drag-and-tap"
  - link_type: "cites"
    target_id: "progressive-disclosure-reduces-cognitive-load"
  - link_type: "cites"
    target_id: "synergy-td-hud-responsive-audit-baseline"
  - link_type: "cites"
    target_id: "synergy-td-mobile-panel-display-none-blocker"
  - link_type: "cites"
    target_id: "synergy-td-touch-target-and-drag-gap"
  - link_type: "cites"
    target_id: "synergy-td-viewport-and-safe-area-gap"
  - link_type: "depends-on"
    target_id: "game-ui-information-architecture"
  - link_type: "depends-on"
    target_id: "mobile-first-touch-interaction-design"
  - link_type: "depends-on"
    target_id: "responsive-game-hud-and-layout"
  - link_type: "depends-on"
    target_id: "touch-vs-pointer-hud-patterns-comparison"
  - link_type: "about"
    target_id: "progressive-disclosure-hud"
  - link_type: "about"
    target_id: "mobile-ergonomics-and-thumb-zones"
  - link_type: "about"
    target_id: "w3c-pointer-events-and-touch-action"
  - link_type: "about"
    target_id: "css-responsive-viewport-and-safe-area"
---

## Purpose

Record the verified UI/UX audit baseline of Synergy TD (`index.html`, `src/style.css`, `src/ui/HudController.ts`, `src/render/VoxelStage.ts`) and lock the binding mobile-first Information Architecture, touch interaction, and responsive HUD decisions needed to satisfy GDD §6.2 across mobile portrait (`390×844`), mobile landscape (`844×390`), tablet, and desktop (`≥ 1024px`).

## When to Use / When NOT

- **Use** as the architectural contract whenever modifying Synergy TD's HUD markup, CSS layout/breakpoints, mobile drawer/bottom-sheet interactions, or Three.js raycasted placement input.
- **Do NOT use** to override Synergy TD's core game-balance rules (see `docs/GDD.md`) or introduce multi-screen navigation flows outside the single-stage responsive HUD.

## Core Knowledge Content

### 1. Executed Baseline Audit (Current Codebase State)

Running the deterministic static audit (`node scripts/audit_ui_responsive.mjs`) confirms that Synergy TD currently passes **0 of 8** mobile-first responsive HUD checks across `index.html`, `src/style.css`, `src/ui/HudController.ts`, and `src/render/VoxelStage.ts`.
<!-- ease:claim id=synergy-td-hud-responsive-audit-baseline -->

### 2. Binding Architecture Decisions (ADRs)

#### ADR-UI-01: Safe-Area Viewport & `100svh` Game Shell
Update `index.html` to include `viewport-fit=cover`, replace static `height: 100vh` on `#app` with `height: 100svh` (with `100vh` fallback), and pad `#top-bar` and `#bottom-bar` with `env(safe-area-inset-*)` so mobile browser chrome and notched displays never clip the Bench or Shop.
<!-- ease:claim id=dynamic-viewport-and-safe-area-prevent-hud-clipping -->

We explicitly choose `100svh` over unbound `100dvh` as the primary `#app` shell height because `dvh` updates are throttled below 60fps during browser toolbar transitions, which risks WebGL canvas resize jitter and raycaster offset glitches mid-drag.
<!-- ease:claim id=dynamic-viewport-dvh-throttling-reflow-hazard -->

#### ADR-UI-02: Mobile-First Breakpoints & Single-Level Bottom Sheets (`< 1024px`)
Refactor `src/style.css` from desktop-first (`max-width: 1120px / 920px`) to a **mobile-first** baseline (`< 1024px` portrait & landscape) with `@media (min-width: 1024px)` restoring the 3-column desktop grid. On `< 1024px`, progressively disclose `#synergy-panel` and `#inspector-panel` via compact Top Bar pill triggers opening a single, non-stacked **Bottom Sheet** so the 3D stage fills screen width while keeping Hero stats, Trait thresholds, and the Sell button 1-tap reachable.
<!-- ease:claim id=progressive-disclosure-reduces-cognitive-load -->
<!-- ease:claim id=bottom-sheets-preserve-context-for-secondary-hud -->

#### ADR-UI-03: Coarse-Pointer Touch Targets (`≥ 44×44px`) & Scoped `touch-action`
Enforce `min-height: 44px; min-width: 44px` on `.btn`, `.bench-slot`, and `.shop-card` (expanding to `48px` height on `@media (any-pointer: coarse)` with `≥ 8px` gap), apply `touch-action: manipulation` on HUD controls, and scope `touch-action: none` exclusively to `#three-root canvas` and draggable `.bench-slot` elements.
<!-- ease:claim id=mobile-touch-targets-require-44-to-48px-minimum -->

#### ADR-UI-04: Dual Input Placement (Tap-to-Place + Pointer-Captured Drag-and-Drop)
Unify `HudController.ts` and `VoxelStage.ts` on W3C Pointer Events (`pointerdown`, `pointermove`, `pointerup`, `pointercancel`, `setPointerCapture`) to support smooth drag-and-drop placement with a 3D hologram + upward finger offset (`~48–64px`) while preserving tap-to-select + tap-to-place as the mandatory single-pointer alternative.
<!-- ease:claim id=pointer-events-and-touch-action-unify-drag-and-tap -->
<!-- ease:claim id=dragging-must-have-single-pointer-tap-alternative -->

## Failure Modes (Mandatory)

1. **Critical Blocker — Hidden Mobile Panels Delete Core Actions:** Synergy TD's current `@media (max-width: 920px)` rule sets `#synergy-panel, #inspector-panel { display: none; }`, making Hero inspection, trait threshold tracking, and `#btn-sell-selected` completely unreachable on mobile screens.
<!-- ease:claim id=synergy-td-mobile-panel-display-none-blocker -->
2. **Mobile Toolbar & Notch Clipping (`100vh` + Missing Safe Areas):** Without `viewport-fit=cover`, `svh`, and `env(safe-area-inset-*)`, iOS Safari and Android Chrome toolbars and home indicators overlap `#bottom-bar` Shop cards and `#top-bar` wave controls.
<!-- ease:claim id=synergy-td-viewport-and-safe-area-gap -->
3. **Unprotected Touch Drag & Undersized Buttons:** Missing `44px` button targets, zero `touch-action` declarations, and click-only `HudController.ts` / `pointerdown`-only `VoxelStage.ts` leave touch players prone to mis-taps and unable to drag-and-drop units onto 3D tiles.
<!-- ease:claim id=synergy-td-touch-target-and-drag-gap -->
4. **Undismissable Mobile Sheets:** Any mobile bottom sheet added for Synergy/Inspector MUST include a visible `≥ 44×44px` Close (`✕`) button and never stack two sheets simultaneously.
<!-- ease:claim id=bottom-sheet-failure-modes-and-explicit-close -->
