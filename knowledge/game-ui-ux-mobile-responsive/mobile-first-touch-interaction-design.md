---
id: "mobile-first-touch-interaction-design"
title: "Mobile-First Touch Interaction Design & Ergonomics"
object_type: "guide"
domain: "game-ui-ux"
description: "Actionable ergonomics and input engineering guide covering touch target sizes (WCAG 2.2 / Google 48px vs physical mm zones), Fitts's Law, mobile grip distributions, drag alternatives, Pointer Events, and CSS touch-action."
when:
  - "Sizing mobile game controls, placing high-frequency buttons, implementing 3D canvas drag-and-drop alongside tap-to-place, or fixing touch gesture hijacking."
trust_tier: "draft"
version: "1.0.0"
source_attribution:
  - uri: "_evidence/game-ui-ux-261205/sources/w3c-wcag22-guidelines.txt"
    sha256: "bcb178541a92883128c4041bbce34f711f82e79bb110f8fbc3cb3add458a6193"
  - uri: "_evidence/game-ui-ux-261205/sources/webdev-accessible-tap-targets.txt"
    sha256: "88e804b364abd1d5a9bb7ecdd493f6dfa06b2be8d5c5c3adcae7979de7f3a048"
  - uri: "_evidence/game-ui-ux-261205/sources/w3c-pointer-events.txt"
    sha256: "1e74a5a38c04f9297797e0ec2721071f7e058ea636a0b035fab1fce2416343bb"
  - uri: "_evidence/game-ui-ux-261205/sources/mdn-pointer-events.txt"
    sha256: "8995522dac9ef7fdd1d756619aa3b5cefabe3ec74d95781adfdc681d7137d739"
  - uri: "_evidence/game-ui-ux-261205/sources/mdn-touch-action.txt"
    sha256: "7bad127769fe2f17de0a56e9f66e44dd8efaff15205babef5f44cd61b0e05db3"
  - uri: "_evidence/game-ui-ux-261205/sources/nng-fitts-law.txt"
    sha256: "15f81b44e805575e657f8f0dbb4404c165198514fffc2d4b0833ba019264a03d"
  - uri: "_evidence/game-ui-ux-261205/sources/uxmatters-mobile-hold.txt"
    sha256: "8b5f3b96aab797279aeb6dff357f36116b2103ed50e8c765def07b8c8349ac6b"
  - uri: "_evidence/game-ui-ux-261205/sources/uxmatters-fingers-touch.txt"
    sha256: "c647dcf468a147faf14b2f02e8d16f8c4ea69c5abf3270facf828e760e97214d"
  - uri: "_evidence/game-ui-ux-261205/sources/gag-full-list.txt"
    sha256: "d7eb1dbd8faeeb09ed9d27c4109dc91324a4cb35fe0e9e460bfb285000e53be3"
link_types:
  - link_type: "cites"
    target_id: "center-vs-corner-tap-accuracy-gradient"
  - link_type: "cites"
    target_id: "corner-hiding-dangerous-actions-grip-fallacy"
  - link_type: "cites"
    target_id: "css-touch-action-prevents-gesture-hijacking"
  - link_type: "cites"
    target_id: "dragging-must-have-single-pointer-tap-alternative"
  - link_type: "cites"
    target_id: "fitts-law-governs-hud-target-size-and-distance"
  - link_type: "cites"
    target_id: "google-48px-touch-target-benchmark"
  - link_type: "cites"
    target_id: "mobile-grip-distribution-and-dynamic-shifting"
  - link_type: "cites"
    target_id: "mobile-touch-targets-require-44-to-48px-minimum"
  - link_type: "cites"
    target_id: "physical-vs-pixel-touch-target-contradiction"
  - link_type: "cites"
    target_id: "pointer-events-and-touch-action-unify-drag-and-tap"
  - link_type: "cites"
    target_id: "touch-action-none-accessibility-zoom-hazard"
  - link_type: "about"
    target_id: "mobile-ergonomics-and-thumb-zones"
  - link_type: "about"
    target_id: "w3c-pointer-events-and-touch-action"
---

## Purpose

Provide an evidence-backed engineering and ergonomics guide for mobile-first touch interaction in browser-based 3D strategy games: sizing touch targets, positioning controls around real hand grips, reconciling pixel vs. physical target rules, supporting drag-and-drop alongside accessible tap-to-place, and configuring W3C Pointer Events with CSS `touch-action`.

## When to Use / When NOT

- **Use** when sizing HUD buttons, shop cards, and bench slots for mobile web; implementing unified mouse/touch drag-and-drop onto a Three.js raycasted 3D stage; or preventing mobile browser scroll/zoom from hijacking gameplay input.
- **Do NOT use** to justify disabling browser pinch-zoom across general reading/settings pages or removing click/tap alternatives in favor of mandatory drag gestures.

## Core Knowledge Content

### 1. Touch Target Sizing: Standards vs. Physical Human Factors

