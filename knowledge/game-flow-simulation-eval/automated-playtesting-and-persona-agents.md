---
id: "automated-playtesting-and-persona-agents"
title: "Automated Playtesting & Procedural Persona Agents"
object_type: "concept"
domain: "game-evaluation"
description: "Defines how procedural personas, configurable RL/MCTS agents, and active learning automate gameplay simulation across diverse player archetypes."
when:
  - "designing AI playtesting bots or selecting simulation architectures to test game levels and mechanics"
trust_tier: "draft"
version: "1.0.0"
source_attribution:
  - uri: "_evidence/game-sim-flow-261205/sources/holmgard-procedural-personas.txt"
    sha256: "7ec6442e3f78afa5861e0b2a0b8a274e0704baed49377d096cfc67e5f416a076"
  - uri: "_evidence/game-sim-flow-261205/sources/human-like-playtesting-agents.txt"
    sha256: "6b57da1e071ad8a6b32708c16e7adda19e9e0fae9a134238e604849badc5a8b1"
  - uri: "_evidence/game-sim-flow-261205/sources/ai-predicting-engagement-difficulty.txt"
    sha256: "d8d3d1815cf82a55453b38dd46935c5a8523320fffc5953b58d7143e8a28e319"
  - uri: "_evidence/game-sim-flow-261205/sources/active-learning-playtesting.txt"
    sha256: "a4438ad459527e29b295879900d4de5bf2406fa364072e2cc2bd3425d97e6140"
  - uri: "_evidence/game-sim-flow-261205/sources/level-design-book-playtest.txt"
    sha256: "9f79bc33cb2e2b69369fcf00cca817233b698a49196bbe51036622fccf74ae03"
link_types:
  - link_type: "cites"
    target_id: "procedural-personas-simulate-player-archetypes"
  - link_type: "cites"
    target_id: "encounters-must-support-project-defined-personas"
  - link_type: "cites"
    target_id: "carmi-summary-metrics-emulate-playstyles"
  - link_type: "cites"
    target_id: "drl-plus-mcts-improves-hard-level-prediction"
  - link_type: "cites"
    target_id: "active-learning-reduces-parameter-tuning-playtests"
  - link_type: "about"
    target_id: "procedural-persona-agents"
  - link_type: "about"
    target_id: "monte-carlo-balance-simulation"
---

## Purpose

Defines the core agent architectures for automated playtesting—procedural personas, configurable human-like RL agents, hybrid DRL+MCTS predictors, and active-learning parameter tuners—so game teams can stress-test engagement and balance before expensive human playtests.

## When to Use / When NOT

- **ALLOWED**: Selecting or designing simulation bots to test level balance, map progression, strategy diversity, or economy curves across many candidate builds.
- **ALLOWED**: Rapidly visualizing how distinct player archetypes (novice, greedy, mono-build, counter-builder) interact with new mechanics or maps.
- **NOT ALLOWED**: Treating a single optimal bot's win rate as proof that human players experience Flow or enjoyment.
- **NOT ALLOWED**: Deploying bots trained purely for superhuman score maximization without play-style constraints to predict casual-player difficulty.

## Core Knowledge Content

### 1. Procedural Personas over Optimal Bots

Traditional Monte Carlo Tree Search (MCTS) assumes a rational win-maximizing agent via UCB1, which fails to capture diverse human habits; procedural personas replace UCB1 with evolved decision heuristics grounded in psychological decision theory to enact distinct archetypal play-styles across levels.
<!-- ease:claim id=procedural-personas-simulate-player-archetypes -->

Because modern game mechanics create wide behavioral variety, automated playtesting must explicitly align agents with project-defined player personas and verify which strategies each encounter supports.
<!-- ease:claim id=encounters-must-support-project-defined-personas -->

### 2. Human-Like Play-Style Emulation (CARMI)

Configurable agents conditioned on relative summary metrics (such as CARMI) can emulate diverse human play-styles even on unseen levels without requiring expensive full-trajectory recordings, making human-like automated testing feasible within production schedules.
<!-- ease:claim id=carmi-summary-metrics-emulate-playstyles -->

### 3. Hybrid DRL + MCTS for Hard-Level Difficulty Prediction

Combining Deep Reinforcement Learning with Monte Carlo Tree Search consistently improves automated prediction of human difficulty and engagement and outperforms both standalone DRL and vanilla MCTS on the hardest levels.
<!-- ease:claim id=drl-plus-mcts-improves-hard-level-prediction -->

### 4. Active Learning for Parameter Tuning

Once core game mechanics are fixed, active learning formalizes low-level parameter tuning and cuts the number of playtests required to find balanced configurations for formal design objectives, while synthetic personas supply rapid interaction feedback whenever human testers are unavailable.
<!-- ease:claim id=active-learning-reduces-parameter-tuning-playtests -->

## Failure Modes (Mandatory)

- **Superhuman Optimizer Bias**: Evaluating a game solely with an optimal win-maximizing bot masks onboarding friction, mid-skill frustration spikes, and unintuitive counterplay that real human play-styles hit.
<!-- ease:claim id=procedural-personas-simulate-player-archetypes -->
- **Unmapped Encounter Personas**: Running generic agents without first defining project-specific personas leaves core archetypes (e.g., economy-first vs. mono-trait builders) untested on critical encounters.
<!-- ease:claim id=encounters-must-support-project-defined-personas -->
- **Weak Search on Late-Game Difficulty**: Using standalone vanilla MCTS or shallow heuristics on high-complexity late-game levels underestimates true solvability and degrades difficulty-prediction accuracy compared to DRL-enhanced MCTS.
<!-- ease:claim id=drl-plus-mcts-improves-hard-level-prediction -->
