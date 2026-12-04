---
id: "reusable-action-segments-for-move-composition"
title: "Blender Actions are standalone reusable animation data-blocks so each discrete motion can "
object_type: "claim"
status: "active"
statement: "Blender Actions are standalone reusable animation data-blocks so each discrete motion can be authored as its own action and exported distinctly."
claim_type: "FACT"
confidence: "HIGH"
atom_ids: ["atom-blender-actions-reusable-library", "atom-gltf-self-contained-action"]
evidence:
  - atom: "atom-blender-actions-reusable-library"
    run: "blender-voxel-asset-261204"
    source: "docs-blender-org-manual-en-latest-animation-actions-html"
    evidence_uri: "_evidence/blender-voxel-asset-261204/sources/blender-actions.txt"
    quote: "For example, if you’re\nbuilding a library of animations (run cycles, jumps, idling, etc.), each\nanimation can go into its own action, which can then be conveniently linked or\nexported as a distinct animation."
  - atom: "atom-gltf-self-contained-action"
    run: "blender-voxel-asset-261204"
    source: "registry-khronos-org-gltf-specs-2-0-gltf-2-0-html"
    evidence_uri: "_evidence/blender-voxel-asset-261204/sources/khronos-gltf2-spec.txt"
    quote: "glTF 2.0 does not specifically define how an animation will be used when imported but, as a best practice, it is recommended that each animation is self-contained as an action."
link_types:
  - link_type: "supported-by"
    target_id: "docs-blender-org-manual-en-latest-animation-actions-html"
  - link_type: "supported-by"
    target_id: "registry-khronos-org-gltf-specs-2-0-gltf-2-0-html"
---

## Statement

Blender Actions are standalone reusable animation data-blocks so each discrete motion can be authored as its own action and exported distinctly.

## Evidence

Quotes and captures are recorded in the evidence list of the frontmatter, one entry per ledger atom.
