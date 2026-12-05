# Hero Visual Spec — Kael (`hero_frost_kael`)

> **Tộc (Origin):** Băng (`frost`) · **Hệ (Class):** Pháo Thủ (`artillery`) · **Bậc giá:** `1g`  
> **Vai trò gameplay:** Công binh súng cối mảnh Băng nổ lan (`range: 195`, `AS: 0.65`, `splashRadius: 56`), chuyên dọn bầy đàn đầu trận giá rẻ.

---

## 0. Định hướng Tạo hình (Theo Dota 2 Character Art Guide)

- **Silhouette (Bóng dáng nhận diện):** Gọn chắc, hơi thấp-rộng kiểu công binh trẻ năng động (`1g`). Điểm nhận diện từ góc nhìn Isometric/Top-Down (`TOP Y+`) là **mũ công binh tròn có cặp kính bảo hộ (goggles) tròng xanh cyan đẩy trên trán**, **áo khoác phao vai trắng tuyết dáng boxy**, **ba lô bình khí lạnh vuông sau lưng** và **ống súng cối lục giác đóng băng ở miệng nòng**.
- **Value Gradient (Chuyển sắc độ Dưới → Trên):**
  - *Vùng chân & bốt (Tối nhất — Value 16–28%):* Bốt đi tuyết đế dày đen xám và quần ống suông chống tuyết màu xanh than đậm.
  - *Vùng thân giữa (Trung bình — Value 42–60%):* Áo khoác phao xanh băng có đai da xám nâu vắt chéo ngực cài đạn băng dự phòng.
  - *Vùng vai, mũ & kính bảo hộ (Sáng nhất — Value 78–96%):* Mảng cầu vai trắng tuyết, chụp tai lông xám sáng, tròng kính bảo hộ phát ánh xanh cyan và viền băng sáng ở miệng súng cối.
- **Areas of Rest vs. Detail Density:**
  - *Vùng nghỉ mắt (Areas of Rest):* Quần chống tuyết xanh đen trơn, mảng cầu vai trắng trên áo phao và thân ống súng cối thép xanh phẳng.
  - *Vùng tập trung chi tiết:* Mũ công binh + kính bảo hộ tròng sáng, đai chéo ngực gắn 2 viên đạn băng mini, ba lô bình khí lạnh sau lưng và miệng súng cối đóng gai băng.

---

## 1. Đầu tóc

- **Kiểu tóc:** Tóc xanh navy sẫm cắt ngắn lòa xòa vài lọn ló ra dưới vành mũ trước trán và sau gáy, tạo nét tinh nghịch, nhiệt huyết của công binh `1g`.
- **Điểm nhấn Tộc & Hệ (Mũ công binh & Kính bảo hộ Băng):** Đội **mũ phi công/công binh mùa đông** ôm đầu màu xanh xám đậm có chụp tai viền lông xám trắng; phía trước trán đẩy lên một cặp **kính bảo hộ gọng bạc có 2 tròng kính lục giác ánh xanh cyan sáng** — vừa định danh Pháo Thủ vừa cực rõ ở góc Top-Down.
- **Khuôn mặt & Biểu cảm:** Gương mặt trẻ sáng, nụ cười tự tin hóm hỉnh, má ửng nhẹ vì gió tuyết; đôi mắt xanh dương sáng lanh lợi.
- **Phụ kiện đầu:** Khăn ống quấn cổ dày màu trắng xám che nhẹ cằm.

---

## 2. Quần áo

- **Áo khoác thám hiểm (Boxy Parka):** Áo khoác phao/bông ngắn ngang hông dáng khối hộp rõ ràng (rất dễ dựng voxel!), nửa dưới màu **xanh băng đậm**, phần cầu vai và cổ áo phối mảng lớn màu **trắng tuyết** tạo điểm sáng trên cao.
- **Đai chéo & Phụ kiện công binh:** Một **dây đai da nâu xám dày vắt chéo từ vai trái xuống hông phải**, trước ngực gắn sẵn **2 viên đạn cầu băng mini** trong vòng kẹp kim loại. Hai tay đeo **găng bảo hộ dày chống cóng** màu xanh đen bọc khớp bạc.
- **Ba lô khí lạnh (Artillery Pack):** Sau lưng đeo **ba lô hộp kim loại hình chữ nhật đứng** bằng thép xám xanh có 1 bình chứa khí lạnh hình trụ gắn giữa, thân bình có 2 khe ngang phát ánh sáng xanh cyan dịu.
- **Quần & Bốt (Grounded Base):** Quần chống tuyết ống rộng vừa màu xanh than rất tối, bo ống vào đôi **bốt đi tuyết cổ lửng đế răng cưa dày** màu đen xám viền bạc.

---

## 3. Vũ khí

