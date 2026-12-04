# GAME DESIGN DOCUMENT (GDD) — SYNERGY TD *(Working Title)*

> **Phiên bản:** 1.2 (Three.js + WebGL2 + 3D Pixel / Voxel — Ngoại hình riêng theo cấp sao, giữ nguyên kích thước)  
> **Trạng thái:** Đã chốt Pre-Production cho kiến trúc 3D Voxel, Rigging & Move Sequence  
> **Ghi chú:** Tài liệu sống (*living document*) làm chuẩn duy nhất cho thiết kế, đồ họa 3D Voxel, animation và lập trình — đồng bộ với `synergy-td-gdd.json`.

---

## 1. Tổng quan & Tầm nhìn (Game Overview & Vision)

### 1.1. High Concept
Một tựa game **Tower Defense 3D phong cách 3D Pixel / Voxel chơi đơn trên nền tảng Web** (**Three.js + WebGL2 + TypeScript 7+**) kết hợp đặt trụ khóa vị trí (kiểu *Kingdom Rush*) với cơ chế **xoay shop mua – tự động gộp nâng sao Hero và kích hoạt bộ Tộc/Hệ (*Traits & Synergies*)** (kiểu *Teamfight Tactics*), vận hành trên pipeline dựng model voxel có texture/material, rigging cho animation và xây dựng **Move** dưới dạng chuỗi (sequence) nhiều actions.

* **Thể loại (Genre):** Tower Defense × Auto-Battler (Roll & Pick / Synergy Builder).
* **Chiều không gian (Dimension):** **3D** (3D Pixel / Voxel, góc nhìn Isometric / Top-down cố định).
* **Game tham chiếu (Comps):** *Kingdom Rush* (địa hình, nhịp wave, chấm sao màn chơi), *Teamfight Tactics* (shop xoay bài, gộp 3 sao, Tộc/Hệ, lãi suất), *Crossy Road / Cube World* (tạo hình 3D Pixel / Voxel sắc nét, dễ đọc khối hình và đổ bóng 3D).

### 1.2. Design Pillars (3 Trụ cột thiết kế — Bộ lọc quyết định)
1. **Ứng biến trước may rủi (Controlled RNG):** Cơ chế xoay shop tạo kịch tính và bất ngờ vui nhộn, nhưng người chơi luôn làm chủ cuộc chơi nhờ quản lý vàng, khóa shop và xoay bài hợp lý.
2. **Sức mạnh đến từ đội hình & vị trí (Synergy & Positioning):** Chiến thắng dựa trên việc kết hợp đúng *Traits & Synergies* và đặt Hero vào điểm nóng địa hình thay vì chỉ dựa vào một đơn vị đơn lẻ.
3. **Vào game nhanh, mượt trên mọi trình duyệt (Instant Cross-Device Web Play):** Không cần cài đặt, chạy mượt trên trình duyệt hỗ trợ WebGL2 ở cả Desktop lẫn Mobile, hiểu luật ngay từ Wave 1.

### 1.3. Target Audience & Platform
* **Target Audience:** Người chơi **solo** yêu thích chiến thuật tính toán, tối ưu kinh tế và build đội hình (fan của *Kingdom Rush*, *Bloons TD*, *TFT*, *Lucky Defense*). Thời lượng mỗi màn ngắn gọn (**5–15 phút**).
* **Platform:** **Web Game Responsive (WebGL2)** — chạy trực tiếp trên trình duyệt **Desktop (chuột + phím tắt)** và **Mobile Web (cảm ứng chạm + kéo-thả)**.

---

## 2. Lối chơi, Vòng lặp & Hệ thống (Core Loop, Mechanics & Systems)

### 2.1. Core Gameplay Loop
```text
[Prep Phase] Mua / Roll Shop ──► Kéo/Đặt Hero vào ô trống ──► Tự động gộp sao & kích Tộc/Hệ
       ▲                                                                    │
       │                                                                    ▼
[Wave End] Nhận thưởng Wave + Lãi suất ◄── [Combat Phase] Wave Start → Hero thi triển Move bắn quái
       │
       ▼ (Hoàn thành toàn bộ Wave)
Thắng màn (Chấm 1–3★ theo Base HP) ──► Mở khóa Map tiếp theo
```

