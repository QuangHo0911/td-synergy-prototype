# Hero Visual Spec — Pyra (`hero_pyro_pyra`)

> **Tộc (Origin):** Hỏa (`pyro`) · **Hệ (Class):** Pháp Sư (`mage`) · **Bậc giá:** `2g`  
> **Vai trò gameplay:** Pháp sư cầu lửa sát thương phép nổ vùng vừa (`range: 185`, `AS: 0.85`, `splashRadius: 48`, bỏ qua giáp vật lý).

---

## 0. Định hướng Tạo hình (Theo Dota 2 Character Art Guide)

- **Silhouette (Bóng dáng nhận diện):** Thanh mảnh, vương giả và mềm mại hơn Ignis nhưng uy nghi rõ rệt của bậc `2g`. Điểm nhận diện từ góc camera Isometric/Top-Down (`TOP Y+`) là **búi tóc cao cài trâm nhật luân vàng**, **vòng hào quang mảnh bằng tàn lửa lơ lửng sau gáy**, cổ áo dựng cao sáng màu và **đỉnh pháp trượng chứa cầu lửa sống**.
- **Value Gradient (Chuyển sắc độ Dưới → Trên):**
  - *Vùng chân & tà váy dưới (Tối nhất — Value 15–28%):* Váy xẻ tà màu đỏ rượu sẫm chuyển đen than, quần bó đen và guốc gỗ đế thấp tối màu.
  - *Vùng thân giữa (Trung bình — Value 40–60%):* Áo pháp sư kiểu Furisode đỏ son kết hợp đai obi đen than thắt nơ sau lưng.
  - *Vùng cổ, vai, đầu & đỉnh trượng (Sáng nhất — Value 78–98%):* Cổ áo dựng trắng kem viền vàng đồng, trâm nhật luân, vòng lửa sau gáy và cầu lửa rực sáng trên đỉnh pháp trượng.
- **Areas of Rest vs. Detail Density:**
  - *Vùng nghỉ mắt (Areas of Rest):* Mảng thân váy dài màu đỏ rượu tối trơn mượt, phần lưng đai obi đen than và mảng cổ áo trắng kem.
  - *Vùng tập trung chi tiết:* Cụm búi tóc–trâm vàng–vòng lửa sau đầu, họa tiết cánh hoa lửa ở mép tay áo rộng, bùa chú treo ở thắt lưng và lồng lư hương trên đỉnh pháp trượng.

---

## 1. Đầu tóc

- **Kiểu tóc:** Tóc đen ánh than mượt, buộc **búi cao lệch về phía đỉnh sau** gọn gàng, thả hai lọn tóc dài uốn gợn ôm dọc hai bên vai với phần đuôi tóc nhuộm chuyển nhẹ sang màu đỏ rượu trầm. Mái bằng cắt tỉa nhẹ hai bên thái dương.
- **Điểm nhấn Tộc (Trâm Nhật Luân & Hào quang tàn lửa):** Cắm ngang búi tóc là một chiếc **trâm vàng đồng hình đĩa mặt trời cách điệu** hai đầu nhọn như cánh hoa bỉ ngạn. Phía sau gáy lơ lửng một **vòng tròn mảnh đứt đoạn bằng 5 đốm tàn lửa vàng cam** xoay nhẹ — giúp phân biệt ngay Pyra với Ignis ở góc nhìn từ trên xuống.
- **Khuôn mặt & Biểu cảm:** Gương mặt thanh tú, tự tin, làn da sáng ấm; đôi mắt sắc màu vàng đồng phát sáng nhẹ, có chấm son đỏ nhỏ dưới đuôi mắt.
- **Phụ kiện đầu:** Khuyên tai đối xứng nhỏ hình giọt lệ bằng đồng vàng.

---

## 2. Quần áo