- **Tên & Kiểu dáng:** **Súng Cối Mảnh Băng (Frost-Shard Mortar)** — ống cối cầm tay ngắn gọn, miệng nòng to bản dạng lăng trụ lục giác (nhỏ gọn hơn đại bác của Vulcan đúng chênh lệch `1g` vs `3g`), có tay cầm xách chiến thuật bên hông/trên thân để cầm gọn bằng tay phải trong tư thế đứng và ôm ngang hông bằng hai tay khi khai hỏa.
- **Cấu trúc chi tiết:**
  - *Thân ống cối:* Lăng trụ lục giác bằng thép xanh xám lì (`#4E6073`), buộc 2 đai bạc có đinh tán (`#BFD0DE`), gắn tay cầm xách/giữ bọc cao su tối (`#1E2835`) và một đồng hồ áp suất tròn phát sáng xanh lam (`#4AD8FF`) bên hông.
  - *Miệng nòng:* Đóng lớp **vành băng gồ ghề có 6 cạnh pha lê nhô ngắn (`#4AD8FF` / `#E6FAFF`)**, lòng nòng phả ánh sáng cyan lạnh.
  - *Đuôi cối:* Nắp khóa tròn bọc cao su xám đen (`#1E2835`) có van xả lạnh để tì chắc khi bắn.
- **Thiết kế 3 góc chiếu vũ khí (`weapon_3view.jpg` — 3-View Orthographic Weapon Breakdown):**
  - **Front / Elevation:** Nhìn thẳng vào miệng nòng hình **lăng trụ lục giác dày chắc** bọc vòng băng 6 chóp pha lê nhọn tỏa sáng cyan quanh lòng nòng tối-phát sáng, 2 đai thép bạc lộ đinh tán, đồng hồ áp suất tròn bên hông và tay cầm xách thép tối phía trên-hông.
  - **Top / Plan:** Nhìn từ trên xuống (miệng nòng hướng sang phải) thể hiện thân ống cối lục giác gọn chắc, 2 vòng đai bạc đinh tán, tay cầm công thái học trên thân, đồng hồ áp suất ló bên cạnh, đuôi nắp cao su tròn phía trái và vành 6 gai băng nhô ngắn quanh miệng nòng phía phải.
  - **Side / Profile:** Góc nghiêng ngang (miệng nòng hướng sang phải) thể hiện tỷ lệ ống cối ngắn-bản rộng chuẩn `1g`, đồng hồ áp suất tròn phát sáng cyan gắn mặt hông, tay cầm xách phía trên/dưới bọc cao su tối, nắp khóa đuôi tròn và mặt cắt 6 gai băng nơi miệng nòng.
- **Gắn kết & Tư thế cầm vũ khí (`Armed Character Pose`):**
  - **`heldHand`:** `"right"` (tay phải nhân vật — bên trái người xem trong ảnh `Front`).
  - **`poseStyle`:** Trong bảng 6 góc A-pose (`character_6view.jpg`), tay phải nhân vật nắm chắc tay cầm chiến thuật của **Súng Cối Mảnh Băng** giữ gọn thấp bên hông phải, mũi nòng chếch xuống-ra ngoài song song đùi phải để hoàn toàn không che chắn áo khoác phao, dây đai chéo ngực gắn 2 viên đạn cầu băng mini và quần chống tuyết; tay trái nhân vật (bên phải ảnh `Front`) thả lỏng mở tự nhiên trong A-pose; khi vào pha chiến đấu (`windup` → `strike`), Kael ôm ngang hông bằng hai tay hơi nghiêng người chếch nòng cối lên `35°` bắn đạn vòng cung nhẹ.

---

## 4. Projectile của vũ khí

- **Tên:** **Đạn Cối Cầu Băng Gai (`prop_kael_hailstone_bomb`)**
- **Thiết kế 3 góc chiếu (`Front / Top / Side`):**
  - **Mặt trước (`Front Elevation`):** Quả cầu băng lục giác gồ ghề màu xanh lam sáng, chính giữa bó một **vòng đai thép xám có 4 đinh tán**, nhô ra **6 mũi gai băng nhọn màu trắng-cyan** chỉa đều ra 6 hướng như thủy lôi băng.
  - **Mặt trên & Mặt bên (`Top Plan / Side Profile`):** Khối cầu gai chắc gọn, kéo phía sau một **đuôi hơi lạnh trắng xóa** mỏng kèm 3–4 mảnh vụn băng nhỏ bay theo.
- **Cảm giác chuyển động:** Bay cong nhẹ tốc độ chậm (`340`), dễ theo dõi bằng mắt thường từ nòng cối cho tới điểm rơi giữa bầy quái.

---

## 5. Effect của projectile

