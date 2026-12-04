---
id: "typescript-import-elision-side-effects"
title: "Without explicit type-only imports, TypeScript import elision can drop side-effectful impo"
object_type: "claim"
status: "active"
statement: "Without explicit type-only imports, TypeScript import elision can drop side-effectful imports when it detects only type usage."
claim_type: "FACT"
confidence: "HIGH"
atom_ids: ["atom-ts-verbatim-module-syntax"]
evidence:
  - atom: "atom-ts-verbatim-module-syntax"
    run: "threejs-webgl2-ts-261204"
    source: "www-typescriptlang-org-tsconfig-verbatimmodulesyntax-html"
    evidence_uri: "_evidence/threejs-webgl2-ts-261204/sources/ts-verbatim-module-syntax.txt"
    quote: "TypeScript detects that you’re only using an import for types and drops the import entirely."
link_types:
  - link_type: "supported-by"
    target_id: "www-typescriptlang-org-tsconfig-verbatimmodulesyntax-html"
---

## Statement

Without explicit type-only imports, TypeScript import elision can drop side-effectful imports when it detects only type usage.

## Evidence

Quotes and captures are recorded in the evidence list of the frontmatter, one entry per ledger atom.
