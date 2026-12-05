# Hero Visual Spec — Glacia (`hero_frost_glacia`)

> **Tộc (Origin):** Băng (`frost`) · **Hệ (Class):** Pháp Sư (`mage`) · **Bậc giá:** `3g`  
> **Vai trò gameplay:** Đại pháp sư Băng Tộc triệu hồi bão tuyết phép diện rộng (`range: 205`, `AS: 0.8`, `splashRadius: 68`), khống chế và đóng băng cả đàn quái.

---

## 0. Định hướng Tạo hình (Theo Dota 2 Character Art Guide)

- **Silhouette (Bóng dáng nhận diện):** Cao ráo, uy nghi, lộng lẫy bậc nhất phe Băng (vị thế `3g`). Điểm nhận diện tức thì từ góc camera Isometric/Top-Down (`TOP Y+`) là **vương miện tinh thể băng đa chóp cao sắc cạnh**, **cổ áo dựng cánh pha lê trắng tuyết**, **dải lụa băng bay uốn vòng qua hai khuỷu tay** và **quyền trượng bông tuyết lục giác cỡ lớn**.
- **Value Gradient (Chuyển sắc độ Dưới → Trên):**
  - *Vùng chân & vạt váy dưới (Tối nhất — Value 14–26%):* Chuyển màu xanh chàm đêm ánh tím rất đậm ở vạt váy dài và giày bệt tối màu.
  - *Vùng thân giữa (Trung bình — Value 42–62%):* Áo đại lễ xanh băng chuyển sắc nhẹ kèm họa tiết bông tuyết bạc ở mép vạt.
  - *Vùng cổ, vai, đầu & đỉnh trượng (Sáng & chói nhất — Value 82–99%):* Vương miện pha lê sáng rực, tóc xanh bạc, cổ lông dựng trắng tuyết, dải lụa băng trong sáng và lõi bông tuyết trên quyền trượng.
- **Areas of Rest vs. Detail Density:**
  - *Vùng nghỉ mắt (Areas of Rest):* Thân váy dài xanh chàm đậm trơn mịn tạo độ rộng uy nghiêm và phần thân áo trên màu lam nhạt ít chi tiết vụn.
  - *Vùng tập trung chi tiết:* Vương miện đa chóp, cổ áo pha lê viền lông tuyết, trâm cài ngực bông tuyết, viền họa tiết lục giác ở gấu tay áo và khung quyền trượng.

---

## 1. Đầu tóc

- **Kiểu tóc:** Tóc dài buông xõa mượt ngang lưng, màu xanh bạc lạnh ở chân tóc chuyển dần sang trắng tuyết ở ngọn tóc; hai lọn tóc trước ôm gọn hai bên má tạo đường nét thanh cao.
- **Điểm nhấn Tộc (Vương miện Tinh Thể Băng):** Đội **vương miện pha lê băng nhiều chóp nhọn cao** (5 chóp đối xứng với chóp giữa cao nhất hình mũi băng sắc cạnh) gắn trên nền vành bạc mảnh — tạo silhouette `3g` vương giả không thể nhầm lẫn ở góc Top-Down.
- **Khuôn mặt & Biểu cảm:** Gương mặt quý phái, bình thản uy nghiêm, làn da trắng sứ lạnh; đôi mắt xanh trắng phát sáng nhẹ không có tròng quá tối.
- **Phụ kiện đầu:** Đôi khuyên tai dài hình **giọt băng pha lê** màu cyan trong suốt.

---

## 2. Quần áo

- **Cổ áo & Vai (Royal Focal Frame):** Cổ áo dựng cao xòe hình **cánh pha lê cắt vát** ở sau gáy, viền trong lót lông tuyết trắng mịn; trước ngực cài một **trâm bạc hình bông tuyết lục giác** có viên ngọc băng nhỏ phát sáng.
- **Áo đại lễ hai lớp (Grand Frost Robe):** Áo choàng pháp sư phương Bắc dáng dài đến mắt cá chân: phần thân trên màu **xanh băng sáng**, chuyển tối mượt dần xuống thân dưới màu **xanh chàm đêm pha tím lạnh** (tôn triệt để Value Gradient). Hai tay áo xòe rộng thanh thoát, mép tay áo in họa tiết **bông tuyết lục giác và cạnh băng bạc sắc nét**.
- **Dải lụa băng (Floating Sash):** Một **dải lụa băng mảnh bán trong suốt** màu xanh trắng sáng vắt vòng sau lưng rồi uốn nhẹ qua hai khuỷu tay (tạo thêm chiều rộng silhouette Pháp Sư `3g` cực đẹp khi nhìn từ trên cao).
- **Eo & Chân (Grounded Base):** Thắt lưng bạc mảnh đính dây ngọc băng rủ ngắn ở chính giữa eo; chân váy dài che kín chân có khe nhỏ phía trước để lộ đôi giày bệt màu xanh đêm viền bạc.