- **Tên:** **Vụ Nổ Mảnh Băng Tỏa Tròn (`vfx_kael_shard_burst`)**
- **Thiết kế 3 góc chiếu (`Front / Side / Top`):**
  - **Mặt trên (`Top Plan`):** Vùng nổ hình **vòng sao băng gai nhọn** (`splashRadius: 56`) màu xanh băng–trắng sáng tỏa đều từ tâm ra ngoài; tâm nổ lóe sáng trắng xanh, rìa ngoài có vòng sương tuyết trắng mỏng.
  - **Mặt trước & Mặt bên (`Front / Side`):** Hàng loạt **mảnh băng hình tam giác/lăng trụ nhọn** (8–10 mảnh) bắn xiên góc `45°` tung lên không trung từ mặt đất, kèm làn bụi tuyết trắng-cyan cuộn nhẹ ở chân vụ nổ.
- **Vai trò thị giác:** Mạnh ở cảm giác "vỡ tung thành mảnh sắc" (khác hoàn toàn lốc xoáy mềm của Glacia), đọc rõ tác dụng dọn Swarm.

---

## 6. Color Palette sử dụng

| Vai trò | Tên màu | Mã HEX | Tỷ lệ | Material & Ứng dụng |
| :--- | :--- | :---: | :---: | :--- |
| **Rest Base (Dark)** | Deep Arctic Slate | `#1E2835` | 34% | `matte` (rough `0.84`) — Quần chống tuyết, bốt, tóc navy, găng tay |
| **Rest Mid-Dark** | Cold Steel Grey | `#4E6073` | 18% | `metal` (rough `0.45`, metal `0.68`) — Thân súng cối, ba lô, mũ công binh |
| **Rest Warm Accent** | Frostbitten Leather | `#5E534F` | 6% | `matte` (rough `0.80`) — Đai chéo ngực, dây đeo ba lô |
| **Rest Light (Highlight)** | Glacier Snow | `#EAF2F8` | 12% | `matte` (rough `0.82`) — Cầu vai áo phao, khăn cổ, lông chụp tai |
| **Origin Primary** | Winter Teal-Blue | `#2D89C8` | 18% | `matte` (rough `0.76`) — Thân áo phao, thân cầu đạn băng |
| **Metal Accent** | Brushed Silver | `#BFD0DE` | 4% | `metal` (rough `0.32`, metal `0.80`) — Gọng kính, đai súng cối, khóa đạn |
| **Skin Tone** | Rosy Cool Fair | `#E2C2B5` | — | `matte` (rough `0.75`) — Mặt, mũi |
| **Emissive Accent** | Cryo Cyan | `#4AD8FF` | 6% | `emissive` (rough `0.28`) — Tròng kính goggles, khe bình khí, gai băng nòng/đạn |
| **Emissive Core** | Ice Spark White | `#E6FAFF` | 2% | `emissive` (rough `0.18`) — Tâm vụ nổ mảnh băng, chóp gai băng sáng |

---

## 7. Checklist Input Tạo hình (Turnaround Prompt Notes)

- **Quy tắc Weapon-First & Phân biệt Trái/Phải:** Luôn sinh bộ sheet vũ khí 3 góc (`weapon_3view.jpg`, `weapon_2star_3view.jpg`, `weapon_3star_3view.jpg`) **TRƯỚC**, sau đó đặt chính xác khẩu Súng Cối vào **tay phải nhân vật (bên trái người xem trong ảnh `Front`)** ở các sheet 6 góc (`character_6view.jpg`, `character_2star_6view.jpg`, `character_3star_6view.jpg`). Phía **phải của nhân vật** (trái ảnh `Front`): đuôi đai chéo xuống hông phải, tay phải nắm tay cầm xách giữ Súng Cối gọn thấp bên hông phải không che thân áo. Phía **trái của nhân vật** (phải ảnh `Front`): đầu dây đai da vắt từ vai trái, tay trái đeo găng bảo hộ thả mở tự nhiên.
- **Mô tả 6 góc Character (`6-View Orthographic Turnaround`):**
  - **Front (`Z+`):** Dáng A-pose gọn chắc năng động; mũ công binh chụp tai lông + cặp kính goggles tròng lục giác cyan trên trán, khăn ống trắng xám, áo khoác phao cầu vai trắng tuyết-thân xanh băng, dây đai chéo từ vai trái xuống hông phải cài 2 viên đạn cầu băng mini, quần chống tuyết tối màu và Súng Cối cầm gọn ở tay phải (bên trái ảnh) tách khỏi thân.
  - **Back (`Z-`):** Lưng mũ công binh, cầu vai trắng tuyết, **ba lô hộp kim loại chữ nhật đứng chứa bình khí lạnh hình trụ có 2 khe sáng cyan** chính giữa lưng, lưng quần/bốt và Súng Cối cầm ở tay phải (bên phải ảnh).
  - **Left (`X-`):** Nghiêng hông trái nhân vật: chụp tai lông bên trái, mặt hông ba lô bình khí lạnh sau lưng, dây đai da trên vai trái, tay trái thả lỏng gọn gàng.
  - **Right (`X+`):** Nghiêng hông phải nhân vật: tay phải nắm Súng Cối Mảnh Băng thấy rõ dáng nghiêng lăng trụ lục giác, đồng hồ áp suất và miệng nòng đóng 6 gai băng ở tiền cảnh, ba lô bình khí lạnh phía sau lưng.
  - **Top (`Y+`):** Góc Top-Down đọc tức thì mũ công binh tròn + kính goggles 2 tròng cyan, mảng cầu vai trắng tuyết dáng boxy, nắp trên ba lô bình khí lạnh sau lưng và ống Súng Cối lục giác nhô gọn bên phải.
  - **Bottom (`Y-`):** Góc đáy thấy rõ hai đế bốt đi tuyết răng cưa dày tối màu phẳng, gầm quần chống tuyết, đáy ba lô khí lạnh phía sau và cạnh dưới ống Súng Cối bên tay phải.
