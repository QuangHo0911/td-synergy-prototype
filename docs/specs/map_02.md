# Object Visual Spec — Map 2: Khúc Cua Đá Cuội (`map_02`)

> **Category:** `prop_environment` · **View Tier:** `3_view_orthographic` · **Symmetry:** `symmetric` *(fixed tabletop orthographic projection)* · **Board Size:** `860 × 540` (`~1.59:1`) · **Biome:** `1. Thung Lũng Cỏ (Meadow Valley)`

## 1. Art Direction
- **Art Style:** Stylized Clash-style miniature 3D tabletop island diorama rendered as a crisp 2D cel-shaded orthographic technical sheet (`voxel-ready`, chunky beveled timber and cobblestone masonry, dark meadow-slate ink outlines `#1E3A2F`, zero pure-black lines).
- **Silhouette Summary:** Floating emerald-topped limestone tabletop island (`860 × 540`, ratio `1.59:1`) carved by a dramatic tight double U-turn cobblestone hairpin road running from top-left Spawn to bottom-right Base. Anchored visually by the Timber Lumber Mill & Crane / Waterwheel perched on the upper-left plateau, low chamfered stone retaining walls hugging every hairpin turn, a central-bend archery training target with felled timber logs, chunky rounded tree clusters framing the borders, and a Rustic Timber Watch-Gate defending the Base on the right edge.
- **Value Gradient (Bottom → Top):**
  - **Lower Base (Darkest Grounding):** Stepped limestone cliff walls (`#6E7B85`), dark forest-shadow cliff bases (`#1E3A2F`), and a clean turquoise shallow-water island rim (`#38BDF8`).
  - **Mid Body (Balanced Playable Deck):** Clean lush emerald meadow lawn (`#5DBB47`) with subtle forest-moss grass accents (`#244739`), contrasted against the warm sandy-cobble hairpin road (`#D6C29F`) bounded by crisp cobble slate retaining curbs (`#57534E`).
  - **Upper Focal (Highest Contrast Crown):** Timber Lumber Mill & Crane boom (`#8B5A2B` oak frame, `#C47A3C` warm plank highlights, `#3B82F6` craft banner, `#B8C7D4` stone-and-iron crane gear), red-and-white archery target (`#D9463E`), Rustic Timber Watch-Gate roof on the right, and glowing emerald rune rings (`#4ADE80`) embedded in the 6 Hero build pedestals.
- **Areas of Rest (60% Playable Clarity):** Uncluttered lush emerald inner U-bend peninsulas surrounding `Ô 2`, `Ô 3`, `Ô 4`, and `Ô 5`, smooth readable cobblestone hairpin road surface free of surface noise, and clean water edge margins so Heroes, AoE effects, and enemy waves read effortlessly.
- **Detail Density Zones:** Upper-left Timber Lumber Mill & Crane / Waterwheel terrace; low chamfered stone retaining walls hugging the 4 hairpin turns; southern/central bend felled logs + archery training target; Rustic Timber Watch-Gate at `(860, 410)`; and the 6 stone Hero build pedestals with prime inner U-bend focal runes at `Ô 2` and `Ô 4`.

## 2. Exact Gameplay Geometry & Coordinates (`860 × 540`)
- **Orientation Convention:** `X` runs left (`0`, Spawn side) to right (`860`, Base side); `Y` runs top/north (`0`) to bottom/south (`540`). Never mirror left and right across views.
- **Single Path (Tight Double U-Turn Hairpin, Top-Left → Bottom-Right):**
  `(0, 120) → (260, 120) → (260, 420) → (460, 420) → (460, 120) → (670, 120) → (670, 410) → (860, 410)`
  - **Spawn Gate:** Top-left edge `(0, 120)` — stone-and-timber Quarry Trailhead Arch.
  - **Base Shrine:** Bottom-right edge `(860, 410)` — Rustic Timber Watch-Gate with twin oak palisade posts, pitched shingle roof, pennant, and glowing emerald beacon lantern.