- **Áo trong & Cổ áo (Focal Frame):** Áo trong cổ dựng cao màu trắng kem viền chỉ đỏ son và viền vàng đồng mảnh ở cổ, tạo khung sáng ôm lấy gương mặt và vai.
- **Áo khoác pháp sư (Furisode Robe):** Áo pháp sư dáng dài cắt gọn phần eo, mở nhẹ ở vai với **hai tay áo rộng rủ hình cánh bướm** (đặc trưng silhouette Pháp Sư). Mặt ngoài tay áo màu đỏ son chuyển tối về đỏ rượu ở gấu, trang trí họa tiết **cánh hoa sen lửa và sóng mây vàng cam** tập trung ở mép dưới tay áo (giữ thân áo trên sạch để làm vùng nghỉ).
- **Đai lưng (Obi & Talismans):** Đai obi bản rộng màu đen than buộc chắc ngang eo, thắt nơ hình hộp vuông gọn ở sau lưng; bên hông trái treo 2 dải **bùa chú giấy kem viền đỏ** có dấu ấn lửa.
- **Chân váy & Giày (Grounded Base):** Chân váy dài màu đỏ rượu rất sẫm xẻ tà hai bên đùi để dễ cử động (và đọc sạch trong voxel rig), bên trong là quần bó đen than đến mắt cá; chân mang tất ngắn màu đen than và giày pháp sư mũi nhọn màu đen viền đỏ sẫm.

---

## 3. Vũ khí

- **Tên & Kiểu dáng:** **Pháp Trượng Nhật Luân (`Solar Censer Staff`)** — trường trượng cao ngang đỉnh đầu nhân vật, dáng thanh thoát cân đối.
- **Cấu trúc chi tiết:**
  - *Thân trượng:* Gỗ mun đen đánh bóng (`#2A1C1E`) dáng trụ lục giác (dễ chuyển khối voxel), bọc các khoen đồng tối màu (`#9E472A`) theo từng đoạn; phần tay cầm quấn vải đỏ sẫm (`#592024`).
  - *Đỉnh trượng (Focal Head):* Một **vòng lồng lư hương bằng đồng đen chạm rãnh mở (`#9E472A` viền `#E0B45C`)** gồm 2 vành giao nhau hình chữ thập nhẹ, treo 2 dải lụa bùa chú màu kem-đỏ ngắn (`#F2EAE0` / `#D43D2A`) ngay dưới cổ trượng; chính giữa vòng lồng là một **quả cầu lửa sống màu vàng kem-cam (`#FFF4B3` → `#FF8C1A`)** lơ lửng không chạm khung.
- **Thiết kế 3 góc chiếu vũ khí 1★ (`weapon_3view.jpg` — `Front / Top / Side`, sinh TRƯỚC nhân vật):**
  - **Front / Elevation:** Toàn thân pháp trượng dựng thẳng đứng cân đối: đỉnh lồng lư hương đồng cháy 2 vành giao nhau để lộ trọn vẹn quả cầu lửa vàng kem-cam lơ lửng ở chính giữa, 2 dải lụa bùa chú kem-đỏ buông đối xứng ngay dưới cổ trượng, thân gỗ mun lục giác có các đốt khoen đồng đều nhịp và tay cầm quấn vải đỏ sẫm.
  - **Top / Plan:** Góc chiếu thẳng từ đỉnh lồng lư hương xuống cho thấy hình chữ thập vuông góc của 2 vành đồng chạm rãnh ôm quanh quả cầu lửa tròn rực sáng ở tâm, cùng 2 dải lụa bùa chú xòe gọn hai bên trục.
  - **Side / Profile:** Góc nghiêng 90° cho thấy rõ mặt cắt của vành đồng thứ hai ôm cầu lửa, độ dày trụ lục giác thân trượng, các khớp khoen đồng nhô nhẹ và chiều rủ thẳng của dải lụa bùa chú dọc cổ trượng.
- **Tư thế cầm vũ khí trên Turnaround 6 góc (`heldHand: "right"`, `poseStyle`):**
  - *Quy ước Trái/Phải (chống lật gương):* **Tay phải nhân vật (bên TRÁI ảnh Front)** nắm phần tay cầm quấn vải đỏ sẫm của **Pháp Trượng Nhật Luân**, dựng thẳng đứng (hoặc hơi nghiêng ngoài ~6°) song song bên ngoài cánh tay phải và ống tay áo furisode trong dáng A-pose (hoàn toàn không che chắn cổ áo trắng kem, đai obi hay vạt váy). **Tay trái nhân vật (bên PHẢI ảnh Front)** duỗi thả tự nhiên gọn gàng phía trên 2 dải bùa chú hông trái.
  - *Tư thế chiến đấu:* Gắn cứng vào khớp `weapon` tay phải (cầm thẳng đứng khi `idle`, nhấc cao tụ lửa ở `windup` và chỉ thẳng đỉnh trượng về phía quái ở `strike`).

---

## 4. Projectile của vũ khí

