# Object Visual Spec — Map 3: Cầu Đá Pháo Đài (`map_03`)

> **Category:** `prop_environment` · **View Tier:** `3_view_orthographic` · **Symmetry:** `symmetric` *(fixed tabletop orthographic projection)* · **Board Size:** `860 × 540` (`~1.59:1`) · **Biome:** `1. Thung Lũng Cỏ (Meadow Valley — Biome Exam)`

## 1. Art Direction
- **Art Style:** Stylized Clash-style miniature 3D tabletop fortress island diorama rendered as a crisp 2D cel-shaded orthographic technical sheet (`voxel-ready`, chunky beveled limestone masonry, vibrant conical castle turrets, dark meadow-slate ink outlines `#1E3A2F`, zero pure-black lines).
- **Silhouette Summary:** Floating emerald-and-limestone fortress tabletop island (`860 × 540`, ratio `1.59:1`) bisected visually by a sunken turquoise waterfall ravine spanned by the raised **Arched Stone Viaduct / Central Bridge** where the figure-8 enemy path crosses TWICE at `(430, 270)`. Crowned on the upper-right / Base edge by the iconic **Twin-Turret Medieval Fortress Castle** featuring vibrant royal-blue and crimson-red conical roofs, fluttering pennants, golden battlements, and a cascading turquoise moat waterfall, balanced by dark conifer pine clusters and 6 rune-lit Hero build pedestals (with `Ô 3` and `Ô 4` dominating the central bridge kill-zone).
- **Value Gradient (Bottom → Top):**
  - **Lower Base (Darkest Grounding):** Deep ravine shadows (`#1E3A2F`), stepped grey limestone island cliff walls (`#6E7B85`), and sunken turquoise waterfall basin & shallow-water perimeter rim (`#38BDF8`).
  - **Mid Body (Balanced Playable Deck):** Clean lush emerald meadow terraces (`#5DBB47`) with shaded pine-moss tones (`#244739`), contrasted cleanly against the warm sandy-cobble figure-8 fortress road (`#D6C29F`) trimmed with cobble slate parapet borders (`#57534E`) across the central bridge.
  - **Upper Focal (Highest Contrast Crown):** Twin-Turret Medieval Fortress Castle crowning the upper-right / Base edge — vibrant royal-blue turret roof (`#3B82F6`), crimson-red turret roof (`#DC2626`), golden crenellated battlements (`#E6B84C`), festive pennant bunting, arched central bridge keystones, and glowing emerald rune rings (`#4ADE80`) embedded inside all 6 Hero pedestals.
- **Areas of Rest (60% Playable Clarity):** Flat uncluttered lush meadow terraces on both banks of the ravine, smooth readable figure-8 cobblestone road surface and bridge deck free of distracting scatter, and clean water edge borders so heavy armored waves and Hero spells read instantly.
- **Detail Density Zones:** Raised central Arched Stone Viaduct / Bridge spanning the sunken turquoise waterfall ravine at `(430, 270)`; upper-right / Base-edge Twin-Turret Medieval Fortress Castle with cascading moat waterfall; upper-left Siege Trailhead Spawn Arch `(0, 150)`; and the 6 circular/octagonal stone Hero build pedestals flanking the bridge kill-zone (`Ô 3`, `Ô 4`).

## 2. Exact Gameplay Geometry & Coordinates (`860 × 540`)
- **Orientation Convention:** `X` runs left (`0`, Spawn side) to right (`860`, Fortress Base side); `Y` runs top/north (`0`) to bottom/south (`540`). Never mirror left and right across views.
- **Single Path (Figure-8 Loop Crossing Central Stone Bridge TWICE, Upper-Left → Bottom-Right):**
  `(0, 150) → (430, 150) → (430, 400) → (180, 400) → (180, 270) → (690, 270) → (690, 140) → (690, 420) → (860, 420)`
  - **Double-Crossing Central Bridge Hub:** Enemies first march south across `(430, 270)` on leg `(430,150) → (430,400)`, loop around the lower-left bend `(180,400) → (180,270)`, and cross `(430, 270)` a SECOND time heading east on `(180,270) → (690,270)` before traversing the eastern fortress spur `(690,270) → (690,140) → (690,420)` into the Base gate `(860,420)`.
  - **Spawn Gate:** Upper-left edge `(0, 150)` — reinforced limestone-and-oak Siege Trailhead Arch.
  - **Base Fortress Gate:** Bottom-right edge `(860, 420)` — fortified bailey portcullis gate connected to the Twin-Turret Medieval Fortress Castle curtain wall, crowned with glowing emerald sanctuary crystal (`#4ADE80`).