---

## 3. Vũ khí

- **Tên & Kiểu dáng:** **Quyền Trượng Bông Tuyết Vĩnh Cửu (Eternal Snowflake Scepter)** — trường trượng cao vượt đỉnh đầu nhân vật, dáng thanh cao nhưng phần đỉnh lớn nổi bật.
- **Cấu trúc chi tiết:**
  - *Thân trượng:* Hợp kim bạc trắng (`#D4E0EC`) xoắn góc cạnh kết hợp đoạn băng cứng xanh lam (`#4EA8DE`), tay cầm bọc vải chàm đậm (`#1B223D`), đuôi trượng vuốt nhọn bọc bạc.
  - *Đỉnh trượng (Focal Head):* Một **khung bông tuyết lục giác lớn bằng bạc và pha lê** (đường kính ngang đầu nhân vật), chính giữa khung có một **tinh thể bát diện màu xanh cyan phát sáng chói (`#64E9FF` / `#EDFDFF`)** lơ lửng tự xoay.
- **Thiết kế 3 góc chiếu vũ khí (`weapon_3view.jpg` — 3-View Orthographic Weapon Breakdown):**
  - **Front / Elevation:** Trường trượng dựng thẳng đứng toàn chiều dài, làm rõ đỉnh khung bông tuyết 6 cánh bằng bạc và pha lê đối xứng ôm viên tinh thể bát diện cyan lơ lửng chính tâm, thân trượng bạc xoắn cạnh kẹp lõi băng xanh lam, bọc tay cầm vải chàm đậm và mũi đuôi bọc bạc.
  - **Top / Plan:** Nhìn thẳng từ đỉnh trượng xuống thấy cạnh trên sắc gọn của khung bông tuyết bạc-pha lê, độ dày vát cạnh của 6 cánh hoa tuyết và khối bát diện phát sáng trắng-cyan ở chính giữa tâm trục.
  - **Side / Profile:** Góc nghiêng ngang 90° so với mặt trước cho thấy độ mỏng thanh tao của mặt khung bông tuyết nhìn nghiêng cạnh, viên tinh thể bát diện lơ lửng nổi bật giữa khe hở trung tâm và đường xoắn góc cạnh dọc thân trượng.
- **Gắn kết & Tư thế cầm vũ khí (`Armed Character Pose`):**
  - **`heldHand`:** `"right"` (tay phải nhân vật — bên trái người xem trong ảnh `Front`).
  - **`poseStyle`:** Trong bảng 6 góc A-pose (`character_6view.jpg`), tay phải nhân vật nắm giữa thân **Quyền Trượng Bông Tuyết Vĩnh Cửu** dựng thẳng đứng (vertical upright) chếch nhẹ ra phía ngoài chân phải sao cho đầu bông tuyết cao vượt nhẹ vai/đầu và thân trượng hoàn toàn tách rời khỏi thân áo đại lễ, tay áo rộng và vạt váy (không chắn ngang ngực hay trâm cài); tay trái nhân vật (bên phải ảnh `Front`) thả mở thanh thoát trong A-pose; khi thi triển đòn đánh (`windup` → `strike`), Glacia nâng cao quyền trượng khiến bông tuyết lóe sáng rồi vung nhẹ về phía trước triệu hồi tinh cầu bão tuyết.

---

## 4. Projectile của vũ khí

- **Tên:** **Tinh Cầu Bão Tuyết (`prop_glacia_blizzard_orb`)**
- **Thiết kế 3 góc chiếu (`Front / Top / Side`):**
  - **Mặt trước (`Front Elevation`):** Một **khối bát diện (octahedron) pha lê băng lớn** có các mặt vát sắc nét (lõi trắng xanh chói, cạnh viền cyan sáng), bao quanh bởi một **vòng tròn tinh thể gồm 3 mảnh băng tam giác nhỏ** bay quay quỹ đạo.
  - **Mặt trên & Mặt bên (`Top Plan / Side Profile`):** Khối tinh thể xoay chậm, kéo phía sau một **dải gió tuyết xoắn nhẹ màu xanh trắng** điểm các hạt tinh thể vuông li ti lấp lánh.
- **Cảm giác chuyển động:** Bay tốc độ vừa (`440`), uyển chuyển và lạnh lẽo, báo trước một vùng bão tuyết khống chế diện rộng.

---

## 5. Effect của projectile

