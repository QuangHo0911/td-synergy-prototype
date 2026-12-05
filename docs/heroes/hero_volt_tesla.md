# Hero Visual Spec — Tesla (`hero_volt_tesla`)

> **Tộc (Origin):** Lôi (`volt`) · **Hệ (Class):** Pháo Thủ (`artillery`) · **Bậc giá:** `2g`  
> **Vai trò gameplay:** Nhà phát minh Pháo Xung Điện bắn nhanh nổ lan (`range: 200`, `AS: 0.72`, `splashRadius: 64`), kích hoạt tốc đánh & sét lan của Lôi Tộc cực mạnh.

---

## 0. Định hướng Tạo hình (Theo Dota 2 Character Art Guide)

- **Silhouette (Bóng dáng nhận diện):** Dáng trung bình chắc chắn kiểu nhà phát minh cơ điện (`2g`), nổi bật bởi các hình khối cơ khí đối xứng rõ ràng. Điểm nhận diện tức thì từ góc camera Isometric/Top-Down (`TOP Y+`) là **mái tóc dựng rối tích điện**, **kính bảo hộ 2 tròng vàng đồng có 2 ăng-ten đồng nhỏ**, **cặp cuộn biến áp Tesla đôi phát hồ quang đeo sau lưng** và **khẩu pháo cuộn dây đồng 3 móng vuốt**.
- **Value Gradient (Chuyển sắc độ Dưới → Trên):**
  - *Vùng chân & ủng (Tối nhất — Value 14–26%):* Ủng cao su cách điện đen dày và quần ống đứng xám đen đậm.
  - *Vùng thân giữa (Trung bình — Value 38–58%):* Tạp dề/gilê da tím đen trước ngực và găng tay cách điện dày màu tím than.
  - *Vùng vai, áo khoác trên, đầu & cuộn đồng lưng (Sáng nhất — Value 76–96%):* Áo khoác kỹ sư trắng ngà xám phần vai trên, cặp tròng kính vàng sáng, 2 quả cầu cuộn biến áp sau lưng phóng tia điện và đầu nòng pháo tụ cầu sét.
- **Areas of Rest vs. Detail Density:**
  - *Vùng nghỉ mắt (Areas of Rest):* Mảng quần xám đen phẳng, mặt sau áo khoác kỹ sư màu trắng ngà xám sạch và phần ống tay áo tối giản.
  - *Vùng tập trung chi tiết:* Kính bảo hộ + 2 ăng-ten đồng trên trán, bộ cuộn biến áp đôi bằng đồng thau sau lưng, các túi dụng cụ nhỏ trên gilê ngực và 3 vòng cuộn dây đồng trên thân pháo.

---

## 1. Đầu tóc

- **Kiểu tóc:** Tóc nâu xám pha vài vệt bạc sáng dựng ngược rối tung thành từng cụm góc cạnh rõ ràng (như vừa bị tĩnh điện giật dựng tóc), tạo khối đầu rất sinh động mà vẫn dễ dựng voxel.
- **Điểm nhấn Tộc & Hệ (Kính bảo hộ & Ăng-ten thu lôi):** Đeo **kính bảo hộ tròn hai tròng lớn gọng đồng thau**, mặt kính ánh vàng đồng phát sáng nhẹ (`emissive`); dây đai da quấn quanh đầu gắn **2 chiếc ăng-ten đồng mảnh hình mũi thu lôi nhỏ** dựng đứng hai bên thái dương.
- **Khuôn mặt & Biểu cảm:** Gương mặt thông minh, ánh mắt hăng say đầy nhiệt huyết phát minh (nụ cười tự tin hơi tinh quái), làn da trung tính.
- **Phụ kiện đầu:** Khăn cổ ngắn màu tím than nhét gọn dưới cổ áo khoác.

---

## 2. Quần áo

- **Áo khoác kỹ sư (Lab-Coat Tunic):** Áo khoác kỹ sư cắt ngắn ngang đùi kiểu bất đối xứng nhẹ màu **trắng ngà pha xám lạnh** (giữ Area of Rest sáng rõ ở nửa thân trên), cổ áo bẻ gọn; hai cầu vai bọc **miếng đệm cao su cách điện màu tím than** viền vàng tối.
- **Áo gilê & Phụ kiện (Detail Hub):** Bên trong mặc áo gilê da tối màu tím xám, cài đai ngang ngực có **2 ống tụ điện mini phát sáng vàng** và móc khóa đồng. Hai cẳng tay đeo **găng tay cao su cách điện dày** màu tím than đến gần khuỷu tay có vòng viền vàng ở miệng găng.
- **Thiết bị lưng (Dual Tesla Coil Pack):** Sau lưng đeo **bộ máy phát biến áp Tesla đôi** — gồm khung hộp thép tối màu gắn **2 trụ cuộn dây đồng thau song song**, trên đỉnh mỗi trụ là một **quả cầu kim loại tròn có tia hồ quang vàng nhỏ nhảy qua lại giữa hai quả cầu** (signature silhouette nhìn cực đã từ góc Top-Down!).
- **Quần & Ủng (Grounded Base):** Quần kỹ sư ống đứng màu xám đen đậm, xỏ vào đôi **ủng cao su cách điện cổ lửng màu đen than** có đế dày viền vàng trầm.

