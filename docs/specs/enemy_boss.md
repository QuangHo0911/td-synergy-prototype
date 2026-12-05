# Object Visual Spec — Boss Khổng Lồ (`enemy_boss` — Crimson Dreadlord Titan)

> **Category:** `creature` · **View Tier:** `6_view_orthographic` · **Symmetry:** `asymmetric` · **Rotation:** `full_360`  
> **Gameplay Context (`enemies.data.ts`):** HP `780` · Speed `36` (Chậm, bất khả kháng) · Armor `30%` · `freezeImmune: true` · Radius `22` (Khổng lồ gấp đôi Bộ Binh) · Synergy TD Boss Palette `#DC2626` / `#FEF08A`  
> **Handheld Weapon:** `Crimson Dreadlord Greataxe` (Held in character's `right` hand — **Standalone 3-View Weapon Sheet REQUIRED FIRST**)

---

## 1. Định hướng Nghệ thuật (Art Direction — Dota 2 Character Art Guide)

- **Art Style:** Thủ lĩnh Boss khổng lồ quy mô **2x** hợp nhất thân hình khối vạm vỡ uy lực của phong cách *chunky voxel* với ngôn ngữ giáp xương-sắt đầy gai của chiến tướng *faceted warlord*, nâng tầm lên sắc đỏ núi lửa, sắt hắc diện thạch và vàng đế vương đặc trưng của **Boss Synergy TD** (`freezeImmune` — mang nội lực dung nham nóng chảy chống đóng băng).
- **Silhouette Top-Down & Isometric:** Hình bóng "Ác Chúa Núi Lửa" áp đảo mọi quái thường: **cặp sừng quỷ khổng lồ vươn cao bọc vòng vàng sáng (`#FEF08A`)**, cặp giáp vai xương-đỏ gai nhọn đồ sộ gắn **2 ống xả/gai chiến lợi phẩm cao vút sau lưng**, dây xích vàng rủ lệch vai trái và cây đại chiến phủ khía đôi (`Crimson Dreadlord Greataxe`) vươn rộng ở tay phải.
- **Value Gradient (Tối dưới → Sáng trên):**
  - **Lower Base (Đáy/Chân — Tối):** Giày sắt núi lửa hắc diện thạch gai nhọn (`#2B1C22`) và giáp ống chân sắt ám khói (`#472A32`) bám nền nặng như đá tảng.
  - **Mid Body (Thân giữa — Trung bình):** Giáp đỏ huyết chiến (`#8C1D24`), giáp ngực đầu lâu có sừng màu xương (`#E5D9C3`), găng tay giáp gai và đai lưng vàng đồng (`#D4AF37`) giữ vạt cờ chiến đỏ rách.
  - **Upper Focal (Đỉnh/Vai/Mắt/Lưỡi đại phủ — Sáng & Áp đảo nhất):** Vòng vàng đế vương rực sáng (`#FEF08A`) trên cặp sừng khổng lồ, đỉnh tấm xương cầu vai và gai lưng, đôi mắt & khe cổ ngữ dung nham phát sáng (`#DC2626` / `#F97316`), cùng mép lưỡi đại phủ khía đôi sáng rực.
- **Areas of Rest vs Detail Density:**
  - *Areas of Rest:* Các diện phẳng lớn màu sắt hắc diện thạch ở giày, ống chân và lưng dưới; các mảng giáp đỏ phẳng trên bắp tay, giáp đùi và nửa trên lá cờ chiến; thân sừng hắc diện thạch trơn giữa các vòng vàng.
  - *Detail Density:* Mũ đầu lâu quỷ + cặp sừng bọc vòng vàng (sừng trái sứt mẻ), giáp ngực đầu lâu rạn cổ ngữ dung nham, cặp cầu vai gai xương-đỏ + dây xích vàng vai trái + 2 gai xả sau lưng, và cây **Crimson Dreadlord Greataxe**.
- **Kỷ luật màu 60–30–10:** ~55% mảng nghỉ sắt hắc diện thạch & sắt ám khói (`#2B1C22` / `#472A32`), ~35% giáp đỏ huyết chiến (`#8C1D24`) + xương ngà (`#E5D9C3`) + vàng chiến (`#D4AF37` / `#FEF08A`), ~10% cổ ngữ & mắt dung nham phát sáng `emissive` (`#DC2626` / `#F97316`); tuyệt đối không dùng đen thuần `#000000`.

---

## 2. Quy ước Trái / Phải & Bất đối xứng (Left / Right Convention)

- **Bên PHẢI nhân vật (`Character's RIGHT` — nằm bên TRÁI người xem trong ảnh `FRONT (Z+)`, bên PHẢI người xem trong ảnh `BACK (Z-)`):**
  - Tay phải đeo găng sắt gai khổng lồ nắm chắc **Crimson Dreadlord Greataxe** chếch xuống dưới ra ngoài ~35° trong A-pose trung tính, **tuyệt đối không che khuất thân hay chân**.
  - Sừng quỷ bên phải nguyên vẹn uốn cong sắc nét; cầu vai phải không treo xích; mép phải của lá cờ chiến đỏ rách ngắn hơn.
- **Bên TRÁI nhân vật (`Character's LEFT` — nằm bên PHẢI người xem trong ảnh `FRONT (Z+)`, bên TRÁI người xem trong ảnh `BACK (Z-)`):**
  - **Sừng quỷ bên trái có vết sứt mẻ chiến trận** khuyết chéo rõ nét ở mép cong ngoài.
  - **Sợi xích chiến lợi phẩm bằng vàng rèn (`#D4AF37` / `#FEF08A`)** treo rủ bất đối xứng vòng từ cầu vai trái xuống ngang bắp tay trên.
  - Dải cờ chiến đỏ rách thả dải xé dài hơn ở phía bên trái; bàn tay trái nắm chặt thành nắm đấm găng giáp gai để trống.

---

## 3. Phân rã 6 Góc Chiếu Trực Giao (6-View Orthographic Breakdown)

- **FRONT (Z+) — Mặt trước (Neutral A-Pose, Tỷ lệ 2x Boss):** Tư thế A-pose uy quyền mặt đối diện người xem; mũ giáp đầu lâu hắc diện thạch đa giác (`#2B1C22`) với đôi mắt dung nham rực lửa (`#DC2626` / `#F97316`) và hàm nanh xương ngà (`#E5D9C3`), đỉnh đầu đội **cặp sừng quỷ khổng lồ màu hắc diện thạch vươn cong lên cao đeo vòng vàng rực (`#FEF08A` / `#D4AF37`)** — sừng TRÁI nhân vật (bên PHẢI ảnh) có vết sứt mẻ rõ rệt. Hai bên là cặp giáp cầu vai đồ sộ nhiều tầng ghép giữa giáp đỏ (`#8C1D24`) và sống xương gai nhọn (`#E5D9C3`), phía sau vai nhô cao **2 trụ gai xả chiến lợi phẩm**, cầu vai TRÁI nhân vật (bên PHẢI ảnh) treo sợi xích vàng rèn bất đối xứng. Trước ngực gắn **tấm giáp đầu lâu có sừng màu xương** với các đường rạn cổ ngữ dung nham phát sáng (`#DC2626` / `#F97316`) chạy dọc ức (biểu thị nội nhiệt `freezeImmune`). Thắt lưng vàng rực (`#D4AF37` / `#FEF08A`) có khóa sừng lớn kẹp trên vạt cờ chiến đỏ rách (`#8C1D24`, viền ấn ký vàng `#FEF08A`, vạt rách dài hơn về bên trái nhân vật). Cẳng tay bọc găng sắt-đỏ gai nhọn, chân bọc giáp gối gai lớn và giày sắt núi lửa gai đế rộng (`#2B1C22`). Tay PHẢI nhân vật (bên TRÁI ảnh) cầm cây đại chiến phủ khía đôi chếch xuống ngoài hoàn toàn tách biệt khỏi thân và chân; tay TRÁI nhân vật (bên PHẢI ảnh) nắm chặt tự nhiên.
- **BACK (Z-) — Mặt sau:** Chỏm sau mũ giáp hắc diện thạch và cặp sừng quỷ vòng vàng (vết sứt sừng trái lộ ở bên TRÁI ảnh), mặt sau cặp cầu vai xương-đỏ gai nhọn kèm sợi xích vàng quấn qua cầu vai trái nhân vật (bên TRÁI ảnh), **cụm lõi xả dung nham sau lưng trên** với 2 trụ gai xả hắc diện thạch vươn cao chéo lên-ra sau và các khe thoát nhiệt đỏ cam phát sáng (`#DC2626` / `#F97316`), thắt lưng vàng mặt sau, vạt cờ chiến đỏ rách sau lưng (dải xé dài hơn ở bên trái nhân vật), giáp tay gai, bắp chân bọc sắt và gót giày sắt gai. Tay PHẢI nhân vật (bên PHẢI ảnh) cầm đại phủ chếch xuống ngoài.
- **LEFT (X-) — Mặt bên TRÁI nhân vật (hướng mặt sang trái):** Mũ đầu lâu quỷ nhô góc cạnh với mắt dung nham cháy sáng, sừng trái khổng lồ vòng vàng lộ rõ vết sứt mẻ chiến trận ở sống ngoài, toàn cảnh cầu vai trái xương-đỏ gai nhọn mang sợi xích vàng rủ xuống bắp tay, trụ gai xả lưng trái nghiêng lên-về sau cùng khe sáng dung nham bên sườn lõi lưng, cánh tay trái găng giáp gai nắm chặt, cạnh thắt lưng vàng và mép trái thả dài của cờ chiến đỏ, giáp gối gai khổng lồ và giày sắt núi lửa trái.
- **RIGHT (X+) — Mặt bên PHẢI nhân vật (hướng mặt sang phải):** Sừng phải khổng lồ vòng vàng nguyên vẹn không sứt, cầu vai phải xương-đỏ gai nhọn trơn sạch (không xích), trụ gai xả lưng phải nghiêng chéo sau lưng, cánh tay phải đeo găng sắt gai nắm chắc **Crimson Dreadlord Greataxe** chếch xuống ngoài phô diễn trọn vẹn mặt phẳng lưỡi đại phủ khía đôi sắc rực hoàn toàn tách khỏi chân, thắt lưng vàng, mép phải ngắn hơn của lá cờ chiến đỏ, giáp gối gai và giày sắt núi lửa phải.
- **TOP (Y+) — Mặt trên nhìn thẳng xuống:** Dấu ấn Boss không thể nhầm lẫn trên bản đồ TD (`radius: 22`): cặp sừng quỷ vòng vàng rực (`#FEF08A`) mở rộng hai bên mũ giáp hắc diện thạch, thanh cầu vai xương-đỏ gai nhọn khổng lồ, 2 trụ gai xả dung nham nhô nổi bật phía sau vai kèm ánh đỏ lõi lưng, sợi xích vàng vắt bên cầu vai trái nhân vật, đỉnh giáp ngực rực ánh cổ ngữ phía trước, và **bản lưỡi đại phủ khía đôi viền vàng-đỏ khổng lồ** vươn mạnh ra bên tay phải nhân vật.
- **BOTTOM (Y-) — Mặt dưới nhìn thẳng lên:** Hai đế giày sắt núi lửa (`#2B1C22`) rộng khổng lồ gắn gai mũi chân đứng tách đều như hai cột trụ, gầm giáp ống chân và vạt giáp hông hắc diện thạch, đường viền rách bất đối xứng đáy vạt cờ chiến đỏ trước/sau (dài hơn bên trái nhân vật), mặt đáy cằm mũ giáp và mép dưới giáp ngực, mặt dưới hai găng giáp gai cùng vòng xích vàng rủ bên trái nhân vật, và mặt đáy cán cùng lưỡi đại chiến phủ ở tay phải nhân vật.

---

## 4. Vũ khí cầm tay — Standalone 3-View Sheet (Tạo TRƯỚC khi tạo nhân vật)

- **Tên vũ khí:** `Crimson Dreadlord Greataxe` (Đại Chiến Phủ Khía Đôi Ác Chúa Đỏ)
- **Tay cầm:** `right` (tay phải nhân vật — bên trái ảnh `FRONT`)
- **Phân rã 3 góc trực giao (`3_view_orthographic`):**
  - **Front (Elevation):** Nhìn trực diện sống lưỡi đại phủ dựng thẳng đứng: hai cạnh lưỡi mài vát phát sáng sắc rực vàng-đỏ (`#FEF08A` / `#DC2626`) kẹp lấy sống thép hắc diện thạch dày cộm (`#2B1C22`) ở tâm gắn phù điêu đầu lâu có sừng bằng xương-vàng, nối xuống cán chiến dài bằng sắt hắc diện thạch có gờ (`#472A32`) bọc vòng vàng tay cầm và chuôi đe có gai nhọn ở đáy.
  - **Top (Plan):** Nhìn thẳng từ đỉnh mũi đại phủ xuống: hình chữ thập đa giác uy lực với chóp gai đỉnh mạ vàng-hắc diện thạch ở tâm, hai cánh lưỡi khía đôi xòe rộng sang hai bên với sống vát lửa vàng-cam sắc lẹm và má thép đỏ tán đinh dày dặn.
  - **Side / End (Profile):** Mặt nghiêng 90° phô trọn diện tích đầu đại phủ (cùng chiều cao Front): lưỡi đại phủ khía đôi khổng lồ — bản lưỡi chém chính cong lớn màu đỏ-hắc diện thạch có **2 vết khía chiến trận sâu sắc cạnh**, rãnh cổ ngữ dung nham phát sáng (`#DC2626` / `#F97316`) chạy dọc tới mép vát vàng sáng rực (`#FEF08A`), lưỡi đối trọng khía đôi gọn hơn phía sau, trục tâm ốp đầu lâu có sừng mạ vàng-xương (`#D4AF37` + `#E5D9C3`), chóp gai đỉnh vươn cao, cán sắt gia cố quấn da đỏ và chuôi sắt mạ vàng có gai.

---

## 5. Companion Assets & Variants

- **Projectile:** Không có (`included: false` — Boss cận chiến nặng).
- **Effect:** Không có (`included: false`).
- **Variants:** Không có (`[]` — 1 hình thái Apex Boss duy nhất).

---

## 6. Bảng màu chuẩn (Color Palette — HEX & Surface)

| Role | Name | HEX | Surface | Tỷ lệ | Ứng dụng chi tiết |
| :--- | :--- | :---: | :--- | :---: | :--- |
| `rest_base` | Volcanic Obsidian Iron | `#2B1C22` | `metal` | ~32% | Mũ giáp sọ quỷ, giày sắt gai, giáp ống chân, thân sừng, cán và khung đại phủ |
| `rest_mid` | Smoldered Iron Plate | `#472A32` | `metal` | ~18% | Diện vát trung gian ở găng giáp, cụm lõi xả lưng, giáp đùi và vạt hông |
| `primary` | Dreadlord Crimson Plate | `#8C1D24` | `metal` | ~20% | Tấm giáp cầu vai đỏ, viền giáp ngực, lá cờ chiến rách, thân lưỡi đại phủ |
| `bone_focal` | Titan Trophy Bone | `#E5D9C3` | `matte` | ~10% | Giáp ngực đầu lâu có sừng, sống xương cầu vai, nanh hàm, đỉnh gai lưng, trục sọ đại phủ |
| `metal_gold` | Gilded War Gold | `#D4AF37` | `metal` | ~6% | Khung thắt lưng chiến, sợi xích vai trái bất đối xứng, vòng gốc sừng, viền đại phủ |
| `highlight_gold` | Sovereign Solar Gold | `#FEF08A` | `metal` | ~5% | Vòng vàng sáng trên cặp sừng, viền ấn ký cờ chiến, mép vát sáng lưỡi đại phủ |
| `emissive_accent` | Magma Scarlet Rune | `#DC2626` | `emissive` | ~6% | Khe cổ ngữ dung nham trên ngực, lõi khe xả lưng, rãnh cổ ngữ lưỡi phủ, viền mắt |
| `emissive_core` | Molten Ember Core | `#F97316` | `emissive` | ~3% | Tâm mắt dung nham nóng chảy, điểm sáng nhiệt cao trong rãnh ngực & khe xả lưng |

---

## 7. Kế hoạch xuất Turnaround Sheet (Stage 2)

1. **`enemy_boss_weapon_3view.jpg`** — Sheet 3 góc (`Front / Top / Side`) riêng cây **Crimson Dreadlord Greataxe** trên nền trắng `#FFFFFF` (**Tạo TRƯỚC**).
2. **`enemy_boss_6view.jpg`** — Sheet 6 góc (`Front / Back / Left / Right / Top / Bottom`) Boss **Crimson Dreadlord Titan** trong A-pose trung tính, tay phải cầm đúng cây đại phủ từ Sheet 1 trên nền trắng `#FFFFFF`.