- **Tên:** **Bão Tuyết Lục Giác Diện Rộng (`vfx_glacia_blizzard_nova`)**
- **Thiết kế 3 góc chiếu (`Front / Side / Top`):**
  - **Mặt trên (`Top Plan`):** Vùng nổ lớn (`splashRadius: 68`): mặt đất đóng băng ngay lập tức thành **họa tiết bông tuyết lục giác sắc cạnh màu trắng-cyan** (báo ranh giới vùng sát thương phép & đóng băng rõ ràng); bao quanh viền ngoài là làn sương tuyết màu lam mờ gọn gàng.
  - **Mặt trước & Mặt bên (`Front / Side`):** Từ tâm bông tuyết bốc xoáy lên một **cột lốc tuyết hình phễu thấp-rộng** gồm 2 dải gió băng trắng-cyan đan xoắn ngược chiều cùng 6–8 mảnh tinh thể hình thoi quay lơ lửng.
- **Vai trò thị giác:** Phản hồi cực sang và dễ đọc cho cả đòn đánh thường lẫn khi kích mốc Băng (4) **Đóng băng `1.2s`**.

---

## 6. Color Palette sử dụng

| Vai trò | Tên màu | Mã HEX | Tỷ lệ | Material & Ứng dụng |
| :--- | :--- | :---: | :---: | :--- |
| **Rest Base (Dark)** | Abyssal Indigo | `#1B223D` | 30% | `matte` (rough `0.82`) — Vạt váy dưới, giày, tay cầm trượng |
| **Rest Mid-Dark** | Royal Twilight Blue | `#2F436E` | 18% | `matte` (rough `0.78`) — Phần chuyển sắc thân váy, lót trong tay áo |
| **Rest Light (Highlight)** | Frost Pearl White | `#F0F6FC` | 14% | `matte` (rough `0.74`) — Cổ lông tuyết, tóc ngọn, dải lụa băng |
| **Origin Primary** | Ice Queen Azure | `#4EA8DE` | 20% | `matte` (rough `0.72`) — Thân áo trên, tay áo rộng, sương bão tuyết |
| **Metal Accent** | Sterling Silver | `#D4E0EC` | 8% | `metal` (rough `0.26`, metal `0.86`) — Khung vương miện, thân & khung trượng, trâm ngực |
| **Skin Tone** | Pale Winter | `#EFE3E2` | — | `matte` (rough `0.74`) — Mặt, cổ, bàn tay |
| **Emissive Accent** | Crystalline Cyan | `#64E9FF` | 7% | `emissive` (rough `0.24`) — Chóp vương miện, lõi bông tuyết, đạn bát diện |
| **Emissive Core** | Pure Glacier Glow | `#EDFDFF` | 3% | `emissive` (rough `0.15`) — Lõi tinh thể trượng, tâm bông tuyết bão tuyết |

---

## 7. Checklist Input Tạo hình (Turnaround Prompt Notes)

- **Quy tắc Weapon-First & Phân biệt Trái/Phải:** Luôn sinh bộ sheet vũ khí 3 góc (`weapon_3view.jpg`, `weapon_2star_3view.jpg`, `weapon_3star_3view.jpg`) **TRƯỚC**, sau đó đặt chính xác cây quyền trượng dựng thẳng đứng trong **tay phải nhân vật (bên trái người xem trong ảnh `Front`)** ở các sheet 6 góc (`character_6view.jpg`, `character_2star_6view.jpg`, `character_3star_6view.jpg`). Tay phải nhân vật (bên trái ảnh `Front`) cầm Quyền Trượng dựng đứng ngoài thân; tay trái nhân vật (bên phải ảnh `Front`) thả tự nhiên thanh thoát cùng dải lụa băng vắt khuỷu tay.
- **Mô tả 6 góc Character (`6-View Orthographic Turnaround`):**
  - **Front (`Z+`):** Dáng A-pose vương giả thanh cao; vương miện 5 chóp băng sắc cạnh, cổ áo cánh pha lê viền lông tuyết trắng, trâm bông tuyết bạc trước ngực, áo đại lễ chuyển sắc xanh băng → chàm đêm, tay áo rộng, dải lụa băng vắt qua hai khuỷu tay và Quyền Trượng dựng thẳng ở tay phải (bên trái ảnh) không che thân áo.
  - **Back (`Z-`):** Mái tóc dài bạc-trắng suôn ngang lưng, mặt sau cổ dựng cánh pha lê, dải lụa băng uốn vòng qua lưng và hai khuỷu tay, lưng váy dài xanh chàm đậm và Quyền Trượng bên tay phải (bên phải ảnh).
  - **Left (`X-`):** Nghiêng hông trái nhân vật: hoa tai giọt băng trái, tay áo xòe rộng bên trái, dải lụa băng vòng qua khuỷu tay trái, tay trái thả thanh thoát, bóng đỉnh trượng bên phải lộ gọn phía xa.
  - **Right (`X+`):** Nghiêng hông phải nhân vật: tay phải nắm Quyền Trượng Bông Tuyết dựng thẳng đứng rõ toàn bộ thân trượng và đỉnh bông tuyết lục giác ở tiền cảnh, cổ cánh pha lê và dải lụa băng vắt khuỷu phải.
  - **Top (`Y+`):** Góc Top-Down đọc tức thì vương miện tinh thể 5 chóp sáng rực, vòng cổ cánh pha lê + lông tuyết trắng, dải lụa băng mở rộng hai bên vai-khuỷu tay và đỉnh bông tuyết Quyền Trượng nổi rõ bên phải.
  - **Bottom (`Y-`):** Góc đáy thấy rõ vành gấu váy dài chàm đêm, hai mũi/đế giày bệt xanh đêm tối màu phẳng, gầm tay áo xòe và chuôi Quyền Trượng ở bên tay phải.