- **6 Hero Build Slots (Circular/Octagonal Stone Pedestals with `#4ADE80` Glowing Rune Rings):**
  - `Ô 1 (165, 225)` — west flank tucked inside the entry-drop corner
  - `Ô 2 (360, 280)` — **prime inner U-bend 1** (central kill-zone covering 3 road legs)
  - `Ô 3 (360, 155)` — upper inner U-bend 1
  - `Ô 4 (565, 260)` — **prime inner U-bend 2** (central kill-zone covering 3 road legs)
  - `Ô 5 (565, 395)` — lower inner U-bend 2
  - `Ô 6 (755, 315)` — east flank guarding the final straightaway to Base
- **Diorama Landmarks (Strictly Outside Playable Road & Pedestal Footprints):**
  - **Timber Lumber Mill & Crane / Waterwheel (`x: 35..220, y: 12..82`):** Chunky wooden crane rig and timber mill deck perched on a stepped upper-left stone foundation overlooking the Spawn road, complete with a toothed waterwheel/gear on the western rim, hanging rope hook, blue craft crest banner (`#3B82F6`), and stacked cut planks.
  - **Archery Training Target & Felled Logs (`x: 325..395, y: 462..516`):** Miniature round red-and-white straw archery target angled beside two banded felled oak logs on the lush meadow bank just south of bottom U-bend 1 (`(260,420)→(460,420)`), keeping inner U-bend slots `Ô 2` and `Ô 4` completely open.
  - **Low Stone Retaining Walls (`#6E7B85` / `#57534E`):** Chamfered miniature cobble masonry curbs (`~10` units high) hugging the outer radii of the 4 hairpin turns at `(260,420)`, `(460,420)`, `(460,120)`, and `(670,120)` to emphasize tactical choke points.
  - **Framing Rounded Tree Clusters:** Puffy stylized emerald canopy groves tucked cleanly in the lower-left corner (`x: 20..185, y: 330..505`), upper-right forest nook (`x: 725..845, y: 20..240`), and north-center edge (`x: 300..410, y: 12..62`).

## 3. 3-View Orthographic Breakdown
- **Front (Elevation):** Straight-on southern orthographic elevation (`860` units wide, looking north) showing the chunky stepped grey limestone island slab (`~72` units thick) dropping cleanly into the flat turquoise shallow-water rim (`#38BDF8`). Across the foreground southern meadow edge sit the rounded lower-left emerald tree cluster, the miniature red-and-white archery training target with felled oak logs near bottom-center (`x ≈ 360`), and low stone retaining walls bordering the southern cobblestone hairpin bend. Rising prominently in the upper-left background above the Spawn entry is the Timber Lumber Mill & Crane tower (`~105` units tall) with its cantilevered wooden crane arm, iron pulley gear, and blue banner emblem. On the viewer's right stands the Rustic Timber Watch-Gate (`~90` units tall) straddling `(860, 410)` with pitched wooden roof and emerald shrine lantern; all 6 Hero pedestals sit low and flush (`~6` units tall) across the flat playable deck.
- **Top (Plan):** Straight-down orthographic plan view (`Y+`, exact `860 × 540` board, ratio `1.59:1`) surrounded by the stepped limestone rim and turquoise shallow-water bevel. Clearly traces the tight double U-turn cobblestone hairpin road: `(0,120) → (260,120) → (260,420) → (460,420) → (460,120) → (670,120) → (670,410) → (860,410)` framed by low chamfered stone retaining walls hugging each bend. Places all 6 circular/octagonal stone Hero pedestals with glowing `#4ADE80` rune rings at their exact gameplay coordinates: `Ô 1 (165,225)`, `Ô 2 (360,280)` (prime inner U-bend 1), `Ô 3 (360,155)`, `Ô 4 (565,260)` (prime inner U-bend 2), `Ô 5 (565,395)`, and `Ô 6 (755,315)`. Upper-left plateau (`x: 35..220, y: 12..82`) hosts the Timber Lumber Mill, angled wooden crane boom, and side waterwheel; south of central U-bend 1 (`x: 325..395, y: 462..516`) rest the felled logs and archery target; Spawn Arch opens at `(0,120)` on the left and the Rustic Timber Watch-Gate guards `(860,410)` on the right, framed by rounded emerald tree groves along the outer corners.
- **Side / End (Profile):** Straight-on right-end orthographic profile (`540` units deep, looking west from the Base side) depicting the consistent stepped limestone island slab above the flat turquoise water bevel. In the near foreground on the south-right (`y = 410`) stands the Rustic Timber Watch-Gate with twin oak posts and pitched timber roof, backed by rounded emerald tree clusters along the upper-right rim (`y: 20..240`). Across the level combat deck sit the low stone retaining curbs and flush Hero pedestals, while rising tall in the far upper-left background (`y: 12..82`) is the distinct silhouette of the Timber Lumber Mill & Crane boom and waterwheel gear, clearly separating foreground Base elevation from distant northern landmark elevation.