- **Sheet Plan đầy đủ (1★ / 2★ / 3★):**
  - `weapon_3view.jpg` → `character_6view.jpg` (1★) · `weapon_2star_3view.jpg` → `character_2star_6view.jpg` (2★) · `weapon_3star_3view.jpg` → `character_3star_6view.jpg` (3★).
  - Companion Sheets: `projectile_3view.jpg`, `projectile_2star_3view.jpg`, `projectile_3star_3view.jpg`, `effect_3view.jpg`, `effect_2star_3view.jpg`, `effect_3star_3view.jpg`.

---

## 8. Nâng cấp 2 Sao (2★ — Công Binh Băng Pháo)

> **Định hướng Silhouette & Value Gradient (2★ Escalation):** Giữ nguyên nhận diện gương mặt, mái tóc xanh navy và bảng màu Băng – Thép của Kael `1★`, nhưng mở rộng rõ rệt bóng dáng vai và lưng khi nhìn từ góc Isometric/Top-Down (`TOP Y+`): **cầu vai giáp thép trắng tạo khối rộng hơn ~20%**, **mũ công binh bọc giáp thép có vành kính kép sáng rực**, và **ba lô bình khí lạnh nâng lên hai xi-lanh áp suất song song**. Value Gradient vẫn neo tối ở chân (bốt bọc mũi thép & quần xanh than Value 16–26%), trung tính có lớp giáp ở thân (Value 42–62%), và đẩy độ sáng mạnh lên cầu vai giáp trắng, kính bảo hộ hai tròng cyan và đồng hồ áp suất trên lưng (Value 80–97%). Areas of Rest được giữ sạch ở mặt giáp vai phẳng, thân quần tối và mặt ống xi-lanh thép để mắt tập trung vào cụm kính bảo hộ, đai 3 quả bom băng trước ngực và bộ van khí lạnh sau lưng.

### 8.1. Đầu tóc
- **Kiểu tóc & Khuôn mặt:** Giữ nguyên mái tóc xanh navy sẫm cắt ngắn lòa xòa ló ra dưới vành mũ, đôi mắt xanh dương sáng lanh lợi và nụ cười tự tin chững chạc hơn của một công binh dày dạn trận mạc.
- **Mũ công binh bọc giáp & Kính bảo hộ kép:** Nâng cấp từ mũ vải `1★` thành **mũ công binh vỏ thép lạnh (`#4E6073`) có gờ đỉnh gia cố và đinh tán bạc**, chụp tai dày hơn viền lông tuyết trắng (`#EAF2F8`) ôm gọn hai bên má. Phía trước trán đeo cặp **kính bảo hộ gọng bạc dày gia cố dạng hai tròng lục giác phát sáng xanh cyan (`#4AD8FF`) sắc nét hơn**, có thêm chốt khóa cơ khí hai bên thái dương.
- **Phụ kiện cổ:** Khăn ống dệt dày màu trắng tuyết viền chỉ xanh băng, có thêm cổ áo giáp mềm đứng ôm gáy.

