# Object Visual Spec — Map 10: Thành Cổ Sấm Sét (`map_10`)

> **Biome:** 4. Thành Cổ Sấm Sét (Thunder Citadel — Grand Finale) · **Category:** `prop_environment` · **View Tier:** `3_view_orthographic` · **Symmetry:** `symmetric` · **Board Footprint:** `860 × 540` (~1.59:1)

## 1. Art Direction & Tabletop Diorama Concept
- **Art Style:** Stylized tabletop miniature voxel-ready Tower Defense diorama, crisp dark-ink cel-shading, faceted royal purple-basalt citadel terraces, high-contrast metallic gold & luminous cyan-gold energy accents on pure white `#FFFFFF` background.
- **Reference Anchor:** Directly inspired by the upper-right **Purple Rocky Citadel with Golden Tesla Coil Dome** in Ref 1 — chunky stepped royal obsidian-violet basalt cliff blocks (`#342854`, `#241C3B`), recessed dark metallic electric conduit pipes embedded along the castle foundations, miniature gold-capped lightning rods framing symmetrical citadel ramparts, and a towering **Arcane Golden Tesla Turbine / Sanctuary Spire** (`#FACC15` / `#D4A017`) enclosed beneath a radiant translucent pale-cyan crystalline energy dome (`#BAE6FD`) crowning the Eastern Grand Gate Plaza.
- **Silhouette Summary:** Grand symmetrical purple-basalt fortress diorama (`860 × 540`, ~1.59:1) with twin mirrored stepped lavender-slate grand causeways (`Cánh Trái` North Wing & `Cánh Phải` South Wing) sweeping inward from twin Western Storm Portals to merge at the Grand Gate Plaza `(640, 270) → (860, 270)`; crowned at the Eastern citadel crest by the unmistakable **Arcane Golden Tesla Turbine under its translucent Electric Cyan-White Energy Dome**, and anchored in the central courtyard by the glowing golden-violet **Ô 7 (Thánh Điện)** `+15% DMG` Sanctum Dais amid 8 maximum tactical build slots.
- **Value Gradient (Bottom → Top):**
  - **Lower Base (Darkest):** Grounded Deep Indigo Stone (`#241C3B`) stepped fortress foundation and recessed dark metal electric conduit troughs (`#4C4469`).
  - **Mid Body (Balanced Rest):** Royal Obsidian-Violet (`#342854`) stepped cliff terraces and smooth Weathered Lavender-Slate (`#645A85`) symmetrical grand causeways giving clear, uncluttered reading zones for 8 heroes and massive finale waves.
  - **Upper Focal (Brightest):** Polished Brass-Gold (`#D4A017`) trim & miniature lightning-rod tips, radiant **Lightning-Gold (`#FACC15`)** Tesla turbine fins, the blazing **Sanctum Sigil Gold (`#FDE047`)** **Ô 7 (Thánh Điện)** `+15% DMG` central dais, and the luminous **Electric Cyan-White (`#BAE6FD`)** crystalline energy dome halo over the Eastern Base Sanctuary Spire.
- **Areas of Rest:** Broad matte Deep Indigo Stone (`#241C3B`) and Royal Obsidian-Violet (`#342854`) symmetrical inner bastion courtyards, plus smooth flat Weathered Lavender-Slate (`#645A85`) grand causeway flagstones.
- **Detail Density Zones:** Twin Western Storm Gate Portals with miniature brass lightning rods, the central symmetrical courtyard housing **Ô 3 (Giữa)** and the ornate glowing **Ô 7 (Thánh Điện)** `+15% DMG` Sanctum Dais at `(565, 270)`, stepped electric conduit channels along the castle plinth, and the iconic Eastern **Grand Gate Plaza & Golden Tesla Turbine Sanctuary Dome** at `(860, 270)`.

## 2. Gameplay Geometry & Coordinate Lock (`860 × 540`)
- **Orientation Convention:** `X = 0` is **West (Left)** → `X = 860` is **East (Right)**; `Y = 0` is **North (Top in Plan / Rear in Front Elevation)** → `Y = 540` is **South (Bottom in Plan / Front Cliff Face in Front Elevation)**.
- **Enemy Paths (2 Mirrored Symmetrical Western Arcs → Merge at Grand Gate Plaza `(640, 270)` → Base Citadel `(860, 270)`):**
  - **Cánh Trái (North Wing):** `(0, 100)` → `(310, 100)` → `(310, 205)` → `(560, 205)` → `(640, 270)` → `(860, 270)`.
  - **Cánh Phải (South Wing):** `(0, 440)` → `(310, 440)` → `(310, 335)` → `(560, 335)` → `(640, 270)` → `(860, 270)`.
