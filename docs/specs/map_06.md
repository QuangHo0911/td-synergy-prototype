# Object Visual Spec — Map 6: Đỉnh Phong Bão Tuyết (`map_06`)

> **Object ID:** `map_06` · **Biome:** Biome 2 — Đỉnh Băng Giá (Frostpeak Final Exam, Frost Resist `-35%`) · **Category:** `prop_environment` · **View Tier:** `3_view_orthographic` · **Symmetry:** `symmetric` · **Board Dimensions:** `860 × 540` (aspect ratio `~1.59:1`)

---

## 1. Art Direction & Dota 2 Readability Rules

- **Art Style:** Stylized tactile tabletop miniature frost-fortress diorama on a clean orthographic sheet, voxel-ready chunky beveled blocks, cel-shaded snow-draped ledges, stepped translucent cobalt-blue ice fortress masonry, and glowing arctic-cyan crystal spires directly inspired by the upper-left **Tiered Translucent Blue Ice Crystal Keep** of the diorama reference.
- **Top-Down Silhouette (`Top / Plan`):** Grand `860 × 540` wind-swept glacier summit island divided longitudinally across 65% of its length by a raised central **Glacier Ice-Wall Spine** separating two long parallel snow terraces (`Lane A` North and `Lane B` South), culminating at the Eastern **Ice-Crown Fortress Spire** guarding the single merged Base choke at `(860, 270)`.
- **Value Gradient (Bottom → Top):**
  - **Lower Base (Darkest Grounding):** Steep, chunky Deep Glacial Slate (`#1E2D42`) diorama bedrock plinth and deep cliff overhangs grounding the high-altitude summit cleanly on pure `#FFFFFF` white.
  - **Mid Body (Balanced Playable Terrain):** Stratified Glacier Cliff Slate (`#263B57`), jagged weathered summit boulders, dark Frost-Pine Evergreen (`#1F4E5F`) windbreak clusters, and bold twin parallel Packed Frost-Cobble corridors (`#64748B` over `#475569` curbs).
  - **Upper Focal (Brightest Contrast):** Thick Crisp Snow-Shelf White (`#E8F1F8`) fortress terraces, stepped Translucent Glacier Blue (`#3B82F6`) ice-crystal wall blocks and Eastern Ice-Crown Keep tiers, crowned by <= 10% glowing Arctic Cyan (`#38BDF8`) / Pure Ice Flare (`#DFF7FF`) crystal spires and arcane frost braziers.
- **Areas of Rest:**
  - Broad, clean snow-swept defensive terraces along the inner flanks of `Lane A` (`Ô 1–3`) and `Lane B` (`Ô 4–6`).
  - Long, straight, uncluttered parallel packed frost-cobble lanes running `640` units cleanly from West to East.
  - Broad beveled glacial slate lower plinth cliffs along the outer island drop-off.
- **Detail Density Zones:**
  - Raised Central **Glacier Ice-Wall Spine** (`x=70..590, y=240..300`) built of stepped snow-capped slate masonry and translucent faceted blue-ice crystal blocks dividing `Lane A` and `Lane B`.
  - Monumental Eastern **Ice-Crown Fortress Spire** at `(860, 270)` modeled after a tiered translucent blue ice crystal keep with stacked snow-trimmed battlements and a faceted glowing cyan crystal crown.
  - Twin Western Blizzard Spawn Gates at `(0, 125)` and `(0, 415)` plus forged iron-silver **glowing frost braziers** (`#94A3B8` bowls with `#38BDF8`/`#DFF7FF` arcane frost-flame) flanking the spawn arches, merge gate `(640, 270)`, and outer summit corners.

---

## 2. Exact Gameplay Geometry & Landmarks (`860 × 540`)

> **Compass & Axis Lock:** West = Left (`x=0`), East = Right (`x=860`), North = Top (`y=0`), South = Bottom (`y=540`).

### Enemy Paths (2 Parallel Independent Spawn Lanes Merging Right Before Base)
1. **Lane A (Bắc / North Parallel Terrace):**
   - `(0, 125) → (640, 125) → (640, 270) → (860, 270)`
2. **Lane B (Nam / South Parallel Terrace):**
   - `(0, 415) → (640, 415) → (640, 270) → (860, 270)`

