---
id: "blender-53-headless-voxel-move-glb-benchmark"
title: "Headless Blender 5.3.0 builds a 3-mesh (36-tri) flat-shaded voxel rig with Closest palette"
object_type: "claim"
status: "active"
statement: "Headless Blender 5.3.0 builds a 3-mesh (36-tri) flat-shaded voxel rig with Closest palette texture, 4 bones, and a 3-Action NLA Move track and exports a 12,320-byte GLB in 298ms."
claim_type: "BENCHMARK"
confidence: "HIGH"
atom_ids: ["atom-local-blender53-voxel-glb-benchmark"]
evidence:
  - atom: "atom-local-blender53-voxel-glb-benchmark"
    run: "blender-voxel-asset-261204"
    source: "local-evidence-blender-voxel-asset-261204-sources-local"
    evidence_uri: "_evidence/blender-voxel-asset-261204/sources/local-blender-voxel-move-proof.txt"
    quote: "BLENDER_VOXEL_PIPELINE_OK version=5.3.0 meshes=3 triangles=36 bones=4 tex_interp=Closest actions=3 nla_track=move_heavy_slash nla_strips=3 glb_bytes=12320 elapsed_ms=298"
link_types:
  - link_type: "supported-by"
    target_id: "local-evidence-blender-voxel-asset-261204-sources-local"
---

## Statement

Headless Blender 5.3.0 builds a 3-mesh (36-tri) flat-shaded voxel rig with Closest palette texture, 4 bones, and a 3-Action NLA Move track and exports a 12,320-byte GLB in 298ms.

## Evidence

Quotes and captures are recorded in the evidence list of the frontmatter, one entry per ledger atom.