- **Sheet Plan đầy đủ (1★ / 2★ / 3★):**
  - `weapon_3view.jpg` → `character_6view.jpg` (1★) · `weapon_2star_3view.jpg` → `character_2star_6view.jpg` (2★) · `weapon_3star_3view.jpg` → `character_3star_6view.jpg` (3★).
  - Companion Sheets: `projectile_3view.jpg`, `projectile_2star_3view.jpg`, `projectile_3star_3view.jpg`, `effect_3view.jpg`, `effect_2star_3view.jpg`, `effect_3star_3view.jpg`.

---

## 8. Nâng cấp 2 Sao (2★ — Băng Hậu Tinh Nhuệ)

- **Định hướng nâng cấp Silhouette & Value Gradient (Top-Down Escalation):**
  - Mở rộng khung vai và đỉnh đầu rõ rệt so với bản 1★ nhờ **vương miện 7 chóp cao sắc cạnh hơn**, **cổ cánh pha lê đa tầng viền lông tuyết dày** và **cầu vai tinh thể bông tuyết góc cạnh**, giúp silhouette nhìn từ góc camera Top-Down (`TOP Y+`) toát lên khí chất hoàng gia sắc lạnh và uy quyền hơn hẳn.
  - **Value Gradient:** Giữ nguyên dải chuyển sắc Dưới → Trên của bản 1★ (vạt váy chàm đêm sâu `#141A33` ở đáy → áo đại lễ xanh lam `#4EA8DE` ở thân giữa → vùng cổ, vai, vương miện bạch kim và băng sáng `#F0F6FC` / `#80F2FF` chói nhất ở trên).
  - **Areas of Rest vs. Detail Density:** Giữ phần thân váy dài xanh chàm trơn mượt làm vùng nghỉ mắt rộng (Areas of Rest), đồng thời dồn chi tiết tinh xảo lên vương miện 7 chóp, áo giáp corset bạc ở eo, cầu vai tinh thể và đường viền ren băng hình học ở gấu tay áo.

### 8.1. Đầu tóc
- **Tóc & Gương mặt:** Kế thừa nguyên vẹn mái tóc dài thẳng màu xanh bạc chuyển trắng tuyết ngang lưng và gương mặt thanh cao quý phái với đôi mắt băng phát sáng nhẹ của 1★; tăng độ bồng mượt nhẹ ở hai lọn tóc ôm má và bổ sung dây trâm bạc mảnh kẹp sau đầu.
- **Vương miện Tinh Thể 7 Chóp (Imperial 7-Point Crown):** Nâng cấp trực tiếp từ vương miện 5 chóp 1★ thành **vương miện 7 chóp cao điêu khắc bằng bạc bạch kim (platinum-silver) kết hợp mũi pha lê băng xanh cyan cắt vát nhiều mặt**, chóp trung tâm cao vượt trội có viền bạc ôm chân tinh thể và viên ngọc băng hình thoi rực sáng trên trán.
- **Phụ kiện đầu:** Khuyên tai giọt băng pha lê dài hơn, có thêm khung bạc hình cánh tuyết nhỏ ở phần chui.

