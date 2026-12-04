# Synergy TD — Agent Workspace Rules

Project: `td-synergy-prototype` (Synergy TD — 3D Pixel / Voxel Tower Defense on Three.js, WebGL2, Vite `^6.2.0`, TypeScript `7+`).
Primary design reference: `docs/GDD.md`.

## Knowledge Packs (`knowledge/`)

This repository stores verified, ontology-first knowledge packs under `knowledge/<topic>/` built with `design-os-knowledge-builder` (`UKMC.v2`).

### Maintaining & Extending Knowledge Packs
- Never hand-edit `claims/`, `sources/`, `captures.jsonl`, or `index.json`.
- Use the `es-knowledge-forge` skill and `knowledge-builder` CLI (`ingest --freeze`, `run record`, `run exec`, `action ...`, `pack check --recheck`) for any additions, benchmarks, or decision updates.
- If a document body is edited directly, immediately run `knowledge-builder index --root knowledge/<topic>` and `knowledge-builder verify --claims knowledge/<topic>`.
- When superseding an architectural/art decision, create a new `decision-record` and deprecate the old one via `knowledge-builder action deprecate` instead of deleting history.