---

## 3. Vũ khí

- **Tên & Kiểu dáng:** **Pháo Cuộn Xung Điện (Arc-Coil Pulse Cannon)** — khẩu pháo năng lượng cỡ vừa cơ động (gọn hơn Đại Bác của Vulcan, tương đương tốc độ bắn nhanh `0.72/s` của bậc `2g`, có tay cầm phụ phía dưới cho tư thế ngắm bắn hai tay trong chiến đấu nhưng ở dáng A-pose tiêu chuẩn được cầm gọn bằng tay phải bên hông).
- **Cấu trúc chi tiết:**
  - *Thân pháo:* Nòng trụ bằng thép tím đen (`#201E29` / `#39324D`), bọc ngoài bởi **3 vòng cuộn dây đồng thau nổi dày (`#C88A36`)** xếp cách đều nhau, giữa các khe vòng phát sáng năng lượng vàng tím (`#FFD926` / `#7E57C2`).
  - *Đầu nòng (Emitter Claws):* Gồm **3 móng vuốt kim loại đồng thau góc cạnh (`#C88A36`)** bố trí đối xứng `120°` mở chĩa về phía trước, tụ một tia điện trắng-vàng (`#FFFCE6` / `#FFD926`) ở giữa tâm nòng.
  - *Tay cầm & Nối năng lượng:* Báng cầm cách điện chính màu tím than ở phía sau (có vòng bảo vệ cò) kèm tay đỡ phụ nhỏ dưới thân nòng; một ống cáp bọc cao su ngắn có vòng vàng nối gọn từ đuôi pháo sang hông phải.
- **Thiết kế 3 góc chiếu vũ khí (`weapon_3view.jpg` — Weapon-First trên nền `#FFFFFF`):**
  - **Front / Elevation:** Góc nhìn chính diện đầu nòng pháo tròn đều — 3 móng vuốt đồng thau góc cạnh xếp đối xứng `120°` quanh miệng nòng thép tối phát lõi tia sét trắng-vàng (`#FFFCE6` / `#FFD926`), nhìn rõ vành tròn ngoài của 3 vòng cuộn dây đồng thau bọc thân pháo cùng khe ánh sáng vàng-tím bên dưới, và báng cầm thẳng đứng ngay trục dưới.
  - **Top / Plan:** Mặt bằng nhìn từ trên xuống hướng đầu nòng sang phải — khối đuôi pháo bọc đồng có chấu nối cáp ngắn, thân nòng hình trụ thép đen ôm gọn bởi 3 vòng cuộn dây đồng thau nổi dày cách đều lộ khe phát sáng vàng-tím giữa các vòng, và cụm 3 móng vuốt đồng thau mở hướng về phía trước tụ cầu hồ quang nhỏ.
  - **Side / Profile:** Mặt nghiêng hướng đầu nòng sang phải — thể hiện đầy đủ tỷ lệ gọn chắc của khẩu pháo: thân nòng trụ ngang, 3 vòng cuộn dây đồng thau nổi gân rõ ràng xen khe phát sáng vàng-tím, 3 móng vuốt phóng điện vươn sắc phía mũi, báng cầm cách điện chính + vành cò phía sau, tay đỡ phụ gọn dưới nòng và khớp cáp cao su ngắn ở đuôi.
- **Armed Character Pose (`heldHand: "right"`):**
  - **Quy ước Trái/Phải & Tư thế A-Pose (`poseStyle`):** **Tay phải đeo găng cách điện của nhân vật (bên trái ảnh Front)** nắm chắc báng cầm chính của **Pháo Cuộn Xung Điện**, giữ khẩu pháo chúc chéo gọn xuống dưới-ra ngoài dọc cạnh hông/đùi phải (không giơ ngang chắn trước ngực) để giữ lộ hoàn toàn áo khoác kỹ sư trắng ngà, áo gilê da, 2 ống tụ điện ngực và bộ biến áp Tesla đôi sau lưng; **tay trái nhân vật (bên phải ảnh Front)** buông mở tự nhiên trong tư thế A-pose. Đồng bộ rõ ràng ở đủ 6 góc (`Front`, `Back`, `Left`, `Right`, `Top`, `Bottom`).
  - **Gắn kết & Tư thế chiến đấu:** Gắn cứng vào khớp `weapon` tay phải; khi chiến đấu (`windup` → `strike`) Tesla đỡ thêm tay trái vào tay nắm phụ phía dưới nòng, 3 vòng cuộn dây sáng rực lên rồi bắn thẳng quả cầu sét cao áp từ giữa 3 móng vuốt.

