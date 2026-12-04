# SYNERGY TD — THIẾT KẾ CHI TIẾT ĐỘ KHÓ & NHỊP WAVE (10 MAPS)

> **Cơ sở thiết kế:** Áp dụng trực tiếp từ [docs/GDD.md](./GDD.md) và knowledge pack [knowledge/tower-defense-flow-design/](../knowledge/tower-defense-flow-design/synergy-td-flow-rules-and-map-application.md).  
> **Mục tiêu Flow:** Giữ người chơi trong **Kênh Flow (A1 → A4)** xuyên suốt 10 màn chơi—mỗi màn giới thiệu hoặc biến tấu một **bài toán không gian / kinh tế mới** chứ không chỉ nhân `hpScale`.

---

## 1. Năm Nguyên tắc Khóa Độ khó & Nhịp điệu (Flow Rules)

1. **Nhịp Răng cưa (Sawtooth Pacing — Căng & Nghỉ):** Không tăng áp lực tuyến tính liên tục. Mọi màn từ 8 wave trở lên đều cài **Wave Thở / Thu hoạch (Breather & Harvest Wave)** ngay trước hoặc sau Mini-Boss để người chơi hồi nhịp, tích lãi và chốt đội hình cho cao trào cuối.
2. **Chu kỳ `Teach → Test → Twist` qua 4 Biomes:**
   - **Biome 1 (Map 1–3):** *Teach* — 1 đường đi, 6 ô; làm quen Core Loop, 4 loại quái, khúc cua cho Hộ Vệ và khắc chế Giáp Nặng.
   - **Biome 2 (Map 4–6):** *Test + Spatial Twist* — Ngã rẽ & 2 cổng Spawn hội tụ; học cách chia hỏa lực 2 nhánh hoặc gom AoE tại giao điểm.
   - **Biome 3 (Map 7–9):** *Economy & Slot Twist* — Siết xuống 5–6 ô trên đường ngắn + xuất hiện **Ô Địa hình Cường hóa**; ép tích lãi, ghép **2★–3★** sớm và tính kỹ luật **khóa vị trí**.
   - **Biome 4 (Map 10):** *Mastery Climax* — 2 cổng Spawn, **8 ô xây dựng**, 12 wave mở khóa tối đa tổ hợp **4 Tộc + 3 Hệ** và 3 đợt Boss.
3. **Player-Centric DDA (Tự chọn độ khó trong lối chơi):** Mọi màn được cân bằng để người chơi an toàn (tiêu vàng sớm) có thể qua màn **1★–2★**, còn người chơi mạo hiểm tích mốc **10g–30g ăn lãi** + đặt Hero tối ưu vào ô đặc biệt sẽ đạt **3★ (≥18/20 HP)**.
4. **Minh bạch Thông tin (Total Information):** Trên các màn 2 đường đi / 2 cổng Spawn (Map 4–6, 9–10), **Next Wave Preview** hiển thị rõ từng cổng Spawn sẽ ra loại quái nào (`Cổng A: 10× Bầy Đàn | Cổng B: 5× Giáp Nặng`) ngay trong Prep Phase để loại bỏ đoán mò.
5. **Không Lock-and-Key & Bù trừ cho Hộ Vệ (Warden):** Mọi màn đều có ít nhất **1–2 ô sát khúc cua chữ U / giao điểm** nơi Hộ Vệ tầm ngắn phủ được 2 đoạn đường, và mọi đợt quái khó đều có **2–3 cách khắc chế độc lập**.

---

## 2. Bảng Tổng quan Đường cong Độ khó 10 Màn chơi