For accessible pointer interaction across mobile web and desktop, WCAG 2.2 sets 24×24 CSS px as the minimum AA baseline and **44×44 CSS px** as the Enhanced Level AAA target size; visually compact icons (such as 24px glyphs) should expand their interactive hitbox via padding and adapt using `@media (any-pointer: coarse)`.
<!-- ease:claim id=mobile-touch-targets-require-44-to-48px-minimum -->

Google's mobile web guidance further recommends a **48×48 device-independent pixel (~9mm)** touch target benchmark with at least **8px** of horizontal and vertical spacing between adjacent interactive elements to prevent fat-finger mis-taps.
<!-- ease:claim id=google-48px-touch-target-benchmark -->

However, empirical touch research challenges uniform pixel standards because device-independent pixels vary across display densities and ignore how finger contact precision changes across screen regions.
<!-- ease:claim id=physical-vs-pixel-touch-target-contradiction -->

Specifically, human tap accuracy is highest at the center of the screen (supporting targets down to ~7mm) and degrades sharply toward screen corners (requiring ~12mm targets).
<!-- ease:claim id=center-vs-corner-tap-accuracy-gradient -->

**Resolution applied in practice:** Enforce `≥ 44×44 CSS px` (`48×48px` preferred for primary mobile buttons, with `≥ 8px` gap) as the deterministic CSS/WCAG floor since web browsers do not expose reliable physical millimeter sizing, while compensating for corner inaccuracy by giving edge/corner controls (Start Wave, Roll, Drawer toggles) generous width/padding and keeping frequent taps in the central/lower reach zone.
<!-- ease:claim id=mobile-touch-targets-require-44-to-48px-minimum -->
<!-- ease:claim id=physical-vs-pixel-touch-target-contradiction -->
<!-- ease:claim id=center-vs-corner-tap-accuracy-gradient -->

### 2. Fitts's Law & Real-World Mobile Hand Grips

By Fitts's Law, the time required to acquire a HUD control grows with movement distance and decreases as the control's smallest dimension (width or height) increases—favoring large, proximate controls for high-frequency actions such as Shop Roll, Bench selection, and Start Wave.
<!-- ease:claim id=fitts-law-governs-hud-target-size-and-distance -->

Field studies of real mobile usage show **49%** of users hold phones one-handed, **36%** cradle the phone with two hands while tapping with one thumb/finger, and **15%** use both thumbs—and users routinely shift grips mid-session to reach different screen regions.
<!-- ease:claim id=mobile-grip-distribution-and-dynamic-shifting -->

### 3. Dual Input Accessibility: Drag-and-Drop + Tap-to-Place

Every drag-and-drop workflow (such as dragging a Hero from the Bench onto a 3D build tile) must provide an equivalent single-pointer non-dragging alternative (tap Bench hero → tap glowing 3D build slot), complying with both WCAG 2.2 SC 2.5.7 (Dragging Movements) and Game Accessibility Guidelines.
<!-- ease:claim id=dragging-must-have-single-pointer-tap-alternative -->

### 4. Unified Pointer Events & CSS `touch-action`

Implement interactive canvas and drag surfaces on **W3C Pointer Events** (`pointerdown`, `pointermove`, `pointerup`, `pointercancel`, `setPointerCapture`) so mouse, touch, and stylus share one unified event pipeline instead of diverging `mouse*` and `touch*` handlers.
<!-- ease:claim id=pointer-events-and-touch-action-unify-drag-and-tap -->

Pair Pointer Events with scoped CSS `touch-action`: apply `touch-action: manipulation` on HUD buttons/cards to eliminate double-tap-to-zoom click delay, and `touch-action: none` strictly on the interactive 3D canvas and draggable bench slots so mobile browsers do not hijack drag gestures into page scrolling (`pointercancel`).
<!-- ease:claim id=css-touch-action-prevents-gesture-hijacking -->

## Failure Modes (Mandatory)

1. **Corner-Hiding Fallacy for Destructive Actions:** Placing destructive buttons (Sell Hero, Reset Save, Restart) in top screen corners assuming one-handed unreachability will protect against mistakes fails because users frequently cradle their phone to tap top controls; rely on explicit confirmation or clear separation instead.
<!-- ease:claim id=corner-hiding-dangerous-actions-grip-fallacy -->
2. **Global `touch-action: none` Accessibility Regression:** Declaring `touch-action: none` on `html`/`body` or text-heavy modal overlays prevents low-vision users from zooming page content; restrict `touch-action: none` strictly to custom 3D canvas / drag surfaces.
<!-- ease:claim id=touch-action-none-accessibility-zoom-hazard -->
3. **Drag-Only Placement Without Single-Pointer Fallback:** Requiring press-and-drag without tap-to-select + tap-to-place fails WCAG 2.2 SC 2.5.7 and breaks usability under finger occlusion or motor impairment.
4. **Silent `pointercancel` Drops During Drag:** Omitting `touch-action: none` and `setPointerCapture(e.pointerId)` on draggable bench-to-canvas interactions causes mobile browsers to abort the drag mid-gesture whenever vertical finger drift triggers scrolling.