* **Điều kiện Thắng (Win):** Tiêu diệt toàn bộ các đợt quái (waves) của bản đồ trước khi máu nhà chính về 0.
* **Điều kiện Thua (Lose):** Máu nhà chính (Base HP, mặc định `20 HP`) giảm về `0`.

### 2.2. Luật lõi (Core Rules)
* **Nâng cấp (Auto-Merge):** Thu thập đủ **3 bản sao cùng cấp sao** (`3× 1★ → 2★`, `3× 2★ → 3★`) tự động gộp ngay lập tức; mỗi cấp sao chuyển sang **hình dáng 3D Voxel tiến hóa riêng biệt nhưng giữ nguyên kích thước (`1.0×`, không phóng to size)**. Nếu có 1 bản sao đang đứng trên map, Hero đó nâng sao và biến đổi hình dáng **tại chỗ** (ưu tiên giữ vị trí trên map). Cho phép mua bản sao thứ 3 kích hoạt gộp ngay cả khi Bench đang đầy.
* **Vị trí (Locked Positioning):** Hero một khi đã đặt xuống ô xây dựng trên map sẽ **khóa chết vị trí** (không thể di chuyển sang ô khác). Muốn đổi vị trí bắt buộc phải **bán** (nhận lại 70% giá trị) rồi xây mới.
* **Giới hạn số Hero (Natural Map Cap):** Lấy luôn **số ô xây dựng có sẵn trên bản đồ** (5–8 ô tùy map) làm giới hạn số Hero trên sân — không có cơ chế lên cấp mở slot.
* **Tính Synergy theo Hero khác tên (Unique Rule):** Chỉ đếm các Hero **khác tên** đang đứng trên map để kích hoạt mốc Tộc/Hệ (đặt 2 bản sao giống hệt nhau chỉ tính là 1).

### 2.3. Điều khiển, Camera & Nhắm mục tiêu (Controls, Camera & Targeting)
* **Camera:** Camera 3D góc nghiêng **Isometric / Top-down cố định** trên Three.js WebGL2 (`OrthographicCamera` hoặc `PerspectiveCamera` FOV hẹp), tự động fit toàn bộ bàn cờ voxel theo kích thước màn hình, không cần xoay/pan phức tạp.
* **Controls (Desktop + Mobile Touch):**
  * **Đặt Hero:** Hỗ trợ song song **2 cách** — (1) Click/Tap chọn Hero ở Bench → Click/Tap vào ô trống trên bản đồ 3D; và (2) **Kéo-thả (Drag & Drop)** từ Bench chiếu tia **Three.js Raycaster** xuống mặt phẳng ô đặt trên map.
  * **Xem thông số & Bán:** Click/Tap vào Hero 3D trên map (hiện vòng tầm đánh 3D + nút Bán 70%) hoặc trên Bench (nút Bán 100%; Desktop hỗ trợ thêm Chuột phải bán nhanh trên Bench).
  * **Phím tắt (Desktop):** `Space` (Start Wave), `D` (Roll Shop), `F` (Khóa/Mở Shop), `Esc` (Bỏ chọn).
* **Targeting Priority:** Mặc định **`First`** (Hero tự động xoay thân/vũ khí và ưu tiên bắn con quái gần nhà chính nhất trong tầm đánh).

### 2.4. Hệ thống 12 Hero (3 Tộc × 4 Hệ)

