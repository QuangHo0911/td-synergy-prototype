---
id: "quantitative-flow-and-engagement-metrics"
title: "Quantitative Flow-Proxy & Balance Telemetry Metrics"
object_type: "guide"
domain: "game-evaluation"
description: "Provides concrete telemetry metrics, skill-vs-luck balance tests, and statistical diagnostic rules for evaluating engagement and Flow proxies from simulation runs."
when:
  - "analyzing simulation outputs, tuning difficulty curves, or auditing whether strategies and waves support Flow"
trust_tier: "draft"
version: "1.0.0"
source_attribution:
  - uri: "_evidence/game-sim-flow-261205/sources/politowski-autonomous-balance.txt"
    sha256: "2f33ffb00843ed310c254e659c89dcbf3d116c28bbca206adc4f2719c06eb1ba"
  - uri: "_evidence/game-sim-flow-261205/sources/jenova-chen-flow-intro.txt"
    sha256: "f5d5399431606f96df70d291dd09bc893c94edd9e4a81a0ff0b13040fe3d7e87"
  - uri: "_evidence/game-sim-flow-261205/sources/ai-predicting-engagement-difficulty.txt"
    sha256: "d8d3d1815cf82a55453b38dd46935c5a8523320fffc5953b58d7143e8a28e319"
  - uri: "_evidence/game-sim-flow-261205/sources/schreiber-metrics-statistics.txt"
    sha256: "28c1c009571a3dff8a7c2865818ca75a3d09faa421c894d41560a8c8ad0c6e33"
link_types:
  - link_type: "cites"
    target_id: "flow-evaluation-requires-skill-challenge-and-tension-metrics"
  - link_type: "cites"
    target_id: "automated-playtesting-detects-balance-and-exploits"
  - link_type: "cites"
    target_id: "popularity-and-win-correlation-separate-meta-from-fun"
  - link_type: "cites"
    target_id: "best-case-ai-runs-can-outperform-averages"
  - link_type: "cites"
    target_id: "mean-median-divergence-exposes-skew-and-exploits"
  - link_type: "cites"
    target_id: "correlation-and-small-samples-mislead-balance-diagnosis"
  - link_type: "cites"
    target_id: "statistics-identify-what-not-why"
  - link_type: "about"
    target_id: "monte-carlo-balance-simulation"
  - link_type: "about"
    target_id: "flow-proxy-telemetry"
  - link_type: "depends-on"
    target_id: "automated-playtesting-and-persona-agents"
---

## Purpose

Establishes the quantitative telemetry metrics, skill-vs-luck balance tests, and statistical hygiene rules required to diagnose whether simulated gameplay stays inside the Flow channel rather than collapsing into boredom, anxiety, or dominant-strategy monotony.

## When to Use / When NOT

- **ALLOWED**: Designing telemetry schemas for headless Monte Carlo simulators or interpreting multi-agent benchmark outputs across maps and patches.
- **ALLOWED**: Detecting dominant strategies, skill-vs-luck imbalance, outlier exploits, or mid/late-game difficulty cliffs before running human playtests.
- **NOT ALLOWED**: Claiming statistical correlation proves mechanical causation without controlled follow-up experiments.
- **NOT ALLOWED**: Using small sample sizes or bare averages (mean without median/distribution) to sign off on balance changes.

## Core Knowledge Content

### 1. Flow-Channel Proxies: Challenge, Ability, Pass Rate, and Churn

Maintaining Flow requires matching activity challenges to player abilities so excessive challenge does not provoke anxiety and insufficient challenge does not induce boredom; in automated playtesting, game difficulty and player engagement are operationalized quantitatively through metrics such as pass rates and churn rates across skill-differentiated agents.
<!-- ease:claim id=flow-evaluation-requires-skill-challenge-and-tension-metrics -->

### 2. Systematic Balance Evaluation: Version Diffs and Skill vs. Luck

Autonomous agents evaluate balance systematically along two axes: comparing difficulty shifts and design defects across game versions, and separating how much a level demands player skill versus luck; instrumenting per-action and per-object telemetry exposes both typical play patterns and the relative power of competing options.
<!-- ease:claim id=automated-playtesting-detects-balance-and-exploits -->

### 3. Popularity vs. Win-Rate Correlation

To avoid mistaking a popular or flashy strategy for an overpowered one—or missing a latent dominant strategy with a high learning curve—teams should track choice popularity separately from each choice's correlation with winning.
<!-- ease:claim id=popularity-and-win-correlation-separate-meta-from-fun -->

### 4. Best-Case AI Runs vs. Average Performance

When average AI agent performance fails to correlate cleanly with human engagement or pass rates, evaluating a subset of repeated best-case AI runs can produce stronger correlations with human difficulty data.
<!-- ease:claim id=best-case-ai-runs-can-outperform-averages -->

Derived: Together, a Flow-ready simulation dashboard should report five layers per map/level: (1) Skill-tier win-rate ladder (Random < Naive/Mono < Greedy < Tactical), (2) Tension & drama profile (close-call win rate and wave-by-wave HP loss sawtooth), (3) Strategy diversity (no single mono-build dominating Tactical), (4) Distribution spread (mean vs. median and best-case subset), and (5) Version-over-version regression delta.

## Failure Modes (Mandatory)

- **Mean-Only Blindness to Outliers and Exploits**: Relying solely on mean outcomes hides skewed distributions and shortcut exploits; whenever mean and median diverge sharply, inspect outliers directly.
<!-- ease:claim id=mean-median-divergence-exposes-skew-and-exploits -->
- **Correlation Mistaken for Causation**: Assuming a high-win-rate unit or item causes victory ignores reverse causality (winning players afford it) and confounding early-game choices; controlled A/B tests are required to establish causation.
<!-- ease:claim id=correlation-and-small-samples-mislead-balance-diagnosis -->
- **Over-Interpreting Telemetry Without Root-Cause Follow-Up**: Statistics reveal *that* a drop-off, spike, or anomaly is occurring, but cannot uniquely identify *why* among competing hypotheses without targeted instrumentation or qualitative observation.
<!-- ease:claim id=statistics-identify-what-not-why -->
