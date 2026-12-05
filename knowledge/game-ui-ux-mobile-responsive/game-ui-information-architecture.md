---
id: "game-ui-information-architecture"
title: "Game UI Information Architecture: Diegetic Taxonomy & Cognitive Load"
object_type: "concept"
domain: "game-ui-ux"
description: "Defines game HUD Information Architecture using Fagerholt & Lorentzon's four-quadrant diegetic taxonomy, functionality preservation, cognitive load limits, and progressive disclosure."
when:
  - "Designing or refactoring a game's HUD hierarchy, deciding which stats belong in world-space vs screen-space, or decluttering strategy/TD interfaces."
trust_tier: "draft"
version: "1.0.0"
source_attribution:
  - uri: "_evidence/game-ui-ux-261205/sources/gamedev-ui-discoveries.txt"
    sha256: "51de3e88fac5a63ff966b6ee3596c06e7ad76440e38569d3e337823fe3ff2a5d"
  - uri: "_evidence/game-ui-ux-261205/sources/wikipedia-hud-video-games.txt"
    sha256: "26f340b09893878718b0ed7033bbfaccf1984af2424410edad72e4f00ffd81f5"
  - uri: "_evidence/game-ui-ux-261205/sources/nng-progressive-disclosure.txt"
    sha256: "f447f4c360b98a9efe974b2f1ae8662ce9fc045b50a81c36f552efe59ab8a310"
  - uri: "_evidence/game-ui-ux-261205/sources/nng-cognitive-load.txt"
    sha256: "a07a94c7cc24b270767b5805243c914d6e8f294cbae67b54a1167558201591d5"
link_types:
  - link_type: "cites"
    target_id: "diegetic-ui-taxonomy-four-quadrants"
  - link_type: "cites"
    target_id: "functionality-preservation-overrides-diegetic-novelty"
  - link_type: "cites"
    target_id: "minimize-extraneous-cognitive-load"
  - link_type: "cites"
    target_id: "progressive-disclosure-reduces-cognitive-load"
  - link_type: "about"
    target_id: "diegetic-ui-taxonomy"
  - link_type: "about"
    target_id: "progressive-disclosure-hud"
---

## Purpose

Establish a principled Information Architecture (IA) model for strategy and Tower Defense game HUDs—defining where information should live (3D world space vs. screen-space HUD), how to prevent cognitive overload, and how to progressively disclose deep tactical data on constrained mobile viewports.

## When to Use / When NOT

- **Use** when structuring a game's HUD information hierarchy, allocating status cues between 3D world-space and 2D overlays, or deciding which panels stay permanently visible versus collapsing into on-demand drawers.
- **Do NOT use** as a purely aesthetic mandate to remove every 2D HUD widget in favor of diegetic props when tactical readability or rapid decision-making suffers.

## Core Knowledge Content

### 1. The Four-Quadrant Game UI Taxonomy (Fagerholt & Lorentzon)

Game user interfaces are classified along two orthogonal axes—whether an element exists in the **game's narrative fiction** and whether it is rendered inside **3D world geometry**—yielding four categories: **Diegetic** (in fiction + in 3D space), **Non-diegetic** (2D screen overlay outside fiction), **Spatial** (in 3D space, outside fiction, such as range rings or tile highlights), and **Meta** (in fiction, rendered on screen such as damage vignettes).
<!-- ease:claim id=diegetic-ui-taxonomy-four-quadrants -->

In Tower Defense and Auto-Battler games, high-speed state reading (gold, wave count, base HP, shop offers) belongs in crisp **non-diegetic** HUD chrome, while positional cues (attack range circles, star-tier visual evolution, enemy health bars, placement slot highlights) belong in **spatial / diegetic** world space so players do not bounce their gaze back and forth between the battlefield and sidebars.
<!-- ease:claim id=diegetic-ui-taxonomy-four-quadrants -->

### 2. Functionality Preservation Over Aesthetic Novelty

Regardless of visual style, a game UI operates as a functional bridge ("virtual prosthesis") translating player intent into game actions; preserving usability and tactical clarity must always override purely cosmetic diegetic realism.
<!-- ease:claim id=functionality-preservation-overrides-diegetic-novelty -->

### 3. Working Memory, Extraneous Cognitive Load, and Progressive Disclosure

Every persistent HUD widget consumes finite working-memory capacity. Interface designers must eliminate **extraneous cognitive load**—visual noise, redundant chrome, or ungrouped metrics that spend mental effort without clarifying the active decision.
<!-- ease:claim id=minimize-extraneous-cognitive-load -->

To support both beginners and tactical depth without cluttering small viewports, HUD information architecture should apply **progressive disclosure**: keep only primary, wave-critical actions and telemetry on the primary screen while deferring detailed synergy breakdowns, unit inspection stats, and map lore to secondary on-demand surfaces (such as dynamic HUD overlays, inspector drawers, or bottom sheets).
<!-- ease:claim id=progressive-disclosure-reduces-cognitive-load -->

| IA Priority Tier | Always-Visible vs. Deferred | Game HUD Examples | Taxonomy Layer |
| --- | --- | --- | --- |
| **Tier 1 (Critical Loop)** | Always visible on primary screen | Base HP, Gold + interest hint, Wave/Phase, Start Wave, Bench & Shop | Non-diegetic HUD |
| **Tier 2 (Spatial Tactical)** | Contextual in 3D battlefield | Build-slot highlights, Attack range ring, Star-tier voxel form, Damage/status VFX | Spatial / Diegetic |
| **Tier 3 (Deep Inspection)** | Progressively disclosed on demand | Full Synergy thresholds table, Hero DPS/Armor stats, Sell action, Map tactical hints | Non-diegetic Drawer / Sheet |
<!-- ease:claim id=progressive-disclosure-reduces-cognitive-load -->
<!-- ease:claim id=diegetic-ui-taxonomy-four-quadrants -->

## Failure Modes (Mandatory)

1. **Diegetic Vanity Breaking Usability:** Hiding essential tactical numbers (gold, synergy counts, exact range) behind slow or illegible in-world props violates functionality preservation and slows critical Prep Phase decisions.
2. **Flat Unprioritized HUD (No Progressive Disclosure):** Displaying every synergy description, legend, map hint, and unit stat simultaneously on narrow screens overwhelms working memory with extraneous cognitive load and crowds out the 3D battlefield.
3. **Orphaned Secondary Features:** Deferring Tier-3 controls (like Hero Sell or Synergy thresholds) into desktop sidebars and then hiding those sidebars on mobile breaks task completion entirely unless a discoverable disclosure trigger exists.