### 8.2. Quần áo
- **Cổ áo & Cầu vai (Multi-Layered Crystal Mantle):** Cổ áo dựng sau gáy mở rộng thành **hai lớp cánh pha lê băng vát cạnh sắc bén hơn** lồng ghép đối xứng, ôm bên trong bởi lớp **lông tuyết trắng dày và bồng bềnh hơn**. Hai bên vai bổ sung **cầu vai pha lê bông tuyết sắc cạnh viền bạc bạch kim** mở rộng độ ngang vai ở góc Top-Down.
- **Áo đại lễ & Giáp Corset Bạc (Armored Corset Sash):** Phát triển trực tiếp từ áo đại lễ kimono xanh lam chuyển chàm đêm của 1★: bổ sung lớp **corset nịt eo giáp bạc điêu khắc (structured silver-armored corset sash)** ôm gọn vòng eo với họa tiết lục giác khắc chìm, thay cho đai vải đơn giản; trước ngực đính **trâm bông tuyết đa tầng lớn hơn** có 2 dây ngọc băng rủ đối xứng ở hông.
- **Tay áo rộng & Ren Băng Bạc:** Hai tay áo đại lễ xòe dài và phân tầng rõ rệt hơn (lớp ngoài xanh băng, lớp lót xanh hoàng gia đậm), mép tay áo trang trí **đường viền ren băng hình học sắc nét bằng bạc bạch kim** và hoa văn tinh thể lục giác dọc nếp rủ.
- **Dải lụa băng có đối trọng pha lê (Weighted Ice-Silk Ribbon):** Dải lụa băng bán trong suốt vắt qua vai và khuỷu tay bản rộng hơn, bay uốn lượn mềm mại với hai đầu gắn **khối tinh thể pha lê cắt vát làm đối trọng** màu cyan trong suốt.
- **Chân & Giày:** Vạt váy dài xẻ tà trước sâu hơn nhẹ với viền bạc đôi sắc sảo, lộ đôi giày bệt xanh đêm có mũi bọc bạc nhọn tinh tế.

### 8.3. Vũ khí
- **Tên & Nâng cấp:** **Quyền Trượng Bông Tuyết Hoàng Gia (Imperial Frost Scepter)** — kế thừa dáng trường trượng 1★ nhưng tinh xảo và uy nghi hơn.
- **Chi tiết nâng cấp:** Thân trượng bạc bạch kim (`#E6F0FA`) xoắn kép ôm lõi băng xanh lam trong suốt (`#3AD8F5`), có thêm khớp chắn tay hình cánh băng vát nhọn; đỉnh trượng mở rộng thành **khung bông tuyết lục giác hai tầng bằng bạc và pha lê** bao quanh một **vòng con quay bạc mảnh** quay quanh tinh thể bát diện cyan sáng rực (`#64E9FF` / `#EDFDFF`).
- **Thiết kế 3 góc chiếu vũ khí 2★ (`weapon_2star_3view.jpg` — 3-View Orthographic Weapon Breakdown):**
  - **Front / Elevation:** Trường trượng dựng thẳng đứng nổi bật đỉnh **bông tuyết lục giác hai tầng** bằng bạc bạch kim & pha lê, chính giữa là vòng con quay bạc nghiêng nhẹ bao bọc tinh thể bát diện cyan sáng rực, khớp chắn tay cánh băng vát nhọn dưới cổ trượng và thân xoắn kép ôm lõi băng.
  - **Top / Plan:** Nhìn từ đỉnh xuống thể hiện độ dày phân tầng 2 lớp của khung bông tuyết, góc nghiêng tinh tế của vòng con quay bạc và viên tinh thể bát diện rực sáng tại trục tâm.
  - **Side / Profile:** Góc nghiêng ngang cho thấy mặt cắt hai lớp khung bông tuyết, đường vòng con quay bạc nhô rõ chiều sâu 3D quanh lõi pha lê lơ lửng, cánh chắn tay vát sắc và thân trượng xoắn kép thẳng tắp.
- **Tư thế cầm vũ khí 2★ (`Armed Character Pose`):** `heldHand: "right"` — trong `character_2star_6view.jpg`, Glacia giữ A-pose hoàng gia với tay phải (bên trái ảnh `Front`) nắm thân **Quyền Trượng Bông Tuyết Hoàng Gia** dựng thẳng đứng bên ngoài hông phải, để lộ nguyên vẹn corset giáp bạc, cầu vai bông tuyết, trâm ngực và dải lụa băng có đối trọng pha lê.

### 8.4. Projectile 2★
- **Tên:** **Tinh Cầu Bão Tuyết Gia Cường (`prop_glacia_blizzard_orb_2star`)**
- **Thiết kế 3 góc chiếu (`Front / Top / Side`):**
  - **Mặt trước (`Front Elevation`):** **Tinh thể bát diện pha lê hai lớp gia cường (double-layered crystalline octahedron)** với lõi trắng băng chói lọi nằm trong lớp vỏ pha lê vát sắc cạnh; bao quanh là một **vòng con quay bạc-băng (silver-ice gyro ring)** có khắc khía hình học và **4 mảnh tinh thể băng nhọn** bay quay đều theo quỹ đạo 4 hướng.
  - **Mặt trên & Mặt bên (`Top Plan / Side Profile`):** Vòng con quay nghiêng tạo chiều sâu khí động học rõ rệt, kéo theo phía sau **hai dải lốc tuyết đan xoắn sắc nét màu trắng-cyan** cùng vệt tinh thể kim cương lấp lánh dày hơn bản 1★.