- **6 Hero Build Slots (Circular/Octagonal Stone Pedestals with `#4ADE80` Glowing Rune Rings):**
  - `Ô 1 (260, 205)` — upper-left inner loop terrace
  - `Ô 2 (355, 335)` — lower-left inner loop terrace
  - `Ô 3 (515, 205)` — **central bridge kill-zone (north flank)**
  - `Ô 4 (515, 340)` — **central bridge kill-zone (south flank)**
  - `Ô 5 (615, 195)` — inner east courtyard overlooking spur & central bridge approach
  - `Ô 6 (765, 345)` — fortress approach pedestal directly guarding the Base gate
- **Diorama Landmarks (Strictly Outside Playable Road & Pedestal Footprints):**
  - **Raised Arched Stone Viaduct / Central Bridge (`x: 385..475, y: 225..315`):** Thick vaulted limestone bridge crossing directly over a sunken turquoise waterfall ravine (`#38BDF8`) cutting beneath the central causeway from a north-central cliff spring (`x ≈ 455, y: 15..110`) through the arched viaduct underpass (`(430, 270)`) and tumbling over the southern island rim (`x ≈ 460, y = 540`) in a white-foamed waterfall.
  - **Twin-Turret Medieval Fortress Castle (`x: 735..860, y: 30..295` + Bailey Gate at `(860, 420)`):** Iconic two-tower miniature citadel perched on a stepped eastern limestone crag — cylindrical west turret with royal-blue conical roof (`#3B82F6`) & fluttering blue pennant, cylindrical east turret with crimson-red conical roof (`#DC2626`) & red pennant, miniature pennant bunting strung between roofs, golden crenellated courtyard battlements (`#E6B84C`), and a central arched stone sluice pouring a bright turquoise cascading moat waterfall (`#38BDF8`) down the cliffside.
  - **Stylized Conifer Pine Clusters (`#1E3A2F` / `#244739` / `#5DBB47`):** Crisp layered triangular evergreen pines framing the lower-left cliff (`x: 20..145, y: 315..505`), northern ravine bank (`x: 160..375, y: 15..95`), and fortress south cliff toe (`x: 720..845, y: 465..525`).

## 3. 3-View Orthographic Breakdown
- **Front (Elevation):** Straight-on southern orthographic elevation (`860` units wide, looking north) showcasing the dramatic multi-level fortress island profile. The thick stepped grey limestone cliff slab (`~78` units tall) is cleanly split near center (`x ≈ 430..465`) by the sunken turquoise waterfall ravine cascading down into the shallow turquoise water base (`#38BDF8`), spanned directly overhead by the **Raised Arched Stone Viaduct / Central Bridge** (`+18` units arch crown with low stone parapets). On viewer's left stand dark triangular conifer pine clusters along the southwestern cliff and the stone Spawn Arch behind at `(0, 150)`. Across the flat meadow terraces sit the 6 flush stone Hero pedestals (`~6` units tall). Towering on viewer's right rises the hero silhouette of Biome 1: the **Twin-Turret Medieval Fortress Castle** (`~145` units tall) with its royal-blue left conical turret, crimson-red right conical turret, strung pennants, golden crenellated battlements, central cascading moat waterfall, and fortified Base Bailey Gate at `(860, 420)`.
- **Top (Plan):** Straight-down orthographic plan view (`Y+`, exact `860 × 540` board, ratio `1.59:1`) framed by stepped limestone cliffs and a turquoise shallow-water rim. Displays the exact figure-8 cobblestone road crossing the central viaduct intersection `(430, 270)` TWICE: `(0,150) → (430,150) → (430,400) → (180,400) → (180,270) → (690,270) → (690,140) → (690,420) → (860,420)`. The sunken turquoise waterfall ravine slices clearly beneath the raised arched stone bridge from the north-central spring to the southern waterfall cliff. Places all 6 circular/octagonal stone Hero pedestals with glowing `#4ADE80` rune rings at exact gameplay coordinates: `Ô 1 (260,205)`, `Ô 2 (355,335)`, `Ô 3 (515,205)` (central bridge kill-zone north), `Ô 4 (515,340)` (central bridge kill-zone south), `Ô 5 (615,195)`, and `Ô 6 (765,345)`. Crowning the upper-right crag (`x: 735..860, y: 30..295`) is the top plan of the Twin-Turret Medieval Fortress Castle showing its circular blue and red conical turret roofs, golden courtyard parapet, cascading blue moat sluice, and connected Base gatehouse at `(860, 420)`, framed by crisp dark conifer pines on the outer cliffs.
- **Side / End (Profile):** Straight-on right-end orthographic profile (`540` units deep, looking west from the Fortress Base edge) displaying the stepped limestone cliff slab above the flat turquoise water rim and the towering layered silhouettes of the eastern fortress complex. On the northern-right crag (`y: 30..295`) rise the twin conical castle turrets (royal blue and crimson red roofs with fluttering pennants), golden crenellations, and cascading turquoise moat waterfall dropping cleanly into the cliff moat; along the southern-right approach (`y = 420`) sits the fortified Base Bailey Gate with emerald beacon crystal. Beyond the fortress courtyard across the central meadow plateau, the raised arch profile of the Central Stone Viaduct rises cleanly over the sunken ravine at `y = 270`, flanked by the flush Hero pedestals and outer conifer pine silhouettes.