---

## 4. Projectile của vũ khí

- **Tên:** **Cầu Sét Cao Áp (`prop_tesla_plasma_orb`)**
- **Thiết kế 3 góc chiếu (`Front / Top / Side`):**
  - **Mặt trước (`Front Elevation`):** Một **quả cầu năng lượng điện tròn** lõi trắng vàng chói, bao bọc bởi **2 vòng từ trường góc cạnh màu tím điện và vàng kim** đan chéo nhau quanh lõi cùng 3 tia sét ngắn ôm bề mặt cầu.
  - **Mặt trên & Mặt bên (`Top Plan / Side Profile`):** Khối cầu sét chắc tròn, kéo phía sau một **đuôi tia hồ quang ziczac kép màu vàng-tím** đan xoắn nhẹ.
- **Cảm giác chuyển động:** Tốc độ bay trung bình (`380`), sáng và dễ đọc, tạo cảm giác điện tích cao áp chuẩn bị phóng điện lan.

---

## 5. Effect của projectile

- **Tên:** **Vùng Sốc Điện Từ Xung Kích (`vfx_tesla_emp_burst`)**
- **Thiết kế 3 góc chiếu (`Front / Side / Top`):**
  - **Mặt trên (`Top Plan`):** Vùng nổ điện từ lớn (`splashRadius: 64`) gồm **2 vòng tròn đồng tâm sắc nét màu vàng chanh và tím điện** nằm sát mặt đất, nối giữa 2 vòng là **6 tia sét gãy khúc hướng tâm**; từ vành ngoài nhô ra **3 nhánh sét ngoằn ngoèo ngắn** (gợi cảm giác sét lan sang 3 quái của mốc Lôi 4).
  - **Mặt trước & Mặt bên (`Front / Side`):** Vòm sóng xung kích điện hình bán cầu thấp trong suốt viền vàng-tím, tâm có cột tia điện nhỏ phóng thẳng lên ngắn.
- **Vai trò thị giác:** Cực kỳ đặc trưng phong cách khoa học-ma thuật (magitech), tách biệt hoàn toàn với bụi đá của Vulcan và mảnh băng của Kael.

---

## 6. Color Palette sử dụng

| Vai trò | Tên màu | Mã HEX | Tỷ lệ | Material & Ứng dụng |
| :--- | :--- | :---: | :---: | :--- |
| **Rest Base (Dark)** | Insulated Charcoal | `#201E29` | 32% | `matte` (rough `0.82`) — Quần, ủng cao su, thân pháo, hộp máy lưng |
| **Rest Mid-Dark** | Rubberized Slate-Violet | `#39324D` | 16% | `matte` (rough `0.78`) — Cầu vai cao su, găng cách điện, gilê da |
| **Rest Light (Highlight)** | Lab Coat Off-White | `#E8E6E1` | 16% | `matte` (rough `0.76`) — Áo khoác kỹ sư nửa thân trên |
| **Metal Accent** | Copper Coil Brass | `#C88A36` | 14% | `metal` (rough `0.30`, metal `0.84`) — Cuộn biến áp lưng, 3 vòng dây pháo, gọng kính, ăng-ten |
| **Origin Primary** | Electric Violet | `#7E57C2` | 10% | `emissive`/`matte` (rough `0.45`) — Vòng từ trường đạn, vòng EMP ngoài |
| **Skin Tone** | Warm Neutral | `#DFB9A2` | — | `matte` (rough `0.75`) — Mặt, cổ |
| **Emissive Accent** | High-Volt Amber | `#FFD926` | 9% | `emissive` (rough `0.26`) — Tròng kính, hồ quang cuộn lưng, khe pháo, tia sét EMP |
| **Emissive Core** | Plasma White-Yellow | `#FFFCE6` | 3% | `emissive` (rough `0.16`) — Lõi cầu sét cao áp, tâm tia hồ quang |

---

## 7. Checklist Input Tạo hình (Turnaround Prompt Notes)

