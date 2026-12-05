# Hero Visual Spec — Ignis (`hero_pyro_ignis`)

> **Tộc (Origin):** Hỏa (`pyro`) · **Hệ (Class):** Xạ Thủ (`marksman`) · **Bậc giá:** `1g`  
> **Vai trò gameplay:** Cung thủ Hỏa bắn nhanh, đơn mục tiêu, dễ ghép `2★` đầu trận (`range: 195`, `AS: 1.25`, sát thương vật lý + Thiêu đốt Hỏa Tộc).  
> **Trạng thái tham chiếu:** Khớp trực tiếp với bộ 3 sheet chuẩn đã dựng (`6-View Orthographic Turnaround`, `Fire Projectile 3-View`, `Hollow Fire Impact Ring 3-View`).

---

## 0. Định hướng Tạo hình (Theo Dota 2 Character Art Guide)

- **Silhouette (Bóng dáng nhận diện):** Thon gọn, năng động kiểu du hiệp trẻ. Điểm nhận diện từ góc camera Isometric/Top-Down (`TOP Y+`) là **cặp sừng lửa đôi sáng rực trên đỉnh trán**, mái tóc đen chĩa nhọn, dải vải trắng kem chéo vai trái và hai ống tay áo haori cam đỏ buông rộng sang hai bên.
- **Value Gradient (Chuyển sắc độ Dưới → Trên):**
  - *Vùng chân & quần (Tối nhất — Value 15–25%):* Quần hakama đen than rộng và tất tabi đen bám chắc xuống mặt đất.
  - *Vùng thân giữa (Trung bình — Value 35–55%):* Áo khoác haori cam đỏ cháy và áo lót đen than tạo độ tương phản vừa phải.
  - *Vùng vai, đầu & vũ khí (Sáng & tương phản cao nhất — Value 75–98%):* Dải vải lanh trắng kem, giáp vai bạc chạm vân mây, **cặp sừng lửa vàng chanh** và lõi năng lượng cung lửa.
- **Areas of Rest vs. Detail Density:**
  - *Vùng nghỉ mắt (Areas of Rest):* Mảng quần hakama đen than rộng (chỉ điểm họa tiết nâu trầm thấp tương phản), mảng áo lót đen giữa ngực và mảng trắng kem trên dải vải chéo.
  - *Vùng tập trung chi tiết:* Cặp sừng lửa & gương mặt, giáp vai trái vân mây, cụm vòng bạc–bùa tròn–tua rua đỏ ở hông, họa tiết ngọn lửa ở tay áo & vạt sau haori, và cây cung lửa.

---

## 1. Đầu tóc

- **Kiểu tóc:** Tóc ngắn đánh rối nhiều lớp màu nâu than đậm, các lọn tóc chĩa nhọn hướng ngang và phủ kín gáy tạo khối silhouette rõ ràng, không quá mảnh để chuyển sang 3D voxel không bị vỡ nét. Phần mái rẽ giữa ôm nhẹ hai bên má.
- **Điểm nhấn Tộc (Sừng lửa):** Một cặp **sừng bằng ngọn lửa sống** mọc đối xứng hai bên trán phía trên chân mày, uốn cong nhẹ hướng lên trên. Sừng chuyển màu từ lõi vàng kem sáng rực ở chân sừng sang cam vàng ở thân và chóp lửa mảnh ở đỉnh.
- **Khuôn mặt & Biểu cảm:** Gương mặt trẻ trung, sắc sảo, làn da rám nắng ấm áp; đôi mắt màu hổ phách cam sáng ánh lên tinh thần quyết đoán.
- **Phụ kiện đầu:** Một chiếc **khuyên tai tua rua đỏ** treo đơn bên tai trái (tạo bất đối xứng nhẹ đúng phong cách Xạ Thủ).

---

## 2. Quần áo

- **Áo trong (Inner Layer):** Áo ba lỗ cổ cao ôm gọn màu đen than mờ (`matte`), không tay để lộ hai bờ vai và cánh tay rám nắng; trước ngực có hai sợi dây mảnh màu trắng kem vắt chéo chữ V gắn hạt charm đỏ nhỏ ngay cổ áo. Hai bên bắp tay và cẳng tay có **hình xăm ngọn lửa đỏ cam** quấn dọc xuống mu bàn tay (kèm bao tay hở ngón đen than ở cẳng tay).
- **Lớp vải chéo & Giáp vai (Asymmetric Accent):** Một dải vải lanh trắng kem viền đỏ son quấn chéo từ vai trái qua ngực xuống vạt áo trước bên phải. Trên vai trái gắn **tấm giáp vai đơn bằng bạc mờ** chạm nổi họa tiết vân mây xoắn vuông góc (kiểu Á Đông, vừa bảo vệ vai cầm cung vừa tạo điểm sáng rõ ở góc nhìn từ trên xuống).
- **Áo khoác ngoài (Haori Cloak):** Áo khoác haori rộng màu đỏ cam cháy, mặc trễ ngang hai cánh tay để tay áo rủ rộng và vạt sau dài hình đuôi én. Trên tay áo và phần dưới vạt lưng in nổi **họa tiết sóng lửa màu cam vàng lớn** sắc cạnh.
- **Thắt lưng & Phụ kiện hông:** Đai vải nâu đen thắt ngang eo; bên hông phải (lệch trước) đeo cụm trang sức gồm **vòng kim loại bạc**, một chiếc **bùa tròn màu đỏ viền bạc khắc vân tròn** và **dải tua rua đỏ** rủ xuống.
- **Quần & Giày dép (Grounded Base):** Quần hakama ống phồng rộng màu đen than đậm, bo gọn ở cổ chân, có họa tiết vân xoắn nâu xám rất trầm (giữ độ tương phản thấp để làm vùng nghỉ). Chân mang tất tabi đen xẻ ngón và dép đế kem dây quai tối màu.

