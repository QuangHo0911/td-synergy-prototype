---
id: "typescript-7-vite-threejs-patterns"
title: "TypeScript 7+ and Vite 6 Architecture Patterns for Three.js"
object_type: "decision-record"
domain: "threejs-webgl2-ts-coding"
description: "Strict TypeScript 7+ compiler guarantees, explicit type-only imports, and Vite 6 ESM pre-bundling for Synergy TD."
when:
  - "Configuring tsconfig.json, Vite build, or authoring TypeScript 7+ modules for Three.js"
trust_tier: "draft"
version: "1.0.0"
source_attribution:
  - uri: "_evidence/threejs-webgl2-ts-261204/sources/ts-strict.txt"
    sha256: "e6d8023c9cbb4326d3393c8dcd3274a328b731c885faa7c793882c3e00c349de"
  - uri: "_evidence/threejs-webgl2-ts-261204/sources/ts-verbatim-module-syntax.txt"
    sha256: "904d1a7159972e74316362f662ecec8735bccec51f356b60afc967b2a5ca04c3"
  - uri: "_evidence/threejs-webgl2-ts-261204/sources/vite-features.txt"
    sha256: "f2c3ae377fa81ab02d0b0d689bb3e7298c370728e8982cd5f3b890db9d9aa079"
  - uri: "_evidence/threejs-webgl2-ts-261204/sources/local-stack-check.txt"
    sha256: "2ac16bc19baadb7b362c1f32e7f7559a359bc15b4d58321adc2ea13c3222f546"
  - uri: "_evidence/threejs-webgl2-ts-261204/sources/ms-ts7-native-port.txt"
    sha256: "0d82a415a87bc9aa4cbcec2c313111f3f98fc923192fad26200678b569a7cde7"
  - uri: "_evidence/threejs-webgl2-ts-261204/sources/ts-isolated-modules.txt"
    sha256: "8664acf45302245644ee07c73d0531baf851fbf40910314b5936ba48e038a171"
  - uri: "_evidence/threejs-webgl2-ts-261204/sources/ts-module-resolution.txt"
    sha256: "da1ad92d5993129916b2cc6ce7a63a190ee3c3c06f5d7d0ada845d8f28aa9340"
  - uri: "_evidence/threejs-webgl2-ts-261204/sources/local-ts7-vite-build.txt"
    sha256: "856c45b98d78b71701795cd402c64183a70b60659c843de41e351f4f4aa079eb"
  - uri: "_evidence/threejs-webgl2-ts-261204/sources/local-vitest-run.txt"
    sha256: "e3e2b85863a4564ef8aab430f40ba904d65cb3907b34e913501fac074865db84"
link_types:
  - link_type: "cites"
    target_id: "workspace-ts7-vite6-verified"
  - link_type: "cites"
    target_id: "typescript-strict-flag-guarantees"
  - link_type: "cites"
    target_id: "vite-bare-import-prebundling"
  - link_type: "cites"
    target_id: "typescript-import-elision-side-effects"
  - link_type: "about"
    target_id: "typescript-7"
  - link_type: "about"
    target_id: "vite-6"
  - link_type: "about"
    target_id: "three-js"
  - link_type: "cites"
    target_id: "typescript-7-native-port-10x-benchmark"
  - link_type: "cites"
    target_id: "typescript-bundler-module-resolution"
  - link_type: "cites"
    target_id: "typescript-vite-isolated-modules-transpile-only"
  - link_type: "cites"
    target_id: "vite-type-only-imports-bundling-guard"
  - link_type: "cites"
    target_id: "workspace-ts7-vite-build-verified"
  - link_type: "cites"
    target_id: "workspace-vitest-core-suite-verified"
---

## Purpose

Lock down TypeScript 7+ compiler flags and Vite 6 module bundling conventions for `td-synergy-prototype`.

## When to Use / When NOT

- **Use when:** Configuring `tsconfig.json`, `vite.config.ts`, or adding new TypeScript modules under `src/`.
- **Do NOT use when:** Writing runtime shader GLSL code.

## Core Knowledge Content

1. **Verified Workspace Toolchain:** The repository's `package.json` pins TypeScript `^7.0.2` and Vite `^6.2.0` for `td-synergy-prototype`.
   <!-- ease:claim id=workspace-ts7-vite6-verified -->
2. **TypeScript 7 Native Port Performance Target:** TypeScript 7.0 is Microsoft's native port of the compiler and language service targeting 10x faster build times and substantially lower memory usage.
   <!-- ease:claim id=typescript-7-native-port-10x-benchmark -->
3. **Mandatory `strict: true`:** Keep TypeScript's `strict` flag enabled across the entire codebase for stronger compile-time correctness guarantees across simulation and Three.js rendering code.
   <!-- ease:claim id=typescript-strict-flag-guarantees -->
4. **Bundler Module Resolution (`moduleResolution: "bundler"`):** Configure `moduleResolution: "bundler"` in `tsconfig.json` so TypeScript resolves `package.json` `imports`/`exports` cleanly for Vite without requiring `.js` extensions on relative imports.
   <!-- ease:claim id=typescript-bundler-module-resolution -->
5. **Vite ESM Pre-Bundling:** Vite pre-bundles bare module imports (such as `three`) into ESM to speed up page load and handle CommonJS/UMD dependencies cleanly.
   <!-- ease:claim id=vite-bare-import-prebundling -->
6. **Verified Production Build & Test Execution:** Running `npm run build` (`tsc --noEmit && vite build`) succeeds cleanly on TypeScript 7.0.2 and Vite 6.4.6 (22 modules transformed in 767ms).
   <!-- ease:claim id=workspace-ts7-vite-build-verified -->
   Running `npm test` executes Vitest 3.2.7 and passes all 5 pure-TS simulation tests in `src/systems/core.test.ts`, proving simulation logic stays decoupled from WebGL2.
   <!-- ease:claim id=workspace-vitest-core-suite-verified -->

## Failure Modes (Mandatory)

1. **Accidental Import Elision of Side-Effect Modules:** When TypeScript detects an import is only used for types, it drops the import completely at emit time — use explicit `import type` (and `verbatimModuleSyntax`) so side-effectful imports are never silently elided.
   <!-- ease:claim id=typescript-import-elision-side-effects -->
2. **Type-Only Imports Bundled Incorrectly by Vite:** Without explicit `import type` / `export type` syntax, single-file bundlers like Vite can incorrectly bundle type-only imports into runtime output.
   <!-- ease:claim id=vite-type-only-imports-bundling-guard -->
3. **Skipped Type Checking & Single-File Transpilation Breakage:** Vite only transpiles `.ts` files per-file without running type checking; always keep `isolatedModules: true` in `tsconfig.json` and run `tsc --noEmit` in CI/build scripts before `vite build`.
   <!-- ease:claim id=typescript-vite-isolated-modules-transpile-only -->