#### A. 3 Tộc (Origins — 4 Hero/Tộc — Mốc 2 / 4)
| Tộc (Màu) | Bản sắc | Mốc (2) | Mốc (4) |
| :--- | :--- | :--- | :--- |
| **Hỏa (Pyro)** 🔴 | DoT & Nổ lan | Đòn đánh gây **Thiêu đốt** (6 dmg phép/s trong 3s). | Quái chết khi đang cháy **phát nổ** (45 dmg phép AoE). |
| **Băng (Frost)** 🔵 | Khống chế (CC) | Đòn đánh **làm chậm 20%** tốc chạy trong 2s. | Mỗi 4 đòn Băng **Đóng băng 1.2s** (+20% sát thương nhận vào). |
| **Lôi (Volt)** 🟡 | Tốc đánh & Sét lan | Hero Lôi nhận **+20% tốc độ đánh**. | Mỗi 3 đòn phóng **Sét lan** nhảy sang 3 quái gần nhất (65% dmg). |

#### B. 4 Hệ (Classes — 3 Hero/Hệ — Mốc 2 / 3)
| Hệ (Vai trò) | Đặc trưng | Mốc (2) | Mốc (3) |
| :--- | :--- | :--- | :--- |
| **Xạ Thủ** *(Marksman)* | Tầm xa, đơn mục tiêu, hạ Boss | +15% tầm đánh & +20% chí mạng (160% dmg). | Chí mạng gây **200% dmg** & **xuyên 30% giáp**. |
| **Pháp Sư** *(Mage)* | Sát thương phép (bỏ qua giáp) | +20% sát thương phép cho Pháp Sư. | +35% sát thương phép & +25% bán kính AoE. |
| **Pháo Thủ** *(Artillery)* | Nổ lan diện rộng, dọn bầy đàn | +15% sát thương nổ lan (Splash AoE). | +30% bán kính nổ & mỗi 3 phát gây **choáng 0.4s**. |
| **Hộ Vệ** *(Warden)* | Tầm ngắn ở khúc cua, phá giáp | Hào quang **giảm 25% giáp** quái trong tầm. | Mỗi 5s tạo xung kích **Trói chân (Root) 1.5s** quái trong tầm. |

#### C. Ma trận 12 Hero (Phân bổ đều 1g – 2g – 3g)
| Hệ \ Tộc | **Hỏa 🔴** | **Băng 🔵** | **Lôi 🟡** |
| :--- | :--- | :--- | :--- |
| **Xạ Thủ** | **Ignis** *(1g)* — Cung lửa bắn nhanh | **Freya** *(2g)* — Nỏ băng xuyên 2 mục tiêu | **Raiden** *(3g)* — Súng tỉa sét tầm cực xa |
| **Pháp Sư** | **Pyra** *(2g)* — Cầu lửa nổ phép vùng vừa | **Glacia** *(3g)* — Bão tuyết phép diện rộng | **Spark** *(1g)* — Tia chớp phép bắn nhanh |
| **Pháo Thủ** | **Vulcan** *(3g)* — Đại bác dung nham AoE lớn | **Kael** *(1g)* — Súng cối mảnh băng nổ lan | **Tesla** *(2g)* — Pháo xung điện bắn nhanh |
| **Hộ Vệ** | **Ember** *(1g)* — Khiên lửa chém vòng tròn | **Boreal** *(2g)* — Hào quang băng kìm chân | **Aegis** *(3g)* — Chiến thần sét AoE cận chiến |

* **Hệ số nâng sao:** `1★ = 100% DMG / 100% AS (1.0× DPS)` • `2★ = 165% DMG / 110% AS (~1.82× DPS)` • `3★ = 250% DMG / 118% AS (2.95× DPS)`.