- **8 Build Slots (MAX 8 Slots: 7 Standard Citadel Pads + 1 SPECIAL CENTRAL BOOST SLOT):**
  | Slot | Coordinate `(X, Y)` | Boost | Visual Pedestal Spec |
  | :--- | :---: | :---: | :--- |
  | **Ô 1 (Trái)** | `(185, 175)` | Standard | Symmetrical octagonal lavender-slate citadel pad (`#645A85`) bordered with Citadel Slate Iron (`#4C4469`) and subtle Polished Brass-Gold (`#D4A017`) corner chevrons inside the North-West wing bend. |
  | **Ô 2 (Trái)** | `(425, 130)` | Standard | Standard brass-trimmed octagonal citadel pad overlooking the upper North Wing terrace. |
  | **Ô 3 (Giữa)** | `(430, 270)` | Standard | Standard brass-trimmed octagonal citadel pad centered on the symmetrical West-Central courtyard spine. |
  | **Ô 4 (Phải)** | `(185, 365)` | Standard | Exact South mirror of Ô 1 inside the South-West wing bend. |
  | **Ô 5 (Phải)** | `(425, 410)` | Standard | Exact South mirror of Ô 2 overlooking the lower South Wing terrace. |
  | **Ô 6 (Cổng)** | `(645, 185)` | Standard | Standard brass-trimmed octagonal gate-guard pad flanking the North side of the Grand Gate Plaza merge. |
  | **Ô 7 (Thánh Điện)** | `(565, 270)` | **`+15% DMG`** | **SPECIAL CENTRAL BOOST PEDESTAL:** Raised ornate golden-violet octagonal **Sanctum Dais** rimmed in Polished Brass-Gold (`#D4A017`), floored in Deep Indigo Stone (`#241C3B`) inlaid with radiant **`#FDE047` / `#FACC15` lightning-bolt sanctum sigils** and 4 miniature corner brass-and-cyan (`#BAE6FD`) arc pylons commanding the exact heart of the citadel! |
  | **Ô 8 (Cổng)** | `(645, 355)` | Standard | Exact South mirror of Ô 6 flanking the South side of the Grand Gate Plaza merge. |

## 3. 3-View Orthographic Breakdown
- **Front (Elevation):** Orthographic view from the South edge (`Y = 540` facing viewer, spanning `X = 0..860` left-to-right). Showcases chunky faceted Royal Obsidian-Violet (`#342854`) and Deep Indigo Stone (`#241C3B`) stepped basalt cliff blocks framed by recessed Citadel Slate Iron (`#4C4469`) electric pipe conduits and glowing golden power seams (`#FACC15`) running along the lower foundation. Along the upper rampart silhouette stand evenly spaced miniature gold-capped lightning rods (`#D4A017` tipped with pale `#BAE6FD` arc beads), the South-West Storm Portal at `X = 0` on the far left, the raised glowing golden-violet **Ô 7 (Thánh Điện)** Sanctum Dais visible at `X = 565` (`#FDE047`), and crowning the far right (`X = 860`) the iconic **Arcane Golden Tesla Turbine / Sanctuary Spire** (`#FACC15` radial golden coil fins on a dark-iron housing) enclosed inside its tall rounded translucent **Electric Cyan-White (`#BAE6FD`) crystalline energy dome**.
- **Top (Plan):** Strict top-down orthographic plan (`Y+`) of the `860 × 540` (~1.59:1) board. Demonstrates razor-sharp North-South bilateral symmetry along `Y = 270`: twin Weathered Lavender-Slate (`#645A85`) grand causeways bordered with dark indigo curbs (`#4C4469`) and recessed brass-gold power inlays enter from twin Western Storm Portals — **Cánh Trái** `(0, 100) → (310, 100) → (310, 205) → (560, 205) → (640, 270) → (860, 270)` and **Cánh Phải** `(0, 440) → (310, 440) → (310, 335) → (560, 335) → (640, 270) → (860, 270)` — uniting at the wide Grand Gate Plaza leading directly into the circular glowing **Golden Tesla Turbine Dome** at `(860, 270)`. All 8 build slots are cleanly separated at exact coordinates: **Ô 1** `(185, 175)`, **Ô 2** `(425, 130)`, **Ô 3** `(430, 270)`, **Ô 4** `(185, 365)`, **Ô 5** `(425, 410)`, **Ô 6** `(645, 185)`, **Ô 8** `(645, 355)`, and the radiant centerpiece **Ô 7 (Thánh Điện)** `+15% DMG` golden-violet Sanctum Dais at `(565, 270)` beaming `#FDE047` lightning sigils. Stepped Royal Obsidian-Violet cliffs (`#342854`) and miniature brass lightning rods frame the outer perimeter.
- **Side / End (Profile):** Orthographic East-end profile looking straight at the `X = 860` side (spanning `Y = 0..540`, North on left to South on right). Presents a majestic perfectly symmetrical `540`-unit citadel elevation: stepped Deep Indigo (`#241C3B`) and Royal Obsidian-Violet (`#342854`) cliff buttresses rise symmetrically from both flanks toward the central Grand Gate Arch at `Y = 270`, pierced by recessed electric pipe conduits (`#4C4469`) at the foundation. Directly crowning the center at `Y = 270` sits the towering **Arcane Golden Tesla Turbine** (`#FACC15` / `#D4A017` ribbed golden wheel) housed within its luminous translucent **Electric Cyan-White (`#BAE6FD`) energy dome**, flanked symmetrically by twin brass-capped citadel lightning towers at `Y = 185` and `Y = 355`, with the glowing rim of **Ô 7 (Thánh Điện)** aligned cleanly along the central `Y = 270` axis behind the gate.