---

## 3. Vũ khí

- **Tên & Kiểu dáng:** **Cung Lửa Rèn Hỏa (`Pyro Recurve Bow`)** — cung tái ngược (recurve) kích thước gọn nhẹ vừa tầm vung nhanh, phù hợp tốc độ bắn `1.25/s` của Xạ Thủ 1g.
- **Cấu trúc chi tiết:**
  - *Tay cầm (Grip):* Quấn vải đen than (`#262120`) có hai khoen chặn bằng đồng đỏ sẫm (`#8F2D21`) và đinh tán hình thoi sắt đen viền bạc (`#C8C4BE`) đồng bộ với thiết kế projectile.
  - *Cánh cung (Limbs):* Khung gỗ than rèn cong góc cạnh sắc nét, mặt ngoài ốp viền đỏ son (`#C9492C`) và nẹp bạc mảnh (`#C8C4BE`); hai đầu cánh cung có khe thông lửa nhỏ tỏa ra ngọn lửa cam vàng nhẹ (`#FF9E1C`) khi kéo cung.
  - *Dây cung (Bowstring):* Sợi năng lượng lửa mỏng màu vàng kem phát sáng (`#FFF099`, `emissive`), nối giữa hai đầu cánh cung.
- **Thiết kế 3 góc chiếu vũ khí 1★ (`weapon_3view.jpg` — `Front / Top / Side`, sinh TRƯỚC nhân vật):**
  - **Front / Elevation:** Mặt nhìn thẳng vào lưng/bụng cánh cung theo trục bắn (hẹp đối xứng): thấy rõ bề rộng cánh cung thuôn gọn về hai đầu, sống ốp đỏ son viền bạc mờ, 2 khoen đồng đỏ sẫm ôm tay cầm đen than, đinh tán hình thoi sắt-bạc ở chính giữa bệ đỡ tên và đường dây năng lượng vàng kem chạy thẳng dọc trục tâm.
  - **Top / Plan:** Góc chiếu từ đỉnh cánh cung nhìn xuống: thấy rõ độ dày khung gỗ than vát cạnh, vị trí khe thông lửa ở chóp cánh cung trên có ngọn lửa cam vàng nhỏ vươn nhẹ, và khoảng cách đều giữa mũi cánh cung với sợi dây năng lượng.
  - **Side / Profile:** Góc nghiêng toàn thân cung (dáng chữ B/recurve đặc trưng): thể hiện trọn vẹn đường cong tái ngược sắc nét hai đầu trên–dưới đối xứng, tay cầm quấn vải đen than ở giữa, viền ốp đỏ son–bạc dọc sống cánh cung, 2 khe lửa đầu mút và sợi dây năng lượng vàng kem căng thẳng phía sau.
- **Tư thế cầm vũ khí trên Turnaround 6 góc (`heldHand: "left"`, `poseStyle`):**
  - *Quy ước Trái/Phải (chống lật gương):* **Tay trái nhân vật (bên PHẢI ảnh Front)** cầm thẳng đứng (hoặc hơi nghiêng ngoài ~10°) vào phần tay cầm giữa của **Cung Lửa Rèn Hỏa** dọc bên ngoài cánh tay trái trong dáng A-pose (cánh cung hướng ra ngoài, hoàn toàn không vắt ngang hay che khuất giáp vai vân mây, dải vải kem chéo ngực hay thân áo haori). **Tay phải nhân vật (bên TRÁI ảnh Front)** duỗi mở tự nhiên ở trạng thái nghỉ.
  - *Tư thế chiến đấu:* Gắn cứng vào khớp `weapon` tay trái hướng về mục tiêu, tay phải kéo dây cung ở pha `windup` → thả tên ở pha `strike`.

---

## 4. Projectile của vũ khí

