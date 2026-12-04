---
id: "typescript-vite-isolated-modules-transpile-only"
title: "Enabling isolatedModules makes TypeScript warn when code cannot be safely transformed by s"
object_type: "claim"
status: "active"
statement: "Enabling isolatedModules makes TypeScript warn when code cannot be safely transformed by single-file transpilers such as Vite's transformer."
claim_type: "FAILURE_MODE"
confidence: "HIGH"
atom_ids: ["atom-r2-ts-isolated-modules", "atom-r2-vite-transpile-only"]
evidence:
  - atom: "atom-r2-ts-isolated-modules"
    run: "threejs-webgl2-ts-261204"
    source: "www-typescriptlang-org-tsconfig-isolatedmodules-html"
    evidence_uri: "_evidence/threejs-webgl2-ts-261204/sources/ts-isolated-modules.txt"
    quote: "Setting the isolatedModules flag tells TypeScript to warn you if you write certain code that can’t be correctly interpreted by a single-file transpilation process."
  - atom: "atom-r2-vite-transpile-only"
    run: "threejs-webgl2-ts-261204"
    source: "vite-dev-guide-features-html"
    evidence_uri: "_evidence/threejs-webgl2-ts-261204/sources/vite-features.txt"
    quote: "Note that Vite only performs transpilation on .ts files and does NOT perform type checking. It assumes type checking is taken care of by your IDE and build process."
link_types:
  - link_type: "supported-by"
    target_id: "www-typescriptlang-org-tsconfig-isolatedmodules-html"
  - link_type: "supported-by"
    target_id: "vite-dev-guide-features-html"
---

## Statement

Enabling isolatedModules makes TypeScript warn when code cannot be safely transformed by single-file transpilers such as Vite's transformer.

## Evidence

Quotes and captures are recorded in the evidence list of the frontmatter, one entry per ledger atom.
