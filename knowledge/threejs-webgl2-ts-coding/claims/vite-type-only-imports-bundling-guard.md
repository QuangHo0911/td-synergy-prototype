---
id: "vite-type-only-imports-bundling-guard"
title: "Vite requires explicit type-only import and export syntax to avoid bundling type-only impo"
object_type: "claim"
status: "active"
statement: "Vite requires explicit type-only import and export syntax to avoid bundling type-only imports incorrectly."
claim_type: "FAILURE_MODE"
confidence: "HIGH"
atom_ids: ["atom-r2-vite-type-only-imports"]
evidence:
  - atom: "atom-r2-vite-type-only-imports"
    run: "threejs-webgl2-ts-261204"
    source: "vite-dev-guide-features-html"
    evidence_uri: "_evidence/threejs-webgl2-ts-261204/sources/vite-features.txt"
    quote: "Use the Type-Only Imports and Export syntax to avoid potential problems like type-only imports being incorrectly bundled, for example:"
link_types:
  - link_type: "supported-by"
    target_id: "vite-dev-guide-features-html"
---

## Statement

Vite requires explicit type-only import and export syntax to avoid bundling type-only imports incorrectly.

## Evidence

Quotes and captures are recorded in the evidence list of the frontmatter, one entry per ledger atom.
