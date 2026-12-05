---
id: "touch-vs-pointer-hud-patterns-comparison"
title: "Touch-First vs Desktop Pointer HUD Patterns Comparison"
object_type: "comparison"
domain: "game-ui-ux"
description: "Compares mobile touch-first HUD patterns against desktop pointer patterns across placement input (drag vs tap-to-place), secondary inspection surfaces (bottom sheets vs persistent sidebars), and diegetic vs non-diegetic readability."
when:
  - "Evaluating UX trade-offs when unifying a desktop and mobile web strategy/TD interface under one codebase."
trust_tier: "draft"
version: "1.0.0"
source_attribution:
  - uri: "_evidence/game-ui-ux-261205/sources/gamedev-ui-discoveries.txt"
    sha256: "51de3e88fac5a63ff966b6ee3596c06e7ad76440e38569d3e337823fe3ff2a5d"
  - uri: "_evidence/game-ui-ux-261205/sources/w3c-wcag22-guidelines.txt"
    sha256: "bcb178541a92883128c4041bbce34f711f82e79bb110f8fbc3cb3add458a6193"
  - uri: "_evidence/game-ui-ux-261205/sources/gag-full-list.txt"
    sha256: "d7eb1dbd8faeeb09ed9d27c4109dc91324a4cb35fe0e9e460bfb285000e53be3"
  - uri: "_evidence/game-ui-ux-261205/sources/nng-bottom-sheet.txt"
    sha256: "78174c30a62d6cc9e8882940f1b644a34356e19ad83660da34adf8b05dbbb31f"
  - uri: "_evidence/game-ui-ux-261205/sources/uxmatters-fingers-touch.txt"
    sha256: "c647dcf468a147faf14b2f02e8d16f8c4ea69c5abf3270facf828e760e97214d"
link_types:
  - link_type: "cites"
    target_id: "bottom-sheet-failure-modes-and-explicit-close"
  - link_type: "cites"
    target_id: "bottom-sheets-preserve-context-for-secondary-hud"
  - link_type: "cites"
    target_id: "center-vs-corner-tap-accuracy-gradient"
  - link_type: "cites"
    target_id: "diegetic-ui-taxonomy-four-quadrants"
  - link_type: "cites"
    target_id: "dragging-must-have-single-pointer-tap-alternative"
  - link_type: "cites"
    target_id: "functionality-preservation-overrides-diegetic-novelty"
  - link_type: "cites"
    target_id: "physical-vs-pixel-touch-target-contradiction"
  - link_type: "compares"
    target_id: "game-ui-information-architecture"
  - link_type: "compares"
    target_id: "mobile-first-touch-interaction-design"
  - link_type: "compares"
    target_id: "responsive-game-hud-and-layout"
  - link_type: "about"
    target_id: "diegetic-ui-taxonomy"
  - link_type: "about"
    target_id: "mobile-ergonomics-and-thumb-zones"
  - link_type: "about"
    target_id: "progressive-disclosure-hud"
---

## Purpose

Compare mobile-first touch HUD patterns against traditional desktop mouse/keyboard HUD patterns across three high-leverage architectural decisions in web strategy and Tower Defense games: unit placement input, secondary panel layout, and world-space vs. screen-space feedback.

## When to Use / When NOT

- **Use** when choosing between unified vs. adaptive UI patterns for a single web codebase that must play smoothly on both mobile touchscreens (`< 1024px`) and desktop monitors (`≥ 1024px`).
- **Do NOT use** to justify copying mobile-collapsed menus directly onto wide desktop screens (where ample horizontal space supports zero-click sidebars) or forcing desktop hover-only tooltips onto touch devices.

## Core Knowledge Content

### 1. Placement Input: Drag-and-Drop vs. Tap-to-Place

Dragging a unit directly from the Bench onto a 3D build pad feels tactile on touchscreens and mirrors desktop auto-battlers, yet drag-only interaction suffers finger occlusion, accidental scroll hijacking, and motor accessibility barriers. Both WCAG 2.2 SC 2.5.7 and Game Accessibility Guidelines mandate a **single-pointer non-dragging alternative** (tap Bench hero → tap glowing build pad), making a **hybrid dual-mode model** (tap-to-place as the guaranteed baseline + pointer-captured drag-and-drop with upward finger offset as an enhancement) strictly superior to either pattern alone.
<!-- ease:claim id=dragging-must-have-single-pointer-tap-alternative -->

