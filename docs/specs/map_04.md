# Object Visual Spec — Map 4: Hẻm Núi Chia Đôi (`map_04`)

> **Object ID:** `map_04` · **Biome:** Biome 2 — Đỉnh Băng Giá (Frostpeak, Frost Resist `-35%`) · **Category:** `prop_environment` · **View Tier:** `3_view_orthographic` · **Symmetry:** `symmetric` · **Board Dimensions:** `860 × 540` (aspect ratio `~1.59:1`)

---

## 1. Art Direction & Dota 2 Readability Rules

- **Art Style:** Stylized tactile tabletop miniature frost diorama on a clean orthographic sheet, voxel-ready chunky beveled geometry, cel-shaded crisp snow shelves, translucent faceted cobalt-blue ice blocks, and deep glacial slate cliffs inspired by the Frost Peak crystal ridge.
- **Top-Down Silhouette (`Top / Plan`):** Rectangular `860 × 540` stepped glacial island plinth with notched snow-cap corners and jagged icicle fringes; instantly recognizable by a single Western Spawn Archway (`x=0, y=260`) forking into an asymmetric short North high-ridge route (`Nhánh Bắc`) and a longer winding South canyon route (`Nhánh Nam`) separated by a dark, crystal-rimmed central **Glacial Fissure / Ice Chasm**, reuniting at `(660,270)` before the Eastern **Frost-Plated Sanctuary Citadel Gate** (`x=860, y=270`).
- **Value Gradient (Bottom → Top):**
  - **Lower Base (Darkest Grounding):** Recessed tabletop bedrock skirt and deep chasm walls in Deep Glacial Slate (`#1E2D42`) anchoring the diorama cleanly against the pure white sheet background (`#FFFFFF`).
  - **Mid Body (Balanced Playable Terrain):** Stepped beveled Glacier Cliff Slate (`#263B57`), dark frost-pine clusters (`#1F4E5F`), and high-readability Packed Frost-Cobble pathways (`#64748B` pavers over `#475569` mortar joints) so enemies and towers never blend into the terrain.
  - **Upper Focal (Brightest Contrast):** Thick overhanging Crisp Snow-Shelf White caps (`#E8F1F8`), Translucent Glacier Blue faceted crystal spires (`#3B82F6`), and <= 10% glowing Arctic Cyan (`#38BDF8`) / Pure Ice Flare (`#DFF7FF`) rune inlays on build slots, chasm glow, and citadel keystone.
- **Areas of Rest:**
  - Clean, smooth snow-dusted plateau terraces around the 6 build slots (`Ô 1` through `Ô 6`).
  - Uniform, uncluttered packed frost-cobble road bands along `Nhánh Bắc` and `Nhánh Nam`.
  - Broad, cleanly faceted glacial slate cliff panels along the lower diorama plinth.
- **Detail Density Zones:**
  - Western Frosted Spawn Archway (`x=0, y=260`) and the directional carved-stone fork pillar at `(180,260)`.
  - Central sunken Glacial Fissure (`x=240..610, y=235..285`) lined with angled translucent ice teeth and glowing rift veins.
  - Eastern multi-tiered Frost-Plated Sanctuary Citadel Gate (`x=860, y=270`).
  - Outer North/South stepped snow ledges studded with icicle clusters and snow-dusted evergreen pines.

---

## 2. Exact Gameplay Geometry & Landmarks (`860 × 540`)

> **Compass & Axis Lock:** West = Left (`x=0`), East = Right (`x=860`), North = Top (`y=0`), South = Bottom (`y=540`).

### Enemy Paths (1 Spawn Left → 2 Branches → 1 Merged Base Right)
1. **Nhánh Bắc (North Branch — shorter, faster high-ridge route):**
   - `(0, 260) → (180, 260) → (180, 125) → (660, 125) → (660, 270) → (860, 270)`
2. **Nhánh Nam (South Branch — longer, winding lower canyon route):**
   - `(0, 260) → (180, 260) → (180, 420) → (430, 420) → (430, 310) → (660, 310) → (660, 270) → (860, 270)`