## 4. Structure Summary
- **Top Deck (`headOrTop`):** Flat playable `860 × 540` meadow plateau divided by the sunken central waterfall ravine, connected by the raised Arched Stone Viaduct / Central Bridge carrying the figure-8 sandy-cobble road, 6 flush rune-lit stone Hero pedestals, and crowned on the upper-right by the Twin-Turret Medieval Fortress Castle.
- **Mid Structure (`bodyOrOutfit`):** Vaulted stone bridge masonry and low cobble road curbs, fortified bailey curtain walls and golden battlements, blue and red conical turret towers with bunting flags, cascading waterfall sluices, Siege Trailhead Spawn Arch, and layered voxel-friendly evergreen pine clusters.
- **Base Slab (`baseOrFeet`):** Deep stepped grey limestone island cliff slab notched at center-south for the ravine waterfall outflow and at east for the castle moat cascade, beveling cleanly into a flat turquoise shallow-water border.

## 5. Color Palette (60–30–10 Readability Discipline)
| Role | Name | HEX | Surface | Usage |
| :--- | :--- | :---: | :--- | :--- |
| Rest Base | Deep Meadow Shadow | `#1E3A2F` | `matte` | Cel-shaded dark ink outlines, deep ravine overhangs, dark evergreen pine base |
| Rest Mid | Shaded Meadow Turf | `#244739` | `matte` | Shaded conifer layers, damp ravine moss, recessed grass tone variation |
| Rest Mid | Cobble Road Slate | `#57534E` | `matte` | Bridge stone parapets, road kerbs, pedestal bevels, portcullis stone frame |
| Rest Highlight | Warm Sandy Cobble | `#D6C29F` | `matte` | Primary readable figure-8 enemy road and bridge deck paving |
| Primary | Lush Diorama Grass | `#5DBB47` | `matte` | Clean flat tabletop meadow terraces (Area of Rest) and bright pine tips |
| Secondary | Stepped Cliff Stone | `#6E7B85` | `matte` | Stepped limestone cliffs, vaulted central bridge arches, fortress castle walls |
| Secondary | Ravine Turquoise Water | `#38BDF8` | `matte` | Sunken central waterfall ravine, castle moat cascade, island shallow-water rim |
| Secondary | Warm Oak Timber | `#8B5A2B` | `matte` | Siege Spawn Arch beams, fortress bailey doors, tiny ravine timber accents |
| Secondary | Fortress Royal Blue | `#3B82F6` | `matte` | Left castle turret conical roof, fluttering blue pennant, bunting triangles |
| Secondary | Fortress Crimson Red | `#DC2626` | `matte` | Right castle turret conical roof, fluttering red pennant, bunting triangles |
| Metal | Citadel Gold Trim | `#E6B84C` | `metal` | Castle golden crenellated battlements, turret finials, and Base gate crest |
| Emissive Accent | Pedestal Rune Emerald | `#4ADE80` | `emissive` | Glowing circular rune rings on all 6 Hero pedestals and Fortress Base beacon |

## 6. Turnaround Sheet Plan
- **Sheet 1 (`map_03_3view.jpg`):** Single 16:9 orthographic sheet on `#FFFFFF` pure white background arranging **Front (Elevation)**, **Top (Plan)**, and **Side / End (Profile)** with dashed alignment guides, exact `860 × 540` figure-8 bridge path and 6 pedestal coordinates, and zero perspective distortion.