| Map | Tên bản đồ | Biome | Đường đi & Spawn | Ô Hero (Cap) | Ô Đặc biệt | Số Wave | Vàng đầu | `hpScale` (W1 → Cuối) | Vai trò Flow (`T-T-T`) |
| :-: | :--- | :--- | :--- | :-: | :--- | :-: | :-: | :-: | :--- |
| **1** | Thung Lũng Khởi Đầu | 1. Thung Lũng Cỏ | 1 chữ S, 1 Spawn | **6** | Không | 7 | 10g | `1.00 → 2.20` | **Teach:** Core Loop & 4 loại quái |
| **2** | Khúc Cua Đá Cuội | 1. Thung Lũng Cỏ | 1 đường chữ U gấp, 1 Spawn | **6** | Không | 7 | 10g | `1.05 → 2.35` | **Test:** Choke point, Swarm & vai trò Hộ Vệ |
| **3** | Cầu Đá Pháo Đài | 1. Thung Lũng Cỏ | 1 đường vòng số 8, 1 Spawn | **6** | Không | 7 | 11g | `1.10 → 2.55` | **Twist (Exam B1):** Giáp Nặng hộ tống Boss |
| **4** | Hẻm Núi Chia Đôi | 2. Đỉnh Băng Giá | 1 Spawn **rẽ 2 nhánh** gộp cuối | **6** | Không | 8 | 12g | `1.15 → 2.70` | **Teach:** Chia nhánh (nhánh ngắn Swarm / nhánh dài Armored) |
| **5** | Hai Cổng Tuyết Phủ | 2. Đỉnh Băng Giá | **2 Spawn** giao nhau ở tâm chữ X | **7** | Không | 8 | 12g | `1.20 → 2.95` | **Test:** 7 ô kích combo lớn + kill-zone giao điểm |
| **6** | Đỉnh Phong Bão Tuyết | 2. Đỉnh Băng Giá | **2 Spawn** song song, gộp sát Base | **7** | Không | 9 | 12g | `1.25 → 3.25` | **Twist (Exam B2):** Thủ độc lập 2 đường + Twin Boss |
| **7** | Lò Rèn Chật Hẹp | 3. Hầm Mỏ Dung Nham | 1 đường chữ Z ngắn, gấp khúc | **5** | Không | 9 | 14g | `1.30 → 3.55` | **Teach:** Ép **5 ô** — xây sâu (2★/3★) thay vì xây rộng |
| **8** | Cầu Dung Nham Cổ | 3. Hầm Mỏ Dung Nham | 1 vòng ngắn quanh hồ dung nham | **5** | 1 ô **+20% Tốc đánh** | 9 | 14g | `1.35 → 3.85` | **Test:** Đánh đổi khóa vị trí vào Ô Cường hóa (đặt sớm vs đợi 3g) |
| **9** | Ngã Ba Địa Ngục | 3. Hầm Mỏ Dung Nham | **2 Spawn** dồn nhanh vào phễu ngắn | **6** | 1 ô **+20% AS** + 1 ô **+15% Range** | 10 | 15g | `1.40 → 4.20` | **Twist (Exam B3):** Nhịp cực gắt, tối ưu từng ô đặc biệt |
| **10** | Thành Cổ Sấm Sét | 4. Thành Cổ Sấm Sét | **2 Spawn** đối xứng gộp tại cổng thành | **8** | 1 ô trung tâm **+15% DMG** | 12 | 16g | `1.45 → 5.00` | **Mastery Climax:** 8 ô full Synergy (4 Tộc + 3 Hệ), 3 đợt Boss |

> **Ghi chú cân bằng kinh tế:** Vàng khởi đầu tăng nhẹ theo Biome (`10g → 12g → 14–15g → 16g`) để bù lại áp lực 2 đường đi ở Biome 2 và giới hạn 5 ô/đường ngắn ở Biome 3, giúp người chơi không rơi vào vùng **Anxiety** ngay Wave 1–2 vì thiếu hỏa lực mở màn.

---

## 3. Nhịp Wave Chi tiết (Sawtooth Beat Sheet) từng Bản đồ

### Biome 1: Thung Lũng Cỏ (Map 1–3 — 7 Waves)

