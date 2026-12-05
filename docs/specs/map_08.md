# Object Visual Spec — Map 8: Cầu Dung Nham Cổ (`map_08`)

> **Biome:** 3. Hầm Mỏ Dung Nham (Magma Forge) · **Category:** `prop_environment` · **View Tier:** `3_view_orthographic` · **Symmetry:** `symmetric` · **Board Footprint:** `860 × 540` (~1.59:1)

## 1. Art Direction & Tabletop Diorama Concept
- **Art Style:** Stylized tabletop miniature voxel-ready Tower Defense diorama, crisp dark-ink cel-shading, blocky stepped volcanic basalt terraces, high gameplay clarity on pure white `#FFFFFF` background.
- **Reference Anchor:** Inspired by the mid-right **Volcano Magma Forge** in Ref 1 — dark stepped charcoal-basalt cliffs sliced by bright orange-gold lava channels pouring off the front cliff face, iron-riveted stone viaduct bridges spanning a bubbling magma moat, and a fiery glowing Forge Boost pedestal commanding the inner island.
- **Silhouette Summary:** Rectangular `860 × 540` (~1.59:1) volcanic island diorama hollowed out by a glowing molten lava moat encircling a central raised Dark Iron-Red Stone plateau; a dark riveted-iron stone viaduct bridge loops tightly around the central basin from the mid-left Spawn Gate to the mid-right Base Citadel, anchored visually by the blazing orange **Ô 3 (Lò Rèn)** Special Boost Pedestal (`+20% Attack Speed`) in the heart of the island.
- **Value Gradient (Bottom → Top):**
  - **Lower Base (Darkest):** Grounded Basalt Charcoal (`#2E2628`) outer cliff plinth and recessed moat piers, punctuated by bright vertical magma waterfalls spilling down the South front cliff face.
  - **Mid Body (Balanced Rest):** Matte Dark Iron-Red Stone (`#472320`) central island & outer ledges paired with smooth Ash-Slate Road (`#6B5850`) bridge decking so moving waves and heroes stay crystal clear.
  - **Upper Focal (Brightest):** Elevated blazing **Forge Boost Orange-Gold** (`#FB923C`) & **Ember Core** (`#FDE047`) **Ô 3 (Lò Rèn)** anvil/forge-rune pedestal at `(515, 205)`, complemented by glowing magma moat crests (`#F97316`) and riveted Forged-Iron (`#78716C`) bridge arches.
- **Areas of Rest:** Broad matte Dark Iron-Red Stone (`#472320`) corners along the North-West and South-West cliff rims, plus the smooth unobstructed Ash-Slate (`#6B5850`) surface of the looping viaduct roadway.
- **Detail Density Zones:** Mid-left iron viaduct Spawn Gate, looping riveted stone-and-iron viaduct arches over the bubbling lava moat, front-cliff magma falls, the unmistakable glowing **Ô 3 (Lò Rèn)** Forge Boost dais at `(515, 205)`, and the mid-right armored Furnace Base Shrine.

## 2. Gameplay Geometry & Coordinate Lock (`860 × 540`)
- **Orientation Convention:** `X = 0` is **West (Left)** → `X = 860` is **East (Right)**; `Y = 0` is **North (Top in Plan / Rear in Front Elevation)** → `Y = 540` is **South (Bottom in Plan / Front Cliff Face in Front Elevation)**.
- **Enemy Path (1 Spawn Mid-Left → Tight Loop Wrapping Around Central Lava Basin → Base Mid-Right):**
  - **Cầu Dung Nham:** `(0, 270)` → `(220, 270)` → `(220, 120)` → `(640, 120)` → `(640, 410)` → `(380, 410)` → `(380, 290)` → `(860, 290)`.
- **5 Build Slots (4 Standard Slots + 1 SPECIAL BOOST SLOT):**
  | Slot | Coordinate `(X, Y)` | Boost | Visual Pedestal Spec |
  | :--- | :---: | :---: | :--- |
  | **Ô 1** | `(145, 195)` | Standard | Recessed octagonal ash-slate pad (`#6B5850`) with beveled Forged-Iron rim (`#78716C`) on the West cliff shelf overlooking the entry turn. |
  | **Ô 2** | `(315, 200)` | Standard | Standard octagonal forged-iron pad on the Western half of the central basalt plateau. |
  | **Ô 3 (Lò Rèn)** | `(515, 205)` | **`+20% Attack Speed`** | **SPECIAL BOOST PEDESTAL:** Raised two-tier forged-iron octagonal forge dais ringed in glowing **Forge Boost Orange-Gold (`#FB923C`)**, featuring a miniature glowing rune-anvil emblem (`#FDE047`) inset flush into the floor and 4 corner ember vents radiating fiery light so it pops unmistakably in Top Plan. |
  | **Ô 4** | `(515, 350)` | Standard | Standard octagonal forged-iron pad positioned on the Southern ledge inside the lower bridge loop. |
  | **Ô 5** | `(745, 215)` | Standard | Standard octagonal forged-iron pad on the Eastern bluff covering the final bridge approach to the Base. |

