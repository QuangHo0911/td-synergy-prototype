# Object Visual Spec — Map 5: Hai Cổng Tuyết Phủ (`map_05`)

> **Object ID:** `map_05` · **Biome:** Biome 2 — Đỉnh Băng Giá (Frostpeak, Frost Resist `-35%`) · **Category:** `prop_environment` · **View Tier:** `3_view_orthographic` · **Symmetry:** `symmetric` · **Board Dimensions:** `860 × 540` (aspect ratio `~1.59:1`)

---

## 1. Art Direction & Dota 2 Readability Rules

- **Art Style:** Stylized tactile tabletop miniature frost diorama on a clean orthographic sheet, voxel-ready chunky beveled geometry, cel-shaded crisp white snow-cap cliffs, translucent cobalt-blue ice portals, frozen turquoise waterfall, and deep glacial blue-slate cliff sides inspired by the Frost Peak island zone.
- **Top-Down Silhouette (`Top / Plan`):** Rectangular `860 × 540` stepped glacier island plinth characterized by symmetrical mirror-balanced twin entrances and exits forming an unmistakable giant diagonal **X-intersection** centered at `(430, 270)` inside a sunken **Octagonal Glacial X-Crossroads Plaza** inlaid with glowing arctic-cyan frost-rune slabs, accented by a **Frozen Turquoise Waterfall** cascading down the front South diorama rim.
- **Value Gradient (Bottom → Top):**
  - **Lower Base (Darkest Grounding):** Recessed Deep Glacial Slate (`#1E2D42`) diorama bedrock footing and shaded cliff undercuts anchoring the miniature island cleanly on pure `#FFFFFF` white.
  - **Mid Body (Balanced Playable Terrain):** Stratified Glacier Cliff Slate (`#263B57`), dark Frost-Pine Evergreen (`#1F4E5F`) groves along the North/South ridges, and clear Packed Frost-Cobble (`#64748B` over `#475569` curbs) forming crisp diagonal X-corridors.
  - **Upper Focal (Brightest Contrast):** Thick beveled Crisp Snow-Shelf White (`#E8F1F8`) upper cliff caps, carved Translucent Glacier Blue (`#3B82F6`) Twin Snowbound Spawn Portals and frozen waterfall cascade, and <= 10% glowing Arctic Cyan (`#38BDF8`) / Pure Ice Flare (`#DFF7FF`) frost-rune slabs at the central plaza and build slots.
- **Areas of Rest:**
  - Broad, clean snow-blanketed plateau quadrants inside the four triangular wedges of the X-intersection hosting the 7 build slots.
  - Smooth, uncluttered frost-cobble road lanes along both diagonal paths (`Cổng Bắc` and `Cổng Nam`).
  - Cleanly terraced glacial slate outer cliff walls flanking the front frozen waterfall.
- **Detail Density Zones:**
  - Sunken Octagonal Glacial X-Crossroads Plaza at `(430, 270)` with beveled translucent ice corner bollards and luminous frost-rune floor slabs.
  - Matching carved-ice Twin Snowbound Spawn Portals on the West edge at `(0, 120)` and `(0, 410)` plus paired frosted Sanctuary Exit Gates at `(860, 130)` and `(860, 410)`.
  - Frozen Turquoise Waterfall spilling off the front (South) diorama cliff rim (`x=390..470, y=500..540`) with frothy snow mist at its base.
  - Stepped North and South border cliffs topped with miniature snow-dusted pines and icicle formations.

---

## 2. Exact Gameplay Geometry & Landmarks (`860 × 540`)

> **Compass & Axis Lock:** West = Left (`x=0`), East = Right (`x=860`), North = Top (`y=0`), South = Bottom (`y=540`).

### Enemy Paths (2 Western Spawns Crossing in Giant Central X-Intersection)
1. **Cổng Bắc (West-Top Spawn → South-East Base Exit):**
   - `(0, 120) → (240, 120) → (430, 270) → (640, 410) → (860, 410)`
2. **Cổng Nam (West-Bottom Spawn → North-East Base Exit):**
   - `(0, 410) → (240, 410) → (430, 270) → (640, 130) → (860, 130)`