### 2.5. Hệ thống Kinh tế & Shop (Economy & Shop)
| Hạng mục | Thông số chuẩn |
| :--- | :--- |
| **Vàng khởi đầu** | `10g–16g` *(tăng nhẹ theo Biome: Map 1–3: `10–11g` • Map 4–6: `12g` • Map 7–9: `14–15g` • Map 10: `16g` để tránh thua oan vì RNG trên map 2 cổng/đường ngắn và mở bài toán tích lãi từ Wave 1)* |
| **Shop & Hàng chờ (Bench)** | Shop `4 ô` • Bench `6 ô` |
| **Làm mới Shop (Refresh)** | Miễn phí `1 lần` đầu mỗi Prep Phase • Roll tay: `2g` • Khóa Shop: `Miễn phí` (giữ sang 1 wave) |
| **Thưởng qua Wave** | `6g` cơ bản (`+1g` tăng thêm sau mỗi 3 wave) |
| **Lãi suất tiết kiệm (Interest)** | `+1g` cho mỗi `10g` giữ lại cuối wave (tối đa `+3g` ở mốc `30g`) |
| **Hoàn tiền khi bán Hero** | Trên Bench: **100%** tổng giá trị • Đã đặt trên Map: **70%** tổng giá trị (làm tròn xuống, tối thiểu `1g`) |
| **Tỉ lệ bậc giá Shop theo Wave** | • **Wave 1–3:** 75% (1g) / 25% (2g) / 0% (3g)<br>• **Wave 4–6:** 50% (1g) / 40% (2g) / 10% (3g)<br>• **Wave 7+:** 30% (1g) / 45% (2g) / 25% (3g) |

### 2.6. Hệ thống Quái vật (4 Enemy Archetypes)
| Loại quái | Đặc điểm & Chỉ số lõi | Cách khắc chế thiết kế |
| :--- | :--- | :--- |
| **1. Bộ Binh (Grunt)** | Máu & tốc độ trung bình, giáp 0, trừ `1 HP`. | Thước đo DPS cơ bản. |
| **2. Bầy Đàn (Swarm)** | Máu thấp, chạy rất nhanh, đi đông (8–16 con), trừ `1 HP`. | Khắc chế bằng **Băng** (chậm), **Lôi** (sét lan), **Pháo Thủ** (AoE). |
| **3. Giáp Nặng (Armored)** | Đi chậm, máu cao, **giảm 55% sát thương vật lý**, trừ `2 HP`, rơi `+1g`. | Khắc chế bằng **Pháp Sư** (phép xuyên giáp), **Hỏa** (đốt), **Hộ Vệ** (phá giáp). |
| **4. Boss / Tinh Anh (Boss)** | Máu cực dày, **kháng Đóng băng/Choáng/Trói** (chỉ nhận 50% hiệu lực làm chậm), trừ `6 HP`, rơi `+5g`. | Khắc chế bằng **Xạ Thủ chí mạng** + Hero **2★/3★**. |

### 2.7. Hệ thống Rigging & Move Sequence (Action Sequencer)
* **Move = Sequence nhiều Actions:** Mọi động tác chiến đấu (`BasicAttack`, `SkillCast`, `MergeCelebrate`, `EnemyWalk`, `EnemyHit`) không viết cứng trong code render mà được lắp ghép từ **chuỗi các Action nhỏ** (tuần tự hoặc song song):
  * Ví dụ Move `PyraFireball`: `AimTarget` (xoay thân) → `Windup` (nhấc gậy + tụ lửa) → `CastStrike` (vung gậy + phát sự kiện `spawnProjectile` & `sfx_shoot_magic`) → `Recoil` (giật nhẹ) → `Recover` (về dáng Idle).
* **Đồng bộ tốc độ:** `ActionSequencer` tự động scale thời lượng từng Action theo tốc độ đánh (*Attack Speed*) của Hero và hệ số tốc độ trận (`1x` / `2x`).

---

## 3. Luồng game & Trạng thái (Game Flow & Structure)

### 3.1. Sơ đồ chuyển màn hình (Screen Flow)
```mermaid
flowchart LR
    Boot["Boot / Loading"] --> Menu["Main Menu"]
    Menu --> MapSelect["Map Select (10 Màn & Tổng Sao)"]
    MapSelect --> Gameplay["Gameplay Scene"]
    Gameplay --> Pause["Pause Modal (Tiếp tục / Chơi lại / Về Map)"]
    Pause --> Gameplay
    Pause --> MapSelect
    Gameplay --> Victory["Victory Modal (1–3★ + Map tiếp theo)"]
    Gameplay --> Defeat["Defeat Modal (Chơi lại / Đổi Map)"]
    Victory --> MapSelect
    Victory --> Gameplay
    Defeat --> Gameplay
    Defeat --> MapSelect
```

