# Object Visual Spec — Map 1: Thung Lũng Khởi Đầu (`map_01`)

> **Category:** `prop_environment` · **View Tier:** `3_view_orthographic` · **Symmetry:** `symmetric` *(fixed tabletop orthographic projection)* · **Board Size:** `860 × 540` (`~1.59:1`) · **Biome:** `1. Thung Lũng Cỏ (Meadow Valley)`

## 1. Art Direction
- **Art Style:** Stylized Clash-style miniature 3D tabletop island diorama presented as a crisp 2D cel-shaded orthographic technical sheet (`voxel-ready`, chunky beveled forms, dark meadow-slate ink outlines `#1E3A2F`, zero pure-black lines).
- **Silhouette Summary:** Floating rectangular-chamfered emerald grass island (`860 × 540`, aspect ratio `1.59:1`) rimmed by stepped grey limestone cliffs and a turquoise shallow-water border. Immediately readable 3-tier S-curve beige road running from the left valley trailhead to the right Sanctuary Gatehouse, anchored visually by the Giant Ceremonial Sword embedded in the lower-left cliff, a sparkling bottom-center brook crossed by an arched stone footbridge, and two clean rows of 6 rune-lit Hero pedestals.
- **Value Gradient (Bottom → Top):**
  - **Lower Base (Darkest Grounding):** Stepped grey limestone cliff slab (`#6E7B85`), deep forest-shadow undercuts (`#1E3A2F`), and tranquil turquoise shallow-water base rim (`#38BDF8`) with subtle sandy shoal edge.
  - **Mid Body (Balanced Playable Deck):** Clean lush emerald meadow lawn (`#5DBB47`) accented with low-contrast shaded grass tufts (`#244739`) and a warm high-contrast sandy-cobble road (`#D6C29F`) trimmed with cobble slate curbs (`#57534E`).
  - **Upper Focal (Highest Contrast Crown):** Giant Ceremonial Sword (forged pale steel `#C9D6E2`, golden crossguard `#F2C94C`, crimson hilt `#D9463E`) on the lower-left outcrop, golden-crested Sanctuary Gatehouse on the right edge, and glowing emerald rune rings (`#4ADE80`) embedded flush inside the 6 Hero build pedestals.
- **Areas of Rest (60% Playable Clarity):** Wide, uncluttered lush grass lawns (`#5DBB47`) across both inner S-curve bands, smooth readable sandy-cobble road lanes (`#D6C29F`) free of noisy debris, and a clean shallow-water perimeter border so Heroes, Enemies, and Projectiles pop with instant combat legibility.
- **Detail Density Zones:** Lower-left Giant Ceremonial Sword boulder + banded barrel + pine cluster; bottom-center turquoise brook with arched stone footbridge and miniature timber pier; Spawn trailhead arch `(0, 110)`; Sanctuary Gatehouse Base `(860, 430)`; and the 6 circular/octagonal stone Hero build pedestals.

## 2. Exact Gameplay Geometry & Coordinates (`860 × 540`)
- **Orientation Convention:** `X` runs left (`0`, Spawn side) to right (`860`, Base side); `Y` runs top/north (`0`) to bottom/south (`540`). Never mirror left and right across views.
- **Single Path (3-Tier S-Curve, Left → Right):**
  `(0, 110) → (690, 110) → (690, 270) → (170, 270) → (170, 430) → (860, 430)`
  - **Spawn Gate:** Left edge `(0, 110)` — mossy timber-and-stone Valley Trailhead Arch.
  - **Base Shrine:** Right edge `(860, 430)` — limestone Sanctuary Gatehouse with warm gold crest and glowing emerald crystal.
- **6 Hero Build Slots (Circular/Octagonal Recessed Stone Pedestals with `#4ADE80` Rune Rings):**
  - **Row 1 (Upper Inner Band, `y = 190`):** `Ô 1 (240, 190)` · `Ô 2 (450, 190)` · `Ô 3 (615, 190)`
  - **Row 2 (Lower Inner Band, `y = 350`):** `Ô 4 (250, 350)` · `Ô 5 (450, 350)` · `Ô 6 (660, 350)`
- **Diorama Landmarks (Strictly Outside Playable Road & Pedestal Footprints):**
  - **Giant Ceremonial Sword in Stone (`x: 30..125, y: 315..495`):** Chunky faceted broadsword driven diagonally into a stepped grey cliff boulder, flanked by an oak barrel topped with miniature red pennants and 4–5 puffy miniature rounded pine/bush clusters.
  - **Turquoise Brook & Arched Stone Footbridge (`x: 375..430, y: 405..540`):** Clear turquoise brook slicing cleanly under a compact grey cobblestone footbridge at `(400, 430)` on Lane 3, emptying into the southern water rim next to a tiny wooden boat dock.
  - **Perimeter Framing Flora:** Low rounded emerald canopy clusters along the northern rim (`y: 12..65`) and northeastern cliff edge (`x: 745..845, y: 40..330`), keeping all 6 build slots and all 3 horizontal road tiers completely unobstructed.