#### Map 1 — Thung Lũng Khởi Đầu *(Đã triển khai trong `src/data/maps/map1.data.ts`)*
* **Hình học:** Đường chữ S 3 tầng, 6 ô trải đều 2 hàng giữa đường đi.
* **Nhịp Sawtooth (7 Waves):**
  * `W1 (1.00×)` **Warm-up:** `7× Grunt` — làm quen mua & đặt Hero.
  * `W2 (1.15×)` **Teach Swarm:** `5× Grunt + 8× Swarm` — giới thiệu quái chạy nhanh.
  * `W3 (1.25×)` **Teach Armored:** `4× Armored + 7× Grunt` — giới thiệu giáp vật lý 55%.
  * `W4 (1.45×)` **Test Mix:** `12× Swarm + 5× Armored` — kiểm tra kết hợp AoE/CC + Phép/Đốt.
  * `W5 (1.55×)` **Mid-Climax:** `6× Grunt + 1× Boss + 10× Swarm` — ra mắt Boss đầu tiên.
  * `W6 (1.85×)` **Sustained Pressure:** `7× Armored + 16× Swarm + 10× Grunt` — dồn sát thương tổng lực.
  * `W7 (2.20×)` **Climax:** `5× Armored + 2× Boss + 14× Swarm`.

#### Map 2 — Khúc Cua Đá Cuội
* **Hình học:** Đường chữ U gấp 2 khúc liên tiếp; **Ô 2 & Ô 4** nằm lọt lòng khúc cua (phủ 3 đoạn đường → đất diễn cho **Hộ Vệ** và **Pháo Thủ**).
* **Nhịp Sawtooth (7 Waves):**
  * `W1 (1.05×)` **Warm-up:** `8× Grunt`.
  * `W2 (1.18×)` **Swarm Rush:** `14× Swarm` — thưởng lớn nếu đặt Băng/Pháo Thủ ở khúc cua.
  * `W3 (1.30×)` **Breather / Bounty:** `6× Grunt + 4× Armored` — tốc độ chậm, rơi `+4g` thưởng để tích lãi.
  * `W4 (1.50×)` **Double Rush:** `10× Swarm → (nghỉ 1.5s) → 12× Swarm + 3× Armored`.
  * `W5 (1.70×)` **Mid-Climax:** `1× Boss + 14× Swarm` — Swarm che tầm bắn nếu không có AoE/Làm chậm.
  * `W6 (1.95×)` **Armor Wave:** `9× Armored + 8× Grunt` — kiểm tra sát thương phép/phá giáp.
  * `W7 (2.35×)` **Climax:** `2× Boss (cách nhau 3.5s) + 18× Swarm`.

#### Map 3 — Cầu Đá Pháo Đài *(Thi tốt nghiệp Biome 1)*
* **Hình học:** Đường vòng số 8 với 1 cây cầu trung tâm (quái đi qua khu vực trung tâm **2 lần**). **Ô 3 & Ô 4** đặt sát cầu là điểm nóng chiến lược.
* **Nhịp Sawtooth (7 Waves):**
  * `W1 (1.10×)` **Warm-up:** `6× Grunt + 2× Armored`.
  * `W2 (1.25×)` **Mixed Test:** `10× Swarm + 4× Armored`.
  * `W3 (1.40×)` **Armor Wall:** `7× Armored` — buộc người chơi có ít nhất 1 giải pháp xuyên giáp (Pháp Sư / Hỏa / Hộ Vệ).
  * `W4 (1.60×)` **Breather / Tempo:** `12× Grunt + 10× Swarm` — hạ nhịp giáp để người chơi roll ghép 2★.
  * `W5 (1.85×)` **Mid-Climax:** `1× Boss + 6× Armored`.
  * `W6 (2.15×)` **Pincer:** `16× Swarm + 8× Armored`.
  * `W7 (2.55×)` **Biome 1 Climax:** `2× Boss + 8× Armored + 12× Swarm`.

---

### Biome 2: Đỉnh Băng Giá (Map 4–6 — 8–9 Waves)