### 8.5. Effect 2★
- **Tên:** **Bão Tuyết Lục Giác Đế Vương (`vfx_glacia_blizzard_nova_2star`)**
- **Thiết kế 3 góc chiếu (`Front / Top / Side`):**
  - **Mặt trên (`Top Plan`):** Ấn chú băng mặt đất nâng cấp thành **ấn bông tuyết lục giác đa tầng sắc cạnh (multi-tiered hexagonal blizzard seal)** gồm vòng hoa văn lục giác trong và vành tinh thể chĩa ra ngoài, bao bởi vòng sương băng sắc nét dễ đọc ranh giới sát thương.
  - **Mặt trước & Mặt bên (`Front / Side`):** Cột lốc tuyết dâng **cao và mạnh mẽ hơn** bản 1★ với **3 dải gió băng trắng-cyan cuộn xoắn dốc lên**, điểm xuyết cụm gai băng nhỏ mọc quanh viền đáy và 10–12 mảnh tinh thể thoi xoay nhanh giữa dòng xoáy.

### 8.6. Color Palette bổ sung (2★)

| Vai trò | Tên màu | Mã HEX | Tỷ lệ | Material & Ứng dụng |
| :--- | :--- | :---: | :---: | :--- |
| **Upgraded Metal** | Platinum Frost Silver | `#E6F0FA` | +6% | `metal` (rough `0.20`, metal `0.90`) — Vương miện 7 chóp, corset giáp bạc, cầu vai, vòng gyro đạn |
| **Deepened Base** | Midnight Glacial Indigo | `#141A33` | +4% | `matte` (rough `0.80`) — Viền chân váy dưới tăng tương phản Value Gradient |
| **Enhanced Crystal** | Sharp Glacier Cyan | `#3AD8F5` | +5% | `emissive/crystal` (rough `0.18`) — Cánh pha lê cổ áo tầng 2, đối trọng lụa, 4 mảnh băng đạn 2★ |
| **Frost Highlight** | Glacial Mist Blue | `#B5EEFF` | +3% | `translucent` (rough `0.22`) — Dải lụa băng mở rộng, vòng sương ấn chú 2★ |

---

## 9. Nâng cấp 3 Sao (3★ — Tuyệt Đối Băng Đế)

- **Định hướng nâng cấp Silhouette, Value Gradient & Hiệu ứng ánh sáng (Apex Top-Down Presence):**
  - Đạt đỉnh cao quyền lực của đại pháp sư `3g` tối thượng: tiến hóa trực tiếp từ phom dáng hoàng gia 2★ đồng thời **tích hợp hiệu ứng ánh sáng phát quang (luminous emissive light effects) trực tiếp lên trang phục**.
  - Từ góc camera Top-Down (`TOP Y+`), người chơi nhận diện tức thì nhờ **vầng hào quang Bông Tuyết Đế Vương phát sáng trắng-cyan lơ lửng sau vương miện**, **đôi cánh pha lê vai phát quang**, **các dải lụa ánh sáng cực quang bán trong suốt bay quanh vai-tay** và **hệ thống cổ ngữ băng phát sáng (glowing frost runes & snowflake constellations)** rực lên trực tiếp trên tay áo, cổ áo, đường ghép corset và chân váy xanh chàm.
  - **Value Gradient & Areas of Rest:** Đáy váy giữ nền xanh chàm thẫm `#10162E` để các chòm sao băng phát sáng nổi bật như bầu trời đêm cực quang mà không gây rối mắt; vùng giữa thân áo vẫn giữ khoảng thở màu xanh băng trong trẻo; vùng đầu, hào quang sau gáy và đôi cánh pha lê vai đạt độ sáng tối đa (`Value 95–100%`).

### 9.1. Đầu tóc
- **Tóc & Biểu cảm:** Mái tóc dài bạc-trắng suôn mượt ánh nhẹ sắc cực quang ở ngọn tóc, bay bồng nhẹ như chịu ảnh hưởng của trường ma lực độ không tuyệt đối; đôi mắt xanh trắng phát quang mạnh và thanh khiết hơn, ấn ngọc trên trán tỏa ánh sáng trắng-cyan mảnh.
- **Vương miện Đế Vương & Hào Quang Bông Tuyết (Imperial Snowflake Halo):** Nâng cấp vương miện 7 chóp 2★ với đường nét chạm khắc bạch kim pha chút ánh vàng nhạt vương giả (`#F7E7B4`), chóp giữa sắc cao hơn; nổi bật nhất là **Vầng Hào Quang Bông Tuyết Lục Giác phát sáng tinh khiết màu trắng băng & cyan cực quang** lơ lửng phía sau vương miện, viền ngoài có các tia tinh thể ánh sáng mảnh đối xứng.
- **Phụ kiện đầu:** Khuyên tai pha lê đa diện phát sáng nhẹ kèm vệt bụi sao băng li ti quanh thái dương.

