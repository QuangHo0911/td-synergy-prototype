---
id: "synergy-td-simulation-eval-harness"
title: "Synergy TD Simulation Evaluation Harness & Flow Pass/Fail Rubric"
object_type: "decision-record"
domain: "game-evaluation"
description: "Locks Synergy TD's executable headless simulation rubric, verified Map 5 and Map 10 baselines, and human triangulation gates for evaluating game Flow."
when:
  - "running or interpreting Synergy TD's scripts/flow_benchmark.ts suite before shipping map or balance changes"
trust_tier: "draft"
version: "1.0.0"
source_attribution:
  - uri: "_evidence/game-sim-flow-261205/sources/synergy-td-flow-benchmark.txt"
    sha256: "520703e7889bd0efcd7510cf2219c447dc104bdbb0781abf774927a53ed41b70"
  - uri: "_evidence/game-sim-flow-261205/sources/politowski-autonomous-balance.txt"
    sha256: "2f33ffb00843ed310c254e659c89dcbf3d116c28bbca206adc4f2719c06eb1ba"
  - uri: "_evidence/game-sim-flow-261205/sources/rupp-balanced-vs-good.txt"
    sha256: "c4ce1905a9c4a5ac472952161246612eb08c03fac581ce7813142a9ec845151c"
  - uri: "_evidence/game-sim-flow-261205/sources/jenova-chen-flow-intro.txt"
    sha256: "f5d5399431606f96df70d291dd09bc893c94edd9e4a81a0ff0b13040fe3d7e87"
link_types:
  - link_type: "cites"
    target_id: "automated-playtesting-detects-balance-and-exploits"
  - link_type: "cites"
    target_id: "flow-evaluation-requires-skill-challenge-and-tension-metrics"
  - link_type: "cites"
    target_id: "synergy-td-simulator-skill-tier-baseline"
  - link_type: "cites"
    target_id: "simulation-proxies-cannot-replace-human-px-validation"
  - link_type: "cites"
    target_id: "synergy-td-late-game-anxiety-spike"
  - link_type: "about"
    target_id: "procedural-persona-agents"
  - link_type: "about"
    target_id: "monte-carlo-balance-simulation"
  - link_type: "about"
    target_id: "flow-proxy-telemetry"
  - link_type: "about"
    target_id: "human-px-flow-instruments"
  - link_type: "depends-on"
    target_id: "automated-playtesting-and-persona-agents"
  - link_type: "depends-on"
    target_id: "quantitative-flow-and-engagement-metrics"
  - link_type: "depends-on"
    target_id: "simulation-vs-human-flow-validation"
---

## Purpose

Locks Synergy TD's executable simulation evaluation harness (`scripts/flow_benchmark.ts` over headless `CombatSimulator`) and defines the quantitative Flow Pass/Fail rubric plus mandatory human-playtest gates before shipping map or balance changes.

## When to Use / When NOT

- **ALLOWED**: Running `./node_modules/.bin/vite-node scripts/flow_benchmark.ts` after editing hero stats, synergy tiers, economy rules, or map wave compositions.
- **ALLOWED**: Auditing whether each Synergy TD map sits inside the Flow channel across skill tiers before inviting human playtesters.
- **NOT ALLOWED**: Declaring a map "fun and in Flow" from headless bot win rates alone without a human playtest pass on clarity, pacing feel, and PXI immersion.
- **NOT ALLOWED**: Cherry-picking a single deterministic seed instead of running the multi-seed suite (minimum 40 seeds per persona strategy).

## Core Knowledge Content

### 1. Executable Skill-Tier Baseline (Mid-Game Map 5)

Autonomous multi-strategy simulation enables systematic balance verification across game versions and skill-versus-luck separation by comparing weak, greedy, mono-trait, and adaptive counter-play policies on identical seed sets.
<!-- ease:claim id=automated-playtesting-detects-balance-and-exploits -->

Maintaining Flow demands keeping challenge aligned with player skill—avoiding boredom at low challenge and anxiety at overwhelming challenge—which automated playtesting tracks via skill-differentiated pass rates and tension profiles.
<!-- ease:claim id=flow-evaluation-requires-skill-challenge-and-tension-metrics -->

In Synergy TD's executed 40-seed benchmark on Map 5 (Mid Game, 8 waves, 2 lanes), the Tactical Econ+Counter persona reaches a 50% win rate with 47.5% close-call wins and 9.4 average winning HP, cleanly outperforming Greedy Econ (32.5% win, 6.2 winning HP) and Random (20% win), demonstrating healthy skill separation and sustained tension.
<!-- ease:claim id=synergy-td-simulator-skill-tier-baseline -->

### 2. Decision: Synergy TD Two-Stage Flow Evaluation Gate

Decision: Stage 1 — Automated Headless Simulation Gate (`scripts/flow_benchmark.ts`, 40+ seeds x 10 personas): every map or balance change MUST satisfy (a) Skill Separation (`Tactical (Econ+Counter)` win rate strictly exceeds `Random` and `Spam 1g` by at least +20 percentage points, with `Spam 1g` at ≤5% on Mid/Late maps), (b) Anti-Dominant Strategy (no single mono-trait or mono-class persona outperforms `Tactical`), (c) Flow-Channel Win Band (Early maps Map 1–3 target 85–100% Tactical win; Mid maps Map 4–7 target 45–75% Tactical win with ≥30% close-call wins; Late maps Map 8–10 target 25–55% Tactical win), and (d) Sawtooth Tension (wave-by-wave average HP loss alternates between breather waves and climax spikes rather than flat zero-loss boredom or unrecoverable W1–W2 wipes).

Decision: Stage 2 — Human Playtest & PX Validation Gate: because heuristic simulation neglects subjective human perception, every milestone build passing Stage 1 must be verified with human playtesters using think-aloud observation and multi-item PXI (Challenge, Clarity of Goals, Progress Feedback, Mastery, Immersion) before certifying Flow.
<!-- ease:claim id=simulation-proxies-cannot-replace-human-px-validation -->

## Failure Modes (Mandatory)

- **Late-Game Anxiety-Zone Overtuning (Observed on Map 10)**: Executed 40-seed simulation on Map 10 (Grand Finale, 12 waves) shows Tactical Econ+Counter collapsing to a 2.5% win rate while Greedy Econ and every mono-trait bot drop to 0%, diagnosing an overtuned late-game spike that pushes even strong strategies into the Anxiety zone and requires wave/economy tuning before human playtesting.
<!-- ease:claim id=synergy-td-late-game-anxiety-spike -->
- **Heuristic Overfitting to Bot Policies**: Tuning map HP strictly until heuristic bots hit target win rates without human validation can still produce unreadable enemy waves, confusing synergy telegraphs, or unenjoyable micromanagement.
<!-- ease:claim id=simulation-proxies-cannot-replace-human-px-validation -->