- **Weapon-First Rule (1★ / 2★ / 3★):** Luôn sinh sheet vũ khí 3 góc (`weapon_3view.jpg`, `weapon_2star_3view.jpg`, `weapon_3star_3view.jpg`) **TRƯỚC**, sau đó truyền làm tham chiếu bắt buộc để sinh sheet nhân vật 6 góc (`character_6view.jpg`, `character_2star_6view.jpg`, `character_3star_6view.jpg`) cầm chính xác khẩu pháo ở tay phải.
- **Character Sheets (`6-View Orthographic Turnaround`):** `FRONT (Z+)`, `LEFT (X-)`, `BACK (Z-)`, `RIGHT (X+)`, `TOP (Y+)`, `BOTTOM (Y-)`; dáng A-pose chắc chắn, tay phải (bên trái ảnh Front) cầm Pháo Cuộn Xung Điện chúc chếch gọn bên hông phải không che ngực hay dàn tụ điện trước áo gilê, tay trái (bên phải ảnh Front) thả mở tự nhiên; thể hiện rõ kính bảo hộ + 2 ăng-ten đồng và bộ cuộn biến áp đôi / lò phản ứng tam trụ trên lưng ở `FRONT`, `LEFT`, `BACK`, `RIGHT`, `TOP`, `BOTTOM`.
- **Weapon, Projectile & Impact Effect Sheets (`3-View Orthographic Sheet`):** Đủ 3 góc `Front / Elevation`, `Top / Plan`, `Side / Profile` trên nền trắng `#FFFFFF` cho vũ khí (`weapon_*_3view.jpg`), đạn (`projectile_*_3view.jpg`) và hiệu ứng (`effect_*_3view.jpg`).

---

## 8. Nâng cấp 2 Sao (2★ — Kỹ Sư Cao Áp)

> **Định hướng tạo hình (Dota 2 Character Art Guide — Tier 2 Escalation):**
> - **Top-Down Silhouette Escalation:** Mở rộng bề ngang vai nhờ bộ **giáp vai Faraday đồng thau – tím than đa tầng**, cặp **ăng-ten cuộn đồng cao hơn** vươn rõ phía trên đầu và **bộ biến áp Tesla đôi cỡ lớn có lá tản nhiệt đồng** cùng **cầu phóng điện hồ quang kép** rực sáng hơn hẳn ở góc nhìn `TOP (Y+)`.
> - **Value Gradient (Dưới → Trên):** Giữ đáy tối vững chắc (`#181622` – `#201E29`) với ủng bọc giáp ống quyển đồng thau trầm; phần thân giữa nâng độ tương phản bằng đai da giữ **4 ống tụ điện phát sáng**; vùng vai trên, áo khoác trắng ngà cắt gọt sắc nét, kính đa tròng sáng rực và cặp cầu biến áp lưng đạt đỉnh sắc độ sáng (`Value 80–98%`).
> - **Areas of Rest vs. Detail Density:** Giữ các mảng **áo khoác trắng ngà lạnh** dọc thân trước/sau và ống quần xám đen làm vùng nghỉ mắt (Areas of Rest) sạch sẽ; gom toàn bộ mật độ chi tiết cao vào 4 cụm trọng tâm: kính quang học đa tròng + ăng-ten, cầu vai Faraday, dàn 4 ống tụ ngực và bộ biến áp kép sau lưng.

### 8.1. Đầu tóc
- **Kiểu tóc:** Kế thừa mái tóc nâu xám pha vệt bạc dựng tĩnh điện từ bản 1★ nhưng các lọn tóc vuốt sắc cạnh, dày khối hơn và vệt bạc sáng nổi rõ hơn do dòng điện tích mạnh hơn.
- **Kính bảo hộ & Ăng-ten nâng cấp:** Nâng cấp từ kính tròn đơn giản lên **kính quang học đa tròng gọng đồng thau gọn sắc** (thêm thấu kính phụ vi chỉnh gắn cạnh tròng phải), mặt kính phát sáng vàng hổ phách mạnh hơn (`#FFD926`). Hai bên dây đai gắn **cặp ăng-ten cuộn đồng cao hơn** có vòng đồng quấn gia cố ở gốc ăng-ten.
- **Biểu cảm & Cổ áo:** Giữ nguyên gương mặt thông minh với nụ cười tự tin tinh quái; khăn cổ tím than gọn gàng nằm trong cổ áo khoác dựng cao sắc sảo hơn.