### 9.2. Quần áo (kèm Hiệu ứng ánh sáng)
- **Đôi Cánh Pha Lê Vai Phát Sáng (Luminous Crystal Shoulder Wings):** Nâng cấp trực tiếp cổ cánh pha lê và cầu vai 2★ thành **đôi cánh pha lê băng trắng-cyan đa tầng bán trong suốt phát sáng rực rỡ** bung xòe thanh thoát sau hai vai, kết hợp cổ lông tuyết trắng muốt viền chỉ bạch kim-vàng nhạt.
- **Cổ Ngữ Băng & Chòm Sao Phát Sáng Trên Trang Phục (Emissive Robe Patterns):** Trực tiếp trên bề mặt trang phục 2★ xuất hiện **các đường cổ ngữ băng phát sáng (glowing frost-rune patterns)** chạy dọc đường nối giáp corset bạc, viền cổ cánh pha lê, dọc mép hai tay áo xòe rộng và **hoa văn chòm sao bông tuyết phát quang màu trắng-cyan** tỏa sáng nổi bật dọc gấu váy xanh chàm đêm.
- **Giáp Corset Đế Vương & Điểm nhấn Bạch Kim – Vàng Nhạt:** Lớp corset bạc bạch kim được chạm nổi tinh xảo hơn với các đường viền **vàng bạch kim nhạt (pale-gold imperial filigree)**, tâm ngực gắn **trâm sao băng lục giác phát quang** tỏa luồng sáng dịu lan nhẹ lên cổ áo.
- **Dải Lụa Ánh Sáng Cực Quang (Radiant Aurora-Light Ribbons):** Nâng cấp dải lụa băng 2★ thành **những dải lụa ánh sáng cực quang bán trong suốt phát quang màu trắng băng – cyan – xanh cực quang** uốn lượn uyển chuyển quanh hai vai, cánh tay và lượn vòng sau lưng, hai đầu lụa tan nhẹ thành vệt bụi sao băng và mảnh tinh thể ánh sáng.
- **Chân váy & Giày:** Vạt váy dài chàm đêm xòe rộng trang trọng, gấu váy tỏa hào quang chòm sao lục giác sắc nét; giày đế bệt chàm đậm viền bạch kim-vàng nhạt và điểm sáng pha lê ở mũi giày.

### 9.3. Vũ khí
- **Tên & Nâng cấp:** **Thần Trượng Độ Không Tuyệt Đối (Absolute-Zero Sovereign Scepter)** — nâng cấp đỉnh cao từ quyền trượng 2★.
- **Chi tiết nâng cấp:** Thân trượng bạch kim (`#E6F0FA`) điểm viền vàng nhạt (`#F5E6B3`) quấn quanh lõi năng lượng cực quang phát sáng (`#7BF6FF`); đỉnh trượng là **vầng hào quang bông tuyết lục giác hoàng gia đa tầng phát sáng rực rỡ** bao bọc một **ngôi sao tinh thể đa diện trắng chói (`#FAFEFF`)** cùng hai vòng năng lượng cực quang giao cắt xoay lơ lửng không tiếp xúc.
- **Thiết kế 3 góc chiếu vũ khí 3★ (`weapon_3star_3view.jpg` — 3-View Orthographic Weapon Breakdown):**
  - **Front / Elevation:** Thần trượng dựng thẳng đứng uy quyền với đỉnh hào quang bông tuyết lục giác đa tầng chạm khắc bạch kim-vàng nhạt, lõi sao tinh thể đa diện trắng lóa chính tâm bao bởi **hai vòng năng lượng cực quang cyan-oải hương giao cắt không tiếp xúc**, cổ trượng gắn cánh băng phát sáng và thân trượng quấn mạch sáng cực quang.
  - **Top / Plan:** Nhìn từ đỉnh xuống thể hiện rõ độ rộng đa tầng của vầng hào quang bông tuyết, góc giao cắt 3D của hai vòng năng lượng cực quang xoay quanh ngôi sao tinh thể trung tâm và phần cánh cổ trượng đối xứng bên dưới.
  - **Side / Profile:** Góc nghiêng ngang phô diễn chiều sâu không gian của cặp vòng năng lượng giao cắt lơ lửng quanh lõi sao trắng, cấu trúc khung bông tuyết đa tầng sắc cạnh và thân trượng mạ bạch kim-vàng nhạt thanh thoát có đuôi nhọn phát sáng.