- **Tên:** **Mũi Tên Hỏa Luân (`prop_fire_projectile`)**
- **Thiết kế 3 góc chiếu (`Front / Top / Side`):**
  - **Mặt trước (`Front Elevation`):** Tâm là **cầu lửa tròn lõi vàng trắng sáng rực** viền lửa cam-đỏ uốn lượn; bao quanh cầu lửa là một **vòng kim loại tròn màu đỏ sẫm** gắn đối xứng **4 đinh tán hình thoi sắt đen viền bạc** ở 4 hướng Đông–Tây–Nam–Bắc; từ 4 đinh tán mọc ra **4 cánh lửa sắc nhọn** tỏa dấu cộng (`+`).
  - **Mặt trên & Mặt bên (`Top Plan / Side Profile`):** Phía trước vòng kim loại là **đầu mũi giáo lửa thuôn nhọn** (lõi vàng nhạt, thân cam sáng, viền đỏ son); phía sau vòng kim loại kéo dài thành **đuôi lửa chẻ rẽ nhánh** kèm 4 cánh lửa quét ngược tạo dáng khí động học tốc độ cao, theo sau bởi 2–3 đốm tàn lửa nhỏ tách rời.
- **Cảm giác chuyển động:** Bay thẳng, tốc độ cao (`540`), silhouette hình mũi tên cánh lửa sắc gọn đọc rõ ngay cả khi bắn liên tục.

---

## 5. Effect của projectile

- **Tên:** **Vòng Lửa Rỗng Va Chạm (`vfx_fire_impact_ring`)**
- **Thiết kế 3 góc chiếu (`Front / Side / Top`):**
  - **Mặt trên (`Top Plan`):** Hình **vòng nổ tròn rỗng tâm** (hollow ring — không che khuất quái đang bị bắn ở giữa). Viền trong cùng là răng cưa lửa màu vàng trắng chói, kế tiếp là lớp lửa cam rực và viền đỏ son; 4 góc vòng phóng chéo ra **4 dải lưỡi lửa uốn cong dài** có giọt lửa nhỏ tách rời ở đầu ngọn; xen giữa 4 góc ở mép ngoài là 4 cụm khói than cuộn tròn.
  - **Mặt trước & Mặt bên (`Front / Side`):** Tạo thành hình **vòm chữ U mở rỗng ở giữa**: sát mặt đất là viền lửa thấp ôm gọn bởi các khối **mây khói màu nâu than sẫm** dày dặn, từ hai bên bốc vút lên các lưỡi lửa cong nhọn thanh thoát với đốm lửa hình giọt nước lơ lửng phía trên đỉnh.
- **Vai trò thị giác:** Phản hồi va chạm sắc nét cho đòn bắn nhanh; khi kích mốc Hỏa (2) sẽ để lại đốm tàn lửa vàng cam li ti bám trên mục tiêu (Thiêu đốt).

---

## 6. Color Palette sử dụng

Tuân thủ tỷ lệ **60% Trung tính/Vùng nghỉ — 30% Màu chủ đạo Tộc — 10% Màu nhấn phát sáng** (chế độ màu phối hòa sắc ấm, kiểm soát độ bão hòa):

| Vai trò | Tên màu | Mã HEX | Tỷ lệ | Material & Ứng dụng |
| :--- | :--- | :---: | :---: | :--- |
| **Rest Base (Dark)** | Obsidian Charcoal | `#262120` | 35% | `matte` (rough `0.82`) — Quần hakama, áo lót, tóc, đế bốt/tất |
| **Rest Mid-Dark** | Warm Soot Brown | `#4A3E3B` | 15% | `matte` (rough `0.85`) — Vân xoắn quần, thắt lưng, khói impact |
| **Rest Light (Highlight)** | Warm Linen Cream | `#EFE9DD` | 10% | `matte` (rough `0.78`) — Dải vải chéo vai, dây áo, đế dép |
| **Origin Primary** | Vermilion Haori | `#C9492C` | 22% | `matte` (rough `0.76`) — Áo khoác haori, viền đỏ, cánh lửa ngoài |
| **Origin Deep Trim** | Dark Crimson Iron | `#8F2D21` | 8% | `metal` (rough `0.42`, metal `0.65`) — Vòng đạn, bùa hông, nẹp cung |
| **Metal Accent** | Weathered Silver | `#C8C4BE` | 3% | `metal` (rough `0.32`, metal `0.78`) — Giáp vai mây, vòng bạc, đinh tán |
| **Skin Tone** | Warm Tan | `#B87D5C` | — | `matte` (rough `0.75`) — Mặt, cổ, cánh tay, bàn chân |
| **Emissive Accent** | Blazing Amber | `#FF9E1C` | 5% | `emissive` (rough `0.35`) — Họa tiết lửa, thân sừng, lớp lửa giữa |
| **Emissive Core** | Solar Pale Yellow | `#FFF099` | 2% | `emissive` (rough `0.25`) — Lõi sừng lửa, lõi đạn, viền trong vòng nổ |

---

## 7. Checklist Input Tạo hình (Turnaround Prompt Notes — Weapon-First)

