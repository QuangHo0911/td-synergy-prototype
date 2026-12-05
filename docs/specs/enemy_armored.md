# Object Visual Spec — Giáp Nặng (`enemy_armored` — Faceted Bone-Steel Juggernaut)

> **Category:** `creature` · **View Tier:** `6_view_orthographic` · **Symmetry:** `asymmetric` · **Rotation:** `full_360`  
> **Gameplay Context (`enemies.data.ts`):** HP `130` · Speed `44` (Chậm, bền bỉ) · Armor `55%` (Giảm sát thương vật lý) · Radius `15` · Synergy TD Palette `#64748B` / `#F8FAFC`  
> **Handheld Weapon:** `Faceted Slate-Steel Battle Axe` (Held in character's `right` hand — **Standalone 3-View Weapon Sheet REQUIRED FIRST**)

---

## 1. Định hướng Nghệ thuật (Art Direction — Dota 2 Character Art Guide)

- **Art Style:** Chiến binh xương bọc giáp nặng phong cách *faceted low-poly / blocky voxel-ready* kế thừa trực tiếp tạo hình Skeleton Warlord đa giác sắc cạnh: các mặt vát phẳng sắc bén, đối lập thị giác mạnh giữa xương ngà sáng, giáp thép xám đá lạnh (`#64748B` / `#475569`), da thuộc cháy sẫm và điểm nhấn vải khố cam cháy rách.
- **Silhouette Top-Down & Isometric:** Bờ vai siêu rộng phình to bởi **cặp cầu vai giáp xương-thép gai nhọn đồ sộ**, đỉnh đầu sọ ngà sáng gài cặp sừng trâu sắt cong vểnh lên hai bên và lưỡi rìu chiến lưỡi liềm bản lớn đưa ra ngoài ở tay phải — giúp người chơi nhận ra ngay quái **Giáp Nặng (55% Armor)** từ góc nhìn camera trên cao.
- **Value Gradient (Tối dưới → Sáng trên):**
  - **Lower Base (Đáy/Chân — Tối):** Giày sắt đen than (`#262F3A`) bản rộng và giáp ống chân thép súng đậm (`#475569`) tạo nền tảng nặng nề vững chãi.
  - **Mid Body (Thân giữa — Trung bình):** Thân lõi da cháy nâu thẫm (`#3B2D26`), khố chiến rách màu cam cháy (`#C86420`), vạt giáp hông chồng lớp, găng tay giáp gai và dây đeo chéo lưng nâu (`#5C3C2A`).
  - **Upper Focal (Đỉnh/Vai/Đầu/Lưỡi rìu — Sáng & Nổi bật nhất):** Mũ sọ ngà trắng (`#E8DFC8` / `#F8FAFC`), bộ giáp lồng ngực xương sườn ngà sáng, mảng xương bọc vai có mũi gai sáng (`#D8CFB8` / `#F8FAFC`) và mép lưỡi rìu mài sắc ánh trắng thép (`#F8FAFC`).
- **Areas of Rest vs Detail Density:**
  - *Areas of Rest:* Các mảng vát phẳng lớn của giày sắt, thân giáp ống tay/ống chân thép xám, mặt lưng da nâu tối và phần thân trên trơn của dải khố cam cháy.
  - *Detail Density:* Mũ sọ + cặp sừng trâu, cặp giáp vai gai xương-thép, bộ giáp xương sườn ngực, khóa thắt lưng đầu lâu lục giác và chiếc rìu chiến Faceted Slate-Steel Battle Axe.
- **Kỷ luật màu 60–30–10:** ~60% mảng nghỉ thép xám tối + da nâu cháy + sắt than (rest/metal), ~30% xương ngà sáng & thép xám trung bình (`#64748B` / `#E8DFC8`), ~10% điểm nhấn nóng vải cam cháy (`#C86420`) và mép vát trắng thép (`#F8FAFC`); không dùng màu đen thuần `#000000`.

---

## 2. Quy ước Trái / Phải & Bất đối xứng (Left / Right Convention)

- **Bên PHẢI nhân vật (`Character's RIGHT` — nằm bên TRÁI người xem trong ảnh `FRONT (Z+)`, bên PHẢI người xem trong ảnh `BACK (Z-)`):**
  - Tay phải đeo găng sắt gai nắm chắc **Faceted Slate-Steel Battle Axe** chếch xuống dưới ra ngoài ~35° trong tư thế A-pose, lưỡi rìu quay ra phía ngoài để **tuyệt đối không che khuất thân hay chân**.
  - Đầu dưới dây đai da chéo lưng móc vào vòng thắt lưng hông phải; vạt dưới khố vải cam cháy rách ngắn hơn ở mép phải.
- **Bên TRÁI nhân vật (`Character's LEFT` — nằm bên PHẢI người xem trong ảnh `FRONT (Z+)`, bên TRÁI người xem trong ảnh `BACK (Z-)`):**
  - Dây đai da chéo lưng (`#5C3C2A`) vắt từ sau vai trái chạy chéo xuống hông phải.
  - Dải khố chiến màu cam cháy (`#C86420`) có dải vải rách thả dài hơn bất đối xứng về phía bên trái.
  - Tay trái nắm chặt thành nắm đấm găng da tối bọc giáp gai thả tự nhiên theo A-pose.

---

## 3. Phân rã 6 Góc Chiếu Trực Giao (6-View Orthographic Breakdown)

- **FRONT (Z+) — Mặt trước (Neutral A-Pose):** Đứng trực diện uy nghi trong A-pose trung tính; mũ đầu lâu đa giác màu xương ngà (`#E8DFC8`, đỉnh vát sáng `#F8FAFC`) với hốc mắt và hốc mũi lõm sâu màu than (`#1E252D`), hai bên gắn cặp sừng trâu sắt đậm (`#3A4652`) uốn cong ngang rồi vểnh nhọn lên trên. Cặp cầu vai giáp xương-thép khổng lồ (`#D8CFB8` viền thép `#64748B`) gắn 3 gai chóp lớn chĩa ra ngoài-lên trên cùng đinh tán nhỏ. Giáp lồng ngực tạo hình bộ xương sườn ngà nối trục xương ức áp trên nền thân da cháy tối (`#3B2D26`). Thắt lưng da nâu có mặt khóa thép lục giác (`#475569`) gắn đầu lâu ngà nổi khối, hai bên là vạt giáp hông xương-thép xếp lớp, chính giữa thả dải khố vải cam cháy rách (`#C86420`) đính 2 hạt xương tròn ở đầu dải và xẻ tà rách dài hơn về bên TRÁI nhân vật (bên PHẢI ảnh). Hai cẳng tay bọc găng thép có 3 gai vát nhô ra ngoài, đầu gối & ống chân bọc giáp thép góc cạnh, giày sắt đen than bản rộng (`#262F3A`). Tay PHẢI nhân vật (bên TRÁI ảnh) cầm cây rìu chiến chếch xuống ngoài hoàn toàn thoáng sạch; tay TRÁI nhân vật (bên PHẢI ảnh) nắm chặt tự nhiên.
- **BACK (Z-) — Mặt sau:** Chỏm sau mũ đầu lâu ngà và cặp sừng trâu cong, mặt sau cặp cầu vai xương-thép đầy gai, lưng trên bọc da cháy tối (`#3B2D26`) có **dây đai da nâu chéo lưng (`#5C3C2A`)** chạy từ vai trái nhân vật (bên TRÁI ảnh) xuống hông phải nhân vật (bên PHẢI ảnh) với khóa thép giữa lưng, biểu tượng đầu lâu ngà thứ hai gắn giữa thắt lưng sau phía trên vạt giáp hông và vạt sau khố vải cam cháy rách (dải dài hơn ở bên trái nhân vật), giáp tay gai, bắp chân tối và gót giày sắt. Tay PHẢI nhân vật (bên PHẢI ảnh) cầm rìu chiến chếch xuống ngoài rõ nét.
- **LEFT (X-) — Mặt bên TRÁI nhân vật (hướng mặt sang trái):** Sừng trâu sắt trái uốn cong lên trước từ mũ sọ ngà, toàn cảnh cầu vai trái xương-thép tua tủa gai vát góc cạnh, dây đai lưng neo gọn phía sau vai trái, cánh tay trái bọc găng thép 3 gai và nắm đấm da tối để trống, giáp hông chồng lớp cùng mép trái thả dài của khố cam cháy, giáp gối nhọn góc cạnh, giáp ống chân thép xám và chiếc giày sắt trái đế phẳng vững chãi.
- **RIGHT (X+) — Mặt bên PHẢI nhân vật (hướng mặt sang phải):** Sừng trâu sắt phải và mặt nghiêng mũ sọ ngà, cầu vai phải xương-thép gai nhọn, cánh tay phải đeo găng thép 3 gai nắm trọn **Faceted Slate-Steel Battle Axe** chếch xuống ngoài phô diễn rõ toàn bộ mặt phẳng lưỡi rìu lưỡi liềm sắc bén tách rời khỏi chân, chốt dây đeo chéo móc vào vòng hông phải, giáp hông phải cùng mép phải ngắn hơn của khố cam cháy, giáp gối, giáp ống chân và giày sắt phải.
- **TOP (Y+) — Mặt trên nhìn thẳng xuống:** Hình bóng "pháo đài di động" cực kỳ dễ đọc cho quái Giáp Nặng: đỉnh sọ ngà trắng sáng (`#F8FAFC` / `#E8DFC8`) ở tâm kẹp giữa cặp sừng trâu sắt vươn ngang rộng, **hai khối cầu vai giáp xương-thép gai nhọn khổng lồ** chiếm tỷ trọng lớn nhất khung hình, lộ nhẹ đoạn dây da chéo ở vai trái sau, hai găng tay giáp gai dang nhẹ theo A-pose, lưỡi rìu chiến thép sáng mở rộng hẳn ra bên tay phải nhân vật, mũi giày sắt nhô nhẹ phía trước.
- **BOTTOM (Y-) — Mặt dưới nhìn thẳng lên:** Hai đế giày sắt đen than (`#262F3A`) phẳng rộng đứng cách đều vững chắc, mặt gầm đa giác của giáp ống chân thép và các vạt giáp hông xương-thép, mép dưới rách bất đối xứng của hai vạt khố cam cháy (dài hơn bên trái nhân vật), mặt dưới cằm sọ và vành dưới giáp xương sườn, mặt dưới cặp găng sắt gai và mặt đáy cán cùng lưỡi rìu ở tay phải nhân vật.

---

## 4. Vũ khí cầm tay — Standalone 3-View Sheet (Tạo TRƯỚC khi tạo nhân vật)

- **Tên vũ khí:** `Faceted Slate-Steel Battle Axe` (Rìu Chiến Thép Đá Đa Giác)
- **Tay cầm:** `right` (tay phải nhân vật — bên trái ảnh `FRONT`)
- **Phân rã 3 góc trực giao (`3_view_orthographic`):**
  - **Front (Elevation):** Nhìn thẳng trực diện vào sống lưỡi rìu (dựng thẳng đứng, đầu rìu ở trên): mép lưỡi mài trắng sáng sắc mảnh (`#F8FAFC`) mở rộng thành hai má lưỡi vát đa giác thép xám (`#64748B` / `#475569`) nối vào cổ ốp thép khối hộp, gắn trên cán gỗ nâu đậm thẳng đứng (`#5C3C2A`) quấn băng da và chụp chuôi thép có mấu gai nhỏ ở đáy.
  - **Top (Plan):** Nhìn thẳng từ đỉnh mũi rìu xuống: hình thoi đa giác sắc gọn của chóp gai đỉnh và cổ ốp thép khối (`#475569`), thuôn nhọn về phía trước thành sống lưỡi thép sáng (`#F8FAFC` / `#64748B`) và khối búa đối trọng phía sau.
  - **Side / End (Profile):** Mặt nghiêng 90° phô trọn diện tích lưỡi rìu (cùng chiều cao Front): lưỡi rìu đơn bản lớn hình bán nguyệt đa giác sắc cạnh (`#64748B` thân lưỡi, `#F8FAFC` bản vát lưỡi sắc rộng, 2 mấu gai nhỏ ở mép trên), cổ ốp thép xám đậm tán đinh (`#475569`) có chóp gai vuông trên đỉnh, cán gỗ dài nâu đậm (`#5C3C2A`) quấn dải da chéo ở 1/3 dưới và chụp chuôi thép loe có 1 gai phụ nhỏ bên hông.

---

## 5. Companion Assets & Variants

- **Projectile:** Không có (`included: false` — quái giáp nặng cận chiến).
- **Effect:** Không có (`included: false`).
- **Variants:** Không có (`[]` — 1 hình thái chuẩn cho archetype Giáp Nặng).

---

## 6. Bảng màu chuẩn (Color Palette — HEX & Surface)

| Role | Name | HEX | Surface | Tỷ lệ | Ứng dụng chi tiết |
| :--- | :--- | :---: | :--- | :---: | :--- |
| `rest_base` | Charcoal Forged Iron | `#262F3A` | `metal` | ~12% | Giày sắt đế rộng, rãnh khớp giáp tối, tấm lót kim loại dưới |
| `rest_shadow` | Hollow Socket Charcoal | `#1E252D` | `matte` | ~4% | Hốc mắt sâu, hốc mũi sọ, bóng rãnh tối sâu (không dùng `#000000`) |
| `rest_mid` | Charred War Leather | `#3B2D26` | `matte` | ~14% | Thân trong sau xương sườn, gốc sừng, bàn tay găng da, bó đùi |
| `rest_leather` | Saddle Harness Brown | `#5C3C2A` | `matte` | ~8% | Thắt lưng, dây đai chéo lưng, cán gỗ & dây quấn rìu chiến |
| `primary` | Synergy Slate Steel | `#64748B` | `metal` | ~16% | Viền giáp cầu vai, thân lưỡi rìu chiến, diện sáng giáp thép |
| `metal_dark` | Tempered Gunmetal Plate | `#475569` | `metal` | ~16% | Găng tay 3 gai, giáp gối, giáp ống chân, đế khóa lục giác, cổ ốp rìu |
| `horn_iron` | Dark Bull-Horn Iron | `#3A4652` | `matte` | ~6% | Cặp sừng trâu sắt cong hai bên mũ sọ và chân các gai nhọn |
| `bone_focal` | Weathered Ivory Bone | `#E8DFC8` | `matte` | ~14% | Mũ đầu lâu, giáp xương sườn ngực, khóa sọ trước/sau, tấm xương cầu vai (`#D8CFB8`) |
| `highlight_accent` | Chalk Bone & Steel Edge | `#F8FAFC` | `metal` | ~4% | Đỉnh vát sáng mũ sọ, mũi gai cầu vai, mép vát sắc lưỡi rìu |
| `accent_cloth` | Tattered Burnt Orange | `#C86420` | `matte` | ~6% | Dải khố chiến rách mặt trước & sau tạo tương phản ấm nổi bật |

---

## 7. Kế hoạch xuất Turnaround Sheet (Stage 2)

1. **`enemy_armored_weapon_3view.jpg`** — Sheet 3 góc (`Front / Top / Side`) riêng cây **Faceted Slate-Steel Battle Axe** trên nền trắng `#FFFFFF` (**Tạo TRƯỚC**).
2. **`enemy_armored_6view.jpg`** — Sheet 6 góc (`Front / Back / Left / Right / Top / Bottom`) chiến binh **Faceted Bone-Steel Juggernaut** trong A-pose trung tính, tay phải cầm đúng cây rìu từ Sheet 1 trên nền trắng `#FFFFFF`.
