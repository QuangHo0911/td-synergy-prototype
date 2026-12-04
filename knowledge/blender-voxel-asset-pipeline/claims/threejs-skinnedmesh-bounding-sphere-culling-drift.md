---
id: "threejs-skinnedmesh-bounding-sphere-culling-drift"
title: "Animated Three.js SkinnedMesh instances can suffer premature frustum culling or raycast mi"
object_type: "claim"
status: "active"
statement: "Animated Three.js SkinnedMesh instances can suffer premature frustum culling or raycast misses unless the bounding sphere is recomputed for the animated pose."
claim_type: "FAILURE_MODE"
confidence: "HIGH"
atom_ids: ["atom-three-skinnedmesh-culling"]
evidence:
  - atom: "atom-three-skinnedmesh-culling"
    run: "blender-voxel-asset-261204"
    source: "threejs-org-docs-pages-skinnedmesh-html"
    evidence_uri: "_evidence/blender-voxel-asset-261204/sources/threejs-skinnedmesh.txt"
    quote: "If the skinned mesh is animated, the bounding sphere should be recomputed\nper frame in order to reflect the current animation state."
link_types:
  - link_type: "supported-by"
    target_id: "threejs-org-docs-pages-skinnedmesh-html"
---

## Statement

Animated Three.js SkinnedMesh instances can suffer premature frustum culling or raycast misses unless the bounding sphere is recomputed for the animated pose.

## Evidence

Quotes and captures are recorded in the evidence list of the frontmatter, one entry per ledger atom.