### 7 Build Slots (3 Hugging Central X-Crossroads + 4 Flanking)
| Slot | Coordinates `(x, y)` | Tactical Zone & Visual Framing |
| :--- | :---: | :--- |
| **Ô 1** | `(180, 210)` | West-North inner flank tucked beneath `Cổng Bắc` entry stretch |
| **Ô 2** | `(180, 330)` | West-South inner flank tucked above `Cổng Nam` entry stretch |
| **Ô 3 (Tâm)** | `(430, 165)` | North apex overlooking the sunken Octagonal X-Crossroads Plaza |
| **Ô 4 (Tâm)** | `(430, 375)` | South apex overlooking the sunken Octagonal X-Crossroads Plaza |
| **Ô 5 (Tâm)** | `(540, 270)` | East wedge right beside the X-Crossroads hub covering both outgoing diagonals |
| **Ô 6** | `(705, 225)` | East-North flank covering the upper exit lane toward `(860, 130)` |
| **Ô 7** | `(705, 320)` | East-South flank covering the lower exit lane toward `(860, 410)` |

---

## 3. 3-View Orthographic Breakdown

### Front (Elevation)
- **Projection:** Pure orthographic Front (Elevation) looking straight North (from South rim `y=540` toward North rim `y=0`), aligned `1:1` horizontally beneath `Top (Plan)` with West (`x=0`) on the viewer's left and East (`x=860`) on the viewer's right.
- **Foreground Waterfall & Plinth:** Thick stepped `#1E2D42`/`#263B57` glacier slate diorama cliff skirt topped with an overhanging `#E8F1F8` snow lip. Directly centered along the front cliff face (`x=390..470`), the **Frozen Turquoise Waterfall** spills vertically down the cliff wall in sculpted translucent `#3B82F6` ice columns accented with `#38BDF8` luminous flow ridges and a sculpted `#E8F1F8` frozen mist plume at the bottom plinth edge.
- **Midground Landmarks:** On the far left (`x=0`), the foreground South-West **Snowbound Spawn Portal** (`y=410`) and background North-West **Snowbound Spawn Portal** (`y=120`) rise in aligned stepped-ice arch silhouettes. At center (`x=430`), the faceted blue-ice bollards of the Octagonal X-Crossroads Plaza peek crisply above the terrace deck.
- **Background Skyline:** Stepped white snow-capped cliffs along the rear North rim (`y=0..85`) carry dense miniature clusters of snow-dusted dark evergreen pines (`#1F4E5F`), while the twin Eastern frosted sanctuary gate-pillars (`x=860`) close the right edge cleanly.

### Top (Plan)
- **Projection:** Pure top-down orthographic plan (`Y+`) covering the exact `860 × 540` board footprint (`~1.59:1`), West (`x=0`) on left, East (`x=860`) on right, North (`y=0`) at top, South (`y=540`) at bottom.
- **Exact Giant X-Intersection Layout:** Packed frost-cobble roads (`#64748B` with `#475569` curbs) launch from the **Twin Snowbound Spawn Portals** at `(0,120)` and `(0,410)`, run straight east to `(240,120)` and `(240,410)`, angle diagonally inward to cross cleanly at the center `(430,270)` inside the sunken **Octagonal Glacial X-Crossroads Plaza** (inlaid with glowing `#38BDF8`/`#DFF7FF` geometric frost-rune slabs and 8 beveled `#3B82F6` ice corner bollards), and continue diagonally to `(640,410) → (860,410)` and `(640,130) → (860,130)`.
- **Exact 7 Build Slots:** Octagonal frosted stone sockets ringed with `#94A3B8` iron trim and subtle `#38BDF8` rune glows placed cleanly at `Ô 1 (180,210)`, `Ô 2 (180,330)`, `Ô 3 Tâm (430,165)`, `Ô 4 Tâm (430,375)`, `Ô 5 Tâm (540,270)`, `Ô 6 (705,225)`, and `Ô 7 (705,320)` with clear visual margins from the diagonal roads.
- **Diorama Rim & Borders:** Stepped white snow-capped border cliffs (`#E8F1F8`) lined with `#1F4E5F` miniature snow-pines frame the top (`y=0..75`) and bottom (`y=465..540`) edges; a frozen icy stream feeds out from beneath the South snow shelf at `(430,510..540)` to spill over the front rim as the Frozen Turquoise Waterfall.