#### Map 4 — Hẻm Núi Chia Đôi
* **Hình học:** 1 cổng Spawn → tách thành **Nhánh Bắc (ngắn, tốc độ cao)** và **Nhánh Nam (dài, nhiều khúc cua)** rồi nhập lại trước Base. 6 ô chia `2 Bắc + 2 Nam + 2 Giao điểm`.
* **Nhịp Sawtooth (8 Waves):**
  * `W1 (1.15×)` **Teach Split:** Bắc `5× Grunt` | Nam `5× Grunt`.
  * `W2 (1.30×)` **Asymmetric Lane:** Bắc `10× Swarm` | Nam `4× Armored` — dạy đọc Preview theo nhánh.
  * `W3 (1.45×)` **Swap Lanes:** Bắc `4× Armored` | Nam `12× Swarm` — phá thói quen đặt lệch 1 bên.
  * `W4 (1.65×)` **Breather / Harvest:** Bắc `4× Grunt + 3× Armored` | Nam `4× Grunt + 3× Armored` (`+6g` bounty).
  * `W5 (1.85×)` **Mid-Climax:** Bắc `14× Swarm` | Nam `1× Boss + 4× Armored`.
  * `W6 (2.10×)` **Dual Pressure:** Bắc `6× Armored + 8× Swarm` | Nam `6× Armored + 8× Swarm`.
  * `W7 (2.35×)` **Pre-Boss Breather:** `10× Grunt + 6× Armored` (chậm, đủ thời gian gom 2★/3★).
  * `W8 (2.70×)` **Climax:** Bắc `1× Boss + 14× Swarm` | Nam `1× Boss + 6× Armored`.

#### Map 5 — Hai Cổng Tuyết Phủ
* **Hình học:** **2 cổng Spawn** (Tây & Bắc) cắt chéo nhau tạo **Ngã tư chữ X** giữa bản đồ. **7 ô xây dựng** (3 ô ôm sát ngã tư chữ X, 4 ô rải 2 nhánh vào/ra).
* **Nhịp Sawtooth (8 Waves):**
  * `W1 (1.20×)` **Warm-up:** Cổng A `6× Grunt` | Cổng B `6× Grunt`.
  * `W2 (1.35×)` **Crossfire Swarm:** Cổng A `10× Swarm` | Cổng B `10× Swarm` (gặp nhau đúng ngã tư chữ X!).
  * `W3 (1.55×)` **Armored March:** Cổng A `5× Armored` | Cổng B `5× Armored`.
  * `W4 (1.75×)` **Mixed Wave:** Cổng A `14× Swarm` | Cổng B `6× Armored + 6× Grunt`.
  * `W5 (1.95×)` **Mid-Climax:** Cổng A `1× Boss + 6× Grunt` | Cổng B `12× Swarm + 4× Armored`.
  * `W6 (2.20×)` **Breather / Harvest:** Cổng A `5× Armored` | Cổng B `5× Armored` (`+10g` bounty nếu dọn sạch!).
  * `W7 (2.55×)` **Siege:** Cổng A `16× Swarm + 6× Armored` | Cổng B `16× Swarm + 6× Armored`.
  * `W8 (2.95×)` **Climax:** Cổng A `1× Boss + 6× Armored` | Cổng B `1× Boss + 16× Swarm` (đến ngã tư chữ X lệch nhau 2s).

#### Map 6 — Đỉnh Phong Bão Tuyết *(Thi tốt nghiệp Biome 2)*
* **Hình học:** **2 cổng Spawn** chạy **song song độc lập 65% chiều dài** rồi mới gộp lại sát Base. **7 ô** (`3 ô Lane A + 3 ô Lane B + 1 ô Chốt cuối`).
* **Nhịp Sawtooth (9 Waves):**
  * `W1–2 (1.25× → 1.45×)` **Setup 2 Lanes:** Grunt → Swarm + Armored chia đều 2 đường.
  * `W3 (1.65×)` **Lane Overload A:** Lane A `16× Swarm + 4× Armored` | Lane B `6× Grunt`.
  * `W4 (1.85×)` **Lane Overload B:** Lane A `6× Grunt` | Lane B `8× Armored + 10× Swarm`.
  * `W5 (2.10×)` **Mid-Climax (Asymmetric Boss):** Lane A `1× Boss` | Lane B `18× Swarm`.
  * `W6 (2.30×)` **Breather / Economy Pivot:** Lane A `5× Armored` | Lane B `5× Armored` (nhịp chậm, mở tỷ lệ shop 3g mạnh ở W7!).
  * `W7 (2.60×)` **Heavy Dual Mix:** Cả 2 lane `7× Armored + 12× Swarm`.
  * `W8 (2.90×)` **Twin Mini-Rush:** Lane A `1× Boss + 8× Grunt` | Lane B `10× Armored`.
  * `W9 (3.25×)` **Biome 2 Climax:** Lane A `1× Boss + 6× Armored` | Lane B `1× Boss + 16× Swarm` xuất phát đồng thời.

