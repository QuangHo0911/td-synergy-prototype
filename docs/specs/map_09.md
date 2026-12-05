# Object Visual Spec — Map 9: Ngã Ba Địa Ngục (`map_09`)

> **Biome:** 3. Hầm Mỏ Dung Nham (Magma Forge — Biome 3 Exam) · **Category:** `prop_environment` · **View Tier:** `3_view_orthographic` · **Symmetry:** `symmetric` · **Board Footprint:** `860 × 540` (~1.59:1)

## 1. Art Direction & Tabletop Diorama Concept
- **Art Style:** Stylized tabletop miniature voxel-ready Tower Defense diorama, crisp dark-ink cel-shading, blocky stepped volcanic basalt cliffs, high contrast tactical clarity on pure white `#FFFFFF` background.
- **Reference Anchor:** Directly inspired by the **Horned Demon-Skull Volcano Forge** on the right side of Ref 1 — twin curved stone horns crowning fiery cauldron lava-vents at the two Western Spawn Portals, glowing vertical magma chutes cascading past dark stepped basalt ledges, forged-iron grates & ladders, and an armored iron-plated Eastern funnel bridge leading to the Base Citadel.
- **Silhouette Summary:** Symmetrical Y-funnel volcanic fortress diorama (`860 × 540`, ~1.59:1) anchored on the West edge by twin **Horned Lava-Vent Gateways** (`Cổng Trên` and `Cổng Dưới`) pouring fiery embers beside stepped basalt cliffs; both lanes converge sharply at center `(430, 270)` onto a narrow riveted-iron funnel causeway charging straight into the fortified Eastern Base Citadel, visually punctuated by **two contrasting elevated Boost Pedestals** along the northern funnel ridge — fiery orange **Ô 3 (Lò Rèn)** vs taller crystalline-cyan **Ô 5 (Đài Cao)**.
- **Value Gradient (Bottom → Top):**
  - **Lower Base (Darkest):** Heavy stepped Basalt Charcoal (`#2E2628`) demon-forge cliff skirt and recessed magma fissures anchoring the diorama slab.
  - **Mid Body (Balanced Rest):** Matte Dark Iron-Red Stone (`#472320`) volcanic shelves and flat Ash-Slate Road (`#6B5850`) / Forged-Iron (`#78716C`) funnel decking creating clean low-noise arenas for combat readability.
  - **Upper Focal (Brightest):** Twin Horned Lava-Vent Spawn Cauldron crowns (`#F97316` / `#FDE047`) on the West, the blazing **Forge Boost Orange** (`#FB923C`) **Ô 3 (Lò Rèn)** dais, the taller cool-contrast **Range Watchtower Cyan** (`#38BDF8`) **Ô 5 (Đài Cao)** spire-dais, and the armored Eastern Base Citadel hearth.
- **Areas of Rest:** Clean matte Dark Iron-Red Stone (`#472320`) triangular wedge between the two converging Western lanes (`X = 60..280, Y = 220..320`), plus smooth unobstructed Ash-Slate (`#6B5850`) lane surfaces.
- **Detail Density Zones:** Twin Western Horned Demon-Skull Lava-Vent Portals at `(0, 115)` and `(0, 425)`, the converging Y-junction iron grate deck at `(430, 270)`, the contrasting boost pair **Ô 3 Lò Rèn** `(485, 190)` + **Ô 5 Đài Cao** `(655, 190)`, and the armored Eastern Base Citadel at `(860, 270)`.

## 2. Gameplay Geometry & Coordinate Lock (`860 × 540`)
- **Orientation Convention:** `X = 0` is **West (Left)** → `X = 860` is **East (Right)**; `Y = 0` is **North (Top in Plan / Rear in Front Elevation)** → `Y = 540` is **South (Bottom in Plan / Front Cliff Face in Front Elevation)**.
- **Enemy Paths (2 Symmetrical Western Spawns → Rapid Funnel Merge at `(430, 270)` → Straight Charge to Base Right):**
  - **Cổng Trên (North Lane):** `(0, 115)` → `(350, 115)` → `(430, 270)` → `(860, 270)`.
  - **Cổng Dưới (South Lane):** `(0, 425)` → `(350, 425)` → `(430, 270)` → `(860, 270)`.
