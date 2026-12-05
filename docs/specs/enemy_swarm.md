# Object Visual Spec — Bầy Đàn (`enemy_swarm` — Voxel Thorn Crawler / Imp Runner)

> **Category:** `creature` · **View Tier:** `6_view_orthographic` · **Symmetry:** `symmetric` · **Rotation:** `full_360`  
> **Gameplay Context (`enemies.data.ts`):** HP `42` · Speed `102` (Rất nhanh!) · Armor `0` · Radius `9` (Nhỏ gọn) · Synergy TD Palette `#4ADE80` / `#BBF7D0`  
> **Handheld Weapon:** Không cầm vũ khí (`hasHandheldWeapon: false` — tấn công bằng móng vuốt và răng nanh)

---

## 1. Định hướng Nghệ thuật (Art Direction — Dota 2 Character Art Guide)

- **Art Style:** Quái thú chạy bầy 3D voxel khối sắc cạnh (*chunky cubic voxel beast*) kết hợp đường nét gai góc góc cạnh của phong cách *faceted dark-fantasy*, giữ số lượng chi tiết gọn gàng để vẫn cực kỳ sắc nét dù kích thước trên màn hình nhỏ (`radius: 9`).
- **Silhouette Top-Down & Isometric:** Thiết kế dáng thân cúi thấp, đầu nhọn về trước, hai tai sừng vát ngược ra sau như cánh tên lửa cùng sống lưng gai băng-xương màu bạc hà nhạt (`#BBF7D0`), tạo thành **hình mũi tên tam giác tốc độ không thể nhầm lẫn** khi nhìn từ góc `TOP (Y+)` lúc cả đàn chạy nước rút.
- **Value Gradient (Tối dưới → Sáng trên):**
  - **Lower Base (Đáy/Bụng/Chân — Tối):** Bụng, gầm hàm, cẳng chân dưới và bàn chân đệm màu xanh rừng thẫm (`#1F3B2C` / `#2E523F`) giúp quái tách biệt rõ khỏi mặt đất.
  - **Mid Body (Thân giữa — Trung bình):** Lớp da voxel màu xanh lục ngọc axit sống động (`#4ADE80`) và mặt bóng rêu (`#229A52`) trên vai, hông và đùi.
  - **Upper Focal (Đỉnh lưng/Mắt — Sáng & Nổi bật nhất):** Hàng 5 gai sống lưng nhọn màu xanh bạc hà sáng (`#BBF7D0`), chóp tai sừng, đầu móng vuốt và cặp mắt xếch phát sáng vàng-bạc hà (`#D9F99D`).
- **Areas of Rest vs Detail Density:**
  - *Areas of Rest:* Hai mảng sườn phẳng màu xanh ngọc, khối vai gù đơn giản và phần bụng tối gọn gàng.
  - *Detail Density:* Khuôn mặt hung hãn (mắt phát sáng lớn, tai sừng vát ngược, nanh nhỏ), hàng 5 gai sống lưng răng cưa và 4 bàn chân 3 móng xòe rộng.
- **Kỷ luật màu 60–30–10:** ~55% xanh lục ngọc & rêu bóng (matte), ~35% xanh rừng thẫm phần đáy + bạc hà nhạt gai sống lưng (matte), ~10% mắt phát sáng `emissive` (`#D9F99D`); tuyệt đối không dùng đen thuần `#000000`.

---

## 2. Quy ước Đối xứng (Symmetry Convention)

- **Đối xứng hai bên hoàn toàn (`symmetric`):** Nửa **TRÁI nhân vật** (bên PHẢI người xem ở ảnh `FRONT`) và nửa **PHẢI nhân vật** (bên TRÁI người xem ở ảnh `FRONT`) là bản phản chiếu đối xứng chính xác qua trục sống lưng gai giữa thân.
- Tư thế đứng 4 chân cúi thấp cân bằng, hai chân trước xòe rộng bằng nhau, hai chân sau gập lò xo cân đối sẵn sàng lao tới.

---

## 3. Phân rã 6 Góc Chiếu Trực Giao (6-View Orthographic Breakdown)