- **Quy ước Bất đối xứng (Asymmetry Lock):**
  - *Bên TRÁI nhân vật (bên PHẢI ảnh `FRONT`):* Khuyên tai tua rua đỏ bên tai trái, giáp vai vân mây bằng bạc (1★–2★) / giáp vai mây hoàng kim lớn (3★), dải vải lanh trắng kem bắt đầu từ vai trái, và **tay trái cầm Cung Lửa** giữ dọc gọn bên hông trái không che ngực.
  - *Bên PHẢI nhân vật (bên TRÁI ảnh `FRONT`):* Cụm vòng bạc–bùa tròn đỏ–tua rua đỏ ở hông phải, nẹp tay xạ thủ sắt đen (2★–3★), tay phải duỗi tự nhiên không cầm vũ khí trong A-pose.
- **Sheet Vũ khí 3 góc (`3-View Orthographic`, sinh TRƯỚC từng bậc sao):** `weapon_3view.jpg` (1★), `weapon_2star_3view.jpg` (2★), `weapon_3star_3view.jpg` (3★) — đủ 3 góc `Front (Elevation)`, `Top (Plan)`, `Side (Profile)` cho Cung Lửa từng bậc sao.
- **Sheet Nhân vật 6 góc có vũ khí (`6-View Orthographic Turnaround`):** `character_6view.jpg` (1★), `character_2star_6view.jpg` (2★), `character_3star_6view.jpg` (3★) — đủ 6 góc `Front (Z+)`, `Left (X-)`, `Back (Z-)`, `Right (X+)`, `Top (Y+)`, `Bottom (Y-)`; dáng đứng A-pose sạch sẽ, tay trái cầm đúng mẫu Cung Lửa của từng bậc sao mà không che thân áo, nét viền rõ, cel-shaded phẳng, nền trắng `#FFFFFF`.
- **Sheet Projectile & Effect 3 góc (đã có):** `projectile_3view.jpg` / `projectile_2star_3view.jpg` / `projectile_3star_3view.jpg` (Mũi Tên Hỏa Luân) và `effect_3view.jpg` / `effect_2star_3view.jpg` / `effect_3star_3view.jpg` (Vòng Lửa Rỗng Va Chạm).

---

## 8. Nâng cấp 2 Sao (2★ — Hỏa Cung Tinh Nhuệ)

> **Định hướng Dota 2 Character Art Guide:** Nâng cấp trực tiếp từ nền tảng trang phục `1★` theo hướng **sắc sảo, thiện chiến và bọc giáp chiến thuật hơn**, mở rộng rõ rệt bóng dáng từ góc nhìn Top-Down (`TOP Y+`) nhờ cặp sừng lửa vươn cao, giáp vai phân tầng và vạt áo haori cắt sắc cạnh.
> - **Silhouette Escalation:** Cặp sừng lửa lớn và nhọn hơn với khóa trán kim loại; giáp vai trái mở rộng thành 2 tầng vân mây bọc viền vàng đồng; tay áo haori góc cạnh hơn kèm nẹp sắt tay phải và giáp hông hai bên.
> - **Value Gradient (Dưới → Trên):** Giữ vùng chân & ống quần hakama đen than sâu (`Value 15–22%`), tăng độ tương phản sắc nét ở tầng giáp hông & đai lưng (`Value 35–55%`), đẩy đỉnh sáng tập trung vào vai giáp bạc-vàng đồng, dải vải kem và cặp sừng lửa rực (`Value 80–98%`).
> - **Areas of Rest:** Bảo toàn hoàn toàn mảng quần hakama đen than rộng và mảng áo lót đen trước ngực để các chi tiết viền vàng-son, giáp sắt và họa tiết lửa đọc rõ ràng trong giao tranh.

### 8.1. Đầu tóc

- **Sừng lửa nâng cấp:** Cặp sừng lửa sống mọc lớn, dài và vươn cao hơn rõ rệt so với bản `1★`, chóp lửa vuốt nhọn sắc bén (lõi `#FFF4B3` vàng trắng chói → thân `#FF9E1C` cam rực → ngọn `#C9492C` đỏ son).
- **Khóa trán kim loại:** Ngay chân hai sừng lửa trên trán gắn thêm một **khóa trán nhỏ bằng sắt rèn đen viền vàng đồng (`#3D383A` / `#D99B38`)** dạng mũi nhọn Á Đông, cố định trục thị giác cho khuôn mặt.
- **Tóc & Phụ kiện:** Mái tóc nâu than đậm giữ dáng đánh rối nhưng các lọn tóc tỉa gọn sắc cạnh hơn; khuyên tai tua rua đỏ bên tai trái bổ sung hạt khóa vàng đồng nhỏ.

### 8.2. Quần áo