### 7 Build Slots (3 Lane A + 3 Lane B + 1 Final Choke)
| Slot | Coordinates `(x, y)` | Tactical Zone & Visual Framing |
| :--- | :---: | :--- |
| **Ô 1 (A)** | `(200, 200)` | West Lane A snow terrace perched north of the central Glacier Ice-Wall Spine |
| **Ô 2 (A)** | `(400, 200)` | Mid Lane A snow terrace facing the central Glacier Ice-Wall Spine |
| **Ô 3 (A)** | `(560, 200)` | East Lane A corner terrace overlooking the `90°` South turn at `(640, 125)` |
| **Ô 4 (B)** | `(200, 340)` | West Lane B snow terrace perched south of the central Glacier Ice-Wall Spine |
| **Ô 5 (B)** | `(400, 340)` | Mid Lane B snow terrace facing the central Glacier Ice-Wall Spine |
| **Ô 6 (B)** | `(560, 340)` | East Lane B corner terrace overlooking the `90°` North turn at `(640, 415)` |
| **Ô 7 (Chốt)** | `(740, 200)` | Final elevated bastion overlooking the merged `(640, 270) → (860, 270)` fortress choke |

---

## 3. 3-View Orthographic Breakdown

### Front (Elevation)
- **Projection:** Pure orthographic Front (Elevation) looking straight North (from South rim `y=540` toward North rim `y=0`), horizontally aligned `1:1` beneath `Top (Plan)` with West (`x=0`) on the viewer's left and East (`x=860`) on the viewer's right.
- **Lower Plinth & Jagged Summit Rim:** Steep chunked tabletop base in Deep Glacial Slate (`#1E2D42`) and stratified Glacier Cliff Slate (`#263B57`) capped by wind-carved `#E8F1F8` snow overhangs, flanked by jagged glacier boulders (`#263B57`/`#64748B`), low wind-bent frost pines (`#1F4E5F`), and forged `#94A3B8` frost braziers glowing `#38BDF8` along the South terrace rim.
- **Midground Ice-Wall Spine:** Spanning cleanly from `x=70` to `x=590` down the board's midline, the raised **Glacier Ice-Wall Spine** rises in stepped battlements of translucent faceted `#3B82F6` cobalt-blue ice blocks and crisp `#E8F1F8` snow caps, creating an unmistakable central architectural crest between the twin Western Blizzard Spawn Gates (`x=0`) and the eastern merge gate (`x=640`).
- **Hero Focal Crown (East Ice-Crown Fortress Spire):** Dominating the right skyline at `x=860`, the stepped multi-tier **Ice-Crown Fortress Spire** climbs in three concentric beveled tiers—thick `#E8F1F8` snow-draped base bastions supporting stacked translucent `#3B82F6` blue-ice keep walls, topped by an asymmetric cluster of gleaming `#38BDF8`/`#DFF7FF` crystal spires directly echoing the reference Frost Peak Keep.

### Top (Plan)
- **Projection:** Pure top-down orthographic plan (`Y+`) covering the exact `860 × 540` board footprint (`~1.59:1`), West (`x=0`) on left, East (`x=860`) on right, North (`y=0`) at top, South (`y=540`) at bottom.
- **Exact Parallel Dual-Lane Layout:** Two long straight `#64748B`/`#475569` frost-cobble roads launch from the twin Western Blizzard Spawn Gates at `(0,125)` (`Lane A`) and `(0,415)` (`Lane B`), run parallel for `640` units to `(640,125)` and `(640,415)`, turn sharply `90°` inward to converge at the brazier-flanked merge gate `(640,270)`, and march east as a single final choke into the **Ice-Crown Fortress Spire** gate at `(860,270)`.
- **Central Glacier Ice-Wall Spine & Exact 7 Build Slots:** Between `x=70..590, y=240..300`, the raised faceted `#3B82F6`/`#E8F1F8` **Glacier Ice-Wall Spine** cleanly separates the two parallel terraces. All 7 octagonal tower build pedestals (`#94A3B8` iron rings with `#38BDF8` frost-rune inlays) sit cleanly unobstructed at `Ô 1 A (200,200)`, `Ô 2 A (400,200)`, `Ô 3 A (560,200)`, `Ô 4 B (200,340)`, `Ô 5 B (400,340)`, `Ô 6 B (560,340)`, and `Ô 7 Chốt (740,200)`.
- **Summit Framing:** Outer North (`y=0..80`) and South (`y=460..540`) margins showcase stepped white snow shelves (`#E8F1F8`), angular glacier boulders, dark frost pines (`#1F4E5F`), and symmetrically placed glowing frost braziers lighting the summit perimeter and the merge junction.

