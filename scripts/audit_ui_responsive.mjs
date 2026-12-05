#!/usr/bin/env node
/**
 * Deterministic static UI/UX & Responsive HUD audit for Synergy TD.
 * Inspects index.html, src/style.css, src/ui/HudController.ts, and src/render/VoxelStage.ts
 * against mobile-first responsive, safe-area, touch-target, and pointer-event baselines.
 */
import fs from 'node:fs';
import path from 'node:path';

const root = process.cwd();
const html = fs.readFileSync(path.join(root, 'index.html'), 'utf8');
const css = fs.readFileSync(path.join(root, 'src/style.css'), 'utf8');
const hud = fs.readFileSync(path.join(root, 'src/ui/HudController.ts'), 'utf8');
const stage = fs.readFileSync(path.join(root, 'src/render/VoxelStage.ts'), 'utf8');

const viewportMatch = html.match(/<meta\s+name="viewport"\s+content="([^"]+)"/i);
const viewportContent = viewportMatch ? viewportMatch[1] : 'MISSING';
const hasViewportFitCover = /viewport-fit\s*=\s*cover/i.test(viewportContent);

const has100vh = /height:\s*100vh\b/.test(css);
const dynamicViewportMatches = css.match(/\b\d+(?:\.\d+)?(dvh|svh|lvh)\b/g) ?? [];
const hasDynamicViewportUnit = dynamicViewportMatches.length > 0;
const safeAreaMatches = css.match(/env\(\s*safe-area-inset-/g) ?? [];
const touchActionMatches = css.match(/touch-action\s*:/g) ?? [];

const maxWidthMedia = [...css.matchAll(/@media\s*\(\s*max-width\s*:\s*([^)]+)\)/g)].map((m) => m[1].trim());
const minWidthMedia = [...css.matchAll(/@media\s*\(\s*min-width\s*:\s*([^)]+)\)/g)].map((m) => m[1].trim());

const hidesPanelsOnMobile = /#synergy-panel\s*,\s*#inspector-panel\s*\{[^}]*display\s*:\s*none/s.test(css);
const btnRuleMatch = css.match(/\.btn\s*\{([^}]*)\}/s);
const btnRuleBody = btnRuleMatch ? btnRuleMatch[1] : '';
const btnHasMinHeight44 = /min-height\s*:\s*(4[4-9]|[5-9]\d)px/.test(btnRuleBody);
const benchSlotHasMinHeight44 = /\.bench-slot\s*\{[^}]*min-height\s*:\s*(4[4-9]|[5-9]\d)px/s.test(css);

const hudClickListeners = (hud.match(/addEventListener\(\s*['"]click['"]/g) ?? []).length;
const hudPointerListeners = (hud.match(/addEventListener\(\s*['"]pointer(down|move|up|cancel)['"]/g) ?? []).length;
const stagePointerDown = (stage.match(/addEventListener\(\s*['"]pointerdown['"]/g) ?? []).length;
const stagePointerMoveOrUp = (stage.match(/addEventListener\(\s*['"]pointer(move|up|cancel)['"]/g) ?? []).length;
const hasPointerCapture = /setPointerCapture/.test(hud) && /setPointerCapture/.test(stage);

const checks = [
  { id: 'viewport-fit-cover', pass: hasViewportFitCover },
  { id: 'dynamic-viewport-dvh-svh', pass: hasDynamicViewportUnit && !has100vh },
  { id: 'safe-area-insets', pass: safeAreaMatches.length > 0 },
  { id: 'css-touch-action', pass: touchActionMatches.length > 0 },
  { id: 'mobile-first-min-width-media', pass: minWidthMedia.length > 0 },
  { id: 'mobile-panels-accessible-drawer', pass: !hidesPanelsOnMobile },
  { id: 'button-min-44px-target', pass: btnHasMinHeight44 && benchSlotHasMinHeight44 },
  { id: 'pointer-drag-and-capture', pass: hudPointerListeners > 0 && stagePointerMoveOrUp > 0 && hasPointerCapture },
];
const passedCount = checks.filter((c) => c.pass).length;

console.log('=== SYNERGY TD RESPONSIVE UI/UX STATIC AUDIT ===');
console.log(
  `Audit Summary: Synergy TD currently passes ${passedCount} of ${checks.length} mobile-first responsive HUD checks across index.html, src/style.css, src/ui/HudController.ts, and src/render/VoxelStage.ts.`
);
console.log(
  `Viewport & Safe Area: index.html defines viewport "${viewportContent}" (viewportFitCover=${hasViewportFitCover}), and src/style.css has static100vh=${has100vh}, ${dynamicViewportMatches.length} dynamic/small viewport units (${dynamicViewportMatches.join(', ') || 'none'}), and ${safeAreaMatches.length} env(safe-area-inset-*) declarations.`
);
console.log(
  `Responsive Layout & IA: src/style.css uses ${minWidthMedia.length} mobile-first min-width queries (${minWidthMedia.join(', ') || 'none'}) and ${maxWidthMedia.length} desktop-first max-width queries (${maxWidthMedia.join(', ') || 'none'}), with hidesPanelsOnMobile=${hidesPanelsOnMobile}.`
);
console.log(
  `Touch Targets & Gesture Guards: .btn min-height>=44px (${btnHasMinHeight44}), .bench-slot min-height>=44px (${benchSlotHasMinHeight44}), and src/style.css contains ${touchActionMatches.length} CSS touch-action declarations.`
);
console.log(
  `Pointer & Drag Input: HudController.ts binds ${hudClickListeners} click listeners and ${hudPointerListeners} pointer listeners, while VoxelStage.ts binds ${stagePointerDown} pointerdown listener and ${stagePointerMoveOrUp} pointermove/pointerup/pointercancel listeners with setPointerCapture=${hasPointerCapture}.`
);
for (const c of checks) {
  console.log(`  [${c.pass ? 'PASS' : 'FAIL'}] ${c.id}`);
}