### 3.2. Cấu trúc mở khóa & Xếp hạng sao (Progression & Persistence)
* **Mở khóa tuyến tính:** Ban đầu mở sẵn **Map 1**. Chiến thắng Map `N` sẽ tự động mở khóa Map `N + 1` (đến hết Map 10).
* **Chấm điểm 1–3 Sao (*Kingdom Rush* style):**
  * **3★ (Hoàn hảo):** Kết thúc màn với `≥ 18 / 20 HP` nhà chính.
  * **2★ (Tốt):** Kết thúc màn với `10 – 17 / 20 HP`.
  * **1★ (Đạt):** Kết thúc màn với `1 – 9 / 20 HP`.
  * *(Chơi lại màn cũ luôn lưu kỷ lục số sao cao nhất; tổng sao tối đa toàn game: `30★`).*
* **Lưu tiến trình (`localStorage`):** Lưu tự động ngay khi kết thúc màn dưới key `synergy_td_save_v1`:
  ```json
  {
    "version": 1,
    "unlockedMap": 1,
    "starsByMap": { "map_01": 3 },
    "audioMuted": false
  }
  ```

---

## 4. Thiết kế màn chơi & Thế giới (World & Level Design)

10 màn chơi địa hình **3D Voxel** được chia thành **4 Vùng đất (Biomes)** với độ phức tạp địa hình và áp lực chiến thuật tăng dần rõ rệt:

| Vùng đất (Biome) | Bản đồ | Đường đi & Cổng Spawn | Ô xây dựng (Cap) | Số Wave | Bài toán chiến thuật trọng tâm |
| :--- | :---: | :--- | :---: | :---: | :--- |
| **1. Thung Lũng Cỏ** *(Voxel Xanh trầm)* | Map 1–3 | 1 đường chữ S đơn giản, 1 cổng Spawn | **6 ô** | **7 wave** | Làm quen Core Loop, Shop Roll, gộp 2★ và cách khắc chế 4 loại quái (Swarm, Armored, Boss). |
| **2. Đỉnh Băng Giá** *(Voxel Lam xám)* | Map 4–6 | Có **ngã rẽ hoặc 2 cổng Spawn** hội tụ về 1 Base • **❄ Kháng Băng -35% DMG** | **6–7 ô** | **8–9 wave** | Ép người chơi chia hỏa lực cho 2 nhánh, tránh spam Mono-Băng (dùng Băng làm CC, phối Hỏa/Lôi gây sát thương). |
| **3. Hầm Mỏ Dung Nham** *(Voxel Đỏ nâu tối)* | Map 7–9 | Đường ngắn, khúc cua gấp; Map 9 có 2 cổng Spawn nhập phễu • **🔥 Kháng Hỏa -35% DMG** | **5–6 ô** *(Map 8: +1 ô `+20% AS`; Map 9: `+20% AS` & `+15% Range`)* | **9–10 wave** | Siết xuống 5 ô buộc tích lãi & ghép **2★–3★** sớm; phá thế spam Mono-Hỏa; đánh đổi khóa vị trí trên Ô Cường hóa. |
| **4. Thành Cổ Sấm Sét** *(Voxel Tím đen)* | Map 10 | **2 cổng Spawn** đối xứng gộp tại cổng thành • **⚡ Kháng Lôi -35% DMG** | **8 ô** *(gồm 1 ô trung tâm `+15% DMG`)* | **12 wave** | Thử thách tổng hợp: phá thế spam Mono-Lôi, tận dụng 8 ô phối chéo đa Tộc + Hệ cùng 3 đợt Boss. |

> **Thiết kế chi tiết 10 màn & Sawtooth Beat Sheet:** Xem [level-design-10-maps.md](./level-design-10-maps.md).

---

## 5. Nhân vật & Bối cảnh thế giới (Characters & Theme — Rút gọn)

Tuân thủ **Scope OUT** (*không làm cốt truyện phức tạp, không hội thoại, không cắt cảnh*), phần thế giới quan chỉ đóng vai trò **mỏ neo thẩm mỹ** để thống nhất Art 3D Voxel & tên gọi:

