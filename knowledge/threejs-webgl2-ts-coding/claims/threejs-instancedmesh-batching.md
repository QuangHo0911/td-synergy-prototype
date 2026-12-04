---
id: "threejs-instancedmesh-batching"
title: "Three.js InstancedMesh renders many objects sharing geometry and material with different w"
object_type: "claim"
status: "active"
statement: "Three.js InstancedMesh renders many objects sharing geometry and material with different world transforms in fewer draw calls."
claim_type: "FACT"
confidence: "HIGH"
atom_ids: ["atom-three-instancedmesh", "atom-r2-webgl2f-instancing"]
evidence:
  - atom: "atom-three-instancedmesh"
    run: "threejs-webgl2-ts-261204"
    source: "threejs-org-docs-pages-instancedmesh-html"
    evidence_uri: "_evidence/threejs-webgl2-ts-261204/sources/threejs-instancedmesh.txt"
    quote: "A special version of a mesh with instanced rendering support. Use\nthis class if you have to render a large number of objects with the same\ngeometry and material(s) but with different world transformations."
  - atom: "atom-r2-webgl2f-instancing"
    run: "threejs-webgl2-ts-261204"
    source: "webgl2fundamentals-org-webgl-lessons-webgl-instanced-drawing"
    evidence_uri: "_evidence/threejs-webgl2-ts-261204/sources/webgl2fundamentals-instancing.txt"
    quote: "WebGL has a feature called instanced drawing.\nIt is basically a way to draw more than one of the\nsame thing faster than drawing each thing individually."
link_types:
  - link_type: "supported-by"
    target_id: "threejs-org-docs-pages-instancedmesh-html"
  - link_type: "supported-by"
    target_id: "webgl2fundamentals-org-webgl-lessons-webgl-instanced-drawing"
---

## Statement

Three.js InstancedMesh renders many objects sharing geometry and material with different world transforms in fewer draw calls.

## Evidence

Quotes and captures are recorded in the evidence list of the frontmatter, one entry per ledger atom.