### 2. Secondary Information: Collapsible Bottom Sheets vs. Persistent Sidebars

On desktop (`≥ 1024px`), persistent left/right sidebars eliminate extra clicks for Synergy counts and Hero stats. On mobile (`< 1024px`), persistent sidebars crush the 3D WebGL stage; **collapsible bottom sheets** preserve map context while progressively disclosing secondary details on demand.
<!-- ease:claim id=bottom-sheets-preserve-context-for-secondary-hud -->

| Dimension | Desktop Pointer HUD (`≥ 1024px`) | Mobile-First Touch HUD (`< 1024px`) | Unified Design Rule |
| --- | --- | --- | --- |
| **Placement Input** | Click-to-place + mouse drag + keyboard shortcuts (`Space`, `D`, `F`, `Esc`) | Tap-to-place + Pointer Events drag with upward finger-offset hologram | Single Pointer Events pipeline; tap-to-place always supported |
| **Synergy & Inspector** | Persistent left/right sidebars (`180–250px`) | Compact toggle pills opening a single non-stacked **Bottom Sheet** with explicit `✕` Close button | Never use `display: none` without a mobile disclosure trigger |
| **Target Geometry** | Compact pointer hitboxes acceptable (`≥ 32px`), hover previews active | `≥ 44–48px` targets, `≥ 8px` gap, larger hitboxes at corners (`~12mm` equivalent) | Adapt padding via `@media (any-pointer: coarse)` + mobile-first base |
| **Tactical Feedback** | World-space range rings + sidebar numbers | Same world-space spatial cues (range rings, glowing pads, 1★/2★/3★ voxel forms) + concise top pills | Keep tactical spatial cues in 3D world; reserve HUD for high-clarity numbers |
<!-- ease:claim id=dragging-must-have-single-pointer-tap-alternative -->
<!-- ease:claim id=bottom-sheets-preserve-context-for-secondary-hud -->
<!-- ease:claim id=diegetic-ui-taxonomy-four-quadrants -->

### 3. Target Sizing Trade-Off: Uniform CSS Floors vs. Regional Spatial Ergonomics

Uniform CSS pixel thresholds (`44–48px`) provide clean automated enforcement across browsers, whereas physical ergonomics studies show fixed pixel rules ignore device density and the sharp drop in tap precision from screen center (`~7mm`) to corners (`~12mm`).
<!-- ease:claim id=physical-vs-pixel-touch-target-contradiction -->

In cross-device game HUDs, combine both: enforce a minimum `44–48 CSS px` floor on all coarse-pointer controls while placing high-frequency combat/shop interactions in the lower-center reach zone and enlarging corner action buttons.
<!-- ease:claim id=center-vs-corner-tap-accuracy-gradient -->

### 4. Diegetic World Cues vs. Non-Diegetic Overlay Readability

Fagerholt & Lorentzon's four-quadrant model separates world-embedded diegetic/spatial cues from flat non-diegetic overlays.
<!-- ease:claim id=diegetic-ui-taxonomy-four-quadrants -->

Because functionality preservation overrides aesthetic diegesis, strategy/TD games should use **spatial UI** in 3D world space (build-pad highlights, attack range rings, star-tier silhouette upgrades) while retaining high-contrast **non-diegetic** overlays for exact economic and wave numbers—especially on small mobile screens where tiny 3D world text becomes unreadable.
<!-- ease:claim id=functionality-preservation-overrides-diegetic-novelty -->

## Failure Modes (Mandatory)

1. **Mobile-Collapsed Patterns Forced onto Desktop:** Porting mobile-only drawers onto wide desktop monitors adds unnecessary clicks and hides strategic synergy telemetry that fits effortlessly beside the 3D stage.
2. **Swipe-Only Bottom Sheets Without Explicit Close Controls:** Omitting a visible `✕` Close button or stacking multiple sheets breaks dismissibility on both touch and keyboard/screen-reader devices.
<!-- ease:claim id=bottom-sheet-failure-modes-and-explicit-close -->
3. **Hover-Dependent Discovery:** Encoding hero synergy tooltips or merge hints exclusively behind CSS `:hover` fails silently on touchscreens where hover does not exist prior to tapping.
