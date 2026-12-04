---
id: "gltf2-runtime-owns-move-playback-sequencing"
title: "glTF 2.0 stores keyframes only and leaves Move playback ordering, looping, and timeline se"
object_type: "claim"
status: "active"
statement: "glTF 2.0 stores keyframes only and leaves Move playback ordering, looping, and timeline sequencing to the runtime engine."
claim_type: "FACT"
confidence: "HIGH"
atom_ids: ["atom-gltf-runtime-playback-order", "atom-three-animationmixer-player"]
evidence:
  - atom: "atom-gltf-runtime-playback-order"
    run: "blender-voxel-asset-261204"
    source: "registry-khronos-org-gltf-specs-2-0-gltf-2-0-html"
    evidence_uri: "_evidence/blender-voxel-asset-261204/sources/khronos-gltf2-spec.txt"
    quote: "glTF 2.0 defines only storage of animation keyframes, so this specification doesn’t define any runtime behavior, such as: order of playing, auto-start, loops, mapping of timelines, etc."
  - atom: "atom-three-animationmixer-player"
    run: "blender-voxel-asset-261204"
    source: "threejs-org-docs-pages-animationmixer-html"
    evidence_uri: "_evidence/blender-voxel-asset-261204/sources/threejs-animationmixer.txt"
    quote: "AnimationMixer is a player for animations on a particular object in\nthe scene. When multiple objects in the scene are animated independently,\none AnimationMixer may be used for each object."
link_types:
  - link_type: "supported-by"
    target_id: "registry-khronos-org-gltf-specs-2-0-gltf-2-0-html"
  - link_type: "supported-by"
    target_id: "threejs-org-docs-pages-animationmixer-html"
---

## Statement

glTF 2.0 stores keyframes only and leaves Move playback ordering, looping, and timeline sequencing to the runtime engine.

## Evidence

Quotes and captures are recorded in the evidence list of the frontmatter, one entry per ledger atom.