- **Tên:** **Cầu Lửa Thiên Thạch (`prop_pyra_fire_orb`)**
- **Thiết kế 3 góc chiếu (`Front / Top / Side`):**
  - **Mặt trước (`Front Elevation`):** Khối **cầu lửa đặc tròn** kích thước lớn hơn mũi tên của Ignis, lõi trong cùng màu trắng vàng rực, bao bọc bởi lớp lửa cam xoáy và 2 vòng quỹ đạo mảnh (1 vòng đồng mảnh + 1 vòng lửa mảnh) nghiêng chéo hình chữ X ôm quanh lõi.
  - **Mặt trên & Mặt bên (`Top Plan / Side Profile`):** Hình giọt cầu lửa chắc nặng có đuôi xoáy hình ốc bằng lửa cam đỏ và khói than nâu mỏng, kèm 3–4 mảnh tàn lửa nhỏ xoay quanh đường bay như vệ tinh.
- **Cảm giác chuyển động:** Bay tốc độ vừa (`430`), nặng và đầm hơn mũi tên của Ignis để người chơi cảm nhận rõ sắp có vụ nổ phép vùng vừa.

---

## 5. Effect của projectile

- **Tên:** **Bùng Nổ Hoa Sen Lửa (`vfx_pyra_lotus_burst`)**
- **Thiết kế 3 góc chiếu (`Front / Side / Top`):**
  - **Mặt trên (`Top Plan`):** Vùng nổ tròn đặc trưng cho bán kính splash `48px`: sát mặt đất in nhanh một **ấn trận vòng tròn đơn giản màu cam vàng** (báo rõ ranh giới sát thương phép), từ tâm nở bung ra **6 cánh lửa lớn hình cánh hoa sen** đối xứng tỏa đều 360°, lõi tâm sáng trắng vàng, rìa ngoài điểm 6 cụm khói tro nhỏ gọn.
  - **Mặt trước & Mặt bên (`Front / Side`):** Dáng bông hoa lửa nở xòe chữ V hướng lên trên, tâm có cột tia sáng vàng mảnh bốc cao ngắn, chân vụ nổ sát đất được neo bằng vòng khói than nâu mỏng.
- **Vai trò thị giác:** Khác hoàn toàn vòng rỗng của Ignis nhờ hình khối **6 cánh hoa sen tỏa tâm** — dễ nhận diện ngay là sát thương phép AoE của Pháp Sư.

---

## 6. Color Palette sử dụng

| Vai trò | Tên màu | Mã HEX | Tỷ lệ | Material & Ứng dụng |
| :--- | :--- | :---: | :---: | :--- |
| **Rest Base (Dark)** | Deep Wine Charcoal | `#2A1C1E` | 32% | `matte` (rough `0.82`) — Tóc, quần bó, giày, đai obi, thân trượng |
| **Rest Mid-Dark** | Crimson Plum | `#592024` | 18% | `matte` (rough `0.80`) — Váy xẻ tà, phần chuyển tối gấu tay áo |
| **Rest Light (Highlight)** | Ivory Silk | `#F2EAE0` | 10% | `matte` (rough `0.74`) — Cổ áo dựng cao, dải bùa chú |
| **Origin Primary** | Scarlet Flame | `#D43D2A` | 22% | `matte` (rough `0.75`) — Áo khoác furisode, cánh lửa ngoài VFX |
| **Origin Secondary** | Burnt Copper | `#9E472A` | 8% | `metal` (rough `0.40`, metal `0.68`) — Khung lồng lư hương, nẹp trượng |
| **Metal Accent** | Antique Gold | `#E0B45C` | 3% | `metal` (rough `0.30`, metal `0.82`) — Trâm nhật luân, viền cổ áo |
| **Skin Tone** | Warm Fair | `#E6BEA5` | — | `matte` (rough `0.74`) — Mặt, cổ, bàn tay |
| **Emissive Accent** | Solar Orange | `#FF8C1A` | 5% | `emissive` (rough `0.35`) — Vòng tàn lửa, hoa văn lửa, lớp lửa giữa |
| **Emissive Core** | Incandescent Cream | `#FFF4B3` | 2% | `emissive` (rough `0.22`) — Lõi cầu lửa đỉnh trượng, lõi đạn & tâm hoa sen |

---

## 7. Checklist Input Tạo hình (Turnaround Prompt Notes — Weapon-First)