* **Bối cảnh 1 câu:** *Triệu hồi các Anh hùng 3D Voxel thuộc 3 Nguyên tố Hỏa – Băng – Lôi để bảo vệ Thánh Điện trước binh đoàn Quái vật xâm lăng.*
* **Nhận diện hình khối (Silhouette) cho 12 Hero & 4 Quái:**
  * **Tộc quyết định Bảng màu & Material:** Hỏa (Đỏ cam + emissive lửa), Băng (Xanh băng + tinh thể), Lôi (Vàng tím + tia chớp).
  * **Hệ quyết định Vũ khí & Silhouette 3D:** Xạ Thủ (Cung/Nỏ/Súng dài vươn ra), Pháp Sư (Gậy phép phát sáng + mũ/áo choàng), Pháo Thủ (Khẩu đại bác/cối to bên cạnh), Hộ Vệ (Khiên lớn/giáp vai dày).
  * **Quái vật:** Bộ Binh (Goblin/Slime voxel giáp nhẹ), Bầy Đàn (Sói/Dơi voxel nhỏ chạy nhanh), Giáp Nặng (Hiệp sĩ sắt/Golem voxel khiên lớn), Boss (Ác ma/Rồng đất voxel kích thước gấp đôi).

---

## 6. Định hướng Đồ họa, UI/UX & Âm thanh (Art, UI/UX & Audio Direction)

### 6.1. Art Direction & Pipeline 3D Pixel / Voxel
* **Phong cách:** **3D Pixel / Voxel** sắc cạnh, tươi sáng, sử dụng texture pixel (`NearestFilter`) kết hợp **Material PBR / Toon** (`MeshStandardMaterial` / `MeshToonMaterial` + `emissive`) để tạo *look & feel* có chiều sâu khối dưới ánh sáng WebGL2.
* **Pipeline Asset & Animation 3 bước:**
  1. **Dựng 3D Voxel Model + Texture & Material:** Thiết kế model dạng khối voxel (bằng MagicaVoxel/Blockbench hoặc procedural voxel builder), gán bảng màu palette texture sắc nét và vật liệu phù hợp từng chất liệu (đá, kim loại, năng lượng phát sáng).
  2. **Rigging cho Animation:** Gắn hệ thống khớp phân cấp (`root → pelvis → torso / head / leftArm / rightArm / weapon / leftLeg / rightLeg`) bằng Bone/Object3D pivot để xoay, nhún, vung vũ khí độc lập từng bộ phận.
  3. **Build Move (Sequence nhiều Actions):** Lắp ghép các **Move** từ chuỗi nhiều **Actions** tuần tự/song song (ví dụ: `aim → windup → swing/cast → triggerVFX → recoil → recover`), dễ tái sử dụng giữa các Hero cùng Hệ.
* **Nguyên tắc Readability 3D:**
  * Nền bản đồ voxel dùng tông **trầm / ít bão hòa**; Hero, Quái, Đạn và VFX dùng màu **bão hòa cao**, có ánh sáng `DirectionalLight + HemisphereLight` và bóng bám đất.
  * **Phân biệt cấp sao (Giữ nguyên kích thước `1.0×` — Tiến hóa hình dáng riêng):** Tuyệt đối **không phóng to kích thước Hero khi lên sao** (`1★ = 2★ = 3★` cùng chiều cao & footprint trên ô xây dựng để không che khuất tầm nhìn và giữ mật độ voxel đồng nhất). Thay vào đó, mỗi cấp sao sở hữu **hình dáng & trang bị 3D Voxel khác biệt hoàn toàn**:
    * **`1★` (Dạng Cơ bản — Base Form):** Giáp nhẹ tối giản, mũ cơ bản, vũ khí đơn tiêu chuẩn theo Hệ.
    * **`2★` (Dạng Tinh nhuệ — Veteran Form):** Thay đổi silhouette với giáp vai (pauldrons), mũ giáp/mũ trụ có mào, áo choàng lưng, vũ khí 2 lớp cải tiến và viền bạc/xanh lam + vòng đế mảnh.
    * **`3★` (Dạng Huyền thoại — Ascended Form):** Biến hóa hình dáng hoàn toàn khác biệt (vẫn gọn trong cùng kích thước `1.0×`) với vương miện/sừng nguyên tố, giáp viền vàng kim, đôi cánh/ấn huyền năng sau lưng, vũ khí thức tỉnh phát sáng mạnh (`emissive`) và vòng ấn vàng 3D dưới chân.