### 8.2. Quần áo
- **Áo khoác chiến kỹ sư (Armored Trench-Labcoat):** Tiến hóa trực tiếp từ áo khoác 1★ thành dáng **trench-labcoat cắt may sắc cạnh hơn**, giữ nền trắng ngà pha xám lạnh (`#ECEAE4`) với đường xẻ tà mạnh mẽ và viền gấu tím than sắc nét.
- **Giáp vai Faraday (Faraday Shoulder Guards):** Thay đệm cao su đơn giản bằng **cầu vai giáp điêu khắc đa tầng bằng đồng thau và thép tím than**, góc cạnh rõ ràng giúp mở rộng silhouette ở góc Top-Down.
- **Đai tụ điện & Găng tay (Harness & Gauntlets):** Đai da nâu đậm gia cố ngang áo gilê tím than, nâng từ 2 lên **4 ống tụ điện thủy tinh phát sáng vàng rực** xếp đối xứng trước ngực kèm thắt lưng khóa đồng dày. Đôi **găng tay cách điện hạng nặng** phủ đến cẳng tay, bọc thêm **vòng cuộn dây đồng thau và ốp bảo vệ mu bàn tay**.
- **Bộ biến áp lưng (Heavy-Duty Dual Tesla Pack):** Kích thước lớn và hầm hố hơn hẳn bản 1★ — khung thép tối màu gia cố chắc chắn, hai trụ biến áp dày hơn gắn **hệ thống lá tản nhiệt bằng đồng xếp tầng**, đỉnh hai trụ là cặp cầu phóng điện kim loại lớn hơn bắn **tia hồ quang kép sáng rực** màu vàng-tím giữa hai cầu.
- **Quần & Ủng bọc giáp:** Quần kỹ sư ống đứng tối màu xỏ vào **đôi ủng cách điện bọc giáp** có **ngàm kẹp ống quyển bằng đồng thau** và đế cách điện dày viền đồng.

### 8.3. Vũ khí
- **Tên & Kiểu dáng:** **Pháo Cuộn Xung Cao Áp (High-Voltage Arc-Coil Cannon — 2★)** — phiên bản gia cường của khẩu pháo 1★ với thân nòng dài và dày lực hơn.
- **Cấu trúc chi tiết:** Bọc ngoài nòng thép tím đen (`#181622` / `#3E3559`) là **4 vòng cuộn gia tốc đồng thau tôi (`#D49538`) kép** có khe tản nhiệt phát sáng vàng-tím (`#FFE135` / `#8E5CE6`); đầu nòng nâng cấp thành **4 móng vuốt dẫn điện đồng thau đối xứng 4 hướng** ôm lấy cầu plasma tích tụ sáng rực (`#FFFDE8`); dây cáp cao áp dày có khớp đồng khóa chắc vào hông phải.
- **Thiết kế 3 góc chiếu vũ khí 2★ (`weapon_2star_3view.jpg` — Weapon-First):**
  - **Front / Elevation:** Đầu nòng cao áp đối xứng 4 hướng với 4 móng vuốt đồng thau góc cạnh kẹp quanh cầu plasma trắng-vàng rực sáng, 4 vòng cuộn gia tốc kép có khía tản nhiệt đồng xếp tầng phía sau và tay cầm bọc giáp bên dưới.
  - **Top / Plan:** Mặt bằng hướng đầu nòng sang phải thể hiện thân nòng dài và dày hơn 1★, 4 cặp vòng cuộn gia tốc đồng thau xen khe tản nhiệt sáng vàng-tím, 4 móng vuốt dẫn điện vươn mạnh ôm cầu điện tích và khối khóa cáp sau đuôi.
  - **Side / Profile:** Mặt nghiêng hướng sang phải nổi bật 4 vòng cuộn gia tốc kép có lá tản nhiệt sắc khối, 4 móng vuốt đầu nòng, báng cầm gia cố ốp đồng phía sau, tay nắm phụ gân thép dưới nòng và khớp cáp cao áp đuôi pháo.
- **Armed Character Pose 2★ (`heldHand: "right"`):** Tay phải đeo găng cách điện ốp đồng (bên trái ảnh Front) cầm gọn **Pháo Cuộn Xung Cao Áp 2★** chúc chếch ra ngoài cạnh đùi phải trong tư thế A-pose, không che chắn 4 ống tụ điện ngực, áo trench-labcoat trắng ngà hay giáp vai Faraday; tay trái buông mở tự nhiên.

### 8.4. Projectile 2★ (`prop_tesla_plasma_orb_2star`)
- **Tên:** **Cầu Sét Siêu Tụ 2★ (Overcharged Plasma Orb)**
- **Thiết kế 3 góc chiếu (`Front / Top / Side`):**
  - **Mặt trước (`Front Elevation`):** Quả cầu plasma cao áp lớn và rực hơn bản 1★, lõi trắng vàng chói (`#FFFCE6`) được bao bọc bởi **3 vòng con quay hồi chuyển bọc giáp đồng thau – tím điện** đan chéo 3 trục có chốt nối thép đen, xung quanh bề mặt cầu dày đặc **vầng hào quang tia hồ quang vàng-tím gãy khúc**.
  - **Mặt trên & Mặt bên (`Top Plan / Side Profile`):** Khối cầu chắc nặng kéo theo **đuôi tia hồ quang xoắn kép dày và dài hơn** màu vàng hổ phách đan tím điện kèm các tia sét phụ tách nhánh.

