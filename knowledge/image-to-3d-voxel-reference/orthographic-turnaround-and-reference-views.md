---
id: "orthographic-turnaround-and-reference-views"
title: "Required Orthographic Views and Turnaround Sheets for Image-to-3D Modeling"
object_type: "guide"
domain: "image-to-3d-voxel-reference"
description: "Standardized orthographic projection views (Front, Side, Back, Top, Bottom, 3/4), turnaround sheet proportions, glTF 2.0 axis conventions, and perspective foreshortening failure modes."
when:
  - "Preparing 2D object or character reference images before blocking out a 3D voxel/mesh model"
trust_tier: "draft"
version: "1.0.0"
source_attribution:
  - uri: "_evidence/image-to-3d-ref-261204/sources/blender-projections.txt"
    sha256: "d5f8ed53c67147e330f2fd0f5aaf2e0b335722456cb057443398aede2fdef535"
  - uri: "_evidence/image-to-3d-ref-261204/sources/wiki-multiview-orthographic.txt"
    sha256: "100cd1235634824a28d49b02fe4b025a9b89e47bccfd3d554be77f71123324fc"
  - uri: "_evidence/image-to-3d-ref-261204/sources/wiki-orthographic-projection.txt"
    sha256: "cad91ebfbdc3d680bd537365ee45a685b0f2d80237d514472e57fc5ebf3e3f8c"
  - uri: "_evidence/image-to-3d-ref-261204/sources/wiki-model-sheet.txt"
    sha256: "9c3f4b0a284280fa843786b6b7258d5dc19f428fa7ff672c01eec752f02333c4"
  - uri: "_evidence/image-to-3d-ref-261204/sources/khronos-gltf2-spec.txt"
    sha256: "47787b283cdc388f4f81e288bedfeacc257b160e7938f62e2a546572c0e969a4"
link_types:
  - link_type: "cites"
    target_id: "orthographic-multiview-eliminates-perspective-distortion"
  - link_type: "cites"
    target_id: "six-principal-orthographic-views-three-minimum"
  - link_type: "cites"
    target_id: "six-axis-views-plans-and-elevations"
  - link_type: "cites"
    target_id: "model-sheet-turnaround-guides-3d-proportions"
  - link_type: "cites"
    target_id: "gltf2-front-up-right-axis-reference-alignment"
  - link_type: "cites"
    target_id: "perspective-foreshortening-distorts-reference-proportions"
  - link_type: "about"
    target_id: "orthographic-turnaround"
  - link_type: "about"
    target_id: "blender"
---

## Purpose

Define the standardized orthographic reference views, turnaround sheet structure, and coordinate conventions required so 2D images of an object or character can be reconstructed accurately into a 3D voxel or polygon model without proportional ambiguity.

## When to Use / When NOT

- **Use when:** Preparing or requesting 2D concept/turnaround sheets for an object, hero, enemy, or weapon before blocking out 3D geometry in Blender for glTF 2.0 / Three.js.
- **Do NOT use when:** Capturing unstructured real-world photographs for Structure-from-Motion photogrammetry (see `single-image-vs-multiview-3d-reconstruction` for multi-view overlap rules).

## Core Knowledge Content

1. **Use Orthographic Projection to Preserve True Proportions:** Orthographic projection maps points along parallel rays perpendicular to the image plane so objects stay the same size regardless of distance, letting modelers judge exact widths, heights, and alignments across views without perspective convergence.
   <!-- ease:claim id=orthographic-multiview-eliminates-perspective-distortion -->
2. **Six Principal Views vs. Three-View Minimum:** Multiview orthographic projection defines up to six primary views parallel to the object's coordinate axes; for symmetric objects, three aligned views — Front (elevation), Top (plan), and Side/End (profile) — usually provide enough geometric information to construct the 3D form.
   <!-- ease:claim id=six-principal-orthographic-views-three-minimum -->
3. **Full Six-View Axis Coverage for Asymmetric or 360°-Viewed Assets:** Selecting two opposite rays of sight along each of the three coordinate axes yields six orthographic projections — Top and Bottom (plans), Front and Back (elevations), and Left and Right (elevations) — which removes ambiguity when assets have distinct backs, undersides, or left/right asymmetry (such as a Tower Defense unit rotating 360° or holding a weapon in one hand).
   <!-- ease:claim id=six-axis-views-plans-and-elevations -->
4. **Turnaround Model Sheets for Character & Limb Consistency:** Model sheets depict head, torso, hands, feet, and silhouette across rotated angles ("model rotation") so 3D artists maintain consistent proportions across every side of the character.
   <!-- ease:claim id=model-sheet-turnaround-guides-3d-proportions -->
5. **Align Reference Front/Up/Right to glTF 2.0 Conventions:** glTF 2.0 uses a right-handed meter-scale coordinate system with `+Y` up, `+Z` forward (asset front), and `-X` right; orienting the Front reference view to Blender `-Y` ensures exported `.glb` assets face `+Z` forward with zero post-export rotation drift.
   <!-- ease:claim id=gltf2-front-up-right-axis-reference-alignment -->

## Failure Modes (Mandatory)

1. **Perspective Foreshortening Distorting Reference Measurements:** Modeling directly from perspective photographs or dramatic 3/4 concept art causes distant parts of the object to appear smaller than near parts, skewing limb lengths, depth thickness, and voxel grid proportions when traced in an orthographic viewport.
   <!-- ease:claim id=perspective-foreshortening-distorts-reference-proportions -->