### 6.2. UI/UX Responsive (Desktop + Mobile Web)
* **Kiến trúc Hybrid:** **Three.js WebGL2 Canvas** render thế giới 3D Voxel ở trung tâm; HTML/CSS Overlay lo toàn bộ HUD sắc nét.
* **Layout Desktop (`≥ 1024px`):** Bố cục 3 cột (Top Bar thông số + Trái: Synergy + Giữa: Three.js Canvas + Phải: Inspector + Dưới: Bench 6 ô & Shop 4 thẻ).
* **Layout Mobile Web (`< 1024px` — tối ưu màn hình ngang & dọc):**
  * Bản đồ 3D chiếm tối đa chiều rộng màn hình.
  * **Synergy Panel & Inspector** thu gọn thành **Drawer / Bottom Sheet** chạm để mở/đóng.
  * **Vùng chạm tối thiểu `≥ 44×44px`** cho mọi nút, ô Shop, Bench và ô đặt Hero.
  * Kéo-thả (Drag & Drop) hiển thị **hologram Hero 3D + vòng tầm đánh** theo ngón tay (offset nhẹ lên trên để không bị che ô đặt).

### 6.3. Audio Direction (2 BGM + 12 SFX thiết yếu)
* **Nhạc nền (BGM — định dạng `.ogg`/`.mp3` nhẹ, loop mượt):**
  1. `bgm_prep` — Nhạc fantasy nhẹ nhàng, nhịp chậm dùng cho Main Menu, Map Select và Prep Phase.
  2. `bgm_combat` — Nhạc dồn dập, kịch tính dùng cho Combat Phase (tăng nhịp khi Boss xuất hiện).
* **Hiệu ứng âm thanh (12 SFX cốt lõi):**
  1. `sfx_buy` (tiếng đồng xu leng keng)
  2. `sfx_roll` (tiếng xào bài / xoay xúc xắc)
  3. `sfx_place` (tiếng đặt khối trụ chắc nịch)
  4. `sfx_sell` (tiếng thu hồi vàng)
  5. `sfx_merge` (âm thanh bùng sáng hoành tráng khi lên `2★` / `3★`)
  6. `sfx_shoot_arrow` (Xạ Thủ bắn tên/đạn)
  7. `sfx_shoot_magic` (Pháp Sư phóng phép)
  8. `sfx_shoot_cannon` (Pháo Thủ bắn + nổ trầm)
  9. `sfx_hit_freeze_volt` (tiếng vỡ băng / tia sét giật)
  10. `sfx_base_hit` (cảnh báo khi quái lọt qua Base)
  11. `sfx_victory` (fanfare chiến thắng + tiếng từng ngôi sao hiện lên)
  12. `sfx_defeat` (nhạc trầm thất bại)
* **Điều khiển âm thanh:** Nút **Mute / Unmute** trên Top Bar (lưu vào `localStorage`), tự động mở khóa AudioContext ở lượt chạm đầu tiên.

---

## 7. Thông số Kỹ thuật, Phạm vi & Quản trị Rủi ro (Technical Specs, Scope & Risks)