- **FRONT (Z+) — Mặt trước (Crouched Symmetric Pose):** Đối diện trực diện người xem; dáng thú lùn bè vững chắc: đầu voxel hình nêm màu xanh lục ngọc (`#4ADE80`) cúi thấp giữa hai vai gù, hai tai sừng ngắn vát chéo lên-ra sau có chóp màu bạc hà sáng (`#BBF7D0`), **cặp mắt xếch lớn phát sáng màu vàng-bạc hà (`#D9F99D`)** nằm sâu dưới vòm mày xanh thẫm (`#1F3B2C`), miệng nhe rộng để lộ 4 chiếc nanh nhỏ sắc gọn. Ức và bụng xanh rừng thẫm nằm dưới vai xanh ngọc, hai mũi gai sống lưng đầu tiên nhô cao sắc nét phía sau đỉnh đầu. Hai chân trước to khỏe chống xòe ra ngoài với 3 móng màu bạc hà sáng, hai chân sau gập gọn phía sau không bị rối hình.
- **BACK (Z-) — Mặt sau:** Toàn bộ tấm lưng gù màu xanh lục ngọc chia đôi đối xứng bởi hàng 5 gai sống lưng bậc thang màu bạc hà sáng (`#BBF7D0`) chạy dọc xuống chiếc đuôi ngắn răng cưa hếch lên; mặt sau hai tai sừng vát ngược, cặp đùi sau săn chắc thuôn xuống cẳng chân xanh rừng thẫm kiểu chân thú (`digitigrade`), hai bàn chân trước lộ đối xứng hai bên sườn.
- **LEFT (X-) — Mặt bên TRÁI nhân vật (hướng mặt sang trái):** Phô diễn hoàn hảo dáng khí động học tốc độ cao: mõm thú vươn thấp về phía trước với mắt xếch sáng và tai sừng vát ngược lên sau, sống lưng cong hình vòm gắn **5 chiếc gai voxel màu bạc hà sáng nghiêng ngược về sau như lưỡi cưa** (lớn nhất sau gáy và nhỏ dần về đuôi), chiếc đuôi ngắn răng cưa vểnh 30° lên trên, chân trước trái vươn tới chống chặt mặt đất, chân sau trái gập hình chữ Z sẵn sàng bật nhảy.
- **RIGHT (X+) — Mặt bên PHẢI nhân vật (hướng mặt sang phải):** Đối xứng gương chính xác với mặt `LEFT (X-)` — mõm nhô về phải, mắt phát sáng, tai sừng vát ngược, sống lưng 5 gai nhọn nghiêng về sau, đuôi ngắn vểnh răng cưa, chân trước phải chống vững và chân sau phải gập lò xo.
- **TOP (Y+) — Mặt trên nhìn thẳng xuống:** Điểm nhận diện mạnh nhất trong game TD cho quái nhỏ chạy nhanh: hình bóng **mũi tên tam giác sắc lẹm** với mũi mõm xanh ngọc ở đỉnh trước, hai tai sừng vát ngược xòe ra như cánh delta, dải gai sống lưng màu bạc hà sáng (`#BBF7D0`) chạy thẳng tâm lưng từ gáy tới chóp đuôi tạo vệt sáng dẫn hướng cực rõ, và 4 bàn chân 3 móng xòe đối xứng 4 góc.
- **BOTTOM (Y-) — Mặt dưới nhìn thẳng lên:** 4 lòng bàn chân đệm xanh rừng thẫm (`#1F3B2C`) xòe 3 móng bạc hà sáng bố trí đối xứng 4 góc, mặt đáy hộp hàm dưới tối màu, mảng ngực-bụng có khía xương màu xanh rừng thẫm, mặt dưới đùi sau và mặt đáy đuôi răng cưa.

---

## 4. Vũ khí, Companion Assets & Variants

- **Handheld Weapon:** Không có (`hasHandheldWeapon: false`). Không cần tạo sheet vũ khí rời.
- **Projectile:** Không có (`included: false`).
- **Effect:** Không có (`included: false`).
- **Variants:** Không có (`[]` — 1 hình thái chuẩn cho archetype Bầy Đàn).

---

## 5. Bảng màu chuẩn (Color Palette — HEX & Surface)

| Role | Name | HEX | Surface | Tỷ lệ | Ứng dụng chi tiết |
| :--- | :--- | :---: | :--- | :---: | :--- |
| `rest_base` | Deep Forest Slate | `#1F3B2C` | `matte` | ~20% | Bụng, gầm hàm, hốc mắt tối, cẳng chân dưới, đệm lòng bàn chân |
| `rest_mid` | Pine Shadow Scale | `#2E523F` | `matte` | ~12% | Gốc tai sừng, vùng chuyển cẳng chân, mặt dưới đuôi, bóng mặt trong đùi |
| `primary` | Acid Emerald Hide | `#4ADE80` | `matte` | ~38% | Toàn bộ lớp da voxel chủ đạo ở đầu, vai gù, sườn, đùi và đuôi |
| `primary_shadow` | Verdant Moss Facet | `#229A52` | `matte` | ~12% | Mặt bóng bên má, sườn thân, cẳng tay và các khía đuôi |
| `rest_highlight` | Pale Mint Thorn | `#BBF7D0` | `matte` | ~12% | Hàng 5 gai sống lưng nhọn, chóp tai sừng, móng vuốt và nanh nhỏ |
| `emissive_accent` | Luminous Lime Eye | `#D9F99D` | `emissive` | ~6% | Cặp mắt xếch phát sáng lớn và ánh phản quang mảnh đỉnh gai sống lưng |

---

## 6. Kế hoạch xuất Turnaround Sheet (Stage 2)

1. **`enemy_swarm_6view.jpg`** — Sheet 6 góc (`Front / Back / Left / Right / Top / Bottom`) quái thú **Voxel Thorn Crawler / Imp Runner** trên nền trắng tinh `#FFFFFF`.