### 6 Build Slots (Octagonal Frosted Stone Pedestals with `#94A3B8` Iron Ring & `#38BDF8` Rune)
| Slot | Coordinates `(x, y)` | Tactical Zone & Visual Framing |
| :--- | :---: | :--- |
| **Ô 1 (Bắc)** | `(310, 195)` | North canyon rim overlooking `Nhánh Bắc` straightaway, perched just north of the central chasm lip |
| **Ô 2 (Bắc)** | `(525, 195)` | East-North ridge covering `Nhánh Bắc` approach toward the eastern merge |
| **Ô 3 (Nam)** | `(295, 345)` | South inner plateau shelf framed inside the `Nhánh Nam` rectangular bend |
| **Ô 4 (Nam)** | `(535, 380)` | South-East terrace flanking the `Nhánh Nam` horizontal return leg |
| **Ô 5 (Giao)** | `(660, 195)` | North confluence overlook positioned directly above the `(660, 270)` merge choke |
| **Ô 6 (Giao)** | `(750, 345)` | Final South-East bastion guarding the merged `(660, 270) → (860, 270)` citadel approach |

---

## 3. 3-View Orthographic Breakdown

### Front (Elevation)
- **Projection:** Pure orthographic elevation looking straight North (from South rim `y=540` toward North rim `y=0`), horizontally aligned `1:1` beneath `Top (Plan)` with West (`x=0`) on the viewer's left and East (`x=860`) on the viewer's right.
- **Lower Plinth & Cliff Skirt:** Thick chunked tabletop base (`#1E2D42` recessed bottom footing rising into `#263B57` beveled slate cliff strata) capped with a pillowy overhanging `#E8F1F8` snow shelf along the foreground South rim, accented by protruding translucent `#3B82F6` icicle fangs and a frozen cyan ice trickle near `x=430`.
- **Midground Skyline:** On the far left (`x=0`), the arched frosted stone Western Spawn Gate rises in crisp profile; near `x=180`, the carved stone fork signpost stands cleanly above the split. Across the center (`x=240..610`), angled blue-ice chasm crystals (`#3B82F6`/`#38BDF8`) peek above the canyon rim between the stepped snow shelves of the South foreground and slightly elevated North background terrace.
- **Upper Focal Silhouette:** Clusters of miniature snow-draped evergreen frost pines (`#1F4E5F` with `#E8F1F8` snow crowns) frame the North ridge behind the board, while on the far right (`x=860`) the taller **Frost-Plated Sanctuary Citadel Gate** anchors the eastern skyline with stepped snow-capped towers, translucent cobalt-blue ice buttresses, and a glowing `#38BDF8`/`#DFF7FF` arcane rune arch.

### Top (Plan)
- **Projection:** Pure top-down orthographic plan (`Y+`) covering the exact `860 × 540` board footprint (`~1.59:1`), West (`x=0`) on left, East (`x=860`) on right, North (`y=0`) at top, South (`y=540`) at bottom.
- **Exact Path & Fork Layout:** Carved `#64748B` frost-cobble road with `#475569` recessed joint lines enters from the single Western Spawn Archway at `(0,260)`, reaches the stone fork marker at `(180,260)`, splits sharply North to `(180,125) → (660,125) → (660,270)` (`Nhánh Bắc`) and South to `(180,420) → (430,420) → (430,310) → (660,310) → (660,270)` (`Nhánh Nam`), then merges straight east into the Sanctuary Citadel Gate at `(860,270)`.
- **Exact Build Slots:** All 6 octagonal stone-and-iron tower pads appear crisp, unobstructed, and evenly scaled at `Ô 1 (310,195)`, `Ô 2 (525,195)`, `Ô 3 (295,345)`, `Ô 4 (535,380)`, `Ô 5 (660,195)`, and `Ô 6 (750,345)`, each ringed with `#94A3B8` metal trim and subtle `#38BDF8` frost-rune etching.
- **Diorama Landmarks & Perimeter:** Between `(240..610, 235..285)`, the sunken dark **Glacial Fissure / Ice Chasm** cleanly divides the North ridge from the South canyon with jagged translucent `#3B82F6` ice shelves and a thin `#38BDF8` glowing floor fissure. Outer North (`y=0..85`) and South (`y=460..540`) borders feature stepped `#E8F1F8` snow ledges, protruding icicle spires, and grouped miniature `#1F4E5F` snow-pines.