- **Giáp vai trái phân tầng & Nẹp tay phải:** Tấm giáp vai trái nâng cấp thành **giáp vai 2 tầng chồng lớp** bằng bạc mờ (`#C8C4BE`) chạm vân mây góc cạnh, bo viền vàng đồng cháy (`#D99B38`). Bên cẳng tay phải bổ sung **nẹp tay xạ thủ nhẹ bằng sắt đen viền vàng đồng (`#3D383A`)** bọc ngoài bao tay hở ngón để giữ dây cung và cân bằng silhouette bất đối xứng.
- **Áo trong & Khóa ngực:** Áo ba lỗ đen than cổ cao bổ sung **khóa sắt đen hình thoi** ngay trước ức (thay cho hạt charm nhỏ ở `1★`) giữ chặt cặp dây trắng kem chéo chữ V.
- **Áo khoác Haori cắt sắc cạnh:** Áo khoác haori đỏ son (`#C9492C`) giữ kiểu mặc trễ vai đặc trưng nhưng đường cắt vạt và đuôi én vuông vức, sắc sảo hơn; toàn bộ viền tay áo và gấu áo bổ sung **đường viền kép vàng đồng — đỏ sẫm (`#D99B38` / `#8F2D21`)**, họa tiết sóng lửa cam vàng dày nét hơn.
- **Đai lưng & Giáp hông:** Dải vải lanh trắng kem chéo vai thêm chỉ viền vàng mảnh; đai eo nâng cấp với **cặp vòng bùa chạm khắc đôi** (2 vòng bạc-vàng đồng lồng nhau kèm bùa tròn đỏ và tua rua kép) cùng **tấm giáp hông kim loại đen phân đốt (`tassets`)** ôm sát hai bên hông phía trên quần hakama.
- **Quần & Giáp ống chân:** Giữ nguyên quần hakama đen than rộng làm vùng nghỉ mắt; phần cổ chân nâng cấp từ tất tabi trơn lên **giáp bọc ống chân (suneate) bằng sắt đen nẹp bạc** buộc gọn trên tất tabi đen và dép chiến đế kem cứng cáp.

### 8.3. Vũ khí

- **Tên & Kiểu dáng:** **Cung Lửa Hai Khe Hỏa Tinh Nhuệ (`Reinforced Pyro Recurve Bow`)** — thân cung thon gọn, góc cạnh và sắc bén hơn bản `1★`.
- **Chi tiết nâng cấp:** Khung cánh cung sắt rèn đen (`#3D383A`) ốp viền đỏ sẫm (`#8F2D21`) & nẹp vàng đồng (`#D99B38`) sắc nét; mỗi đầu cánh cung nâng cấp thành **khe thông lửa đôi (double flame vents)** phun hai tia lửa cam vàng (`#FF9E1C` / `#FFF4B3`) rõ khi kéo cung; dây cung năng lượng mảnh sáng hơn (`#FFF4B3`).
- **Thiết kế 3 góc chiếu vũ khí 2★ (`weapon_2star_3view.jpg` — `Front / Top / Side`, sinh TRƯỚC `character_2star_6view.jpg`):**
  - **Front / Elevation:** Trục mặt trước đối xứng sắc cạnh với sống cánh cung bằng sắt rèn đen ốp viền vàng đồng hai mép, khóa bệ đỡ tên hình thoi sắt-vàng ở trung tâm và cặp khe lửa đôi tỏa ánh sáng đều ở đầu trên–dưới.
  - **Top / Plan:** Góc từ đỉnh cung cho thấy cấu trúc vát giác hai lớp của đầu cánh cung sắt-đồng, hai khe xả lửa song song nhả tia lửa cam vàng và sợi dây năng lượng vàng trắng căng thẳng phía sau.
  - **Side / Profile:** Đường cong recurve góc cạnh chiến thuật hơn bản `1★`, hiện rõ nẹp vàng đồng chạy dọc khung sắt đen–đỏ sẫm, tay cầm bọc da đen có khóa chốt vàng đồng hai đầu, 2 khe lửa đôi ở mỗi chóp cánh cung và dây cung năng lượng rực sáng.
- **Tư thế cầm vũ khí 2★ (`heldHand: "left"`, `poseStyle`):** **Tay trái nhân vật (bên PHẢI ảnh Front)** nắm chắc thân **Cung Lửa Hai Khe Hỏa Tinh Nhuệ** giữ thẳng gọn bên hông trái (hơi chếch ngoài ~10°), tách biệt hoàn toàn khỏi giáp vai 2 tầng và vạt áo haori; tay phải mang nẹp xạ thủ duỗi mở tự nhiên ở bên hông phải.

### 8.4. Projectile 2★

