---
id: "synergy-td-threejs-187-postprocessing-baseline"
title: "Local Node audit of installed Three.js r187 confirms AgXToneMapping, NeutralToneMapping, P"
object_type: "claim"
status: "active"
statement: "Local Node audit of installed Three.js r187 confirms AgXToneMapping, NeutralToneMapping, PCFSoftShadowMap, EffectComposer, UnrealBloomPass, GTAOPass, BokehPass, OutputPass, RoomEnvironment, and mergeGeometries are available."
claim_type: "FACT"
confidence: "HIGH"
atom_ids: ["a27", "a29"]
evidence:
  - atom: "a27"
    run: "diorama-aesthetics-261205"
    source: "local-evidence-diorama-aesthetics-261205-sources-local"
    evidence_uri: "_evidence/diorama-aesthetics-261205/sources/local-threejs-187-api-audit.txt"
    quote: "Postprocessing & Environment exports verified: {\n  EffectComposer: 'function',\n  RenderPass: 'function',\n  UnrealBloomPass: 'function',\n  GTAOPass: 'function'"
  - atom: "a29"
    run: "diorama-aesthetics-261205"
    source: "local-evidence-diorama-aesthetics-261205-sources-local-3"
    evidence_uri: "_evidence/diorama-aesthetics-261205/sources/local-threejs-build-check.txt"
    quote: "> td-synergy-prototype@0.1.0 build\n> tsc --noEmit && vite build\n\nvite v6.4.6 building for production..."
link_types:
  - link_type: "supported-by"
    target_id: "local-evidence-diorama-aesthetics-261205-sources-local"
  - link_type: "about"
    target_id: "selective-emissive-bloom"
  - link_type: "supported-by"
    target_id: "local-evidence-diorama-aesthetics-261205-sources-local-3"
---

## Statement

Local Node audit of installed Three.js r187 confirms AgXToneMapping, NeutralToneMapping, PCFSoftShadowMap, EffectComposer, UnrealBloomPass, GTAOPass, BokehPass, OutputPass, RoomEnvironment, and mergeGeometries are available.

## Evidence

Quotes and captures are recorded in the evidence list of the frontmatter, one entry per ledger atom.