### 7.1. Tech Stack & Kiến trúc
* **Engine & Tooling:** **Three.js (WebGL2)** • **TypeScript 7+** (`strict: true`) • **Vite 6** • **Vitest** (unit test cho hệ thống lõi) • **MagicaVoxel / Blockbench** (dựng model voxel & rigging).
* **Kiến trúc tách lớp (Data-Driven):**
  * `src/data/` — Toàn bộ số liệu cân bằng (Heroes, Traits, Enemies, Economy, 10 Maps, định nghĩa Move Sequences).
  * `src/systems/` — Logic thuần TypeScript độc lập với Three.js (`EconomySystem`, `ShopSystem`, `MergeSystem`, `SynergySystem`, `SaveSystem`).
  * `src/render/` (hoặc `src/engine/`) — Three.js WebGL2 Renderer, Voxel Model/Material Factory, Rigging Controller, `ActionSequencer` (Move runner), Camera & Raycaster.
  * `src/ui/` — HTML/CSS HUD Overlay responsive (giao tiếp 2 chiều qua `EventBus`).

### 7.2. Mục tiêu Hiệu năng (Performance Targets)
* **Framerate:** Ổn định **60 FPS** trên trình duyệt Desktop phổ thông và **≥ 45–60 FPS** trên điện thoại tầm trung khi có 40+ quái voxel & VFX cùng lúc.
* **Dung lượng tải ban đầu (Initial Load):** `< 12–15 MB` toàn bộ asset 3D & âm thanh.
* **Trình duyệt hỗ trợ:** Chrome, Safari (iOS/macOS), Firefox, Edge bản mới hỗ trợ **WebGL2**.

### 7.3. Phạm vi dự án (Scope IN & OUT)
* **Scope IN (Làm):** 10 màn chơi địa hình 3D Voxel (4 Biomes) với hệ thống mở khóa & chấm 1–3 sao; 12 Hero 3D Voxel (3 Tộc × 4 Hệ) có texture/material, rigging và Move chuỗi nhiều actions; 4 loại Quái; Shop + Bench + Auto-merge 3★; Three.js + WebGL2 + TypeScript 7+; Drag & Drop Raycasting + Click-to-place; 2 BGM + 12 SFX; Responsive Desktop & Mobile Web; lưu tiến trình `localStorage`.
* **Scope OUT (Không làm):** Không cốt truyện phức tạp / hội thoại, không hệ thống nâng cấp chỉ số RPG / trang bị ngoài trận, không Online Multiplayer / PvP / Bảng xếp hạng server, không Procedural Map Generation.

### 7.4. Bảng Rủi ro & Cách phòng ngừa (Risk Register)
| Rủi ro | Mức độ | Biện pháp giảm thiểu |
| :--- | :---: | :--- |
| **Chật chội HUD & kéo-thả Raycasting trên Mobile Web (< 1024px)** | Cao | Tách Synergy/Inspector thành Drawer đóng mở; test sớm trên viewport `390×844` và `844×390`; offset vị trí thả ngón tay khi Drag & Drop. |
| **Tụt FPS WebGL2 do quá nhiều draw calls voxel / shadow map nặng** | Cao | Dùng `InstancedMesh` / `MergedGeometry` cho địa hình & hạt VFX, chia sẻ palette Material, giới hạn shadow map và `devicePixelRatio <= 2`. |
| **Lệch nhịp giữa Move Sequence và logic sát thương khi bật 2x** | Trung bình | Cho `ActionSequencer` chạy theo `deltaTime * gameSpeed` và kích hoạt projectile/damage qua event hook gắn trực tiếp trong Move. |
| **Mất cân bằng giữa 10 Map & 12 Hero** | Trung bình | Giữ toàn bộ chỉ số trong `src/data/` để cân bằng nhanh không đụng code; gắn công cụ log DPS/tỉ lệ thắng trong dev mode. |

---

## 8. Mô hình kinh doanh & Phát hành (Monetization & Distribution)

* **Mô hình:** **Miễn phí 100% (Freeware)** — Không quảng cáo (No Ads), không giao dịch trong game (No IAP), không thu thập dữ liệu người dùng.
* **Mục tiêu:** Hoàn thiện sản phẩm chất lượng cao cho mục đích học tập, làm Portfolio và phát hành cộng đồng.
* **Kênh phát hành dự kiến:** Build tĩnh (`vite build` → thư mục `dist/`) đóng gói lên **itch.io** (HTML5 Web Embed) và/hoặc host miễn phí qua **GitHub Pages / Cloudflare Pages**.
