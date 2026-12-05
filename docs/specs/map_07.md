# Object Visual Spec — Map 7: Lò Rèn Chật Hẹp (`map_07`)

> **Biome:** 3. Hầm Mỏ Dung Nham (Magma Forge) · **Category:** `prop_environment` · **View Tier:** `3_view_orthographic` · **Symmetry:** `symmetric` · **Board Footprint:** `860 × 540` (~1.59:1)

## 1. Art Direction & Tabletop Diorama Concept
- **Art Style:** Stylized tabletop miniature voxel-ready Tower Defense diorama, crisp dark-ink cel-shading, blocky chamfered basalt cliff terraces, high gameplay readability on pure white `#FFFFFF` background.
- **Reference Anchor:** Inspired by the mid-right **Volcano Magma Forge** in Ref 1 — steep stepped charcoal-basalt quarry walls, forged-iron smelter grates, riveted minecart rails, warm-timber inspection ladders propped along rock tiers, and recessed orange-gold lava drainage trenches.
- **Silhouette Summary:** Compact rectangular basalt foundry slab (`860 × 540`, ~1.59:1) framed by rugged stepped dark-stone retaining walls along the North and South edges, cut cleanly through the center by a tight diagonal Z-switchback ash-slate track leading from an upper-left mine portal to a heavy iron-ribbed blast-furnace Base archway on the lower-right.
- **Value Gradient (Bottom → Top):**
  - **Lower Base (Darkest):** Grounded vertical strata of Basalt Charcoal (`#2E2628`) skirted around the rectangular diorama plinth, keeping the slab anchored.
  - **Mid Body (Balanced Rest):** Matte Dark Iron-Red Stone (`#472320`) foundry deck slabs and smooth Ash-Slate Road (`#6B5850`) track providing calm low-noise contrast behind heroes and enemies.
  - **Upper Focal (Brightest):** Forged-Iron (`#78716C`) build-slot rings, glowing Molten Lava (`#F97316`) perimeter drainage trenches, and Ember Core (`#FDE047`) furnace hearth vents crowning the Western Spawn and Eastern Base Blast-Furnace Archway.
- **Areas of Rest:** Broad matte Dark Iron-Red Stone (`#472320`) quarry terraces in the South-West and North-East corners, plus the smooth flat Ash-Slate Road (`#6B5850`) surface of the Z-switchback track.
- **Detail Density Zones:** Upper-left iron mine-portal frame, central diagonal switchback forge grates & minecart rails, the 5 compact octagonal build pedestals, outer lava drainage sluices with wooden ladders, and the lower-right iron-ribbed Base Blast-Furnace Archway.

## 2. Gameplay Geometry & Coordinate Lock (`860 × 540`)
- **Orientation Convention:** `X = 0` is **West (Left)** → `X = 860` is **East (Right)**; `Y = 0` is **North (Top in Plan / Rear in Front Elevation)** → `Y = 540` is **South (Bottom in Plan / Front Cliff Face in Front Elevation)**.
- **Enemy Path (1 Spawn Upper-Left → Compact Diagonal Z-Switchback → Base Lower-Right):**
  - **Hầm Lò Rèn:** `(0, 145)` → `(560, 145)` → `(300, 390)` → `(860, 390)`.
- **5 Build Slots (Strict 5-Slot Cap — No Special Boost Slots):**
  | Slot | Coordinate `(X, Y)` | Visual Pedestal Spec |
  | :--- | :---: | :--- |
  | **Ô 1** | `(245, 220)` | Standard recessed octagonal ash-slate pad (`#6B5850`) with beveled Forged-Iron rim (`#78716C`) and bolted corner rivets south of upper straightaway. |
  | **Ô 2** | `(430, 220)` | Standard forged-iron octagonal pad positioned inside the upper Z-bend pocket, flanking the diagonal smelter grate track. |
  | **Ô 3** | `(385, 315)` | Standard forged-iron octagonal pad tucked below the diagonal switchback corner, overlooking the lower bend. |
  | **Ô 4** | `(545, 315)` | Standard forged-iron octagonal pad lining the inner foundry ledge north of the eastern exit run. |
  | **Ô 5** | `(700, 315)` | Standard forged-iron octagonal pad guarding the final approach into the Eastern Base Blast-Furnace Archway. |
- **Special Boost Slots:** None (`0` boost slots — tight 5-slot industrial layout).