- **Quy ước Bất đối xứng (Asymmetry Lock):**
  - *Bên PHẢI nhân vật (bên TRÁI ảnh `FRONT`):* **Tay phải cầm Pháp Trượng Nhật Luân** dựng thẳng gọn bên ngoài ống tay áo phải (đỉnh trượng chứa cầu lửa cao ngang đỉnh đầu, tách biệt rõ khỏi vòng hào quang sau gáy và thân áo).
  - *Bên TRÁI nhân vật (bên PHẢI ảnh `FRONT`):* 2 dải bùa chú giấy kem viền đỏ (1★) / 3 dải bùa chú xếp lớp (2★–3★) treo ở hông trái, tay trái duỗi mở tự nhiên không cầm vũ khí.
- **Sheet Vũ khí 3 góc (`3-View Orthographic`, sinh TRƯỚC từng bậc sao):** `weapon_3view.jpg` (1★), `weapon_2star_3view.jpg` (2★), `weapon_3star_3view.jpg` (3★) — đủ 3 góc `Front (Elevation)`, `Top (Plan)`, `Side (Profile)` cho Pháp Trượng Nhật Luân từng bậc sao.
- **Sheet Nhân vật 6 góc có vũ khí (`6-View Orthographic Turnaround`):** `character_6view.jpg` (1★), `character_2star_6view.jpg` (2★), `character_3star_6view.jpg` (3★) — đủ 6 góc `Front (Z+)`, `Left (X-)`, `Back (Z-)`, `Right (X+)`, `Top (Y+)`, `Bottom (Y-)`; dáng A-pose gọn gàng, tay phải cầm đúng mẫu Pháp Trượng của từng bậc sao không che thân áo, vòng tàn lửa / hào quang mặt trời sau gáy hiện rõ ở cả `Front`, `Back`, `Top`.
- **Sheet Projectile & Effect 3 góc (đã có):** `projectile_3view.jpg` / `projectile_2star_3view.jpg` / `projectile_3star_3view.jpg` (Cầu Lửa Thiên Thạch / Nhật Luân / Nhật Thực) và `effect_3view.jpg` / `effect_2star_3view.jpg` / `effect_3star_3view.jpg` (Bùng Nổ Hoa Sen Lửa).

---

## 8. Nâng cấp 2 Sao (2★ — Viêm Liên Tinh Nhuệ)

> **Định hướng Tạo hình (Dota 2 Character Art Guide — Tier 2 Escalation):**
> - **Silhouette Escalation (`TOP Y+` & Isometric):** Giữ nguyên bộ khung thanh mảnh và tay áo cánh bướm đặc trưng của Pyra 1★, nâng cấp độ uy nghi ở trục vai–đầu thông qua **khăn choàng vai bán giáp đỏ-vàng có cấu trúc sắc nét**, **trâm nhật luân hoa sen vàng lớn hơn** và **vòng 7 tàn lửa sáng khít hơn** sau gáy để nhận diện rõ bậc 2★ ngay từ góc camera trên cao.
> - **Value Gradient (Dưới → Trên):** Đẩy độ tương phản đậm hơn ở vùng chân váy đỏ rượu than sẫm (`#1F1215`) và giày gót thấp nẹp đồng (`Value 12–24%`), chuyển lên thân áo đỏ son & đai obi khóa giáp kim loại (`Value 40–62%`), và tập trung điểm sáng cao nhất ở cổ áo dựng cao viền vàng điêu khắc, khăn choàng vai và vòng 7 đốm lửa sau đầu (`Value 82–98%`).
> - **Areas of Rest Preserved:** Giữ mảng thân váy đỏ rượu tối và mặt lưng áo khoác trên sạch mượt làm vùng nghỉ mắt; gom toàn bộ mật độ chi tiết mới vào cụm trâm đầu, viền giáp vai, khóa obi kim loại và hoa văn thêu vàng ở gấu tay áo/gấu váy.

### 8.1. Đầu tóc
- **Kiểu tóc:** Giữ nguyên mái tóc đen ánh than búi cao sau gáy với hai lọn tóc gợn sóng ôm vai nhuộm chuyển đỏ rượu ở đuôi để đảm bảo nhận diện liên tục từ 1★.
- **Trâm Nhật Luân Hoa Sen (Nâng cấp):** Nâng cấp chiếc trâm mũi tên đơn giản thành **trâm vương miện nhật luân hoa sen vàng đồng chạm nổi cầu kỳ** với cánh hoa sen kép hai đầu và mảnh kim loại uốn lượn ôm chân búi tóc.
- **Hào quang 7 tàn lửa:** Vòng tàn lửa sau gáy tăng từ 5 lên **7 đốm lửa vàng cam sắc nét, sáng rực và xếp khít thành cung tròn rõ ràng hơn**, kèm khuyên tai đồng vàng gắn hạt ngọc lửa nhỏ.