## 3. 3-View Orthographic Breakdown
- **Front (Elevation):** Straight-on southern orthographic elevation (`860` units wide, looking north) showing the thick stepped limestone island slab (`~72` units high) beveling smoothly into the turquoise shallow-water base plate (`#38BDF8`) with a small sandy cove on the far left and wooden pier at bottom-center. On the viewer's left rises the tallest silhouette landmark: the Giant Ceremonial Sword embedded at a crisp tilt in its rocky cliff outcrop beside the oak barrel and puffy rounded pines, with the Spawn Trailhead Arch visible behind on the upper-left plateau. At bottom-center, the turquoise brook cuts a notched channel through the cliff rim beneath the low arched cobblestone footbridge on Lane 3. Across the flat tabletop deck, the 6 stone Hero pedestals sit cleanly flush (`~6` units tall) with subtle glowing emerald rune trims. On the viewer's right stands the arched stone Sanctuary Gatehouse (`~95` units tall) with golden battlements and emerald shrine crystal.
- **Top (Plan):** Straight-down orthographic plan view (`Y+`, exact `860 × 540` board, ratio `1.59:1`) centered over the turquoise water rim. Displays the exact 3-tier S-curve sandy-cobble road `(0,110) → (690,110) → (690,270) → (170,270) → (170,430) → (860,430)` with crisp stone curb borders (`#57534E`), Spawn Gate at `(0,110)` on the left edge, and Sanctuary Gatehouse at `(860,430)` on the right edge. All 6 octagonal stone Hero pedestals with glowing `#4ADE80` circular rune inlays sit precisely in two aligned rows: `Ô 1 (240,190)`, `Ô 2 (450,190)`, `Ô 3 (615,190)`, `Ô 4 (250,350)`, `Ô 5 (450,350)`, `Ô 6 (660,350)`. In the lower-left quadrant (`x: 30..125, y: 315..495`) sits the angled Giant Sword hilt, boulder, barrel, and tree cluster; at bottom-center (`x: 400, y: 405..540`) the turquoise brook passes beneath the Lane 3 stone footbridge to the southern pier. Large uninterrupted emerald grass Areas of Rest separate every lane and slot.
- **Side / End (Profile):** Straight-on right-end orthographic profile (`540` units deep, looking west from the Base side) showing the uniform tabletop slab thickness (`~72` units of stepped limestone cliff above the flat turquoise shallow-water base). In the near foreground on the south-right (`y = 430`) stands the arched Sanctuary Gatehouse framing the road exit, while behind it across the flat playable deck rise the rounded perimeter tree clusters on the northern rim (`y: 12..65`), the slight crown of the bottom-center cobblestone footbridge, and the distant tall profile silhouette of the Giant Ceremonial Sword blade and golden crossguard towering on the far southwestern cliff (`y ≈ 385`). Confirms clean vertical layering: water rim → stepped cliff → flat combat deck → flush build pedestals → perimeter landmarks.

## 4. Structure Summary
- **Top Deck (`headOrTop`):** Flat playable `860 × 540` lush meadow plateau with crisp S-curve sandy-cobble path, 6 flush octagonal stone Hero pedestals with glowing emerald rune rings, Giant Sword landmark, and Sanctuary Gatehouse roof crown.
- **Mid Structure (`bodyOrOutfit`):** Stepped terrain borders, cobble road kerbs, arched stone footbridge spanning the turquoise brook, oak barrel and wooden pier props, Valley Trailhead Spawn Arch, and rounded voxel-friendly foliage clusters.
- **Base Slab (`baseOrFeet`):** Chamfered multi-tier grey limestone island cliff rim resting cleanly inside a flat turquoise shallow-water bevel frame with sandy beach accents along the southwest corner.

## 5. Color Palette (60–30–10 Readability Discipline)
| Role | Name | HEX | Surface | Usage |
| :--- | :--- | :---: | :--- | :--- |
| Rest Base | Deep Meadow Shadow | `#1E3A2F` | `matte` | Cel-shaded ink outlines, deep cliff foliage shadows, dark pine bases |
| Rest Mid | Shaded Meadow Turf | `#244739` | `matte` | Subtle grass patch variation, shaded foliage undersides, mossy gate trim |
| Rest Mid | Cobble Road Slate | `#57534E` | `matte` | Recessed road kerbs, stone pedestal bevels, footbridge cobble joints |
| Rest Highlight | Warm Sandy Cobble | `#D6C29F` | `matte` | Primary readable 3-tier S-curve enemy road and southwest sandy beach rim |
| Primary | Lush Diorama Grass | `#5DBB47` | `matte` | Broad flat tabletop meadow lawn (Area of Rest) and puffy miniature treetops |
| Secondary | Stepped Cliff Stone | `#6E7B85` | `matte` | Stepped limestone island cliffs, Giant Sword boulder, Sanctuary Gatehouse walls |
| Secondary | Shallow Turquoise Water | `#38BDF8` | `matte` | Perimeter shallow-water diorama bevel edge and bottom-center brook stream |
| Secondary | Warm Oak Timber | `#8B5A2B` | `matte` | Banded barrel, miniature southern wooden pier, Spawn trailhead beams |
| Metal | Forged Sword Steel | `#C9D6E2` | `metal` | Giant Ceremonial Sword broad blade and Sanctuary Gatehouse iron trim |
| Metal | Ceremonial Hilt Gold | `#F2C94C` | `metal` | Giant Sword crossguard, Sanctuary Gatehouse crest, and landmark accents |
| Emissive Accent | Sanctuary Rune Emerald | `#4ADE80` | `emissive` | Glowing circular rune inlay on all 6 Hero build pedestals and Base Shrine crystal |
| Secondary | Banner Crimson | `#D9463E` | `matte` | Giant Sword wrapped grip/pommel and miniature barrel pennants |

## 6. Turnaround Sheet Plan
- **Sheet 1 (`map_01_3view.jpg`):** Single 16:9 orthographic sheet on `#FFFFFF` pure white background arranging **Front (Elevation)**, **Top (Plan)**, and **Side / End (Profile)** with dashed alignment guides, exact `860 × 540` S-curve road and 6 pedestal coordinates, and zero perspective distortion.
