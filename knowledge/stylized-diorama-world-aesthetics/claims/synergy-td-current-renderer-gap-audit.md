---
id: "synergy-td-current-renderer-gap-audit"
title: "Local audit of Synergy TD confirms WebGL2Engine uses ACESFilmicToneMapping and PCFShadowMa"
object_type: "claim"
status: "active"
statement: "Local audit of Synergy TD confirms WebGL2Engine uses ACESFilmicToneMapping and PCFShadowMap without EffectComposer or PMREMGenerator, while VoxelStage uses a 36-degree PerspectiveCamera with HemisphereLight and InstancedMesh but no ShaderMaterial water shaders."
claim_type: "FACT"
confidence: "HIGH"
atom_ids: ["a28"]
evidence:
  - atom: "a28"
    run: "diorama-aesthetics-261205"
    source: "local-evidence-diorama-aesthetics-261205-sources-local-2"
    evidence_uri: "_evidence/diorama-aesthetics-261205/sources/local-synergy-td-render-audit.txt"
    quote: "WebGL2Engine uses PCFShadowMap: true\nWebGL2Engine uses ACESFilmicToneMapping: true\nWebGL2Engine uses EffectComposer: false\nWebGL2Engine uses PMREMGenerator: false"
link_types:
  - link_type: "supported-by"
    target_id: "local-evidence-diorama-aesthetics-261205-sources-local-2"
  - link_type: "about"
    target_id: "stylized-diorama-lighting-ao"
---

## Statement

Local audit of Synergy TD confirms WebGL2Engine uses ACESFilmicToneMapping and PCFShadowMap without EffectComposer or PMREMGenerator, while VoxelStage uses a 36-degree PerspectiveCamera with HemisphereLight and InstancedMesh but no ShaderMaterial water shaders.

## Evidence

Quotes and captures are recorded in the evidence list of the frontmatter, one entry per ledger atom.