## 4. Structure Summary
- **Top Deck (`headOrTop`):** Flat playable `860 × 540` emerald meadow deck inlaid with the crisp double U-turn sandy-cobble hairpin road, 6 flush rune-lit octagonal stone Hero pedestals, upper-left Timber Lumber Mill & Crane silhouette, and right-edge Timber Watch-Gate roof.
- **Mid Structure (`bodyOrOutfit`):** Low chamfered stone retaining walls hugging all 4 hairpin bends, stacked felled oak logs and red-and-white archery training target near bottom-center, Quarry Trailhead Spawn Arch, oak palisade Watch-Gate, waterwheel sluice, and puffy rounded emerald tree clusters around outer borders.
- **Base Slab (`baseOrFeet`):** Stepped sculpted grey limestone island cliff base with deep meadow-shadow undercuts resting cleanly inside a beveled turquoise shallow-water perimeter rim.

## 5. Color Palette (60–30–10 Readability Discipline)
| Role | Name | HEX | Surface | Usage |
| :--- | :--- | :---: | :--- | :--- |
| Rest Base | Deep Meadow Shadow | `#1E3A2F` | `matte` | Cel-shaded dark ink outlines, shaded foliage recesses, cliff overhangs |
| Rest Mid | Shaded Meadow Turf | `#244739` | `matte` | Subtle grass shading variation and dark moss trim along retaining walls |
| Rest Mid | Cobble Road Slate | `#57534E` | `matte` | Hairpin road curbs, stone retaining wall caps, pedestal bevels, mill gear stone |
| Rest Highlight | Warm Sandy Cobble | `#D6C29F` | `matte` | Primary readable double U-turn cobblestone hairpin road and cove sand |
| Primary | Lush Diorama Grass | `#5DBB47` | `matte` | Clean flat tabletop meadow deck (Area of Rest) and puffy rounded treetops |
| Secondary | Stepped Cliff Stone | `#6E7B85` | `matte` | Stepped limestone island rim, Lumber Mill stone footing, retaining wall masonry |
| Secondary | Shallow Turquoise Water | `#38BDF8` | `matte` | Island shallow-water bevel rim and waterwheel millrace channel |
| Secondary | Warm Oak Timber | `#8B5A2B` | `matte` | Timber Lumber Mill frame, crane boom, waterwheel paddles, felled logs, Watch-Gate |
| Secondary | Milled Cedar Plank | `#C47A3C` | `matte` | Watch-Gate shingle roof, mill deck planks, stacked lumber highlights |
| Metal | Mill Iron Hardware | `#B8C7D4` | `metal` | Crane pulley brackets, gear hubs, Watch-Gate hinges and lanterns |
| Secondary | Craft Crest Blue | `#3B82F6` | `matte` | Lumber Mill hanging guild crest banner and tiny Watch-Gate pennant |
| Secondary | Target Crimson | `#D9463E` | `matte` | Central-bend archery training target bullseye rings and road marker flags |
| Emissive Accent | Pedestal Rune Emerald | `#4ADE80` | `emissive` | Glowing circular rune rings inside all 6 Hero pedestals and Watch-Gate beacon |

## 6. Turnaround Sheet Plan
- **Sheet 1 (`map_02_3view.jpg`):** Single 16:9 orthographic sheet on `#FFFFFF` pure white background arranging **Front (Elevation)**, **Top (Plan)**, and **Side / End (Profile)** with dashed alignment guides, exact `860 × 540` double U-turn road and 6 pedestal coordinates, and zero perspective distortion.