## 3. 3-View Orthographic Breakdown
- **Front (Elevation):** Orthographic view from the South edge (`Y = 540` facing viewer, spanning `X = 0..860` left-to-right). Shows the stepped Basalt Charcoal (`#2E2628`) and Dark Iron-Red Stone (`#472320`) diorama cliff base with recessed horizontal lava drainage sluices (`#F97316` / `#FDE047`) glowing near the lower rim, miniature Warm Timber Oak (`#9C6B3B`) inspection ladders leaning against the blocky front cliff tiers, and forged-iron anchor rings along the stone face. Above the flat deck silhouette rise the upper-left iron mine-tunnel frame at `(0, 145)` on the far left, five low-profile octagonal iron build-slot plinths across the mid-deck, industrial smelter grate exhaust vents, and the imposing lower-right iron-ribbed Blast-Furnace Base Archway at `(860, 390)` on the far right with glowing orange-gold firebox slits.
- **Top (Plan):** Strict top-down orthographic plan (`Y+`) of the `860 × 540` (~1.59:1) diorama board. Clearly charts the single Ash-Slate Road (`#6B5850`) Z-switchback track lined with miniature Forged-Iron (`#78716C`) minecart rails and recessed smelter grates: entering from the West Spawn Portal at `(0, 145)`, running East to `(560, 145)`, cutting diagonally South-West to `(300, 390)`, and running East into the Base Blast-Furnace Archway at `(860, 390)`. All 5 octagonal standard build pedestals sit at exact gameplay coordinates — **Ô 1** `(245, 220)`, **Ô 2** `(430, 220)`, **Ô 3** `(385, 315)`, **Ô 4** `(545, 315)`, **Ô 5** `(700, 315)` — clustered tightly within the central Z-core. Steep stepped charcoal-basalt quarry walls (`#2E2628`) and glowing outer lava drainage trenches (`#F97316` with `#FDE047` molten seams) frame the North and South board rims without intruding on the playable track or slots.
- **Side / End (Profile):** Orthographic East-end profile looking straight at the `X = 860` side (spanning `Y = 0..540`, North on left to South on right). Displays the full `540`-unit cross-section thickness of the stepped basalt cliff slab, showing the chunky blocky rock strata descending into the flat diorama base. The recessed Blast-Furnace Base Archway sits prominently at `Y = 390` (right of center) with heavy curved forged-iron ribs (`#78716C`), stone flue chimney vents, and glowing ember core firebox (`#F97316` / `#FDE047`). To the left (`Y = 145` rear plane), the silhouette of the stepped northern mine wall, recessed lava drainage channel outlet, and miniature wooden inspection ladder confirm vertical depth consistency across all three views.

## 4. Landmark & Structural Prop Checklist
- **Western Spawn Portal `(0, 145)`:** Heavy bolted forged-iron mine-shaft bulkhead (`#78716C`) embedded into the North-West basalt cliff wall with glowing ember warning slits (`#F97316`).
- **Eastern Base Blast-Furnace Archway `(860, 390)`:** Thick dark-stone citadel gate reinforced by 3 riveted forged-iron arches, glowing golden-orange furnace grate hearth (`#FDE047`), and twin short stone smokestacks.
- **Industrial Foundry Details:** Embedded iron minecart rail sleepers along straight path segments, slotted iron smelter floor grates at Z-turns `(560, 145)` and `(300, 390)`, miniature wooden ladders (`#9C6B3B`) scaling outer rock steps, and narrow perimeter lava drainage channels along the North and South outer cliff edges.

## 5. Color Palette (60–30–10 Discipline)
| Role | Name | HEX | Surface | Usage |
| :--- | :--- | :---: | :--- | :--- |
| `rest_base` | Basalt Charcoal | `#2E2628` | `matte` | Outer cliff plinth, vertical stepped quarry walls, deep rock crevices |
| `rest_mid` | Dark Iron-Red Stone | `#472320` | `matte` | Main stepped foundry floor plateau and interior masonry blocks |
| `rest_highlight` | Ash-Slate Road | `#6B5850` | `matte` | Clean diagonal Z-switchback enemy roadway and recessed slot centers |
| `metal` | Forged Iron | `#78716C` | `metal` | Minecart rails, smelter grates, build-slot octagonal rims, Base furnace ribs |
| `secondary` | Warm Timber Oak | `#9C6B3B` | `matte` | Miniature wooden inspection ladders, mine framing timbers, rail ties |
| `emissive_accent` | Molten Lava Glow | `#F97316` | `emissive` | Perimeter lava drainage trenches, furnace doorway glow, grate under-lit seams |
| `emissive_core` | Ember Core | `#FDE047` | `emissive` | Brightest molten lava highlights, Base blast-furnace core, smelter vents |

## 6. Turnaround Sheet Plan
- **`map_07_3view.jpg`:** Single 16:9 orthographic technical sheet on pure `#FFFFFF` background containing aligned **Front (Elevation)**, **Top (Plan)**, and **Side / End (Profile)** views of the `860 × 540` Cramped Magma Foundry diorama with crisp cel-shaded linework and dashed alignment guides.