## 3. 3-View Orthographic Breakdown
- **Front (Elevation):** Orthographic view from the South edge (`Y = 540` facing viewer, spanning `X = 0..860` left-to-right). Showcases the chunky stepped Basalt Charcoal (`#2E2628`) cliff face broken by two bright glowing **magma waterfalls** (`#F97316` with `#FDE047` molten cores) pouring out of notched basalt spillways down the front cliff skirt. Dark iron-riveted stone viaduct bridge arches (`#78716C`) span above the recessed lava moat along the mid-band, with miniature wooden maintenance ladders (`#9C6B3B`) braced against the rock piers. Rising cleanly above the central plateau silhouette at `X = 515` is the raised glowing orange-gold **Ô 3 (Lò Rèn)** Forge Boost dais (`#FB923C` / `#FDE047`) with twin corner ember vents, flanked on the far left by the Mid-Left Spawn Arch `(0, 270)` and on the far right by the Mid-Right Furnace Base Shrine `(860, 290)`.
- **Top (Plan):** Strict top-down orthographic plan (`Y+`) of the `860 × 540` (~1.59:1) board. Clearly traces the tight looping Ash-Slate Road (`#6B5850`) viaduct bridge bordered by riveted Forged-Iron (`#78716C`) guardrails: entering at `(0, 270)` → `(220, 270)` → North to `(220, 120)` → East to `(640, 120)` → South to `(640, 410)` → West to `(380, 410)` → North to `(380, 290)` → straight East across the inner span to `(860, 290)`. A bubbling molten lava moat (`#F97316` / `#FDE047`) rings the central basalt island beneath the bridge spans and drains through South-edge magma chutes. The 5 build slots sit at exact coordinates: standard pads **Ô 1** `(145, 195)`, **Ô 2** `(315, 200)`, **Ô 4** `(515, 350)`, **Ô 5** `(745, 215)`, and the unmistakable glowing orange-gold **Ô 3 (Lò Rèn)** `+20% Attack Speed` forge-rune pedestal at `(515, 205)` right at the tactical core of the loop.
- **Side / End (Profile):** Orthographic East-end profile looking straight at the `X = 860` side (spanning `Y = 0..540`, North on left to South on right). Shows the stepped Basalt Charcoal (`#2E2628`) foundation, the recessed lava basin cut beneath the viaduct deck, and the arched Forged-Iron bridge pier supporting the final straightaway into the armored Furnace Base Shrine centered at `Y = 290` (just right of midline). The raised glowing silhouette of **Ô 3 (Lò Rèn)** (`#FB923C` / `#FDE047`) aligns clearly along the `Y = 205` plane to the left of center, while the Southern cliff spillway (`Y = 540` on the right) shows the magma waterfall pouring cleanly down the front rock face.

## 4. Landmark & Structural Prop Checklist
- **Central Molten Lava Moat & Magma Falls:** Recessed bubbling magma channel encircling the inner basalt plateau, feeding two notched front-cliff lava waterfalls on the South face (`Y = 540`).
- **Ancient Riveted Viaduct Bridges:** Elevated Ash-Slate (`#6B5850`) bridge spans carried on dark basalt piers with Forged-Iron (`#78716C`) riveted side parapets and iron truss undersides.
- **Special Boost Pedestal — Ô 3 Lò Rèn `(515, 205)`:** Raised two-tier forged-iron forge dais emitting warm `#FB923C` / `#FDE047` light, crowned with a crisp glowing rune-anvil crest and four corner ember vents (`+20% Attack Speed`).
- **Mid-Left Spawn Arch `(0, 270)` & Mid-Right Base Citadel `(860, 290)`:** Heavy volcanic stone-and-iron portal at West entry and fortified blast-furnace gateway with glowing ember core at East exit.

## 5. Color Palette (60–30–10 Discipline)
| Role | Name | HEX | Surface | Usage |
| :--- | :--- | :---: | :--- | :--- |
| `rest_base` | Basalt Charcoal | `#2E2628` | `matte` | Outer stepped diorama cliff base, bridge piers, recessed moat walls |
| `rest_mid` | Dark Iron-Red Stone | `#472320` | `matte` | Central basalt island plateau and outer volcanic cliff shelves |
| `rest_highlight` | Ash-Slate Road | `#6B5850` | `matte` | Looping viaduct bridge deck and standard octagonal slot interiors |
| `metal` | Forged Iron | `#78716C` | `metal` | Riveted viaduct railings, truss arches, standard slot rims, Base gate armor |
| `secondary` | Warm Timber Oak | `#9C6B3B` | `matte` | Miniature cliffside inspection ladders and bridge scaffolding braces |
| `primary` | Forge Boost Orange-Gold | `#FB923C` | `emissive` | Ô 3 (Lò Rèn) Special Boost pedestal rim, corner ember vents, anvil aura (`+20% AS`) |
| `emissive_accent` | Molten Lava Glow | `#F97316` | `emissive` | Bubbling central lava moat, front-cliff magma waterfalls, bridge under-glow |
| `emissive_core` | Ember Core | `#FDE047` | `emissive` | Ô 3 Lò Rèn central anvil sigil, molten waterfall crest highlights, Base hearth |

## 6. Turnaround Sheet Plan
- **`map_08_3view.jpg`:** Single 16:9 orthographic technical sheet on pure `#FFFFFF` background containing aligned **Front (Elevation)**, **Top (Plan)**, and **Side / End (Profile)** views of the `860 × 540` Ancient Magma Bridge diorama with crisp cel-shaded linework and dashed alignment guides.