### 8.2. Quần áo
- **Cổ áo dựng & Khăn choàng vai bán giáp:** Cổ áo trong trắng kem dựng cao hơn, bọc **viền vàng đồng chạm nổi sắc sảo**. Khoác thêm một lớp **khăn choàng vai bán giáp dáng cấu trúc (structured shoulder capelet)** màu đỏ son viền đồng vàng ôm gọn hai bờ vai phía trên hai tay áo rộng cánh bướm furisode.
- **Tay áo Furisode:** Giữ nguyên phom tay áo rộng rủ hình cánh bướm, tăng độ tinh xảo ở họa tiết cánh hoa sen lửa cam-vàng và thêm đường chỉ thêu vàng đồng dọc viền mép tay áo.
- **Đai lưng Obi & Bùa chú:** Đai obi bản rộng màu đen than được gia cố thêm **khóa giáp kim loại đồng vàng tạo hình cánh sen sắc bén** ở chính giữa bụng; phía sau nơ obi thả thêm **dải thắt lưng xếp tầng đỏ son viền vàng** dài và uyển chuyển hơn. Bên hông treo 3 dải bùa chú giấy kem viền đỏ-vàng xếp lớp.
- **Chân váy & Giày:** Chân váy xẻ tà nhiều lớp sẫm màu hơn (đỏ rượu than `#1F1215` kết hợp lớp lót đỏ mận), thêm **đường thêu hoa văn hoa sen vàng đồng chạy dọc gấu váy**. Nâng cấp giày pháp sư thành **bốt gót thấp cổ lửng màu đen than có nẹp giáp mũi và viền cổ chân bằng đồng ánh kim**.

### 8.3. Vũ khí (Pháp Trượng Nhật Luân Tinh Nhuệ — `Elite Solar Censer Staff`)
- **Thân trượng:** Trụ lục giác gỗ mun tối màu (`#1F1215`) bọc thêm các đốt nẹp đồng chạm rãnh sắc nét hơn (`#7A3A24` viền `#F0C66A`), phần chuôi trượng gắn mũi nhọn đồng đen.
- **Đỉnh trượng:** Lồng lư hương mở rộng thành cấu trúc **hai vành đồng vàng đan cánh sen (`#F0C66A` / `#7A3A24`)** chắc chắn hơn, treo 2 dải lụa bùa chú đỏ-kem dài có tua vàng; lõi cầu lửa ở tâm (`#FFF4B3` → `#FFA62B`) lớn và rực sáng hơn 1★.
- **Thiết kế 3 góc chiếu vũ khí 2★ (`weapon_2star_3view.jpg` — `Front / Top / Side`, sinh TRƯỚC `character_2star_6view.jpg`):**
  - **Front / Elevation:** Đỉnh trượng nổi bật với hai vành đồng vàng uốn dáng cánh hoa sen kép ôm trọn cầu lửa lớn sáng gắt hơn 1★, cặp dải lụa đỏ-kem tua vàng buông gọn dưới cổ trượng, thân gỗ mun lục giác nạm các đốt nẹp đồng chạm rãnh và đầu chuôi nhọn đồng đen ở đáy.
  - **Top / Plan:** Cho thấy hoa văn cánh sen đồng vàng đan chéo 4 hướng bao quanh lõi cầu lửa tròn rực sáng và độ rộng đối xứng của cổ trượng bọc vàng.
  - **Side / Profile:** Thể hiện rõ chiều sâu giao cắt giữa hai vành cánh sen, mặt cắt các đốt nẹp đồng chạm nổi dọc thân trượng lục giác, phần tay cầm bọc vải đỏ sẫm và mũi nhọn đồng ở đáy trượng.
- **Tư thế cầm vũ khí 2★ (`heldHand: "right"`, `poseStyle`):** **Tay phải nhân vật (bên TRÁI ảnh Front)** dựng thẳng **Pháp Trượng Nhật Luân Tinh Nhuệ** gọn gàng bên ngoài vai và ống tay áo furisode phải trong dáng A-pose (hoàn toàn không che khăn choàng vai bán giáp hay khóa giáp cánh sen trên đai obi); tay trái mở tự nhiên bên hông trái.