---

### Biome 3: Hầm Mỏ Dung Nham (Map 7–9 — 9–10 Waves — 5–6 Ô)

#### Map 7 — Lò Rèn Chật Hẹp
* **Hình học:** Đường chữ Z ngắn & gấp, 1 Spawn, **chỉ 5 ô xây dựng** (không có ô đặc biệt) → bài học thuần túy về **xây sâu (ghép 2★/3★) & tích lãi**.
* **Nhịp Sawtooth (9 Waves):**
  * `W1–2 (1.30× → 1.50×)` **Fast Start:** `8× Grunt` → `12× Swarm + 4× Grunt` (Vàng khởi đầu `14g` giúp đặt khung 3–4 tướng ngay).
  * `W3 (1.75×)` **Armor Check:** `6× Armored + 6× Grunt`.
  * `W4 (2.00×)` **Swarm Check:** `20× Swarm`.
  * `W5 (2.25×)` **Mid-Climax:** `1× Boss + 8× Swarm + 4× Armored`.
  * `W6 (2.45×)` **Breather / Merge Prep:** `7× Armored` (đi chậm, thưởng `+7g` giúp roll ghép 2★/3★).
  * `W7 (2.80×)` **High Pressure:** `18× Swarm + 8× Armored`.
  * `W8 (3.15×)` **Double Threat:** `1× Boss + 10× Armored`.
  * `W9 (3.55×)` **Climax:** `2× Boss (cách 3s) + 18× Swarm + 6× Armored`.

#### Map 8 — Cầu Dung Nham Cổ
* **Hình học:** Đường vòng ngắn quanh hố dung nham, 1 Spawn, **5 ô** trong đó **Ô 3 (trung tâm)** là **Ô Lò Rèn (`+20% Tốc đánh`)**.
* **Đánh đổi Flow (Interesting Decision):** Đặt tướng 1g vào Ô Lò Rèn để khỏe đầu trận (nhưng sau bán mất 30% vàng), hay chịu khó thủ 4 ô ngoài để dành Ô Lò Rèn cho tướng 2g–3g 2★/3★?
* **Nhịp Sawtooth (9 Waves):**
  * `W1–2 (1.35× → 1.55×)` **Warm-up:** Grunt → Grunt + Swarm.
  * `W3–4 (1.80× → 2.10×)` **Counterplay Push:** Armored dày (`8×`) → Swarm siêu nhanh (`22×`).
  * `W5 (2.40×)` **Mid-Climax:** `1× Boss + 12× Swarm`.
  * `W6 (2.65×)` **Breather / Bounty:** `9× Armored` (`+9g` bounty, chuẩn bị chốt chủ lực trên Ô Lò Rèn).
  * `W7–8 (3.05× → 3.45×)` **Sustained Siege:** `16× Swarm + 9× Armored` → `2× Boss (cách 5s)`.
  * `W9 (3.85×)` **Climax:** `2× Boss + 8× Armored + 20× Swarm`.

#### Map 9 — Ngã Ba Địa Ngục *(Thi tốt nghiệp Biome 3)*
* **Hình học:** **2 cổng Spawn** nhập nhanh thành 1 đường ngắn dẫn thẳng về Base. **6 ô** gồm **1 Ô Lò Rèn (`+20% AS`)** ở điểm nhập phễu và **1 Ô Đài Quan Sát (`+15% Range`)** ở tuyến sau.
* **Nhịp Sawtooth (10 Waves):**
  * `W1–2 (1.40× → 1.65×)` **Opening:** Grunt & Swarm chia 2 cổng.
  * `W3–4 (1.95× → 2.25×)` **Dual Archetype:** Cổng A `8× Armored` | Cổng B `16× Swarm`.
  * `W5 (2.50×)` **Breather / Harvest:** `10× Armored` chia 2 cổng (`+10g` bounty).
  * `W6 (2.85×)` **Mid-Climax:** Cổng A `1× Boss + 6× Armored` | Cổng B `16× Swarm`.
  * `W7 (3.10×)` **Recovery / Tier-3 Pivot:** `14× Grunt + 6× Armored` (mốc tỉ lệ 3g đạt 25%).
  * `W8–9 (3.45× → 3.80×)` **Double Siege:** Wave hỗn hợp dày đặc → `2× Boss` (mỗi cổng 1 con).
  * `W10 (4.20×)` **Biome 3 Climax:** Cổng A `1× Boss + 8× Armored` | Cổng B `1× Boss + 20× Swarm` + `1× Boss` thứ 3 ra sau 4s.