- **Tên:** **Mũi Tên Hỏa Luân Tinh Nhuệ (`prop_fire_projectile_2star`)**
- **Mặt trước (`Front Elevation`):** Vòng kim loại đỏ sẫm (`#8F2D21`) dày dặn hơn, vát cạnh viền vàng đồng (`#D99B38`), gắn **4 đinh tán kim loại sắt-vàng vát giác sắc nhọn** ở 4 hướng chính cùng 4 chốt vàng nhỏ xen kẽ. Bốn cánh lửa tỏa chữ thập (`+`) kéo dài hơn và tách thành **cánh lửa lưỡi kép sắc bén** (lõi vàng trắng bên trong, ngạnh đỏ son bên ngoài); cầu lửa trung tâm sáng gắt hơn (`#FFF4B3`).
- **Mặt trên & Mặt bên (`Top Plan / Side Profile`):** Đầu mũi giáo lửa phía trước vuốt dài, thuôn nhọn khí động học hơn và có ngàm kim loại vàng-sắt nhỏ ôm chân mũi tên; đuôi lửa phía sau kéo dài thành **đuôi chẻ ngạnh kép** sắc nét kèm chuỗi đốm tàn lửa vàng cam bay đều theo trục.

### 8.5. Effect 2★

- **Tên:** **Vòng Lửa Rỗng Hỏa Tán (`vfx_fire_impact_ring_2star`)**
- **Mặt trên (`Top Plan`):** Giữ tâm rỗng trắng sạch để không che quái; răng cưa lửa vàng trắng bên trong sắc và dày nhịp hơn; ngoài 4 dải lửa uốn dài ở 4 góc còn mọc thêm **4 gai lửa phụ sắc nhọn** tạo nhịp 8 cánh rõ rệt. Các cụm khói nâu than bên ngoài được nén gọn, sắc khối và có ánh cam hắt nhẹ ở mép trong.
- **Mặt trước & Mặt bên (`Front / Side`):** Vòm lửa chữ U mở rỗng vươn **cao và thanh thoát hơn**, cấu trúc lưỡi lửa 2 tầng sắc cạnh; phía trên đỉnh các ngọn lửa tạo thành **vương miện tia lửa (spark crown)** gồm các giọt tàn lửa vàng trắng sáng rực lơ lửng theo vòng.

### 8.6. Color Palette bổ sung (2★)

Kế thừa toàn bộ bảng màu `1★` và bổ sung 4 sắc độ kim loại — nhiệt cao để đánh dấu bậc tiến hóa:

| Vai trò | Tên màu | Mã HEX | Tỷ lệ bổ sung | Material & Ứng dụng |
| :--- | :--- | :---: | :---: | :--- |
| **Trim Metal (Upgraded)** | Burnished Gold Trim | `#D99B38` | 4% | `metal` (rough `0.30`, metal `0.85`) — Viền giáp vai, khóa trán, viền gấu haori, viền vòng đạn |
| **Armor Base (Dark)** | Forged Gunmetal Iron | `#3D383A` | 6% | `metal` (rough `0.40`, metal `0.72`) — Nẹp tay phải, giáp hông, giáp ống chân, khóa ngực |
| **Deep Flame Edge** | High-Heat Crimson | `#B83222` | 3% | `matte` / `emissive` — Viền ngoài cánh lửa 2★ và gấu haori |
| **Upgraded Core** | Bright Ember Core | `#FFF4B3` | 2% | `emissive` (rough `0.20`) — Lõi sừng 2★, lõi mũi tên, vương miện tia lửa |

---

## 9. Nâng cấp 3 Sao (3★ — Hỏa Thần Thức Tỉnh)

> **Định hướng Dota 2 Character Art Guide:** Đỉnh cao thị giác của Ignis — tiến hóa trực tiếp từ phom giáp chiến `2★` và **tích hợp trực tiếp hiệu ứng ánh sáng phát quang (`emissive light effects`) ngay trên trang phục**, đồng thời nâng cấp vượt bậc uy lực của cả Projectile lẫn Impact Effect.
> - **Silhouette Escalation (Apex Top-Down Read):** Cặp sừng lửa hóa vương miện vàng trắng rực cháy kèm **vòng hào quang tàn lửa lơ lửng sau gáy**, bộ **giáp vai song đôi mạ vàng rèn** tỏa khe năng lượng cháy, vạt áo haori uy nghi với các dải tàn lửa bay lên từ cổ tay và gấu áo.
> - **Value Gradient (Dưới → Trên):** Chân & mảng chính quần hakama đen than (`Value 15–22%`) giữ chân nhân vật chắc chắn trên nền bản đồ, chuyển dần qua các đường chỉ rune lửa phát sáng ở hông & tay áo (`Value 55–75%`), bùng sáng tối đa ở vai giáp vàng rèn, vương miện sừng lửa và vòng hào quang đầu (`Value 90–100%`).
> - **Areas of Rest:** Mảng tối giữa quần hakama và lớp áo lót đen than giữa ngực vẫn được bảo toàn để các đường **rune lửa phát quang** trên dải vải kem, viền haori và cánh tay tạo độ tương phản sắc lẹm mà không bị rối mắt.

### 9.1. Đầu tóc