### 8.4. Projectile 2★ (`prop_pyra_fire_orb_2star`)
- **Tên:** **Cầu Lửa Nhật Luân Gia Cường (Reinforced Double-Ringed Molten Solar Orb)**
- **Thiết kế 3 góc chiếu (`Front / Top / Side`):**
  - **Mặt trước (`Front Elevation`):** Quả cầu lửa nóng chảy đậm đặc hơn với lõi trắng vàng lớn hơn, lớp lửa xoáy đỏ cam bung ra các **tia lửa nhọn sắc bén (sharper flame flares)**; hai vòng quỹ đạo chéo nâng cấp thành **vòng đồng vàng rèn có chạm rãnh phát sáng** đan xen vòng lửa sáng rực.
  - **Mặt trên & Mặt bên (`Top Plan / Side Profile`):** Đuôi sao chổi lửa xoáy dài và có lực đẩy mạnh hơn, gồm dải lửa vàng cam sắc cạnh, làn khói than sẫm mỏng phía sau và 6 mảnh tàn lửa hình thoi quay quanh thân đạn.

### 8.5. Effect 2★ (`vfx_pyra_lotus_burst_2star`)
- **Tên:** **Bùng Nổ Bát Diệp Viêm Liên (Crisp 8-Petal Elevated Crimson Lotus Burst)**
- **Thiết kế 3 góc chiếu (`Front / Side / Top`):**
  - **Mặt trên (`Top Plan`):** Tăng từ 6 lên **8 cánh hoa sen lửa sắc nét** nở đều 360° với lớp lõi vàng trắng rộng hơn; sát mặt đất hiện rõ **vòng ấn trận pháp 2 lớp phát sáng rực rỡ** kèm các ký tự phù chú mảnh màu vàng cam, rìa ngoài có 8 cụm khói than nhỏ cân đối.
  - **Mặt trước & Mặt bên (`Front / Side`):** Bông hoa lửa vươn cao và dốc hơn hình đài sen tinh nhuệ, cột tia sáng trung tâm dày và sáng hơn 1★, chân lửa neo gọn trên nền ấn trận và viền khói tro.

### 8.6. Color Palette bổ sung (2★)

| Vai trò | Tên màu | Mã HEX | Ứng dụng bổ sung (2★) |
| :--- | :--- | :---: | :--- |
| **Rest Deep Base** | Obsidian Wine | `#1F1215` | Lớp váy xẻ tà ngoài sẫm hơn, bốt gót thấp |
| **Armored Metal** | Forged Bronze | `#7A3A24` | Nẹp giày, khung giáp vai, vòng quỹ đạo rèn |
| **Regal Gold Accent** | Royal Gilded Gold | `#F0C66A` | Trâm sen nhật luân, khóa giáp obi, viền cổ áo & thêu gấu váy |
| **Enhanced Flame** | Blazing Amber | `#FFA62B` | Vòng 7 tàn lửa sáng hơn, ấn trận 2★, tia lửa sắc của đạn |

---

## 9. Nâng cấp 3 Sao (3★ — Nhật Luân Hỏa Đế)

> **Định hướng Tạo hình (Dota 2 Character Art Guide — Tier 3 Apex Evolution):**
> - **Silhouette Escalation (`TOP Y+` & Isometric):** Đỉnh cao uy quyền của Hỏa Pháp Sư — nâng cấp trực tiếp từ bộ 2★ với **vòng hào quang mặt trời rực cháy liền mạch có tia nhật hoa sau đầu** (thay thế vòng tàn lửa rời) và **dải lụa ánh sáng lửa vàng-cam bán trong suốt uốn lượn lơ lửng sau vai**, tạo bóng dáng Đế Vương cực kỳ dễ nhận diện từ góc nhìn Top-Down trong giao tranh hỗn loạn.
> - **Emissive Integration (Hiệu ứng ánh sáng trực tiếp trên trang phục):** Tích hợp trực tiếp các **mạch ánh sáng mặt trời và phù chú hoa sen phát sáng** lên giáp vai, cổ áo, mép tay áo rộng và gấu váy, tạo cảm giác trang phục được rèn bằng hỏa linh sống động.
> - **Value Gradient & Areas of Rest:** Đẩy phần váy dài tầng dưới và nền obi xuống sắc đen rượu huyền sâu (`#170C10`, `Value 8–18%`) để giữ trọn vùng nghỉ mắt, đồng thời làm nổi bật cực đại độ tương phản với các dải phù chú phát sáng (`#FFFCE0` / `#FFB833`, `Value 92–100%`) tập trung ở phần đầu, vai và mép áo.