- **6 Build Slots (4 Standard Slots + 2 CONTRASTING SPECIAL BOOST SLOTS):**
  | Slot | Coordinate `(X, Y)` | Boost | Visual Pedestal Spec |
  | :--- | :---: | :---: | :--- |
  | **Ô 1** | `(225, 195)` | Standard | Recessed octagonal ash-slate pad (`#6B5850`) with beveled Forged-Iron rim (`#78716C`) inside the upper converging wedge. |
  | **Ô 2** | `(225, 345)` | Standard | Symmetrical standard octagonal forged-iron pad mirroring Ô 1 inside the lower converging wedge. |
  | **Ô 3 (Lò Rèn)** | `(485, 190)` | **`+20% Attack Speed`** | **SPECIAL BOOST PEDESTAL (FORGE):** Raised two-tier forged-iron octagonal forge dais glowing in **Forge Boost Orange (`#FB923C`)** with `#FDE047` rune-anvil floor inlay and 4 fiery corner ember vents, overlooking the Y-merge choke. |
  | **Ô 4** | `(485, 350)` | Standard | Standard octagonal forged-iron pad directly south of the funnel bridge mirroring Ô 3. |
  | **Ô 5 (Đài Cao)** | `(655, 190)` | **`+15% Range`** | **SPECIAL BOOST PEDESTAL (WATCHTOWER):** Noticeably taller stepped dark-stone & forged-iron watchtower dais inlaid with glowing **Range Watchtower Cyan (`#38BDF8`)** sighting crystal prisms and a crisp cyan crosshair-ring floor sigil for instant silhouette and color contrast against Ô 3. |
  | **Ô 6** | `(655, 350)` | Standard | Standard octagonal forged-iron pad directly south of the eastern funnel approach mirroring Ô 5. |

## 3. 3-View Orthographic Breakdown
- **Front (Elevation):** Orthographic view from the South edge (`Y = 540` facing viewer, spanning `X = 0..860` left-to-right). Showcases steep stepped Basalt Charcoal (`#2E2628`) volcanic cliffs with vertical glowing lava-vent chutes (`#F97316` / `#FDE047`), riveted iron wall rings, and miniature wooden inspection ladders (`#9C6B3B`). On the far left (`X = 0`), the unmistakable **Horned Demon-Skull Volcano Portal** silhouette rises cleanly with twin curved grey-basalt horns flanking a glowing molten cauldron crown and fiery furnace eye-slit vents (South gate in foreground, North twin aligned behind). Across the mid-high deck silhouette, the **two contrasting Boost Pedestals** read instantly: the fiery orange-gold **Ô 3 (Lò Rèn)** forge dais at `X = 485` (`#FB923C`) sits at medium height, while the **taller** elevated **Ô 5 (Đài Cao)** cyan-crystal watchtower dais at `X = 655` (`#38BDF8`) projects higher above the parapet, leading right into the heavy armored Eastern Base Citadel at `X = 860`.
- **Top (Plan):** Strict top-down orthographic plan (`Y+`) of the `860 × 540` (~1.59:1) board. Clearly displays the symmetrical Y-shaped Ash-Slate Road (`#6B5850`) funnel: **Cổng Trên** emerging from the North-West Horned Lava-Vent Gateway at `(0, 115)` → `(350, 115)` → `(430, 270)` and **Cổng Dưới** emerging from the South-West Horned Lava-Vent Gateway at `(0, 425)` → `(350, 425)` → `(430, 270)`, fusing into a reinforced Forged-Iron (`#78716C`) plated funnel bridge straight East from `(430, 270)` to the armored Base Citadel at `(860, 270)`. Lava chasms (`#F97316` / `#FDE047`) glow along the North and South outer cliff trenches flanking the funnel bridge. All 6 build slots align precisely: standard pads **Ô 1** `(225, 195)`, **Ô 2** `(225, 345)`, **Ô 4** `(485, 350)`, **Ô 6** `(655, 350)`, plus the two unmistakable color-coded Special Boost Pedestals — fiery orange **Ô 3 (Lò Rèn)** at `(485, 190)` (`#FB923C`) and cool glowing cyan **Ô 5 (Đài Cao)** at `(655, 190)` (`#38BDF8`).
- **Side / End (Profile):** Orthographic East-end profile looking straight at the `X = 860` side (spanning `Y = 0..540`, North on left to South on right). Presents the symmetrical `540`-unit cross-section of the Hellmouth volcanic fortress: the central armored **Eastern Base Citadel** sits squarely on the midline at `Y = 270` with bolted iron gate plates (`#78716C`), stone battlements, and a blazing ember core portcullis (`#F97316` / `#FDE047`). Rising behind on the North half (`Y = 190`) are the staggered silhouettes of the taller cyan **Ô 5 (Đài Cao)** watchtower dais (`#38BDF8`) and the orange **Ô 3 (Lò Rèn)** forge dais (`#FB923C`), while the twin symmetrical silhouettes of the Western **Horned Lava-Vent Gateways** frame the far outer flanks at `Y = 115` (left) and `Y = 425` (right).