### 8.5. Effect 2★ (`vfx_tesla_emp_burst_2star`)
- **Tên:** **Lưới Xung Điện Từ Cao Áp 2★ (Tri-Ring EMP Arc Grid)**
- **Thiết kế 3 góc chiếu (`Front / Side / Top`):**
  - **Mặt trên (`Top Plan`):** Vùng nổ điện từ mở rộng với **lưới mặt đất 3 vòng tròn đồng tâm** (vành ngoài tím điện đậm, vòng giữa vàng cao áp, vòng lõi trắng vàng) được liên kết bởi **8 tia sét hướng tâm sắc bén**; từ vành ngoài phóng mạnh ra **5 nhánh sét lan phân nhánh dày đặc** màu tím-vàng.
  - **Mặt trước & Mặt bên (`Front / Side`):** Vòm sóng xung kích điện cao và sáng rõ hơn với các **đường gân năng lượng kinh tuyến vàng-tím**, trụ sét trung tâm phóng cao mạnh mẽ hơn và các nhánh hồ quang bám sát mặt đất tỏa rộng ra hai bên.

### 8.6. Color Palette bổ sung (2★)

| Vai trò | Tên màu | Mã HEX | Tỷ lệ | Material & Ứng dụng |
| :--- | :--- | :---: | :---: | :--- |
| **Armored Base** | Deep Obsidian Charcoal | `#181622` | 30% | `matte` (rough `0.80`) — Khung máy biến áp lớn, đế ủng, lõi khớp giáp |
| **Faraday Plate** | Armored Slate-Violet | `#3E3559` | 17% | `matte`/`semi-metal` (rough `0.58`) — Giáp vai Faraday, găng cách điện gia cố |
| **Coat Highlight** | Crisp Lab Off-White | `#ECEAE4` | 15% | `matte` (rough `0.74`) — Áo khoác trench-labcoat cắt gọt sắc nét |
| **Heavy Metal** | Tempered Coil Brass | `#D49538` | 16% | `metal` (rough `0.26`, metal `0.88`) — Lá tản nhiệt đồng, 3 vòng đạn, ngàm ủng, kính đa tròng |
| **Origin Surge** | Charged Electric Violet | `#8E5CE6` | 10% | `emissive` (rough `0.38`) — Vòng gyro đạn 2★, lưới EMP ngoài & tia sét lan |
| **Emissive Surge** | Overvolt Amber | `#FFE135` | 9% | `emissive` (rough `0.22`) — 4 ống tụ ngực, tròng kính đa tròng, hồ quang kép sau lưng |
| **Plasma Core** | Arc White-Gold | `#FFFDE8` | 3% | `emissive` (rough `0.14`) — Lõi cầu sét 2★, đỉnh trụ sét EMP |

---

## 9. Nâng cấp 3 Sao (3★ — Đại Sư Cuộn Cảm)

> **Định hướng tạo hình (Dota 2 Character Art Guide — Tier 3 Master / Luminous Ascension):**
> - **Top-Down Silhouette Escalation:** Đỉnh cao thị giác của bậc 3★ là **Lò Phản Ứng Tesla Tam Trụ (Triple-Spire Sovereign Tesla Reactor)** khổng lồ sau lưng với 3 cột đồng mạ vàng phát hồ quang trắng-vàng & tím điện tạo thành một **vầng hào quang công nghệ (technological halo)** rực rỡ sau bờ vai, kết hợp **vòng hào quang điện hổ phách phóng trực tiếp giữa hai ăng-ten thái dương** — nhận diện tức thì ở mọi góc quay chiến trường.
> - **Luminous Outfit Integration (Hiệu ứng ánh sáng trực tiếp lên trang phục):** Toàn bộ giáp và áo khoác tiến hóa từ 2★ được khắc **hệ thống mạch dẫn năng lượng và đường chỉ cổ ngữ Faraday phát sáng vàng-tím** chạy dọc cổ áo dựng, giáp vai, găng tay và gấu áo, khiến bản thân bộ trang phục phát sáng sống động như một bộ giáp dẫn điện siêu dẫn.
> - **Value Gradient & Areas of Rest:** Vẫn giữ lõi quần tối màu (`#151320`) và các mảng thân áo trắng ngà sáng (`#F4F2EC`) làm vùng nghỉ mắt có kiểm soát, giúp các **đường mạch phát sáng**, **viền vàng đồng đánh bóng sáng** và **hào quang tam trụ** bật sáng tối đa mà không bị nhiễu thị giác.

### 9.1. Đầu tóc
- **Kiểu tóc:** Mái tóc dựng tích điện bùng nổ hơn từ bản 2★, các vệt bạc chuyển ánh bạch kim sáng nhẹ ở ngọn tóc như luôn ngập trong từ trường cao áp.
- **Kính quá tải & Hào quang ăng-ten (Overcharged Goggles & Electric Halo):** Kính quang học đa tròng nâng cấp khung **vàng đồng đánh bóng sáng**, mặt kính **phát sáng chói trắng-vàng quá tải (`#FFF6A8`)** tỏa vầng sáng rõ quanh hốc mắt. Cặp **ăng-ten thái dương mạ vàng cỡ đại** có vòng tụ điện nhỏ trên thân và **một dải hào quang điện màu vàng hổ phách tích tụ phóng trực tiếp vòng cung nối giữa hai đầu ăng-ten** phía trên trán.