- **Vương miện sừng lửa vàng trắng:** Cặp sừng lửa phát triển thành **sừng vương miện rực cháy nhiều nhánh** sáng trắng vàng (`#FFFBE0` → `#FFB732` → `#E84A27`), ôm chân sừng là **vương miện trán bằng vàng rèn (`#F2C14E`)** khắc rãnh phát sáng.
- **Vòng hào quang tàn lửa (Floating Ember Ring):** Phía sau đầu lơ lửng một **vòng hào quang lửa mảnh hình tròn đứt khúc bằng ánh sáng vàng cam**, điểm các hạt tàn lửa nhỏ xoay quanh (đọc cực rõ ở cả góc `FRONT` lẫn `TOP Y+`).
- **Tóc & Đôi mắt:** Mái tóc đen than dài nhọn và bay bổng hơn, phần đuôi lọn tóc hắt ánh sáng hổ phách ấm; đôi mắt rực sáng sắc vàng nóng chảy (`#FFB732`).

### 9.2. Quần áo (kèm Hiệu ứng ánh sáng)

- **Giáp vai song đôi vàng rèn có khe năng lượng:** Nâng cấp từ giáp vai đơn `2★` thành **bộ giáp vai hoàng kim song đôi** (vai trái giữ dáng vân mây phân tầng lớn uy nghi, vai phải bổ sung tấm giáp vai ngọn lửa gọn nhẹ dành cho tay kéo cung) đúc bằng vàng rèn (`#F2C14E`) viền sắt đen, tích hợp **khe xả năng lượng lửa phát sáng trắng vàng (`emissive vents`)**.
- **Đường Rune Lửa phát quang trên trang phục:** Dọc theo **dải vải lanh trắng kem chéo ngực**, **viền gấu & tay áo haori đỏ son**, và **nẹp tay giáp vàng-sắt** đều dệt chìm các **đường vân cổ ngữ lửa (glowing fire-rune lines)** phát ánh sáng cam vàng (`#FFB732` lõi `#FFFBE0`) nổi bật trực tiếp trên nền vải và kim loại.
- **Luồng tàn lửa lơ lửng (Ember Wisps):** Từ cổ tay áo rộng và vạt đuôi én haori tỏa lên các **dải khói sáng và tàn lửa vàng cam mỏng manh** uốn lượn nhẹ (giữ sạch trong khung A-pose, không che khuất cấu trúc thân).
- **Hình xăm lửa phát sáng:** Hình xăm ngọn lửa trên hai bắp tay và cẳng tay chuyển sang trạng thái **phát sáng nóng chảy (`molten glow`)** màu vàng cam rực thay vì mực đỏ cam phẳng như `1★`/`2★`.
- **Đai lưng, Giáp hông & Giáp ống chân hoàng kim:** Cặp vòng bùa hông và tấm giáp hông `2★` nâng cấp thành **giáp hông mạ vàng rèn khắc rune sáng** kèm dây tua rua đỏ viền chỉ vàng; giáp ống chân (`greaves`) ôm gọn cổ chân với nẹp vàng rèn và đường gân ánh sáng mảnh phía trên dép chiến.

### 9.3. Vũ khí

- **Tên & Kiểu dáng:** **Hỏa Phụng Nhật Cung (`Apex Solar Phoenix Recurve Bow`)** — cung tái ngược biểu tượng tối thượng của Xạ Thủ Hỏa `3★`.
- **Chi tiết nâng cấp:** Khung cung hắc diện thạch (`#262120`) ốp vàng rèn (`#F2C14E`) tạo dáng cánh phượng hoàng uốn cong sắc nét; mỗi cánh cung có **3 khe xả năng lượng lửa rực sáng (`#FFB732` → `#FFFBE0`)**; quanh tay cầm lơ lửng vòng rune lửa siêu nhỏ và dây cung chuyển thành **tia năng lượng trắng vàng chói (`#FFFBE0`)**.
- **Thiết kế 3 góc chiếu vũ khí 3★ (`weapon_3star_3view.jpg` — `Front / Top / Side`, sinh TRƯỚC `character_3star_6view.jpg`):**
  - **Front / Elevation:** Trục mặt trước uy nghi với sống cánh phượng hoàng vàng rèn ôm lõi hắc diện thạch, vòng rune lửa phát sáng lơ lửng đồng tâm quanh khu vực tay cầm giữa và tia sáng từ 3 tầng khe xả trên mỗi đầu cánh cung.
  - **Top / Plan:** Cho thấy bản cánh phượng hoàng vát lớp vàng-đen, vòng rune lửa tròn nhỏ xoay quanh trục tay cầm và chóp cánh cung vươn nhọn có 3 khe lửa rực sáng thẳng hàng với dây cung trắng vàng.
  - **Side / Profile:** Đường cong recurve dáng đôi cánh phượng hoàng bùng mở rõ nét nhất: khung hắc diện thạch viền vàng rèn sắc lẹm, 3 khe xả năng lượng xếp bậc dọc mỗi cánh cung, vòng rune lửa nhỏ bao quanh báng cầm và dây cung tia năng lượng trắng vàng chói căng thẳng phía sau.
