# Object Visual Spec — Bộ Binh (`enemy_grunt` — Voxel Cyclops Grunt)

> **Category:** `creature` · **View Tier:** `6_view_orthographic` · **Symmetry:** `asymmetric` · **Rotation:** `full_360`  
> **Gameplay Context (`enemies.data.ts`):** HP `75` · Speed `62` · Armor `0` · Radius `12` · Synergy TD Accent `#94A3B8` / `#E2E8F0`  
> **Handheld Weapon:** `Iron-Bound Voxel War Club` (Held in character's `right` hand — **Standalone 3-View Weapon Sheet REQUIRED FIRST**)

---

## 1. Định hướng Nghệ thuật (Art Direction — Dota 2 Character Art Guide)

- **Art Style:** Quái vật 3D voxel khối vuông chắc nịch (*chunky flat-faceted cubic voxels*), kế thừa trực tiếp tinh thần Cyclops-Orc một mắt tạo khối lập phương rõ cạnh, ánh sáng phẳng sắc nét, viền bóng đậm sắc sảo, tối ưu để dựng mô hình voxel 3D không mất chi tiết ở góc nhìn top-down/isometric.
- **Silhouette Top-Down & Isometric:** Thân hình vai rộng ngực nở dạng hình thang ngược vững chãi, đầu vuông gài sâu vào cầu vai, chỏm tóc mohawk nâu nhọn nổi rõ ở chính giữa đỉnh đầu, mắt đơn lớn chính diện và cây chùy chiến bịt sắt (`Iron-Bound Voxel War Club`) đưa lệch ra ngoài ở tay phải tạo hình bóng bất đối xứng cực dễ nhận diện trên đường đi.
- **Value Gradient (Tối dưới → Sáng trên):**
  - **Lower Base (Đáy/Chân — Tối):** Còng da cổ chân nâu sẫm (`#6B442A`), ống chân xanh rêu tối (`#6F874F`) và vạt khố da nâu đậm giúp bám chặt mặt đường TD.
  - **Mid Body (Thân giữa — Trung bình):** Thân trên xanh ô-liu (`#8FA86C` / `#6F874F`), dây nịt da nâu đen (`#4A2E1B`), dây đeo chéo ngực, còng cổ tay da nâu và khóa thắt lưng thép xám (`#94A3B8`).
  - **Upper Focal (Đỉnh/Đầu/Vũ khí — Sáng & Tương phản cao nhất):** Trán và cầu vai xanh ô-liu sáng (`#8FA86C`), lòng trắng mắt đơn (`#F2F4F0`) tương phản gắt với đồng tử than chì (`#1F272E`), cặp nanh ngà (`#EDE7D5`), chỏm mohawk nâu (`#5A3A28`) và đầu chùy bọc thép ánh bạc (`#94A3B8` / `#E2E8F0`).
- **Areas of Rest vs Detail Density:**
  - *Areas of Rest:* Hai mảng ngực phẳng, mặt lưng rộng, bắp tay/đùi khối vuông trơn và các phiến khố da chia múi đơn giản.
  - *Detail Density:* Cụm mắt Cyclops + hàm dưới có 2 nanh, khóa thắt lưng thép vuông, và phần đầu chùy đóng đai sắt đinh tán.
- **Kỷ luật màu 60–30–10:** ~60% mảng da xanh ô-liu + da thuộc trầm (matte), ~30% xanh rêu bóng & gỗ nâu đậm, ~10% điểm nhấn kim loại thép sáng (`#94A3B8` / `#E2E8F0`) cùng lòng trắng mắt và nanh ngà; tuyệt đối không dùng đen thuần `#000000`.

---

## 2. Quy ước Trái / Phải & Bất đối xứng (Left / Right Convention)

- **Bên PHẢI nhân vật (`Character's RIGHT` — nằm bên TRÁI người xem trong ảnh `FRONT (Z+)`, bên PHẢI người xem trong ảnh `BACK (Z-)`):**
  - Tay phải cầm **Iron-Bound Voxel War Club** chếch xuống dưới ra ngoài ~35° trong tư thế A-pose chuẩn để **tuyệt đối không che khuất thân hay chân**.
  - Đầu dưới của dây đeo da chéo ngực neo vào hông phải; vai phải da trơn đồng màu xanh ô-liu.
- **Bên TRÁI nhân vật (`Character's LEFT` — nằm bên PHẢI người xem trong ảnh `FRONT (Z+)`, bên TRÁI người xem trong ảnh `BACK (Z-)`):**
  - Dây đeo da chéo (`#4A2E1B`) vắt từ vai trái chạy chéo xuống hông phải.
  - Cụm ô voxel da lốm đốm sáng hơn nhẹ trên bắp vai trái.
  - Tay trái để trống, nắm hờ thành khối nắm đấm vuông thả tự nhiên theo A-pose.

---

## 3. Phân rã 6 Góc Chiếu Trực Giao (6-View Orthographic Breakdown)

- **FRONT (Z+) — Mặt trước (Neutral A-Pose):** Đối diện trực diện người xem; đầu vuông gài sát vai, chỏm mohawk gai nâu (`#5A3A28`) giữa đỉnh đầu, tai vuông nhỏ hai bên, lông mày khối dày che nhẹ phía trên **1 mắt Cyclops duy nhất** chính giữa (lòng trắng `#F2F4F0`, con ngươi vuông tối `#1F272E`), hàm dưới nhô vuông có 2 răng nanh ngà nhỏ (`#EDE7D5`). Ngực vuông vức có dây da chéo chạy từ vai trái nhân vật (bên phải ảnh) xuống hông phải nhân vật (bên trái ảnh). Thắt lưng da nâu đậm (`#4A2E1B`) có khóa vuông thép xám sáng (`#94A3B8` / `#E2E8F0`), khố da nâu chia 4–5 phiến chồng lớp (`#6B442A`), còng da cổ tay & cổ chân, chân trần vuông 3 ngón. Tay PHẢI nhân vật (bên TRÁI ảnh) cầm chùy chiến chếch xuống ngoài hoàn toàn tách rời thân; tay TRÁI nhân vật (bên PHẢI ảnh) thả nắm đấm vuông.
- **BACK (Z-) — Mặt sau:** Chỏm mohawk nâu chạy dọc gáy đầu vuông, mặt sau hai tai khối, lưng vai rộng cơ bắp khối lập phương với dây da chéo đi từ vai trái nhân vật (bên TRÁI ảnh) xuống hông phải nhân vật (bên PHẢI ảnh) kèm khóa móc thép nhỏ, đai thắt lưng chạy vòng sau eo, các phiến khố da sau hông, còng cổ tay & cổ chân, gót chân vuông. Tay PHẢI nhân vật (bên PHẢI ảnh) cầm chùy chiến đưa chếch xuống ngoài rõ nét.
- **LEFT (X-) — Mặt bên TRÁI nhân vật (hướng mặt sang trái):** Dáng đầu hộp với hàng gai mohawk nâu trên đỉnh, hốc mắt lõm dưới vòm mày nhô, hàm dưới trề có nanh trái lộ rõ, tai vuông trái, mảng voxel da lốm đốm sáng trên cầu vai trái, dây da vắt qua vai trái, cánh tay trái chắc nịch đeo còng cổ tay và nắm đấm vuông để trống, mép hông khố da nâu xếp lớp, còng cổ chân và bàn chân trái 3 ngón chỉ thẳng về phía trước.
- **RIGHT (X+) — Mặt bên PHẢI nhân vật (hướng mặt sang phải):** Dáng đầu hộp với gai mohawk nâu, mày nhô và hàm nanh phải, tai vuông phải, cầu vai phải trơn, cánh tay phải đeo còng da cầm trọn cây **Iron-Bound Voxel War Club** chếch xuống ngoài thể hiện rõ toàn bộ mặt bên của vũ khí, chốt dây đeo chéo gắn bên hông phải, vạt khố da hông phải, còng cổ chân và bàn chân phải 3 ngón.
- **TOP (Y+) — Mặt trên nhìn thẳng xuống:** Hình bóng chữ T / hình thang vai rộng cực rõ cho camera Tower Defense: chỏm tóc mohawk nâu gai chạy giữa đỉnh đầu vuông xanh ô-liu sáng, hai khối cầu vai sáng nổi bật (vai trái nhân vật có đốm voxel sáng + đoạn dây da chéo), hai tay mở nhẹ theo A-pose, tay phải nhân vật vươn khối đầu chùy bọc thép xám sáng (`#94A3B8`) lệch hẳn sang một bên tạo dấu hiệu nhận diện tức thì, mũi 3 ngón chân ló nhẹ phía trước.
- **BOTTOM (Y-) — Mặt dưới nhìn thẳng lên:** Hai lòng bàn chân phẳng khối vuông 3 ngón đứng tách đều vững chãi, mặt dưới còng cổ chân và ống chân, viền đáy rỗng của các phiến khố da nâu bao quanh hông, mặt dưới hai cẳng tay và nắm đấm trái, phần đáy vuông của hàm dưới trề, và mặt đáy thân chùy gỗ/sắt ở tay phải nhân vật.

---

## 4. Vũ khí cầm tay — Standalone 3-View Sheet (Tạo TRƯỚC khi tạo nhân vật)

- **Tên vũ khí:** `Iron-Bound Voxel War Club` (Chùy Chiến Voxel Bịt Sắt)
- **Tay cầm:** `right` (tay phải nhân vật — bên trái ảnh `FRONT`)
- **Phân rã 3 góc trực giao (`3_view_orthographic`):**
  - **Front (Elevation):** Dựng thẳng đứng (đầu chùy ở trên, chuôi ở dưới): cán gỗ nâu đậm (`#5A3A28`) khối vuông chắc chắn với chụp chuôi thép xám vuông (`#94A3B8`), phần trên phình bậc thang thành bầu chùy gỗ bát giác voxel dày dặn, ôm bởi 2 vòng đai thép xám tán đinh (`#94A3B8` viền sáng `#E2E8F0`) và các đinh gai khối chóp cụt thép nhô đều 4 phía.
  - **Top (Plan):** Nhìn thẳng từ đỉnh đầu chùy xuống: nắp chụp thép vuông bậc thang (`#94A3B8` / `#E2E8F0`) ở tâm, bao quanh bởi khối gỗ thân chùy (`#5A3A28`) và 4 mấu đinh thép vuông nhô đối xứng theo 4 trục 90°.
  - **Side / End (Profile):** Mặt nghiêng 90° cùng chiều cao với Front: thấy rõ thân cán gỗ thẳng có đoạn quấn dây da cầm tay nâu sẫm (`#4A2E1B`), nắp chuôi thép vuông đáy, cổ chuyển bậc lên bầu chùy gỗ nặng, hai đai thép xám song song và hàng đinh thép nhô sắc nét.

---

## 5. Companion Assets & Variants

- **Projectile:** Không có (`included: false` — quái đánh cận chiến).
- **Effect:** Không có (`included: false`).
- **Variants:** Không có (`[]` — 1 hình thái chuẩn cho archetype Bộ Binh).

---

## 6. Bảng màu chuẩn (Color Palette — HEX & Surface)

| Role | Name | HEX | Surface | Tỷ lệ | Ứng dụng chi tiết |
| :--- | :--- | :---: | :--- | :---: | :--- |
| `rest_base` | Dark Walnut Leather | `#4A2E1B` | `matte` | ~15% | Dây thắt lưng, dây đeo chéo ngực/lưng, dây quấn chuôi chùy, rãnh da tối |
| `rest_mid` | Tanned Brute Leather | `#6B442A` | `matte` | ~15% | Các phiến khố da, còng da cổ tay, còng da cổ chân |
| `rest_shadow` | Charcoal Slate Ink | `#1F272E` | `matte` | ~5% | Đồng tử mắt Cyclops, hốc miệng tối, bóng rãnh sâu (không dùng `#000000`) |
| `primary` | Olive Sage Voxel Hide | `#8FA86C` | `matte` | ~30% | Da xanh ô-liu sáng ở trán, cầu vai, ngực trên, cánh tay, mu bàn chân |
| `primary_shadow` | Moss Orc Shade | `#6F874F` | `matte` | ~15% | Bóng da thân dưới, gầm cánh tay, ống chân, ô voxel lốm đốm da |
| `accent_wood` | Mahogany Club Wood | `#5A3A28` | `matte` | ~10% | Chỏm mohawk gai nâu, thân gỗ và cán cây chùy chiến |
| `metal` | Synergy Slate Steel | `#94A3B8` | `metal` | ~7% | Khóa thắt lưng vuông, chốt dây đeo, đai thép & đinh đầu chùy, nắp chuôi |
| `highlight_accent` | Ivory Tusk & Steel Glint | `#E2E8F0` | `metal` | ~3% | Mép vát sáng kim loại thép; đi kèm răng nanh ngà (`#EDE7D5`) và lòng trắng mắt (`#F2F4F0`) |

---

## 7. Kế hoạch xuất Turnaround Sheet (Stage 2)

1. **`enemy_grunt_weapon_3view.jpg`** — Sheet 3 góc (`Front / Top / Side`) riêng cây **Iron-Bound Voxel War Club** trên nền trắng `#FFFFFF` (**Tạo TRƯỚC**).
2. **`enemy_grunt_6view.jpg`** — Sheet 6 góc (`Front / Back / Left / Right / Top / Bottom`) nhân vật **Voxel Cyclops Grunt** trong A-pose trung tính, tay phải cầm đúng cây chùy từ Sheet 1 trên nền trắng `#FFFFFF`.