### Side / End (Profile)
- **Projection:** Pure orthographic East-end profile looking straight West (from `x=860` toward `x=0`), showing the exact `540`-unit board depth with the South rim (`y=540`) on the viewer's left and the North rim (`y=0`) on the viewer's right, matching `Front (Elevation)` heights `1:1`.
- **Symmetrical Twin-Portal Framing:** Both Eastern frosted sanctuary gate-arches stand clearly in balanced head-on profile at `y=410` (viewer's left) and `y=130` (viewer's right), echoing the taller carved-ice Twin Snowbound Spawn Portals visible along the far western horizon.
- **Waterfall Protrusion & Cliff Relief:** On the far left edge (South rim `y=540`), the sculpted **Frozen Turquoise Waterfall** (`#3B82F6`/`#38BDF8`) juts slightly outward in crisp cascading side-profile down the `#263B57` cliff wall to the `#1E2D42` base plinth. Stepped white snow-capped cliffs and miniature `#1F4E5F` snow-pines frame both South (left) and North (right) margins symmetrically around the slightly recessed central plateau (`y=270`).

---

## 4. Structure & Companion Policy

- **Head / Upper Crown:** Twin carved-ice Snowbound Spawn Portals (`x=0, y=120 & y=410`), paired East Sanctuary gate-pillars, stepped snow-capped border cliffs, and snow-dusted evergreen pine crowns.
- **Body / Playable Plateau:** `860 × 540` board featuring the diagonal X-intersection frost-cobble roads, central sunken Octagonal Glacial X-Crossroads Plaza with glowing frost-rune slabs, and 7 octagonal build pedestals.
- **Base / Plinth:** Chunky beveled tabletop diorama plinth in Deep Glacial Slate (`#1E2D42`) and Glacier Cliff Slate (`#263B57`), highlighted on the front South face by the Frozen Turquoise Waterfall cascade.
- **Handheld Weapon / Companions / Variants:** None (`hasHandheldWeapon: false`, `projectile.included: false`, `effect.included: false`, `variants: []`).

---

## 5. Color Palette (Biome 2 Frostpeak — 60–30–10 Discipline)

| Role | Name | HEX | Surface | Ratio / Usage |
| :--- | :--- | :---: | :---: | :--- |
| `rest_base` | Deep Glacial Slate | `#1E2D42` | `matte` | ~18% — Grounded plinth bedrock base, cliff undercuts, recessed plaza rim shadows |
| `rest_mid` | Glacier Cliff Slate | `#263B57` | `matte` | ~16% — Beveled stepped cliff walls, portal plinth masonry, shaded borders |
| `rest_mid` | Recessed Road Basalt | `#475569` | `matte` | ~8% — Road curbing, octagonal plaza sunken paving joints, stone dividers |
| `rest_mid` | Packed Frost-Cobble | `#64748B` | `matte` | ~10% — Diagonal X-intersection road flagstones (`Cổng Bắc` & `Cổng Nam`) |
| `rest_highlight` | Crisp Snow-Shelf White | `#E8F1F8` | `matte` | ~18% — Thick snow caps on cliffs, portal snow drifts, waterfall base mist, pine snow |
| `primary` | Translucent Glacier Blue | `#3B82F6` | `matte` | ~13% — Carved-ice Twin Spawn Portals, octagonal plaza ice bollards, frozen waterfall body |
| `secondary` | Frost-Pine Evergreen | `#1F4E5F` | `matte` | ~7% — Miniature snow-dusted evergreen pine trees on North and South cliffs |
| `metal` | Frosted Iron-Silver | `#94A3B8` | `metal` | ~3% — 7 build-slot iron socket rings, portal arch trim, rune frame inlays |
| `emissive_accent` | Arctic Cyan Crystal | `#38BDF8` | `emissive` | ~5% — Central X-plaza frost-rune slabs, waterfall ice highlights, build-slot runes |
| `emissive_core` | Pure Ice Flare | `#DFF7FF` | `emissive` | ~2% — Center rune keystone of the X-plaza and portal crest highlights |

---

## 6. Turnaround Sheet Plan (`spec-to-orthographic-sheet`)

- **Output Sheet:** `map_05_3view.jpg` (`16:9`, pure `#FFFFFF` white background, zero perspective distortion, dashed technical alignment guides linking `Front (Elevation)`, `Top (Plan)`, and `Side / End (Profile)`).