### Side / End (Profile)
- **Projection:** Pure orthographic East-end profile looking straight West (from `x=860` toward `x=0`), showing the exact `540`-unit board depth with the South rim (`y=540`) on the viewer's left and the North rim (`y=0`) on the viewer's right, matching the exact vertical elevation heights of `Front (Elevation)`.
- **Foreground Focal (East Citadel):** Centered at `y=270`, the **Frost-Plated Sanctuary Citadel Gate** stands cleanly in head-on symmetrical profile—twin stepped slate-and-snow towers (`#263B57`/`#E8F1F8`) armored with faceted translucent `#3B82F6` ice plates flanking a glowing `#38BDF8` recessed portal arch.
- **Cross-Section Terrain Relief:** To the viewer's left (South half, `y=270..540`), the diorama steps down slightly into the winding `Nhánh Nam` canyon terrace framed by overhanging snow lips and South-rim icicle spires; to the viewer's right (North half, `y=0..270`), the plateau rises slightly onto the crisp `Nhánh Bắc` high snow ridge topped with snow-dusted evergreen pines (`#1F4E5F`).
- **Base Continuity:** The entire `540`-unit profile rests on the same beveled `#1E2D42`/`#263B57` layered tabletop plinth skirt with matching vertical thickness and snow-cap overhang as `Front (Elevation)`.

---

## 4. Structure & Companion Policy

- **Head / Upper Crown:** Snow-capped citadel gatehouse towers (`x=860, y=270`), outer ridge crystal spires, snow-draped pine crowns, and elevated North rim ledges.
- **Body / Playable Plateau:** `860 × 540` carved frost-cobble road network (`Nhánh Bắc` + `Nhánh Nam`), central sunken Glacial Fissure, directional fork stone, and 6 octagonal tower build pedestals.
- **Base / Plinth:** Chunky beveled tabletop diorama block with dark `#1E2D42` recessed footing and `#263B57` stratified glacier cliff walls.
- **Handheld Weapon / Companions / Variants:** None (`hasHandheldWeapon: false`, `projectile.included: false`, `effect.included: false`, `variants: []`).

---

## 5. Color Palette (Biome 2 Frostpeak — 60–30–10 Discipline)

| Role | Name | HEX | Surface | Ratio / Usage |
| :--- | :--- | :---: | :---: | :--- |
| `rest_base` | Deep Glacial Slate | `#1E2D42` | `matte` | ~18% — Grounded plinth footing, deep chasm shadows, cliff undercuts |
| `rest_mid` | Glacier Cliff Slate | `#263B57` | `matte` | ~16% — Beveled cliff walls, fortress masonry base, shaded terrain |
| `rest_mid` | Recessed Road Basalt | `#475569` | `matte` | ~8% — Road curbing, cobble mortar joints, shadow paving |
| `rest_mid` | Packed Frost-Cobble | `#64748B` | `matte` | ~10% — Main playable road flagstones along `Nhánh Bắc` and `Nhánh Nam` |
| `rest_highlight` | Crisp Snow-Shelf White | `#E8F1F8` | `matte` | ~18% — Thick overhanging snow caps, terrace decks, pine snow drifts |
| `primary` | Translucent Glacier Blue | `#3B82F6` | `matte` | ~14% — Faceted ice fortress blocks, chasm teeth, outer icicle spires |
| `secondary` | Frost-Pine Evergreen | `#1F4E5F` | `matte` | ~7% — Miniature snow-dusted evergreen pine clusters along borders |
| `metal` | Frosted Iron-Silver | `#94A3B8` | `metal` | ~3% — Build-slot socket rings, spawn-gate brackets, citadel trim |
| `emissive_accent` | Arctic Cyan Crystal | `#38BDF8` | `emissive` | ~4% — Build-slot frost runes, chasm rift glow, spawn/base portal runes |
| `emissive_core` | Pure Ice Flare | `#DFF7FF` | `emissive` | ~2% — High-contrast inner core of citadel keystone and crystal peaks |

---

## 6. Turnaround Sheet Plan (`spec-to-orthographic-sheet`)

- **Output Sheet:** `map_04_3view.jpg` (`16:9`, pure `#FFFFFF` white background, zero perspective distortion, dashed technical alignment guides linking `Front (Elevation)`, `Top (Plan)`, and `Side / End (Profile)`).