## 4. Landmark & Structural Prop Checklist
- **Grand Gate Plaza & Arcane Golden Tesla Turbine Dome `(860, 270)`:** Directly adapted from Ref 1's upper-right Purple Tesla Island — radiant radial-finned golden Tesla coil turbine (`#FACC15` / `#D4A017`) mounted atop a dark iron-and-violet pedestal inside a crisp translucent rounded crystalline energy dome (`#BAE6FD`).
- **Special Central Boost Pedestal — Ô 7 Thánh Điện `(565, 270)`:** Ornate stepped golden-violet octagonal Sanctum Dais radiating `#FDE047` lightning-bolt floor sigils with four corner brass-and-cyan arc pylons (`+15% DMG`).
- **Symmetrical Storm Portals `(0, 100)` & `(0, 440)`:** Twin stepped obsidian-violet archway gates crowned by brass conductor rings (`#D4A017`) and crackling cyan-white arc tips (`#BAE6FD`).
- **Citadel Perimeter Props:** Miniature gold-capped lightning rods perched along the stepped North and South basalt ramparts, recessed metallic electric conduit pipes (`#4C4469`) tracing the foundation steps, and glowing `#FACC15` power inlays along causeway borders.

## 5. Color Palette (60–30–10 Discipline)
| Role | Name | HEX | Surface | Usage |
| :--- | :--- | :---: | :--- | :--- |
| `rest_base` | Deep Indigo Stone | `#241C3B` | `matte` | Stepped citadel base plinth, recessed masonry shadows, inner ground tiles (`groundA`) |
| `rest_mid` | Royal Obsidian-Violet | `#342854` | `matte` | Chunky faceted purple-basalt perimeter cliffs, bastion buttresses, upper terrace blocks |
| `rest_highlight` | Weathered Lavender-Slate | `#645A85` | `matte` | Symmetrical North & South grand causeways, Grand Gate Plaza flagstones, standard slot centers |
| `primary` | Citadel Slate Iron | `#4C4469` | `metal` | Recessed foundation electric conduit pipes, causeway curbs, standard build-slot rims, gate frames |
| `metal` | Polished Brass-Gold | `#D4A017` | `metal` | Lightning-rod caps, Tesla turbine housing brackets, Ô 7 Sanctum rim, Grand Gate trim |
| `emissive_accent` | Lightning-Gold Coil | `#FACC15` | `emissive` | Central Tesla turbine glowing fins, causeway power inlays, Storm Portal energy crests |
| `emissive_core` | Sanctum Sigil Gold | `#FDE047` | `emissive` | Ô 7 (Thánh Điện) Special Boost `+15% DMG` radiant lightning floor sigils and turbine core |
| `emissive_core` | Electric Cyan-White Arc | `#BAE6FD` | `emissive` | Translucent crystalline energy dome halo over the Sanctuary Spire and crackling lightning-rod tips |

## 6. Turnaround Sheet Plan
- **`map_10_3view.jpg`:** Single 16:9 orthographic technical sheet on pure `#FFFFFF` background containing aligned **Front (Elevation)**, **Top (Plan)**, and **Side / End (Profile)** views of the `860 × 540` Thunder Citadel Grand Finale diorama with crisp cel-shaded linework and dashed alignment guides.
