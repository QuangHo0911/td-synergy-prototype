---
id: "threejs-webgl2-renderer-setup"
title: "Three.js & WebGL2 Renderer Setup and Lifecycle"
object_type: "guide"
domain: "threejs-webgl2-ts-coding"
description: "WebGL2 context initialization, opaque canvas compositing, context loss handling, and explicit GPU resource disposal."
when:
  - "Setting up or debugging WebGLRenderer, canvas lifecycle, or VRAM cleanup in Synergy TD"
trust_tier: "draft"
version: "1.0.0"
source_attribution:
  - uri: "_evidence/threejs-webgl2-ts-261204/sources/mdn-webgl2-context.txt"
    sha256: "7b832b0d8e9882700d3a9e2b5b26391d0d41ff52fdaf9dfc949fcc3c328d75b1"
  - uri: "_evidence/threejs-webgl2-ts-261204/sources/mdn-webgl-best-practices.txt"
    sha256: "e294c94c34e3ee9f82d6272c3a28c9309b76e634d74614cf3f3d5c6ea729b0d9"
  - uri: "_evidence/threejs-webgl2-ts-261204/sources/threejs-webglrenderer.txt"
    sha256: "0740b6b6f6f41d690f3f0484e8f2f99a6374c9bbb5955dcb88fe5d23fb27a2c8"
  - uri: "_evidence/threejs-webgl2-ts-261204/sources/webgl2fundamentals-resizing.txt"
    sha256: "5707c9cfe096bd430d37a04297a89d371d8464eef29eefe4f6022c24328de103"
link_types:
  - link_type: "cites"
    target_id: "webgl2-es3-context"
  - link_type: "cites"
    target_id: "webgl-opaque-canvas-alpha-false"
  - link_type: "cites"
    target_id: "webgl-context-lost-handling"
  - link_type: "cites"
    target_id: "webgl-explicit-vram-disposal"
  - link_type: "about"
    target_id: "three-js"
  - link_type: "about"
    target_id: "webgl2"
  - link_type: "cites"
    target_id: "threejs-webglrenderer-setanimationloop"
  - link_type: "cites"
    target_id: "threejs-webglrenderer-drawingbuffer-pixelratio"
  - link_type: "cites"
    target_id: "webgl2-canvas-drawingbuffer-vs-css-size"
---

## Purpose

Establish verified WebGL2 context initialization, compositing, and GPU memory disposal standards for Synergy TD's Three.js renderer.

## When to Use / When NOT

- **Use when:** Creating `THREE.WebGLRenderer`, configuring canvas options, handling GPU context loss, or tearing down scenes/levels.
- **Do NOT use when:** Writing pure TypeScript simulation logic under `src/systems/` (keep simulation decoupled from WebGL2).

## Core Knowledge Content

1. **WebGL2 OpenGL ES 3.0 Context:** Synergy TD targets WebGL2 (`WebGL2RenderingContext`), which provides the OpenGL ES 3.0 rendering context for an HTML `<canvas>` element; Three.js `WebGLRenderer` uses WebGL 2 exclusively (WebGL 1 support was removed in r163).
   <!-- ease:claim id=webgl2-es3-context -->
2. **Opaque Canvas Compositing:** Because the 3D scene fills the viewport with a sky/biome backdrop and HTML HUD overlays sit above it, initialize the WebGL2 context with `alpha: false` so the browser composites the canvas as opaque without extra alpha-blending cost.
   <!-- ease:claim id=webgl-opaque-canvas-alpha-false -->
3. **Managed Animation Loop (`setAnimationLoop`):** Define the render loop via `WebGLRenderer.setAnimationLoop()` rather than manually calling `requestAnimationFrame()` for best cross-environment compatibility and clean teardown (`setAnimationLoop(null)`).
   <!-- ease:claim id=threejs-webglrenderer-setanimationloop -->
4. **Drawing Buffer Sizing & Pixel Ratio:** `WebGLRenderer` computes the backing drawing buffer size from logical width, logical height, and `pixelRatio` — configure `setPixelRatio` / `setDrawingBufferSize` deliberately (capping DPR at 2 on high-DPI mobile screens) to keep fragment fill-rate bounded.
   <!-- ease:claim id=threejs-webglrenderer-drawingbuffer-pixelratio -->

## Failure Modes (Mandatory)

1. **Unhandled Context Loss (`webglcontextlost`):** Mobile GPUs or VRAM pressure can drop the WebGL2 context mid-wave; applications must listen for and handle `webglcontextlost` events gracefully.
   <!-- ease:claim id=webgl-context-lost-handling -->
2. **VRAM Leaks from Relying on JavaScript GC:** Never wait for JavaScript's garbage collector to reclaim orphaned WebGL buffers, textures, or programs — always explicitly call `dispose()` on the renderer and scene GPU resources when unloading a map or unit.
   <!-- ease:claim id=webgl-explicit-vram-disposal -->
3. **Blurry / Stretched Canvas from Drawingbuffer vs. CSS Size Mismatch:** Every canvas has both a pixel `drawingbuffer` size and a CSS display size; updating only CSS dimensions without syncing the renderer's drawingbuffer stretches and blurs 3D Pixel / Voxel edges.
   <!-- ease:claim id=webgl2-canvas-drawingbuffer-vs-css-size -->
