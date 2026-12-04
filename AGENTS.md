# Synergy TD — Agent Workspace Rules

Project: `td-synergy-prototype` (Synergy TD — 2D Anime Chibi Tower Defense on Phaser `^4.2.1`, Vite `^6.2.0`, TypeScript).
Primary design reference: `docs/GDD.md`.

## Knowledge Packs (`knowledge/`)

This repository stores verified, ontology-first knowledge packs under `knowledge/<topic>/` built with `design-os-knowledge-builder` (`UKMC.v2`).

### Available Packs
- `knowledge/2d-art-pipeline/` — Industry 2D Game Art Pipeline & Synergy TD Vertical Slice Art Spec:
  - `art-direction-readability.md` (`concept`): Silhouette Black Fill Test, vertical value gradient, environment separation, pose gaps.
  - `animation-pipeline-comparison.md` (`comparison`): Frame-by-frame sprite sheets vs skeletal rigging (Spine / Unity 2D) vs indie hybrid tweens.
  - `webgl-atlas-optimization.md` (`guide`): Texture Atlas packing (`padding >= 2`, `extrude`, `trim`), safe dimensions (`<= 2048px`), PNG-8/WebP sizing, `BootScene` preload, ETC2 alpha blending failure mode.
  - `synergy-td-vertical-slice-art-spec.md` (`decision-record`): Locked Vertical Slice asset specs for Synergy TD Map 1 (Phaser 4 + Anime Chibi).
- `knowledge/modular-sprite-animation/` — Modular 2D Sprite Creation & Part-by-Part Animation Pipeline:
  - `modular-part-anatomy-and-painting.md` (`concept`): Separating body parts onto layers, hidden-area overpaint, rounded joint ends, front/back split, neutral straight pose & resolution headroom.
  - `rigging-pivots-hierarchy-and-draw-order.md` (`guide`): Hip-rooted parent-child hierarchy, anatomical joint pivots (`[0,0]` Container origin), decoupled draw order, runtime part swapping, and lean mesh weights.
  - `part-animation-tooling-comparison.md` (`comparison`): Spine vs Unity/Godot engine rigs vs shallow Phaser Container + Tweens; zero-alpha hidden-part waste & nested Container overhead failure modes.
  - `synergy-td-chibi-part-pipeline-spec.md` (`decision-record`): Locked 6-part Anime Chibi breakdown (`shadow/aura`, `back_cloak`, `body`, `head`, `offhand`, `weapon_arm`) on flat 1-level Phaser 4 Containers + Tweens.

### Mandatory Consultation Rule
Before working on **any** of the following tasks, consult the relevant pack under `knowledge/` first:
1. Writing or refactoring Phaser asset loading (`BootScene`, `this.load.atlas` / `multiatlas`, loading progress UI) → `knowledge/2d-art-pipeline/`.
2. Creating Texture Atlas export scripts, image compression pipelines, or sprite/VFX/UI asset specs → `knowledge/2d-art-pipeline/`.
3. Generating art briefs, sprite prompts, or reviewing visual readability/contrast in combat scenes → `knowledge/2d-art-pipeline/`.
4. Splitting 2D characters into modular body parts, painting joints/layers, rigging pivots/draw order, or implementing part-by-part animations (`Phaser.GameObjects.Container` + `Tweens`) → `knowledge/modular-sprite-animation/`.

### How to Query Efficiently
Do **not** read every file under `knowledge/2d-art-pipeline/` by default. Query `index.json` via the CLI first, then open only the relevant document(s):

```bash
# List all documents and decision records
knowledge-builder query --root knowledge/2d-art-pipeline --fields id,object_type,title

# Find documents/claims related to Phaser 4
knowledge-builder query --root knowledge/2d-art-pipeline --linked-to phaser-4 --fields id,object_type,title

# Inspect verified claims (especially FAILURE_MODE and BENCHMARK)
knowledge-builder query --root knowledge/2d-art-pipeline --object-type claim --fields id,claim_type,title
```

### Non-Negotiable Constraints (from `knowledge/`)
- **Texture Atlases over loose PNGs**: Pack related sprites into atlases with `shape padding >= 2px`, `extrude = 1px`, and `trim` enabled; keep each atlas page `<= 2048x2048` for mobile WebGL safety.
- **BootScene Preloading**: Load shared atlases in a dedicated `BootScene` using Phaser Loader progress events before starting gameplay scenes.
- **ETC2 Alpha Hazard**: Do not enable ETC2 compressed textures with default Phaser premultiplied-alpha blending on semi-transparent sprites without overriding blend mode to straight-alpha.
- **Top-Down Readability**: Keep Map 1 terrain low-saturation/darker value; ensure Hero/Enemy silhouettes pass the 100% zoom Black Fill Test with weapons/props separated from the body and drop shadows grounded beneath units.
- **Vertical Slice Lean Scope**: Use Hybrid animation (1–4 frame 256×256 Anime Chibi sprites + Phaser Tweens) and distinguish 1★/2★/3★ via scale + ground aura/particles instead of drawing 3 separate sprite sets.
- **Modular Part Painting & Overpaint**: When building part-based sprites, paint hidden joint areas with rounded overlapping ends, split front/back cloak or hair layers separately, and draw deformable parts straight and axis-aligned.
- **Shallow Phaser Containers & Visibility**: Keep modular hero rigs to a **flat 1-level** `Phaser.GameObjects.Container` (never deeply nested Containers per joint), and hide unused parts/auras with `setVisible(false)` rather than `alpha = 0`.

### Maintaining & Extending Knowledge Packs
- Never hand-edit `claims/`, `sources/`, `captures.jsonl`, or `index.json`.
- Use the `es-knowledge-forge` skill and `knowledge-builder` CLI (`ingest --freeze`, `run record`, `run exec`, `action ...`, `pack check --recheck`) for any additions, benchmarks, or decision updates.
- If a document body is edited directly, immediately run `knowledge-builder index --root knowledge/<topic>` and `knowledge-builder verify --claims knowledge/<topic>`.
- When superseding an architectural/art decision, create a new `decision-record` and deprecate the old one via `knowledge-builder action deprecate` instead of deleting history.