### Side / End (Profile)
- **Projection:** Pure orthographic East-end profile looking straight West (from `x=860` toward `x=0`), showing the exact `540`-unit board depth with the South rim (`y=540`) on the viewer's left and the North rim (`y=0`) on the viewer's right, matching `Front (Elevation)` heights `1:1`.
- **Foreground Hero Silhouette (Ice-Crown Fortress Spire):** Centered squarely at `y=270`, the monumental **Ice-Crown Fortress Spire** displays its full head-on stepped silhouette: wide `#263B57`/`#E8F1F8` fortified base gate arch, middle tier of translucent faceted `#3B82F6` cobalt-blue ice fortress blocks wrapped in thick beveled snow drifts, and upper crown of jagged `#38BDF8`/`#DFF7FF` crystal spires rising symmetrically above the central axis.
- **Symmetrical Twin-Lane Terrace Cross-Section:** Flanking the central fortress axis cleanly on viewer's left (`Lane B`, South `y=270..540`) and viewer's right (`Lane A`, North `y=0..270`), the two wind-swept snow terraces extend symmetrically to the outer jagged glacier boulders, miniature `#1F4E5F` frost pines, and glowing `#38BDF8` frost braziers perched on the beveled `#1E2D42`/`#263B57` tabletop plinth.

---

## 4. Structure & Companion Policy

- **Head / Upper Crown:** Multi-tiered translucent blue-ice **Ice-Crown Fortress Spire** (`x=860, y=270`), crystal-crested central **Glacier Ice-Wall Spine**, glowing frost braziers, and snow-draped outer pine crowns.
- **Body / Playable Plateau:** `860 × 540` wind-swept twin snow terraces carved with parallel `Lane A` and `Lane B` frost-cobble roads merging at `(640, 270)`, twin Western Blizzard Spawn Gates, jagged glacier boulders, and 7 octagonal tower pedestals.
- **Base / Plinth:** Steep chunky tabletop summit plinth in Deep Glacial Slate (`#1E2D42`) and stratified Glacier Cliff Slate (`#263B57`) capped by wind-carved overhanging snow shelves (`#E8F1F8`).
- **Handheld Weapon / Companions / Variants:** None (`hasHandheldWeapon: false`, `projectile.included: false`, `effect.included: false`, `variants: []`).

---

## 5. Color Palette (Biome 2 Frostpeak — 60–30–10 Discipline)

| Role | Name | HEX | Surface | Ratio / Usage |
| :--- | :--- | :---: | :---: | :--- |
| `rest_base` | Deep Glacial Slate | `#1E2D42` | `matte` | ~18% — Grounded summit plinth footing, steep cliff undercuts, deep boulder crevices |
| `rest_mid` | Glacier Cliff Slate | `#263B57` | `matte` | ~15% — Stratified cliff walls, fortress masonry base, jagged summit boulders |
| `rest_mid` | Recessed Road Basalt | `#475569` | `matte` | ~8% — Road curbs, stone merge gate threshold, cobble mortar lines |
| `rest_mid` | Packed Frost-Cobble | `#64748B` | `matte` | ~10% — Parallel `Lane A`, `Lane B`, and final choke road flagstones |
| `rest_highlight` | Crisp Snow-Shelf White | `#E8F1F8` | `matte` | ~18% — Wind-swept snow terraces, tiered fortress snow ledges, spine caps |
| `primary` | Translucent Glacier Blue | `#3B82F6` | `matte` | ~15% — Tiered Ice-Crown Fortress Keep blocks and central Glacier Ice-Wall Spine |
| `secondary` | Frost-Pine Evergreen | `#1F4E5F` | `matte` | ~6% — Wind-swept snow-dusted evergreen pine clusters along outer borders |
| `metal` | Frosted Iron-Silver | `#94A3B8` | `metal` | ~3% — Frost brazier bowls, 7 build-slot socket frames, fortress gate trim |
| `emissive_accent` | Arctic Cyan Crystal | `#38BDF8` | `emissive` | ~5% — Ice-Crown crystal spires, frost brazier flames, spine accents, slot runes |
| `emissive_core` | Pure Ice Flare | `#DFF7FF` | `emissive` | ~2% — Highest luminance crystal crown peaks and arcane frost brazier cores |

---

## 6. Turnaround Sheet Plan (`spec-to-orthographic-sheet`)

- **Output Sheet:** `map_06_3view.jpg` (`16:9`, pure `#FFFFFF` white background, zero perspective distortion, dashed technical alignment guides linking `Front (Elevation)`, `Top (Plan)`, and `Side / End (Profile)`).