### 9.2. Quần áo (kèm Hiệu ứng ánh sáng)
- **Áo khoác Đại Sư tích sáng (Luminous Sovereign Trench-Coat):** Nâng cấp trực tiếp từ áo khoác 2★ với phom cổ đứng uy nghi và vạt áo dài xẻ đuôi mạnh mẽ, viền **vàng đồng đánh bóng sáng (`#F0B941`)**. **Hiệu ứng ánh sáng trực tiếp trên trang phục:** Các **đường mạch năng lượng phát sáng màu vàng kim và tím điện** cùng **đường chỉ rune Faraday phát sáng** chạy xuyên suốt viền cổ áo, nẹp ngực, nếp gấp tay áo và toàn bộ gấu áo khoác.
- **Giáp vai, Đai tụ & Găng siêu dẫn:** Giáp vai Faraday đa tầng bọc viền **vàng đồng sáng bóng**, tích hợp các khe mạch phát sáng vàng-tím nhịp nhàng. Đai ngực gia cố mang **4 lõi tụ plasma siêu nạp** phát sáng trắng-vàng nối bằng ống dẫn sáng mảnh tới hai cánh tay. Đôi **găng tay cách điện Đại Sư** bọc giáp khớp vàng đồng có các vòng dẫn điện phát sáng quanh cổ tay và đường mạch sáng chạy dọc mu bàn tay.
- **Lò Phản Ứng Tesla Tam Trụ (Triple-Spire Sovereign Tesla Reactor):** Tiến hóa vượt bậc từ bộ đôi 2★ thành **lò phản ứng 3 trụ đồng mạ vàng khổng lồ** sau lưng (1 trụ trung tâm cao nhất + 2 trụ cánh nghiêng đối xứng chữ V có lá tản nhiệt tầng và vòng cổ đồng sáng), đỉnh 3 trụ mang 3 quả cầu cộng hưởng **bùng cháy tia hồ quang trắng-vàng và tím điện dày đặc tạo thành một vầng hào quang công nghệ rực rỡ sau bờ vai**.
- **Quần & Ủng Đại Sư:** Quần tối màu giữ trục nền vững, kết hợp **ủng bọc giáp Đại Sư** có tấm giáp ống quyển vàng đồng đánh bóng và đường chỉ mạch năng lượng tím-vàng phát sáng dọc khe giáp.

### 9.3. Vũ khí
- **Tên & Kiểu dáng:** **Pháo Cộng Hưởng Đại Sư (Sovereign Resonance Arc Cannon — 3★)** — siêu pháo cộng hưởng magitech với thân thép tím đen (`#151320` / `#362B5C`) viền vàng đồng đánh bóng (`#F0B941`), dọc nòng là **rãnh lõi plasma hở phát sáng trắng-vàng (`#FFFFF2` / `#FFE84D`)**, **4 vòng tụ năng lượng lơ lửng nhẹ quanh nòng** và **4 móng vuốt mạ vàng phóng hồ quang tím-vàng (`#A46CFF` / `#FFE84D`) liên tục**.
- **Thiết kế 3 góc chiếu vũ khí 3★ (`weapon_3star_3view.jpg` — Weapon-First):**
  - **Front / Elevation:** Mặt cắt đầu nòng siêu pháo với 4 móng vuốt vàng đồng đánh bóng xòe đối xứng 4 trục, 4 vòng tụ cộng hưởng vàng-tím lơ lửng đồng tâm bao quanh thân nòng, tâm lõi sao plasma trắng-vàng chói lòa giật hồ quang tím-vàng liên tục.
  - **Top / Plan:** Mặt bằng hướng mũi pháo sang phải lộ rãnh lõi plasma hở sáng rực chạy suốt sống trên thân nòng viền vàng đồng, 4 vòng tụ năng lượng tách nổi nhẹ bao quanh thân nòng, 4 móng vuốt cộng hưởng mạ vàng ở đầu nòng và cụm tụ đuôi khảm cổ ngữ Faraday.
  - **Side / Profile:** Mặt nghiêng hướng sang phải thể hiện dáng siêu pháo Đại Sư hùng dũng với thân thép tím đen viền vàng sáng, rãnh lõi plasma hở xuyên dọc giữa nòng, 4 vòng tụ lơ lửng cách đều có tia hồ quang nhỏ liên kết, 4 móng vuốt phóng điện phía mũi, báng cầm Đại Sư mạ vàng và tay đỡ phụ gọn dưới thân.