### 8.2. Quần áo
- **Áo khoác công binh chiến thuật (Tactical Armored Parka):** Dáng áo khoác phao dày dặn và rộng vai hơn bản `1★`, vẫn giữ phân mảng thân dưới xanh băng (`#2D89C8`) và phần cầu vai trắng tuyết (`#EAF2F8`), nhưng được ốp thêm **bộ cầu vai giáp thép trắng vát cạnh (sculpted steel-white shoulder armor plates)** viền thép lạnh (`#4E6073`) và đinh tán bạc (`#BFD0DE`) phủ lên phần yoke tuyết — tạo silhouette vuông vức, chiến thuật cực rõ ở góc Top-Down.
- **Đai chéo kép & Đạn dự phòng:** Nâng cấp từ 1 dây đai lên **bộ đai da nâu xám kép gia cố khóa bạc** vắt chéo ngực, mang theo **3 viên đạn cầu băng mini bọc khung thép** xếp đều rõ ràng từ vai xuống hông.
- **Găng giáp thép lạnh:** Hai tay mang **găng tay chiến thuật bọc giáp cẳng tay và đốt ngón bằng thép lạnh (`#4E6073`) viền bạc (`#BFD0DE`)** thay cho găng vải có miếng bọc nhỏ ở `1★`.
- **Ba lô bình khí lạnh đôi (Twin-Cylinder Cryo-Tank):** Nâng cấp khung thép sau lưng lớn hơn, chứa **2 bình trụ khí lạnh áp suất cao đặt song song**, mỗi bình có vạch mức phát sáng xanh cyan (`#4AD8FF`), ống dẫn nối đỉnh bình và **đồng hồ đo áp suất tròn phát sáng** gắn ở mặt trên/giữa dễ nhìn từ góc `TOP (Y+)` và `BACK (Z-)`.
- **Quần & Bốt bọc giáp:** Quần chống tuyết xanh than đậm (`#1E2835`) gắn thêm **giáp bảo vệ đầu gối hình lục giác bằng thép lạnh viền bạc**, bo gọn vào đôi **bốt tuyết cổ cao bọc mũi thép (steel-capped arctic boots)** đế răng cưa dày dặn.

### 8.3. Vũ khí (2★)
- **Tên & Nâng cấp:** **Súng Cối Băng Pháo Gia Cố (Reinforced Frost-Shard Mortar)** — thân ống lục giác dày bản hơn bằng thép tôi lạnh (`#3A4C5E`), thêm bộ nẹp khung thép bạc (`#BFD0DE` / `#D8E6F2`) chạy dọc 3 cạnh, đồng hồ áp suất kép bên hông phát sáng cyan (`#6BE4FF`) và vành miệng nòng đóng **8 gai pha lê băng sắc lớn hơn** với rãnh tản nhiệt lạnh hắt ánh sáng trắng xanh (`#E6FAFF`).
- **Thiết kế 3 góc chiếu vũ khí 2★ (`weapon_2star_3view.jpg` — 3-View Orthographic Weapon Breakdown):**
  - **Front / Elevation:** Miệng nòng lục giác gia cố dày hơn 1★ với **8 gai pha lê băng lớn vát sắc nhọn** tỏa đều quanh miệng nòng phát sáng, 3 sống nẹp khung thép bạc nổi rõ quanh ống, đồng hồ áp suất kép lộ bên hông và tay cầm xách bọc giáp phía trên.
  - **Top / Plan:** Miệng nòng hướng sang phải thấy thân ống dày bản với thanh nẹp thép bạc chạy dọc sống trên, 2 khe tản nhiệt lạnh phát sáng cyan gần đầu nòng, tay cầm xách chiến thuật gia cố và nắp khóa đuôi bọc thép đinh tán.
  - **Side / Profile:** Góc nghiêng ngang nổi bật cụm đồng hồ áp suất kép sáng cyan gắn bên hông, các rãnh tản nhiệt hắt sáng băng, tay cầm trên & tay giữ dưới bọc giáp, nẹp khung bạc dọc ống và vành 8 gai pha lê vươn mạnh ở đầu nòng.
- **Tư thế cầm vũ khí 2★ (`Armed Character Pose`):** `heldHand: "right"` — trong `character_2star_6view.jpg`, Kael giữ A-pose vững chắc với tay phải (bên trái ảnh `Front`) nắm tay cầm xách của **Súng Cối Băng Pháo Gia Cố** buông thấp gọn bên hông phải, tách hẳn khỏi cầu vai giáp thép trắng, bộ đai kép 3 bom băng trước ngực và ba lô bình khí lạnh đôi sau lưng.

### 8.4. Projectile 2★ (`prop_kael_hailstone_bomb_2star`)
- **Tên:** **Đạn Cối Chùm Băng Lồng Thép 8 Gai (Reinforced Iron-Caged 8-Spike Hailstone Cluster Bomb)**
- **Thiết kế 3 góc chiếu (`Front / Top / Side`):**
  - **Mặt trước (`Front Elevation`):** Khối cầu băng đa diện màu xanh lam đậm sáng bị siết chặt bởi **bộ lồng đai thép chữ thập gia cố (reinforced iron cage)** có 8 đinh tán bạc lớn; các **vết nứt lõi băng phát sáng cyan rực (`#4AD8FF` → `#E6FAFF`)** xé sáng giữa các mảng tinh thể; **8 mũi gai băng pha lê lớn sắc nhọn** (4 trục chính + 4 đường chéo, kèm 2 chóp lõi trước/sau) tua tủa đều tạo bóng dáng nguy hiểm hơn hẳn bản 6 gai `1★`.
  - **Mặt trên & Mặt bên (`Top Plan / Side Profile`):** Thân lồng thép dày nổi khối rõ, kéo theo **vệt khí lạnh đặc và rộng hơn** mang theo 6–8 mảnh tinh thể băng nhỏ tách ra trên đường bay.

