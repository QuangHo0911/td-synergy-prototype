---
id: "workspace-ts7-vite-build-verified"
title: "Workspace production build (tsc --noEmit && vite build) passes with TypeScript 7.0.2 and V"
object_type: "claim"
status: "active"
statement: "Workspace production build (tsc --noEmit && vite build) passes with TypeScript 7.0.2 and Vite 6.4.6, transforming 22 modules in 767ms."
claim_type: "BENCHMARK"
confidence: "HIGH"
atom_ids: ["atom-r2-exec-ts7-vite-build"]
evidence:
  - atom: "atom-r2-exec-ts7-vite-build"
    run: "threejs-webgl2-ts-261204"
    source: "local-evidence-threejs-webgl2-ts-261204-sources-local-ts7"
    evidence_uri: "_evidence/threejs-webgl2-ts-261204/sources/local-ts7-vite-build.txt"
    quote: "vite v6.4.6 building for production...\ntransforming...\n✓ 22 modules transformed."
link_types:
  - link_type: "supported-by"
    target_id: "local-evidence-threejs-webgl2-ts-261204-sources-local-ts7"
---

## Statement

Workspace production build (tsc --noEmit && vite build) passes with TypeScript 7.0.2 and Vite 6.4.6, transforming 22 modules in 767ms.

## Evidence

Quotes and captures are recorded in the evidence list of the frontmatter, one entry per ledger atom.