- **Tư thế cầm vũ khí 3★ (`heldHand: "left"`, `poseStyle`):** **Tay trái nhân vật (bên PHẢI ảnh Front)** cầm thẳng đứng **Hỏa Phụng Nhật Cung** ở bên ngoài hông trái trong dáng A-pose sạch sẽ (giữ vòng rune và cánh cung hoàn toàn tách khỏi giáp vai hoàng kim song đôi và các đường rune phát sáng trên dải vải ngực); tay phải duỗi tự nhiên bên hông phải.

### 9.4. Projectile 3★

- **Tên:** **Thần Tiễn Nhật Luân Phượng Hoàng (`prop_fire_projectile_3star`)**
- **Thiết kế nâng cấp vượt bậc (`Front / Top / Side`):**
  - **Mặt trước (`Front Elevation`):** Tiến hóa từ vòng đơn thành **vòng tròn đồng tâm kép mạ vàng rèn — đỏ sẫm chạm hoa văn cổ ngữ** (`#F2C14E` / `#8F2D21`) gắn 4 chốt kim cương vàng-sắt sắc cạnh ở 4 trục chính và 4 ngạnh vàng phụ ở 4 góc chéo. Tâm là **lõi mặt trời trắng vàng chói lòa (`#FFFBE0`)** tỏa quầng nhiệt cam rực; từ vòng ngoài phóng ra **cánh lửa ba lưỡi dáng cánh phượng hoàng** (triple winged flame blades) sải rộng uy lực.
  - **Mặt trên & Mặt bên (`Top Plan / Side Profile`):** Đầu mũi giáo năng lượng trắng vàng xuyên giáp có giáp vòng vàng ôm phía trước; hai vòng đồng tâm xếp tầng khí động học tạo lực đẩy phản lực; phía sau bung rộng **bộ cánh lửa phượng hoàng 3 tầng quét ngược** kèm **hai dải xoắn tàn lửa đôi (twin spiraling ember trails)** kéo dài rực rỡ.

### 9.5. Effect 3★

- **Tên:** **Hỏa Đỉnh Nhật Luân Khổng Lồ (`vfx_fire_impact_ring_3star`)**
- **Thiết kế nâng cấp vượt bậc (`Front / Side / Top`):**
  - **Mặt trên (`Top Plan`):** Vẫn bảo toàn **tâm rỗng trung tâm** để đọc rõ mục tiêu, nhưng mở rộng thành **vòng lửa đa tầng quy mô lớn**: sát mặt đất khắc nổi **vòng pháp trận cổ ngữ lửa phát sáng (`etched glowing fire-rune ground circle`)**, bao quanh bởi **vòng sóng xung kích lửa thứ cấp bên ngoài (`secondary outer shockwave ring`)**, bung tỏa **8 lưỡi lửa phượng hoàng xoắn cao** đối xứng rực rỡ cùng các khối mây tro than nặng nề ánh tàn lửa nóng chảy.
  - **Mặt trước & Mặt bên (`Front / Side`):** Dựng lên **xoáy lửa rỗng đa tầng hình vương miện/miệng núi lửa (Grand Solar Caldera)** — tầng dưới là vành sóng xung kích ngang và cụm khói tro than viền lửa dày dặn (`#332B2A`), tầng giữa là lõi xoáy trắng vàng — đỏ son rực cháy, vút lên cao thành **8 cột lưỡi lửa phượng hoàng uốn xoắn** kèm hào quang tàn lửa vàng trắng dày đặc bay bổng trên đỉnh.

### 9.6. Color Palette bổ sung (3★)

Bổ sung hệ sắc độ hoàng kim phát quang và lõi nhiệt cực đại, vẫn neo trên nền nghỉ `#262120`:

| Vai trò | Tên màu | Mã HEX | Tỷ lệ bổ sung | Material & Ứng dụng |
| :--- | :--- | :---: | :---: | :--- |
| **Gilded Armor** | Forged Solar Gold | `#F2C14E` | 7% | `metal` (rough `0.24`, metal `0.90`) — Giáp vai song đôi, vương miện trán, vòng đồng tâm đạn 3★, giáp hông |
| **Apex Emissive Core** | Molten White-Gold | `#FFFBE0` | 4% | `emissive` (rough `0.15`) — Lõi sừng vương miện, lõi rune sáng, lõi đạn mặt trời, tâm xoáy lửa |
| **Luminous Runes** | Radiant Rune Amber | `#FFB732` | 6% | `emissive` (rough `0.22`) — Đường rune lửa trên dải vải/haori/nẹp tay, vòng hào quang đầu, hình xăm phát sáng |
| **Solar Flame** | Incandescent Vermilion | `#E84A27` | 5% | `emissive` (rough `0.30`) — Cánh lửa phượng hoàng 3★, viền sóng xung kích, 8 lưỡi lửa caldera |
| **Ember-Lit Smoke** | Ember-Lit Ash | `#332B2A` | 4% | `matte` (rough `0.86`) — Mây tro than nặng nề của effect 3★ có mép hắt sáng cam |