### 8.5. Effect 2★ (`vfx_kael_shard_burst_2star`)
- **Tên:** **Vụ Nổ Chùm Gai Băng Đa Tầng (Jagged Multi-Ring Ice-Shard Detonation)**
- **Thiết kế 3 góc chiếu (`Front / Side / Top`):**
  - **Mặt trên (`Top Plan`):** Vòng nổ mở rộng rõ rệt gồm **2 vòng sao gai băng đồng tâm lệch pha** (vòng trong trắng-cyan chói gắt, vòng ngoài 12–16 mũi gai xanh băng vươn xa) nằm trên **vòng sóng xung kích băng vỡ và mây tuyết cuộn dày** quanh rìa.
  - **Mặt trước & Mặt bên (`Front / Side`):** **Mật độ mảnh gai tinh thể dày gấp đôi bản `1★`** (14–18 lưỡi băng đa diện kích thước lớn nhỏ xen kẽ) phóng tung từ tâm nổ theo góc `30°–85°`, chân vụ nổ có vòng lóe sáng trắng xanh gắt hơn và cuộn sương lạnh dày dặn.

### 8.6. Color Palette bổ sung (2★)
| Vai trò | Tên màu | Mã HEX | Tỷ lệ | Material & Ứng dụng |
| :--- | :--- | :---: | :---: | :--- |
| **Armor Steel White** | Frosted Armor White | `#D8E6F2` | 14% | `metal` (rough `0.36`, metal `0.62`) — Cầu vai giáp trắng vát cạnh, viền mũ giáp |
| **Reinforced Gunmetal** | Tempered Cold Steel | `#3A4C5E` | 16% | `metal` (rough `0.40`, metal `0.74`) — Vỏ mũ giáp, găng tay giáp, gối giáp, lồng thép đạn 2★ |
| **Gauge & Fissure Glow** | Bright Cryo Surge | `#6BE4FF` | 8% | `emissive` (rough `0.22`) — Kính kép sáng mạnh, đồng hồ áp suất đôi, khe nứt lõi đạn 2★ |

---

## 9. Nâng cấp 3 Sao (3★ — Đại Công Sư Băng Hà)

> **Định hướng Silhouette, Ánh sáng & Value Gradient (3★ Apex Evolution):** Tiến hóa trực tiếp từ bộ giáp công binh `2★` lên chuẩn **Đại Công Sư Băng Hà (Grand Glacial Artificer)** với **hiệu ứng ánh sáng phát quang (emissive light effects) tích hợp trực tiếp trên toàn bộ trang phục**. Ở góc nhìn Top-Down (`TOP Y+`), Kael `3★` dễ dàng nhận ra tức thì nhờ **vầng sáng kính visor cyan rực rỡ**, **các đường mạch năng lượng băng hình lục giác phát sáng dọc cầu vai giáp bạch kim, đường may áo parka, găng tay và giáp ống chân**, cùng **lò phản ứng băng 3 lõi sau lưng tỏa chùm sáng trắng-cyan và các mảnh tinh thể làm mát lơ lửng**. Value Gradient vẫn giữ nền chân tối chắc (Value 16–26%) làm bệ đỡ tương phản cho các đường mạch sáng và lớp giáp bạch kim – vàng nhạt (Value 85–100%) ở vai, mũ và lưng. Areas of Rest được bảo toàn trên các mảng giáp trắng thép trơn và vải parka xanh sâu để các đường dẫn sáng (energy conduits) sắc gọn, không bị nhiễu thị giác.

### 9.1. Đầu tóc
- **Kiểu tóc & Khuôn mặt:** Giữ nguyên gương mặt Kael và mái tóc xanh navy sẫm ngắn gọn, ánh mắt xanh sáng đầy khí chất thủ lĩnh công binh bậc thầy; thêm hắt sáng xanh cyan dịu từ vành kính visor xuống sống mũi và gò má.
- **Mũ Giáp Băng Hà & Kính Visor Phát Quang:** Tiến hóa từ mũ giáp `2★` với lớp vỏ thép lạnh phủ **viền bạch kim bạc (`#E4EFF7`) và chỉ vàng nhạt bậc thầy (`#E8D092`)**, hai bên đỉnh mũ mở **khe tản nhiệt tinh thể băng phát quang (glowing ice-crystal vents)** nhô nhẹ ra sau tạo bóng dáng uy dũng ở góc `TOP (Y+)`. Cặp kính bảo hộ nâng cấp thành **kính visor-goggles hai tròng phát sáng rực rỡ (`#7AEBFF` → `#F0FCFF`)** có viền mạch năng lượng sáng dọc gọng bạc-vàng. Chụp tai lông tuyết dày viền chỉ bạc tinh xảo.

