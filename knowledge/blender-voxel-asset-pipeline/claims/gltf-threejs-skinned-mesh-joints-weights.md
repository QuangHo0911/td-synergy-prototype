---
id: "gltf-threejs-skinned-mesh-joints-weights"
title: "glTF 2.0 represents rigged mesh deformation via Linear Blend Skinning using skin objects, "
object_type: "claim"
status: "active"
statement: "glTF 2.0 represents rigged mesh deformation via Linear Blend Skinning using skin objects, joint node hierarchies, and vertex joint/weight attributes."
claim_type: "FACT"
confidence: "HIGH"
atom_ids: ["atom-gltf-linear-blend-skinning", "atom-three-skinnedmesh-attrs"]
evidence:
  - atom: "atom-gltf-linear-blend-skinning"
    run: "blender-voxel-asset-261204"
    source: "registry-khronos-org-gltf-specs-2-0-gltf-2-0-html"
    evidence_uri: "_evidence/blender-voxel-asset-261204/sources/khronos-gltf2-spec.txt"
    quote: "glTF 2.0 meshes support Linear Blend Skinning via skin objects, joint hierarchies, and designated vertex attributes."
  - atom: "atom-three-skinnedmesh-attrs"
    run: "blender-voxel-asset-261204"
    source: "threejs-org-docs-pages-skinnedmesh-html"
    evidence_uri: "_evidence/blender-voxel-asset-261204/sources/threejs-skinnedmesh.txt"
    quote: "Next to a valid skeleton, the skinned mesh requires skin indices and weights\nas buffer attributes in its geometry. These attribute define which bones affect a single\nvertex to a certain extend."
link_types:
  - link_type: "supported-by"
    target_id: "registry-khronos-org-gltf-specs-2-0-gltf-2-0-html"
  - link_type: "supported-by"
    target_id: "threejs-org-docs-pages-skinnedmesh-html"
---

## Statement

glTF 2.0 represents rigged mesh deformation via Linear Blend Skinning using skin objects, joint node hierarchies, and vertex joint/weight attributes.

## Evidence

Quotes and captures are recorded in the evidence list of the frontmatter, one entry per ledger atom.