---

### Biome 4: Thành Cổ Sấm Sét (Map 10 — 12 Waves — Chung kết)

#### Map 10 — Thành Cổ Sấm Sét *(Grand Finale)*
* **Hình học:** **2 cổng Spawn** đối xứng chạy 2 cánh vòng cung lớn rồi hợp lưu tại **Quảng trường Cổng Thành**. **8 ô xây dựng** (3 ô Cánh Trái, 3 ô Cánh Phải, 2 ô Quảng trường—trong đó **Ô 7 trung tâm** là **Ô Thánh Điện `+15% DMG`**).
* **Ý đồ Flow:** Với **8 ô**, người chơi đạt đỉnh tự do build đội hình (kích đồng thời **4 Tộc + 3 Hệ**, hoặc **4 Hỏa + 4 Băng**, kèm 2–3 chủ lực 3★).
* **Nhịp Sawtooth (12 Waves):**
  * `W1–2 (1.45× → 1.70×)` **Warm-up & Economy:** Grunt → Swarm + Grunt chia 2 cánh (`16g` đầu trận).
  * `W3–4 (2.00× → 2.35×)` **Dual-Lane Test:** Armored + Swarm xen kẽ 2 cánh.
  * `W5 (2.55×)` **Breather 1 (Harvest):** `12× Armored` chia đều 2 cánh (`+12g` thưởng, nhịp chậm để ăn lãi +3g).
  * `W6 (2.95×)` **Mid-Climax 1:** Cánh Trái `1× Boss + 14× Swarm` | Cánh Phải `8× Armored`.
  * `W7 (3.15×)` **Breather 2 (Tier-3 Pivot):** `16× Grunt + 8× Armored` — bắt đầu khung Shop `30/45/25%` săn tướng 3g.
  * `W8–9 (3.55× → 3.95×)` **Sustained Siege:** Đợt công thành tổng hợp dày đặc ở cả 2 cánh (`20× Swarm + 10× Armored`).
  * `W10 (4.35×)` **Twin Boss Climax:** Cánh Trái `1× Boss + 8× Armored` | Cánh Phải `1× Boss + 18× Swarm`.
  * `W11 (4.50×)` **Final Breather (Last Merge Prep):** `12× Armored` (`+12g` bounty) — cơ hội vàng để chốt **Hero 3★** cuối cùng trước trận chung kết!
  * `W12 (5.00×)` **Grand Finale:** **3 Boss** tiến quân theo nhịp lệch (`0s` Cánh Trái Boss 1, `3s` Cánh Phải Boss 2, `7s` Cánh Trái Boss 3) cùng hộ tống `10× Armored + 24× Swarm`.

---

## 4. Điểm cần Chốt trước khi Code vào `src/data/maps/`

1. **Ô Địa hình Đặc biệt ở Map 8, 9, 10 (`+20% AS`, `+15% Range`, `+15% DMG`):** Đã chuyển hóa quyết định mở ở `GDD.md` thành 3 loại ô trực quan, tạo thêm chiều sâu cho luật **Khóa vị trí** mà không làm phức tạp UI.
2. **Hỗ trợ Đa đường đi (`paths: Vec2[][]`) trong Engine:** Hiện tại `MapConfig` trong `src/core/types.ts` đang dùng 1 mảng `waypoints: Vec2[]`. Để chạy Map 4–6, 9–10, chỉ cần mở rộng nhẹ sang `paths: Vec2[][]` (mỗi `WaveGroup` gắn `pathIndex?: number`, mặc định `0` để tương thích ngược 100% với Map 1).