- **Armed Character Pose 3★ (`heldHand: "right"`):** Tay phải găng giáp Đại Sư phát sáng mạch điện (bên trái ảnh Front) cầm gọn **Pháo Cộng Hưởng Đại Sư 3★** chúc chếch thoáng ra ngoài cạnh chân phải trong dáng A-pose chuẩn, để lộ hoàn toàn áo khoác Đại Sư khắc mạch sáng Faraday, 4 lõi tụ plasma ngực và Lò Phản Ứng Tesla Tam Trụ sau lưng; tay trái buông mở tự nhiên ở đủ 6 góc.

### 9.4. Projectile 3★ (`prop_tesla_plasma_orb_3star`)
- **Tên:** **Lõi Kỳ Dị Siêu Điện Áp (Apex Overdrive Singularity Plasma Core)**
- **Thiết kế 3 góc chiếu (`Front / Top / Side`):**
  - **Mặt trước (`Front Elevation`):** Một **ngôi sao sét thu nhỏ màu trắng-vàng chói lòa (`#FFFFFF` → `#FFE548`)** nằm ở tâm, bị giam giữ trong **lồng năng lượng đồng mạ vàng và tím điện tinh xảo gồm 3 vòng con quay hồi chuyển giao cắt**, gắn **4 đầu phóng hồ quang sắc nhọn (4 arcing prong emitters)** bắn tia sét rực lửa bao quanh quỹ đạo.
  - **Mặt trên & Mặt bên (`Top Plan / Side Profile`):** Khối cầu lồng xoay uy lực kéo phía sau một **đuôi plasma xoắn ba nhánh (braided triple-helix plasma tail)** gầm rú màu trắng-vàng đan tím điện chói, kèm vô số tia hồ quang vỡ nhánh dọc thân đuôi.

### 9.5. Effect 3★ (`vfx_tesla_emp_burst_3star`)
- **Tên:** **Đại Chấn Động Điện Từ Megavolt (Grand Megavolt EMP Cataclysm)**
- **Thiết kế 3 góc chiếu (`Front / Side / Top`):**
  - **Mặt trên (`Top Plan`):** Một **lưới mạch EMP hình học đa vòng đồng tâm khổng lồ** khắc rực sáng trên mặt đất bằng ánh sáng **trắng-vàng và tím điện** (gồm các vòng mạch đồng tâm, nút tụ góc cạnh, họa tiết Faraday và 12 tia dẫn hướng tâm), từ vành ngoài **6 xúc tu sét lan phân nhánh dữ dội (6 violent forked chain-lightning tendrils)** giật mạnh vươn xa ra xung quanh.
  - **Mặt trước & Mặt bên (`Front / Side`):** Một **vòm vỏ plasma cao sừng sững nứt vỡ tia hồ quang** bao trùm toàn vùng nổ, ngay chính tâm là **cột sét đỉnh thiên (blazing central lightning spire)** rực chói trắng-vàng vươn thẳng xuyên đỉnh vòm, chân vòm tỏa sóng xung kích vàng-tím cùng 6 nhánh sét lan vươn mạnh ra ngoài rìa.

### 9.6. Color Palette bổ sung (3★)

| Vai trò | Tên màu | Mã HEX | Tỷ lệ | Material & Ứng dụng |
| :--- | :--- | :---: | :---: | :--- |
| **Master Base** | Void Obsidian | `#151320` | 26% | `matte` (rough `0.78`) — Quần, khung lò phản ứng tam trụ, đế ủng |
| **Sovereign Plate** | Royal Indigo-Violet | `#362B5C` | 15% | `semi-metal` (rough `0.48`) — Giáp vai Faraday 3★, giáp găng & giáp ống quyển |
| **Coat Rest** | Radiant Ivory-White | `#F4F2EC` | 14% | `matte` (rough `0.72`) — Nền áo khoác Đại Sư làm nổi bật các đường mạch sáng |
| **Master Trim** | Polished Sovereign Gold-Brass | `#F0B941` | 18% | `metal` (rough `0.18`, metal `0.94`) — Viền áo Đại Sư, 3 trụ lò phản ứng, lồng gyro 3★, giáp ủng |
| **Circuit Violet** | Luminous Plasma Violet | `#A46CFF` | 10% | `emissive` (rough `0.30`) — Đường mạch tím trên áo, hào quang tam trụ, 6 nhánh sét EMP 3★ |
| **Overdrive Gold** | Blazing Volt Gold | `#FFE84D` | 11% | `emissive` (rough `0.18`) — Đường mạch Faraday vàng, hào quang giữa 2 ăng-ten, cột sét trung tâm |
| **Singularity Core** | Blinding White-Gold | `#FFFFF2` | 6% | `emissive` (rough `0.10`) — Tròng kính quá tải, lõi sao sét 3★, tâm cột sét Megavolt |