### 9.1. Đầu tóc
- **Kiểu tóc:** Búi tóc cao hoàng gia đen tuyền ánh đỏ rượu ở đuôi hai lọn tóc dài buông vai, gọn gàng và uy nghi.
- **Vương miện Trâm Nhật Luân:** Nâng cấp trâm 2★ thành **vương miện trâm hoa sen nhật luân bằng vàng ròng chạm lọng** có biểu tượng đĩa mặt trời phát sáng trắng vàng ở trung tâm búi tóc.
- **Hào quang Nhật Luân Rực Cháy (Solar Halo):** Thay thế hoàn toàn vòng 7 tàn lửa bằng một **vòng hào quang mặt trời rực cháy liền mạch màu trắng-vàng-cam** xoay sau đầu, với các tia nhật hoa sắc bén và ký tự ánh sáng tỏa sáng chói lọi.

### 9.2. Quần áo (kèm Hiệu ứng ánh sáng trực tiếp)
- **Giáp ngực & Khăn choàng vai Vàng Đồng Phát Sáng:** Nâng cấp khăn choàng vai 2★ thành **giáp vai và yếm ngực chạm trổ hoa văn vàng đồng tinh xảo (ornate chest/shoulder filigree)**, bên trong các rãnh chạm có **mạch ánh sáng mặt trời rực cháy (inner solar veins)** tỏa sáng vàng cam trực tiếp trên giáp.
- **Phù chú Hoa Sen Phát Sáng trên Trang phục:** Dọc theo **cổ áo dựng cao**, **viền mép hai tay áo cánh bướm rộng** và **gấu váy xẻ tà nhiều lớp** được khắc nổi các **hoa văn phù chú hoa sen lửa phát sáng rực rỡ** màu trắng vàng chuyển cam rực, tạo viền sáng lung linh trực tiếp trên vải.
- **Dải Lụa Ánh Sáng Lửa Thiên Tiên:** Một **dải lụa bán trong suốt bằng ánh sáng lửa vàng-cam tinh khiết (translucent floating ribbon of firelight)** uốn lượn lơ lửng phía sau hai vai, vắt cong qua hai cánh tay như dải tiên y bằng hỏa quang.
- **Thân váy, Đai Obi & Giày Hỏa Đế:** Giữ thân váy dài xẻ tà nhiều lớp màu đỏ rượu đen huyền (`#170C10`) làm vùng nghỉ mắt sang trọng, phần obi đen than gắn **khóa giáp mặt trời mạ vàng phát sáng ở tâm** kèm dải thắt lưng lụa đỏ-vàng dài và bùa chú viền kim quang. Giày pháp sư gót thấp bọc giáp mũi và cổ chân mạ vàng đồng có khe sáng hỏa linh mảnh.

### 9.3. Vũ khí (Pháp Trượng Nhật Luân Hỏa Đế — `Imperial Solar Censer Staff`)
- **Thân trượng:** Trượng dài đen huyền (`#170C10`) bọc hoa văn vàng ròng (`#F7D272`), chạy dọc thân trượng là các đường mạch phù chú phát sáng vàng cam (`#FF6B1A` / `#FFB833`).
- **Đỉnh trượng:** Thiên cầu nhật luân **3 vòng vàng đồng lồng vào nhau (`#F7D272`)** gắn tia nhật hoa sắc nhọn, giữ chính giữa một **lõi mặt trời siêu sáng trắng-vàng (`#FFFCE0`)** phát hào quang mạnh, bên dưới treo dải lụa hỏa quang bán trong suốt (`#FFB833`).
- **Thiết kế 3 góc chiếu vũ khí 3★ (`weapon_3star_3view.jpg` — `Front / Top / Side`, sinh TRƯỚC `character_3star_6view.jpg`):**
  - **Front / Elevation:** Đỉnh trượng rực rỡ với bộ **thiên cầu nhật luân 3 vòng vàng ròng đồng tâm** đính các gai tia nhật hoa sắc nhọn ôm trọn lõi mặt trời trắng vàng chói lòa, cổ trượng chạm lọng vàng treo dải lụa hỏa quang bán trong suốt và thân trượng đen huyền khắc mạch phù chú sáng chạy xuống chuôi mũi nhọn vàng-đen.
  - **Top / Plan:** Lộ rõ cấu trúc 3 vòng thiên cầu astrolabe đan chéo không gian 3 trục quanh lõi mặt trời trung tâm cùng các gai tia nhật hoa tỏa đều 360°.
  - **Side / Profile:** Góc nghiêng hiện rõ tầng độ sâu của 3 vòng thiên cầu vàng ròng, độ cong mềm của dải lụa hỏa quang rủ dưới cổ trượng, hoa văn chạm lọng vàng và rãnh mạch phù chú phát sáng dọc thân trượng lục giác.