### 9.2. Quần áo (kèm Hiệu ứng ánh sáng)
- **Áo khoác & Giáp Vai Đại Công Sư:** Phát triển trực tiếp từ áo parka chiến thuật `2★`, lớp **cầu vai giáp thép trắng tạo khối sắc sảo hơn có viền bạch kim (`#E4EFF7`) và nẹp vàng nhạt (`#E8D092`)**. Khắp bề mặt cầu vai giáp và dọc đường may áo khoác xanh băng có **các đường dẫn năng lượng cyan phát sáng (luminous glowing cyan energy conduits) và hoa văn mạch băng lục giác (hexagonal frost-circuit light lines)** tỏa ánh sáng rực nhưng sắc nét.
- **Đai chéo chiến thuật & 3 Lõi Bom Băng Phát Quang:** Bộ đai đôi gia cố khóa bạch kim – vàng nhạt ôm chắc trước ngực, cài **3 viên đạn lõi băng siêu nạp phát sáng rực ở khe nứt trung tâm**.
- **Găng Tay Năng Lượng Băng:** Găng giáp thép nặng nâng cấp từ `2★` với **các rãnh mạch phát sáng cyan dọc mu bàn tay, khớp ngón và vòng cổ tay**, viền bạch kim – vàng nhạt.
- **Lò Phản Ứng Băng 3 Lõi (Overcharged Triple-Core Cryo-Reactor Backpack):** Nâng cấp vượt bậc từ bộ bình đôi `2★` thành **lò phản ứng 3 lõi băng thẳng đứng (1 lõi lớn giữa + 2 lõi phụ hai bên)** bọc khung thép bạch kim – vàng nhạt, **phát ra chùm ánh sáng trắng-băng & cyan rực (`#7AEBFF` / `#F0FCFF`) từ các khe xả phía trên và 3–4 mảnh tinh thể băng làm mát lơ lửng (floating frost-crystal coolant shards)** quay quanh đỉnh lò phản ứng.
- **Quần, Giáp Ống Chân & Bốt Bạch Kim:** Quần chống tuyết xanh than tối (`#1E2835`) được trang bị **giáp đầu gối nối liền giáp ống chân (armored shin guards) có đường rãnh mạch băng phát sáng dọc trục**, kết hợp **bốt tuyết bọc giáp mũi thép viền bạch kim – vàng nhạt** đế dày vững chãi.

### 9.3. Vũ khí (3★)
- **Tên & Nâng cấp:** **Đại Pháo Cối Băng Hà Quá Tải (Overcharged Glacial Nova Mortar)** — thân ống cối lục giác cỡ đại bọc giáp bạch kim (`#E4EFF7`) & nẹp vàng nhạt (`#E8D092`), chạy dọc **mạch dẫn năng lượng băng phát quang (`#7AEBFF`)**, tích hợp **vòng con quay tinh thể nổi quanh miệng nòng** cùng 8 lưỡi băng pha lê tỏa hào quang trắng xanh (`#F0FCFF`).
- **Thiết kế 3 góc chiếu vũ khí 3★ (`weapon_3star_3view.jpg` — 3-View Orthographic Weapon Breakdown):**
  - **Front / Elevation:** Miệng đại pháo cối lục giác uy lực bọc giáp bạch kim-vàng nhạt, nổi bật **vòng con quay tinh thể băng-bạch kim lơ lửng đồng tâm quanh miệng nòng** kết hợp 8 lưỡi pha lê dao cạo phát sáng rực rỡ và lòng nòng siêu nạp trắng lóa.
  - **Top / Plan:** Miệng nòng hướng sang phải phô diễn thân pháo lục giác bọc giáp bạch kim có chỉ vàng nhạt và **mạch năng lượng lục giác cyan sáng rực chạy dọc thân**, tay cầm xách công thái học gia cố, đuôi nạp áp suất phát sáng và vòng con quay + 8 lưỡi băng quanh miệng nòng.
  - **Side / Profile:** Góc nghiêng ngang thể hiện rõ chiều sâu **vòng con quay tinh thể nổi không tiếp xúc quanh đầu nòng**, 8 lưỡi băng vươn dài, cụm đồng hồ áp suất năng lượng phát sáng cyan bên hông, hệ thống mạch sáng chạy suốt thân ống và tay cầm chiến thuật bọc bạch kim.
