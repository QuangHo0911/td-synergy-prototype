---
id: "webgl2-es3-context"
title: "WebGL2RenderingContext provides the OpenGL ES 3.0 rendering context for an HTML canvas ele"
object_type: "claim"
status: "active"
statement: "WebGL2RenderingContext provides the OpenGL ES 3.0 rendering context for an HTML canvas element."
claim_type: "FACT"
confidence: "HIGH"
atom_ids: ["atom-webgl2-es3", "atom-r2-three-webgl2-only"]
evidence:
  - atom: "atom-webgl2-es3"
    run: "threejs-webgl2-ts-261204"
    source: "developer-mozilla-org-en-us-docs-web-api"
    evidence_uri: "_evidence/threejs-webgl2-ts-261204/sources/mdn-webgl2-context.txt"
    quote: "The WebGL2RenderingContext interface provides the OpenGL ES 3.0 rendering context for the drawing surface of an HTML <canvas> element."
  - atom: "atom-r2-three-webgl2-only"
    run: "threejs-webgl2-ts-261204"
    source: "threejs-org-docs-pages-webglrenderer-html"
    evidence_uri: "_evidence/threejs-webgl2-ts-261204/sources/threejs-webglrenderer.txt"
    quote: "This renderer uses WebGL 2 to display scenes.\nWebGL 1 is not supported since r163."
link_types:
  - link_type: "supported-by"
    target_id: "developer-mozilla-org-en-us-docs-web-api"
  - link_type: "supported-by"
    target_id: "threejs-org-docs-pages-webglrenderer-html"
---

## Statement

WebGL2RenderingContext provides the OpenGL ES 3.0 rendering context for an HTML canvas element.

## Evidence

Quotes and captures are recorded in the evidence list of the frontmatter, one entry per ledger atom.