- **Tư thế cầm vũ khí 3★ (`heldHand: "right"`, `poseStyle`):** **Tay phải nhân vật (bên TRÁI ảnh Front)** dựng thẳng **Pháp Trượng Nhật Luân Hỏa Đế** sạch sẽ bên ngoài cánh tay phải trong dáng A-pose (giữ đỉnh thiên cầu 3 vòng tách rời hẳn khỏi hào quang mặt trời sau đầu và dải lụa ánh sáng lửa sau vai để không che giáp ngực chạm lọng); tay trái buông thanh thoát bên hông trái.

### 9.4. Projectile 3★ (`prop_pyra_solar_eclipse_nova_3star`)
- **Tên:** **Thiên Cầu Nhật Thực Siêu Tân Tinh (Apex Solar Eclipse Nova Orb)**
- **Thiết kế 3 góc chiếu (`Front / Top / Side`):**
  - **Mặt trước (`Front Elevation`):** Một **lõi mặt trời trắng-vàng siêu chói khổng lồ** rực cháy mãnh liệt, được bao bọc bởi **3 vòng thiên cầu astrolabe lồng vào nhau** (kết hợp vành đồng vàng chạm khắc tinh xảo và vòng ánh sáng lửa thuần khiết) cùng các **gai nhật hoa sắc nhọn (flaring solar corona spikes)** tỏa ra xung quanh.
  - **Mặt trên & Mặt bên (`Top Plan / Side Profile`):** Kéo theo một **đuôi sao chổi xoắn ốc hoàng kim dài và hùng vĩ**, kết hợp dòng lửa rực cháy, các cánh hoa sen ánh sáng vàng bay tách ra phía sau và dải tàn lửa lấp lánh như tinh vân.

### 9.5. Effect 3★ (`vfx_pyra_imperial_lotus_cataclysm_3star`)
- **Tên:** **Đại Bùng Nổ Hoàng Liên Hỏa Đế (Grand Imperial Flame-Lotus Cataclysm)**
- **Thiết kế 3 góc chiếu (`Front / Side / Top`):**
  - **Mặt trên (`Top Plan`):** **Hoa sen lửa 2 tầng 12 cánh** (6 cánh ngoài đỏ son-cam rực xen kẽ 6 cánh trong trắng-vàng chói lọi) nở bung hoành tráng từ một **ấn trận pháp mặt trời cầu kỳ nhiều lớp phát sáng rực rỡ** trên mặt đất, bao quanh bởi vòng tàn lửa lơ lửng và viền khói tro than đậm kịch tính ở rìa ngoài.
  - **Mặt trước & Mặt bên (`Front / Side`):** Đài sen lửa 2 tầng vươn cao hùng vĩ, chính giữa phóng thẳng lên **cột ánh sáng hoàng kim sừng sững**, có **vòng tàn lửa thứ cấp lơ lửng** xoay quanh thân cột sáng ở tầng giữa, và phần chân vụ nổ được neo chắc chắn bằng rìa khói tro đen than tương phản mạnh.

### 9.6. Color Palette bổ sung (3★)

| Vai trò | Tên màu | Mã HEX | Ứng dụng bổ sung (3★) |
| :--- | :--- | :---: | :--- |
| **Apex Rest Base** | Eclipse Obsidian | `#170C10` | Lớp váy hoàng gia tối sâu, nền tương phản cho phù chú phát sáng |
| **Imperial Filigree** | Imperial Sun Gold | `#F7D272` | Vương miện trâm, giáp vai chạm lọng, 3 vòng astrolabe của đạn |
| **Emissive Vein Glow** | Molten Vein Glow | `#FF6B1A` | Mạch sáng bên trong giáp ngực/vai, lớp lửa trung gian đại bùng nổ |
| **Firelight Ribbon** | Celestial Firelight | `#FFB833` | Dải lụa ánh sáng lửa bán trong suốt sau vai, ấn trận mặt trời 3★ |
| **Apex Emissive Core** | Solar White-Gold | `#FFFCE0` | Vòng hào quang mặt trời sau đầu, phù chú phát sáng, lõi thiên cầu & cột sáng |