- **Tư thế cầm vũ khí 3★ (`Armed Character Pose`):** `heldHand: "right"` — trong `character_3star_6view.jpg`, Glacia đứng A-pose Đế Vương với tay phải (bên trái ảnh `Front`) nắm **Thần Trượng Độ Không Tuyệt Đối** dựng thẳng đứng chếch nhẹ ngoài chân phải, tách biệt hoàn toàn với đôi cánh pha lê vai phát sáng, dải lụa ánh sáng cực quang, vầng hào quang Bông Tuyết sau vương miện và chòm sao cổ ngữ trên váy.

### 9.4. Projectile 3★
- **Tên:** **Tinh Tú Bão Tuyết Vĩnh Hằng (`prop_glacia_apex_star_prism_3star`)** — nâng cấp vượt bậc về quy mô và hiệu ứng so với bản 2★.
- **Thiết kế 3 góc chiếu (`Front / Top / Side`):**
  - **Mặt trước (`Front Elevation`):** **Lõi sao tinh thể đa diện rực sáng màu trắng băng cực đại (Apex Eternal Blizzard Star-Prism)** được bao bọc bởi một **vầng hào quang bông tuyết lục giác chạm khắc cầu kỳ đang xoay** và **hai vòng năng lượng cực quang màu cyan cắt chéo nhau (twin intersecting aurora-cyan energy rings)** có 6 tia tinh thể nhỏ sáng chói đính quanh quỹ đạo.
  - **Mặt trên & Mặt bên (`Top Plan / Side Profile`):** Cụm sao tinh thể và hai vòng năng lượng tạo hình khối 3D quyền uy ở mọi góc nhìn, kéo dài phía sau một **dải lụa bão tuyết xoắn ốc hoàng gia phát sáng** xen lẫn **các ngôi sao băng lăng trụ (ice-prism stars)** và bụi ánh sáng cực quang lấp lánh.

### 9.5. Effect 3★
- **Tên:** **Đại Thánh Đường Bão Tuyết Độ Không Tuyệt Đối (`vfx_glacia_cathedral_blizzard_3star`)** — nâng cấp đột phá thành đại chiêu thị giác tầm cỡ 3★.
- **Thiết kế 3 góc chiếu (`Front / Top / Side`):**
  - **Mặt trên (`Top Plan`):** Mặt đất bùng nở **đại ấn bông tuyết lục giác hai vòng đồng tâm phát sáng tinh xảo (double-concentric glowing hexagonal snowflake grand seal)** khắc cổ ngữ băng quanh viền; bao tròn chu vi ngoài là **vòng cột băng nhọn hoắt trong suốt (ring of towering jagged translucent ice spires)** chĩa đối xứng như vương miện thánh đường băng, bên trong cuộn xoáy hào quang cực quang trắng-cyan.
  - **Mặt trước & Mặt bên (`Front / Side`):** Quanh mép ngoài dựng lên **vòng gai tinh thể băng khổng lồ cao vút sắc nhọn** tạo khung kiến trúc tráng lệ; bên trong là **cơn lốc bão tuyết cực quang trắng-cyan hai lớp xoáy ngược chiều** cuộn cao, và ngay chính tâm vút thẳng lên một **cột ánh sáng sao băng đông cứng chói lọi (radiant vertical pillar of frozen starlight)** điểm hàng loạt ngôi sao băng 4 cánh và mảnh lăng trụ lơ lửng.

### 9.6. Color Palette bổ sung (3★)

| Vai trò | Tên màu | Mã HEX | Tỷ lệ | Material & Ứng dụng |
| :--- | :--- | :---: | :---: | :--- |
| **Imperial Accent** | Pale Celestial Gold | `#F5E6B3` | +4% | `metal` (rough `0.18`, metal `0.92`) — Viền chạm khắc vương miện 3★, chỉ corset, khung hào quang & trượng |
| **Aurora Emissive** | Radiant Aurora Cyan | `#7BF6FF` | +7% | `emissive` (rough `0.12`) — Cổ ngữ băng trên váy & tay áo, vòng năng lượng đạn 3★, dải lụa cực quang |
| **Starlight Core** | Absolute Zero White | `#FAFEFF` | +6% | `emissive` (rough `0.08`) — Hào quang Bông Tuyết sau đầu, lõi sao đạn 3★, cột sáng sao băng trung tâm effect 3★ |
| **Prism Tint** | Celestial Ice Lavender | `#C8D8FF` | +3% | `translucent/emissive` (rough `0.16`) — Ánh chuyển cực quang trên cánh pha lê vai, gai băng đại thánh đường và vệt sao băng |
| **Abyssal Contrast** | Deep Polar Night | `#10162E` | +2% | `matte` (rough `0.82`) — Nền vạt váy dưới làm nổi bật chòm sao bông tuyết phát quang 3★ |