- **Tư thế cầm vũ khí 3★ (`Armed Character Pose`):** `heldHand: "right"` — trong `character_3star_6view.jpg`, Kael đứng A-pose uy dũng với tay phải (bên trái ảnh `Front`) nắm tay cầm chiến thuật giữ **Đại Pháo Cối Băng Hà Quá Tải** gọn thấp bên hông phải, chếch nhẹ xuống-ra ngoài để không che chắn mạch dẫn năng lượng trên parka, 3 lõi bom băng phát sáng trước ngực, kính visor phát quang và lò phản ứng 3 lõi sau lưng.

### 9.4. Projectile 3★ (`prop_kael_hailstone_bomb_3star`)
- **Tên:** **Đầu Đạn Cối Siêu Tân Tinh Băng Hà (Apex Cryo-Cluster Nova Shell)**
- **Thiết kế 3 góc chiếu (`Front / Top / Side`):**
  - **Mặt trước (`Front Elevation`):** **Đầu đạn cối bọc giáp băng lục giác đa diện cỡ nặng**, thân giáp tách mở bởi **các khe nứt lõi băng trắng-cyan chói lòa (`#F0FCFF` / `#4AD8FF`)**; bao quanh thân là **vòng con quay bạc-bạch kim & băng phát sáng (glowing silver-and-ice gyro collar)** điểm xuyết chỉ vàng nhạt, mọc ra **8 mũi gai pha lê dao cạo khổng lồ (huge razor crystal spikes)** sắc bén. Xung quanh đầu đạn có **3 tiểu đầu đạn băng mini quay quỹ đạo (3 orbiting mini cryo-submunitions)** sẵn sàng tách nổ chùm.
  - **Mặt trên & Mặt bên (`Top Plan / Side Profile`):** Hình khối đầu đạn lục giác có mũi nhọn xuyên gió phía trước, vòng gyro nổi dày ở giữa, 3 tiểu đầu đạn bay kèm đối xứng, kéo phía sau một **đuôi sao chổi băng dày đặc rực sáng (intense frost-comet wake)** với tia sáng cyan và mảnh tinh thể vỡ văng theo.

### 9.5. Effect 3★ (`vfx_kael_shard_burst_3star`)
- **Tên:** **Siêu Tân Tinh Phá Băng Đại Băng Hà (Grand Glacial Shatter Supernova)**
- **Thiết kế 3 góc chiếu (`Front / Side / Top`):**
  - **Mặt trên (`Top Plan`):** Một **hố xung kích lục giác khổng lồ phát sáng trắng-cyan (`glowing hexagonal white-cyan shock-crater`)** in rạn nứt băng trên mặt đất; từ tâm bùng ra **2 vòng đồng tâm các ngọn tháp băng đa diện nhọn hoắt**, trung tâm rực lên **ngôi sao lóe sáng băng trắng chói**, bao bọc bởi **vòng hơi lạnh áp suất cao và hàng chục mảnh pha lê sắc bén** văng tỏa rộng.
  - **Mặt trước & Mặt bên (`Front / Side`):** Một **vương miện sừng sững gồm các cột gai băng bán trong suốt đa diện (towering jagged crown of translucent faceted ice spires)** dựng vút lên thành 2 tầng đồng tâm, chính giữa bắn vọt **cột chớp sao băng thẳng đứng trắng lóa (blazing vertical ice-star flash)**, kết hợp **mưa mảnh pha lê dao cạo dày đặc** và **các vòng hơi lạnh đồng tâm** cuộn trào sát mặt đất.

### 9.6. Color Palette bổ sung (3★)
| Vai trò | Tên màu | Mã HEX | Tỷ lệ | Material & Ứng dụng |
| :--- | :--- | :---: | :---: | :--- |
| **Platinum Trim** | Polished Platinum Silver | `#E4EFF7` | 12% | `metal` (rough `0.22`, metal `0.88`) — Viền giáp vai, khung lò phản ứng 3 lõi, vòng gyro đạn 3★ |
| **Master Accent** | Pale Frost Gold | `#E8D092` | 4% | `metal` (rough `0.26`, metal `0.85`) — Chỉ viền bậc thầy trên mũ, vai, khóa đai, nẹp lò phản ứng |
| **Circuit Conduit Glow** | Radiant Cryo Conduit | `#7AEBFF` | 11% | `emissive` (rough `0.18`) — Kính visor, mạch lục giác trên giáp/parka/găng/ống chân, tinh thể lơ lửng |
| **Supernova Core** | Blinding Glacial White | `#F0FCFF` | 5% | `emissive` (rough `0.10`) — Tâm lò phản ứng 3 lõi, khe nứt lõi đạn 3★, chớp sao dọc tâm vụ nổ 3★ |