## 4. Landmark & Structural Prop Checklist
- **Twin Horned Lava-Vent Spawn Portals `(0, 115)` & `(0, 425)`:** Directly adapted from Ref 1's Demon-Skull Volcano Forge — twin curved basalt stone horns, glowing circular cauldron mouths on top, ember slit grates, and lava runnels trickling down stepped rocks.
- **Iron-Plated Funnel Bridge `(430, 270) → (860, 270)`:** Narrow bolted Forged-Iron (`#78716C`) floor plates spanning over recessed molten magma channels, lined with stubby iron stanchions.
- **Contrasting Boost Pedestal Pair:**
  - **Ô 3 (Lò Rèn) `(485, 190)`:** Warm fiery-orange (`#FB923C` / `#FDE047`) low-broad forge dais with glowing rune-anvil emblem (`+20% Attack Speed`).
  - **Ô 5 (Đài Cao) `(655, 190)`:** Cool high-contrast cyan (`#38BDF8`) taller tiered stone watchtower dais with 4 corner cyan sighting crystals (`+15% Range`).
- **Armored Eastern Base Citadel `(860, 270)`:** Heavy symmetrical charcoal-basalt bastion reinforced by forged-iron ribs, glowing furnace portcullis, and flanking brazier pylons.

## 5. Color Palette (60–30–10 Discipline)
| Role | Name | HEX | Surface | Usage |
| :--- | :--- | :---: | :--- | :--- |
| `rest_base` | Basalt Charcoal | `#2E2628` | `matte` | Stepped demonic cliff base, twin horned gateway horns, fortress plinth |
| `rest_mid` | Dark Iron-Red Stone | `#472320` | `matte` | Converging volcanic plateau ground tiles and bastion terraces |
| `rest_highlight` | Ash-Slate Road | `#6B5850` | `matte` | Dual Western lane roadways and standard octagonal build-slot inner pads |
| `metal` | Forged Iron | `#78716C` | `metal` | Funnel bridge deck plates, horned gate shackles, standard slot rims, Base citadel armor |
| `secondary` | Warm Timber Oak | `#9C6B3B` | `matte` | Miniature cliffside inspection ladders and mine bracing posts |
| `primary` | Forge Boost Orange | `#FB923C` | `emissive` | Ô 3 (Lò Rèn) Special Boost `+20% AS` fiery forge pedestal rim and ember vents |
| `emissive_accent` | Range Watchtower Cyan | `#38BDF8` | `emissive` | Ô 5 (Đài Cao) Special Boost `+15% RNG` elevated cyan-crystal watchtower dais & sighting ring |
| `emissive_accent` | Molten Lava Glow | `#F97316` | `emissive` | Twin horned lava-vent cauldrons, cliff magma chutes, funnel-side lava chasms |
| `emissive_core` | Ember Core | `#FDE047` | `emissive` | Furnace eye-slits, molten cauldron hearts, Ô 3 anvil sigil, Base portcullis core |

## 6. Turnaround Sheet Plan
- **`map_09_3view.jpg`:** Single 16:9 orthographic technical sheet on pure `#FFFFFF` background containing aligned **Front (Elevation)**, **Top (Plan)**, and **Side / End (Profile)** views of the `860 × 540` Hellmouth Funnel diorama with crisp cel-shaded linework and dashed alignment guides.
