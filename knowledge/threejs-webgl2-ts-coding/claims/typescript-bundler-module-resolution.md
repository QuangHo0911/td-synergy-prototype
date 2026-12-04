---
id: "typescript-bundler-module-resolution"
title: "TypeScript moduleResolution 'bundler' supports package.json imports and exports without re"
object_type: "claim"
status: "active"
statement: "TypeScript moduleResolution 'bundler' supports package.json imports and exports without requiring file extensions on relative import paths."
claim_type: "FACT"
confidence: "HIGH"
atom_ids: ["atom-r2-ts-bundler-resolution"]
evidence:
  - atom: "atom-r2-ts-bundler-resolution"
    run: "threejs-webgl2-ts-261204"
    source: "www-typescriptlang-org-tsconfig-moduleresolution-html"
    evidence_uri: "_evidence/threejs-webgl2-ts-261204/sources/ts-module-resolution.txt"
    quote: "'bundler' for use with bundlers. Like node16 and nodenext, this mode supports package.json \"imports\" and \"exports\", but unlike the Node.js resolution modes, bundler never requires file extensions on relative paths in imports."
link_types:
  - link_type: "supported-by"
    target_id: "www-typescriptlang-org-tsconfig-moduleresolution-html"
---

## Statement

TypeScript moduleResolution 'bundler' supports package.json imports and exports without requiring file extensions on relative import paths.

## Evidence

Quotes and captures are recorded in the evidence list of the frontmatter, one entry per ledger atom.
