---
id: "blender-armature-empty-groups-explicit-assignment"
title: "Armature Deform With Empty Groups creates one vertex group per deforming bone with zero we"
object_type: "claim"
status: "active"
statement: "Armature Deform With Empty Groups creates one vertex group per deforming bone with zero weights so rigid voxel parts can be assigned exact 1.0 weights per bone."
claim_type: "FACT"
confidence: "HIGH"
atom_ids: ["atom-blender-empty-groups"]
evidence:
  - atom: "atom-blender-empty-groups"
    run: "blender-voxel-asset-261204"
    source: "docs-blender-org-manual-en-latest-animation-armatures"
    evidence_uri: "_evidence/blender-voxel-asset-261204/sources/blender-armature-parenting.txt"
    quote: "When parenting it will create empty vertex groups\non the child objects (if they do not already exist) for and named after each deforming bone in the armature."
link_types:
  - link_type: "supported-by"
    target_id: "docs-blender-org-manual-en-latest-animation-armatures"
---

## Statement

Armature Deform With Empty Groups creates one vertex group per deforming bone with zero weights so rigid voxel parts can be assigned exact 1.0 weights per bone.

## Evidence

Quotes and captures are recorded in the evidence list of the frontmatter, one entry per ledger atom.
