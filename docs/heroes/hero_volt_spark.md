# Hero Visual Spec — Spark (`hero_volt_spark`)

> **Tộc (Origin):** Lôi (`volt`) · **Hệ (Class):** Pháp Sư (`mage`) · **Bậc giá:** `1g`  
> **Vai trò gameplay:** Tiểu pháp sư Lôi bắn tia chớp phép tốc độ cao (`range: 175`, `AS: 1.15`, sát thương phép bỏ qua giáp), trị quái Giáp Nặng ngay từ những wave đầu.

---

## 0. Định hướng Tạo hình (Theo Dota 2 Character Art Guide)

- **Silhouette (Bóng dáng nhận diện):** Nhỏ nhắn, lanh lợi, giàu năng lượng nhất dàn Pháp Sư (`1g`). Điểm nhận diện cực rõ từ góc nhìn Isometric/Top-Down (`TOP Y+`) là **chiếc mũ pháp sư chóp nhọn gấp khúc hình tia sét**, **áo choàng poncho ngắn viền răng cưa màu vàng hổ phách-kem** và **đũa phép chạc chữ Y phát hồ quang**.
- **Value Gradient (Chuyển sắc độ Dưới → Trên):**
  - *Vùng chân & quần (Tối nhất — Value 16–28%):* Giày bốt ngắn nâu đen, tất dài tối màu và quần đùi phồng tím đen đậm.
  - *Vùng thân giữa (Trung bình — Value 45–65%):* Áo sơ mi tay phồng tím than và áo choàng poncho ngắn vàng hổ phách.
  - *Vùng cổ, mũ & đầu đũa (Sáng & rực nhất — Value 80–98%):* Nơ bùa chú trắng sáng trước cổ, tóc vàng dựng tích điện, viền vàng trên mũ pháp sư gấp khúc và tia hồ quang trắng-vàng giữa hai chạc đũa phép.
- **Areas of Rest vs. Detail Density:**
  - *Vùng nghỉ mắt (Areas of Rest):* Mảng mặt trên áo choàng poncho vàng-kem sạch, phần chóp thân mũ tím than trơn và quần phồng tối màu.
  - *Vùng tập trung chi tiết:* Chóp mũ gấp khúc tia sét + dải băng vàng quanh vành mũ, tóc vàng xù hai bên tai, nơ bùa chú trước ngực và đầu chạc đồng chữ Y trên đũa phép.

---

## 1. Đầu tóc

- **Kiểu tóc:** Tóc ngắn màu **vàng rơm sáng pha chút tím nhạt ở chân tóc**, phần tóc hai bên thái dương dựng xù nhẹ như bị tích điện tạo hai chùm nhọn tinh nghịch ló ra dưới vành mũ.
- **Điểm nhấn Tộc & Hệ (Mũ Pháp Sư Tia Sét):** Đội **mũ pháp sư vành rộng vừa bằng vải tím đậm**, phần **chóp mũ gấp khúc 2 đoạn góc cạnh giống hình tia sét ziczac** (silhouette cực kỳ dễ thương và nhận ra tức thì ở góc `TOP Y+`), quanh chân mũ quấn dải băng vàng đồng gắn 1 bùa chú giấy trắng nhỏ.
- **Khuôn mặt & Biểu cảm:** Gương mặt nhỏ nhắn tinh nghịch, nụ cười hào hứng; đôi mắt to màu vàng chanh sáng lấp lánh năng lượng.
- **Phụ kiện đầu:** Không thêm phụ kiện nhỏ để tránh rối vùng mũ vốn đã rất đặc trưng.

---

## 2. Quần áo

- **Áo choàng ngắn (Zigzag Poncho):** Khoác ngoài là **áo choàng poncho ngắn ngang eo** cắt gấu hình **răng cưa tia sét lớn** màu vàng hổ phách trầm pha mảng sáng màu kem ở phần vai trên — giúp nhân vật nổi bật rõ trên nền map trầm.
- **Áo trong & Nơ cổ (Focal Accent):** Bên trong là áo sơ mi pháp sư tay phồng màu tím than đậm; trước cổ thắt **chiếc nơ lớn bằng vải bùa chú màu trắng ngà viền vàng** tạo điểm sáng ngay dưới cằm.
- **Cẳng tay:** Đeo găng tay hở ngón màu đen tím gọn nhẹ, cổ tay đeo **hai vòng đồng tích điện mỏng** có chấm phát sáng vàng nhỏ.
- **Quần, Tất & Giày (Grounded Base):** Quần đùi phồng kiểu học viện pháp sư màu **tím đen đậm**, mang **tất dài ngang gối màu tím than có 2 sọc vàng tối bất đối xứng** (bên trái cao hơn bên phải nhẹ) và đôi **bốt cổ ngắn màu nâu than khóa đồng**.

---

## 3. Vũ khí

- **Tên & Kiểu dáng:** **Đũa Phép Chạc Sét (Forked Spark Wand)** — gậy phép ngắn gọn dài khoảng nửa thân người, rất linh hoạt cho tốc độ phóng phép `1.15/s`.
- **Cấu trúc chi tiết:**
  - *Thân đũa:* Gỗ tối màu (`#221B33`) bọc xoắn một sợi dây đồng mảnh dẫn điện (`#C79A3B`), đuôi đũa đính hạt đồng tròn.
  - *Đỉnh đũa (Forked Head):* Chẻ đôi thành **hai nhánh đồng thau góc cạnh hình chữ Y (`#C79A3B`)**, giữa hai đầu nhánh luôn có một **tia hồ quang sét nhỏ màu trắng-vàng (`#FFFEE0` / `#FFE838`)** nhảy tanh tách làm điểm hội tụ phép.
- **Thiết kế 3 góc chiếu vũ khí (`weapon_3view.jpg` — Weapon-First trên nền `#FFFFFF`):**
  - **Front / Elevation:** Đũa phép dựng thẳng đứng chính diện — đầu đũa chẻ đối xứng thành chạc chữ Y góc cạnh bằng đồng thau bóng (`#C79A3B`) có tia hồ quang ziczac trắng-vàng (`#FFFEE0` / `#FFE838`) nối giữa hai đầu nhánh, thân gỗ tối màu (`#221B33`) quấn xoắn sợi đồng mảnh đều tay, đuôi đũa gắn hạt đồng tròn gọn gàng.
  - **Top / Plan:** Góc nhìn đỉnh chạc chữ Y từ trên xuống thể hiện rõ hai nhánh đồng thau mở rộng đều sang trái-phải, tia hồ quang trắng-vàng bắt ngang khoảng trống chính tâm và tiết diện tròn của cổ đồng + thân đũa nằm thẳng bên dưới.
  - **Side / Profile:** Mặt nghiêng vuông góc mặt chạc — nhìn thấy thân gỗ thuôn nhẹ quấn sợi đồng xoắn, hạt đồng tròn ở đuôi, và cạnh sắc góc của nhánh đồng chữ Y xếp chồng thẳng hàng kèm điểm sáng hồ quang trên đỉnh.
- **Armed Character Pose (`heldHand: "right"`):**
  - **Quy ước Trái/Phải & Tư thế A-Pose (`poseStyle`):** **Tay phải nhân vật (bên trái ảnh Front)** nắm gọn thân **Đũa Phép Chạc Sét** hướng hơi chéo ra ngoài-lên trên hoặc chúc chếch gọn bên hông phải, tách thoáng hoàn toàn khỏi áo choàng poncho răng cưa, nơ bùa cổ trắng ngà và đôi chân; **tay trái nhân vật (bên phải ảnh Front)** buông mở tự nhiên theo tư thế A-pose. Nhất quán ở cả 6 góc (`Front`, `Back`, `Left`, `Right`, `Top`, `Bottom`).
  - **Gắn kết & Tư thế chiến đấu:** Gắn cứng vào khớp `weapon` tay phải; khi đánh (`windup` → `strike`) Spark vẩy nhanh cổ tay phóng từng tia chớp gãy khúc dồn dập.

---

## 4. Projectile của vũ khí

- **Tên:** **Tia Chớp Gãy Khúc (`prop_spark_zip_bolt`)**
- **Thiết kế 3 góc chiếu (`Front / Top / Side`):**
  - **Mặt trước (`Front Elevation`):** Mũi tia sáng hình **thoi 4 cánh nhỏ** màu trắng chói lõi vàng, rìa ngoài có vầng sáng vàng chanh gọn.
  - **Mặt trên & Mặt bên (`Top Plan / Side Profile`):** Một **mũi tia sét 3 đoạn ziczac sắc cạnh** (tạo hình khối góc cạnh rất đẹp khi chuyển sang 3D Voxel!), kích thước nhỏ gọn, kèm **2 đốm tia lửa điện hình thoi li ti** tách rời hai bên thân tia sét.
- **Cảm giác chuyển động:** Bay rất lẹ (`500`), gọn và sắc, không gây rối mắt ngay cả khi Spark nhận buff tốc đánh của Lôi Tộc.

---

## 5. Effect của projectile

- **Tên:** **Té Sét Tĩnh Điện (`vfx_spark_static_pop`)**
- **Thiết kế 3 góc chiếu (`Front / Side / Top`):**
  - **Mặt trên (`Top Plan`):** Cụm **5–6 nhánh tia sét ziczac ngắn** bung tỏa tròn gọn quanh điểm trúng đích, tâm lóe trắng vàng sáng chói, đầu các nhánh sét pha nhẹ ánh tím điện.
  - **Mặt trước & Mặt bên (`Front / Side`):** Vụ nổ điện hình cầu sao gọn nhẹ (không có khói nặng), kèm 3–4 hạt tia lửa hình dấu chấm vuông bật ra rồi tắt nhanh.
- **Vai trò thị giác:** Nhẹ, trong, sắc cạnh — giữ màn hình sạch sẽ khi Spark bắn liên thanh vào quái Giáp Nặng.

---

## 6. Color Palette sử dụng

| Vai trò | Tên màu | Mã HEX | Tỷ lệ | Material & Ứng dụng |
| :--- | :--- | :---: | :---: | :--- |
| **Rest Base (Dark)** | Deep Storm Violet | `#221B33` | 32% | `matte` (rough `0.82`) — Quần đùi phồng, găng tay, tất dài, bốt, thân đũa |
| **Rest Mid-Dark** | Arcane Indigo | `#3E315C` | 18% | `matte` (rough `0.78`) — Mũ pháp sư tia sét, áo sơ mi tay phồng |
| **Rest Light (Highlight)** | Parchment Ivory | `#F5EFE0` | 10% | `matte` (rough `0.76`) — Nơ bùa chú cổ, bùa trên mũ, mảng vai poncho |
| **Origin Primary** | Amber Volt Yellow | `#E8B224` | 22% | `matte` (rough `0.75`) — Áo choàng poncho răng cưa, tóc vàng rơm |
| **Metal Accent** | Polished Brass | `#C79A3B` | 8% | `metal` (rough `0.32`, metal `0.80`) — Đầu chạc chữ Y, vòng cổ tay, dây đồng đũa |
| **Skin Tone** | Bright Warm Fair | `#F0CEB8` | — | `matte` (rough `0.74`) — Mặt, cổ, ngón tay |
| **Emissive Accent** | Electric Lemon | `#FFE838` | 7% | `emissive` (rough `0.28`) — Tia sét projectile, hồ quang chạc đũa, nhánh sét pop |
| **Emissive Core** | White-Gold Spark | `#FFFEE0` | 3% | `emissive` (rough `0.18`) — Lõi hồ quang đũa, lõi tia chớp, tâm nổ tĩnh điện |

---

## 7. Checklist Input Tạo hình (Turnaround Prompt Notes)

- **Weapon-First Rule (1★ / 2★ / 3★):** Luôn sinh sheet vũ khí 3 góc (`weapon_3view.jpg`, `weapon_2star_3view.jpg`, `weapon_3star_3view.jpg`) **TRƯỚC**, sau đó truyền làm tham chiếu bắt buộc để sinh sheet nhân vật 6 góc (`character_6view.jpg`, `character_2star_6view.jpg`, `character_3star_6view.jpg`) cầm chính xác cây đũa/trượng ở tay phải.
- **Character Sheets (`6-View Orthographic Turnaround`):** `FRONT (Z+)`, `LEFT (X-)`, `BACK (Z-)`, `RIGHT (X+)`, `TOP (Y+)`, `BOTTOM (Y-)`; dáng A-pose nhỏ nhắn năng động (~88% chiều cao Ignis), tay phải (bên trái ảnh Front) cầm gọn Đũa/Trượng tách thoáng bên hông phải không che thân, tay trái (bên phải ảnh Front) thả mở tự nhiên; làm nổi bật mũ chóp gấp khúc hình tia sét, poncho/áo choàng gấu răng cưa và sọc tất bất đối xứng ở cả 6 góc.
- **Weapon, Projectile & Impact Effect Sheets (`3-View Orthographic Sheet`):** Đủ 3 góc `Front / Elevation`, `Top / Plan`, `Side / Profile` trên nền trắng `#FFFFFF` cho vũ khí (`weapon_*_3view.jpg`), đạn (`projectile_*_3view.jpg`) và hiệu ứng (`effect_*_3view.jpg`).

---

## 8. Nâng cấp 2 Sao (2★ — Lôi Thuật Học Sĩ)

> **Định hướng Tạo hình 2★ (Dota 2 Character Art Guide — Tier 2 Escalation):**
> - **Silhouette (Bóng dáng nhận diện Top-Down `TOP Y+`):** Mở rộng dứt khoát và sắc nét hơn hẳn bản 1★ mà vẫn giữ nguyên cấu trúc nhận diện cốt lõi của Spark. Ở góc `TOP Y+`, vành mũ pháp sư tia sét rộng và góc cạnh hơn với **khóa cánh sét bằng đồng thau** và **hai dải bùa chú màu ngà tung bay phía sau**, kết hợp với **áo choàng hai tầng răng cưa vàng hổ phách – chàm đậm** trải rộng qua cầu vai có cấu trúc, tạo khối tam giác-tia sét mạnh mẽ và uy lực hơn.
> - **Value Gradient (Chuyển sắc độ Dưới → Trên):**
>   - *Vùng chân & bốt (Tối & vững — Value 16–30%):* Quần đùi xếp ly tím đen kèm tà áo đuôi tôm chàm đậm viền vàng mảnh, chuyển xuống **đôi bốt cao ngang gối bọc ốp đồng thau** tạo thế đứng chắc chắn hơn bản 1★.
>   - *Vùng thân giữa (Trung bình-Tương phản cao — Value 42–70%):* Áo choàng hai tầng (tầng trên vàng hổ phách, tầng lót dưới chàm đậm cắt răng cưa sâu) phối **kẹp vai tia sét bằng đồng thau** và găng tay hở ngón bọc giáp đồng có vòng sạc phát sáng.
>   - *Vùng cổ, mũ & đầu đũa (Sáng & sắc nhất — Value 82–98%):* Dải khăn bùa chú cổ trắng ngà viền vàng bản dày hơn, chỏm tóc vàng chanh sắc gọn, mũ tia sét cỡ lớn có khóa cánh sét đồng thau và lõi hồ quang chạc đũa sáng rực.
> - **Areas of Rest vs. Detail Density:**
>   - *Vùng nghỉ mắt (Areas of Rest):* Mảng thân mũ chàm đậm trơn sắc cạnh, mảng vai trên màu kem ngà sạch, bề mặt tầng áo choàng vàng hổ phách chính và phần thân quần xếp ly tối màu.
>   - *Vùng tập trung chi tiết:* Khóa cánh sét đồng thau + hai dải bùa giấy ở vành mũ, nút thắt khăn bùa cổ viền vàng, cặp kẹp vai tia sét đồng thau, vòng sạc phát sáng trên găng tay giáp đồng và đường cắt răng cưa hai tầng của áo choàng.

### 8.1. Đầu tóc
- **Kiểu tóc:** Vẫn giữ mái tóc vàng rơm sáng tích điện với chân tóc ánh tím nhạt, nhưng các chùm tóc nhọn hai bên thái dương và sau gáy được tạo khối **dài, sắc và bồng bềnh hơn** như mang dòng điện tĩnh mạnh hơn; ánh mắt vàng chanh tự tin, sắc sảo hơn nhưng vẫn giữ nét tinh nghịch lanh lợi.
- **Mũ Pháp Sư Tia Sét 2★ (Upgraded Zigzag Wizard Hat):** Vành mũ mở rộng hơn ~15% với đường viền góc cạnh dứt khoát và chỉ vàng mảnh chạy sát mép. Phần chóp mũ gập khúc 2 đoạn sắc nét hơn; quanh chân mũ là dải băng đồng thau bản rộng hơn gắn **khóa cài hình đôi cánh tia sét bằng đồng thau (`#D4A43C`)** ở mặt trước-lệch phải, từ đó rủ ra **hai dải bùa chú giấy màu trắng ngà (`#F5EFE0`) viền vàng** uốn nhẹ về phía sau.

### 8.2. Quần áo
- **Áo choàng hai tầng răng cưa (Double-Tier Jagged Mage Mantle):** Nâng cấp trực tiếp từ poncho 1★ thành **áo choàng học sĩ hai tầng** phủ qua cầu vai có đệm cấu trúc gọn gàng:
  - *Tầng vai trên (Yoke):* Mảng vai màu trắng ngà cắt viền chữ V góc cạnh, cố định bằng **cặp kẹp vai hình tia sét bằng đồng thau** ở hai bên đầu vai.
  - *Tầng choàng giữa & dưới:* Tầng ngoài cắt răng cưa tia sét sâu màu vàng hổ phách (`#E8B224`) viền kem-vàng sắc nét, xếp chồng lên **tầng lót dưới màu tím chàm đậm (`#3E315C`) viền chỉ vàng** thò ra các mũi nhọn xen kẽ, tạo chiều sâu rõ rệt ở cả 6 góc chiếu.
- **Khăn bùa chú cổ (Rich Talisman Neck Sash):** Nâng cấp từ nơ cổ 1★ thành **nơ kết hợp hai vạt khăn bùa chú dài hơn màu trắng ngà thêu viền vàng đồng** xếp lớp gọn trước ức, có ấn ký tia sét nhỏ màu đồng ở trung tâm nút thắt.
- **Cẳng tay & Găng tay (Brass-Armored Fingerless Gauntlets):** Áo trong tay phồng chàm đậm có bo cổ tay viền vàng; nâng cấp găng tay hở ngón thành **găng giáp nhẹ ốp bản đồng thau mu bàn tay và cổ tay**, tích hợp **vòng đồng sạc điện phát sáng vàng chanh (`#FFE838`)** ôm quanh cổ tay.
- **Quần, Tà áo & Giày bốt (Grounded 2★ Base):** Thay quần phồng cơ bản bằng **quần đùi xếp ly tím đen (`#221B33`) kết hợp vạt đuôi áo pháp sư xẻ chữ V viền chỉ vàng** phía sau và hai bên hông. Chuyển từ tất dài + bốt thấp sang **đôi bốt chiến pháp cao ngang gối màu nâu-tím than có ốp bảo vệ ống đồng và khóa cài bằng đồng thau**, giữ tổng thể sắc gọn và chững chạc hơn.

### 8.3. Vũ khí
- **Tên & Kiểu dáng:** **Trượng Ngắn Song Chạc Lôi (Twin-Forked Arc Wand — 2★)** — dài hơn bản 1★ khoảng 15%, cân đối và sắc bén hơn.
- **Cấu trúc chi tiết:**
  - *Thân đũa:* Gỗ mun tím đen (`#221B33`) bọc hai dải đồng thau rèn (`#D4A43C`) xoắn kép đan chéo có rãnh phát sáng vàng chanh mờ (`#FFE838`); chuôi đũa gắn mấu nhọn hình tia sét bằng đồng.
  - *Đỉnh đũa:* Mở rộng thành **chạc chữ Y đôi có cánh phụ góc cạnh bằng đồng thau (`#D4A43C`)**, ôm lấy **một vòng đồng hội tụ nhỏ** ở tâm nơi tia hồ quang trắng-vàng (`#FFFEE0` / `#FFE838`) nhảy liên tục kèm các tia tĩnh điện mảnh màu tím điện (`#8B5CF6`).
- **Thiết kế 3 góc chiếu vũ khí 2★ (`weapon_2star_3view.jpg` — Weapon-First):**
  - **Front / Elevation:** Trượng ngắn dựng thẳng đứng lộ rõ đỉnh song chạc chữ Y có hai cánh phụ góc cạnh đối xứng bằng đồng thau sáng ôm vòng hội tụ trung tâm rực tia sét trắng-vàng xen ánh tím điện, thân gỗ mun bọc dải đồng xoắn kép có rãnh sáng vàng và mấu chuôi hình tia sét sắc gọn.
  - **Top / Plan:** Góc nhìn đỉnh từ trên xuống thể hiện hai tầng cánh chạc chữ Y xòe đối xứng quanh vòng hội tụ trung tâm và tia hồ quang giao cắt qua lõi.
  - **Side / Profile:** Mặt nghiêng thẳng cho thấy độ dày bản chạc đồng góc cạnh, vòng hội tụ nhìn cạnh mảnh ở giữa, đường xoắn kép đồng thau bọc thân gỗ mun và mũi chuôi tia sét sắc cạnh.
- **Armed Character Pose 2★ (`heldHand: "right"`):** Tay phải đeo găng giáp đồng (bên trái ảnh Front) cầm gọn **Trượng Ngắn Song Chạc Lôi 2★** dựng chếch nhẹ bên ngoài hông phải trong tư thế A-pose, không che khuất áo choàng 2 tầng răng cưa, kẹp vai đồng thau hay khăn bùa cổ trắng ngà; tay trái thả mở tự nhiên.

### 8.4. Projectile 2★ (`prop_spark_twin_dart_2star`)
- **Tên:** **Phi Tiêu Sét Song Ngạnh (Twin-Pronged Jagged Lightning Dart)**
- **Thiết kế 3 góc chiếu (`Front / Top / Side`):**
  - **Mặt trước (`Front Elevation`):** Mũi sao 4 cánh vát cạnh lớn và sắc hơn bản 1★, lõi trắng-vàng (`#FFFEE0`) rực sáng, bao quanh bởi **vầng vòng tia lửa điện quay (`orbiting spark halo`)** gồm 4 mảnh tia lửa hình thoi sáng và viền hào quang vàng chanh – tím điện mỏng.
  - **Mặt trên & Mặt bên (`Top Plan / Side Profile`):** Thân mũi sét ziczac 3 đoạn cỡ lớn hơn bản 1★ ~30%, **đầu mũi chẻ đôi dạng song ngạnh sắc nhọn** như ngọn giáo sét, phần giữa thân có **vòng tia lửa quỹ đạo góc cạnh** xoay quanh trục bay cùng 4 đốm tia lửa hình thoi theo đuôi.
- **Cảm giác chuyển động:** Xé gió sắc lẹm, có cảm giác xuyên giáp phép mạnh mẽ hơn hẳn bản 1★ nhưng vẫn giữ biên dáng sạch để đọc rõ khi bắn tốc độ cao.

### 8.5. Effect 2★ (`vfx_spark_static_burst_2star`)
- **Tên:** **Bùng Nổ Sao Tĩnh Điện (8-Branch Crackling Static Star-Burst)**
- **Thiết kế 3 góc chiếu (`Front / Side / Top`):**
  - **Mặt trên (`Top Plan`):** Nâng từ 5–6 nhánh lên **8 nhánh tia sét ziczac gãy khúc sắc nét** bung tỏa đối xứng động quanh tâm lóe trắng-vàng rực rỡ, bên ngoài bao bởi **vòng sóng điện màu tím chớp (`#8B5CF6`) đứt khúc góc cạnh** và 6–8 hạt tia lửa vuông/thoi văng xa.
  - **Mặt trước & Mặt bên (`Front / Side`):** Cầu sao tĩnh điện sáng và rộng hơn bản 1★ ~30%, kết hợp mặt phẳng vòng tròn tím điện cắt ngang tạo độ khối 3D rõ ràng khi lên mô hình Voxel.

### 8.6. Color Palette bổ sung (2★)

| Vai trò | Tên màu | Mã HEX | Tỷ lệ | Material & Ứng dụng |
| :--- | :--- | :---: | :---: | :--- |
| **Metal Upgrade** | Gleaming Forge Brass | `#D4A43C` | +4% | `metal` (rough `0.28`, metal `0.85`) — Khóa cánh sét mũ, kẹp vai tia sét, ốp găng tay & ốp bốt cao cổ |
| **Trim Accent** | Warm Gold Thread | `#F2C94C` | +3% | `matte/metal` (rough `0.42`) — Viền chỉ vàng mép mũ, viền khăn bùa cổ, viền tà áo & tầng lót chàm |
| **Secondary Energy** | Electric Violet | `#8B5CF6` | +3% | `emissive` (rough `0.26`) — Vòng ngoài Effect 2★, đầu ngạnh phụ & ánh tia thứ cấp trên Projectile 2★ |

---

## 9. Nâng cấp 3 Sao (3★ — Tiểu Lôi Thánh)

> **Định hướng Tạo hình 3★ (Dota 2 Character Art Guide — Apex Tier 3 Luminous Evolution):**
> - **Silhouette (Bóng dáng nhận diện Top-Down `TOP Y+`):** Đạt đỉnh uy nghi nhưng vẫn giữ tỷ lệ tiểu pháp sư lanh lợi đặc trưng. Ở góc `TOP Y+`, nổi bật tức thì nhờ **vầng hào quang sao điện ba tia (`tri-spark electric star halo`) bay lơ lửng quanh chóp mũ tia sét**, cùng các **hoa văn cổ ngữ sét phát sáng trực tiếp trên vành mũ và rìa áo choàng hai tầng**, biến Spark thành một tiêu điểm phát quang rực rỡ trên bàn cờ mà không cần thêm giáp nặng rườm rà.
> - **Value Gradient (Chuyển sắc độ Dưới → Trên):**
>   - *Vùng chân & bốt (Tối đậm làm nền cho ánh sáng — Value 14–28%):* Bốt cao cổ tím đen chạm viền vàng kim rực (`#FFD54F`) và các rãnh sạc sét mảnh sáng nhẹ, giữ đế nhân vật bám mặt đất chắc chắn.
>   - *Vùng thân giữa (Tương phản cao giữa nền tối và chỉ sáng phát quang — Value 40–85%):* Áo choàng hai tầng giữ nền vàng hổ phách & chàm đậm nhưng nay được **chạm khắc đường chỉ hoa văn tia sét phát quang (`luminous lightning filigree`)** chạy dọc mép răng cưa, kẹp vai, nơ cổ và có **các cung hồ quang điện vàng chanh – tím ánh nhảy nhẹ quanh cổ tay và gấu áo choàng**.
>   - *Vùng đầu & đỉnh mũ (Đỉnh sáng cực đại — Value 90–100%):* Cổ ngữ sét phát sáng trắng-vàng cháy rực dọc thân & vành mũ, hào quang sao ba tia xoay lơ lửng quanh chóp mũ, đôi mắt sáng ánh năng lượng lôi thần và đầu trượng hội tụ lõi bão điện.
> - **Areas of Rest vs. Detail Density:**
>   - *Vùng nghỉ mắt (Areas of Rest):* Giữ sạch các mảng nền bên trong thân mũ tím chàm đậm, mặt phẳng lưng/ngực áo choàng vàng hổ phách và phần ống quần tối màu — để các **đường viền ánh sáng phát quang (emissive filigree)** và **tia hồ quang sống** thật sự tỏa sáng, không bị nhiễu thị giác.
>   - *Vùng tập trung chi tiết:* Hào quang sao 3 tia quanh chóp mũ, cổ ngữ sét phát sáng dọc vành mũ, nút nơ cổ phát quang + kẹp vai vàng kim sáng rực, vòng cổ tay giáp vàng phát hồ quang điện và viền răng cưa áo choàng rực sáng.

### 9.1. Đầu tóc
- **Kiểu tóc:** Mái tóc vàng rơm sáng bồng bềnh sắc nét hơn, phần chóp các lọn tóc nhọn sáng rực gần sang sắc vàng chanh (`#FFE838`) như đang bốc điện tích, chân tóc ánh tím điện (`#8B5CF6`) rõ hơn; đôi mắt vàng chanh rực sáng với con ngươi hình tia sao nhỏ sắc sảo, nụ cười đầy khí phách của bậc Tiểu Lôi Thánh.
- **Mũ Pháp Sư Lôi Thánh 3★ (Luminous Runic Lightning Hat):** Kế thừa phom mũ tia sét 2★ sắc góc hơn nữa với **viền vàng kim sáng (`#FFD54F`)**, khóa cánh sét đôi chạm trổ tinh xảo hơn và hai dải bùa chú trắng ngà có **ký tự cổ ngữ sét phát quang**.
  - **Hiệu ứng ánh sáng trực tiếp trên mũ:** Các **cổ ngữ tia sét phát sáng trắng-vàng (`#FFFEE0` / `#FFE838`)** rực sáng dọc theo sống gập khúc của chóp mũ và chạy viền quanh vành mũ; bao quanh đỉnh chóp mũ nhọn là **một vầng hào quang sao điện ba tia (`floating tri-spark electric star halo`)** lơ lửng không chạm vải, tỏa ánh sáng vàng chanh pha viền tím điện thanh thoát.

### 9.2. Quần áo (kèm Hiệu ứng ánh sáng)
- **Áo choàng hai tầng Lôi Thánh (Radiant Filigree Double-Tier Mantle):** Giữ phom áo choàng hai tầng răng cưa 2★ với cầu vai cứng cáp hơn, nạm **ốp vai cánh sét vàng kim sáng (`#FFD54F`)** và tầng lót chàm-tím đậm sâu sắc hơn để tôn ánh sáng.
  - **Hoa văn ánh sáng phát quang trên trang phục:** Các **đường chỉ hoa văn tia sét vàng sáng phát quang (`luminous golden-yellow lightning filigree`)** chạy trực tiếp dọc toàn bộ mép răng cưa của áo choàng, viền mảng vai trắng ngà, viền nơ khăn cổ bùa chú và rãnh khắc trên cặp kẹp vai.
- **Khăn bùa chú cổ & Áo trong:** Nơ khăn cổ trắng ngà bản lớn hơn với tâm gắn **viên lõi tinh thể sét hình thoi phát sáng trắng-vàng** nạm khung vàng kim; dọc hai vạt khăn có đường cổ ngữ ánh sáng vàng rực.
- **Cẳng tay, Găng giáp & Hồ quang điện sống:** Găng tay hở ngón bọc giáp vàng kim (`#FFD54F`) tinh xảo hơn với **vòng sạc kép phát sáng rực rỡ** ở cổ tay.
  - **Hồ quang ánh sáng nhảy quanh trang phục:** Các **tia hồ quang điện mảnh màu vàng chanh (`#FFE838`) và tím điện (`#9D6BFF`)** lách tách uốn lượn nhẹ nhàng ôm sát quanh cổ tay găng và men theo rìa gấu răng cưa của áo choàng, tạo cảm giác cả bộ lễ phục đang tràn đầy dòng điện sống (nhưng vẫn giữ bố cục gọn gàng, không che khuất dáng A-pose).
- **Quần, Tà áo & Giày bốt 3★:** Quần xếp ly tím đen kèm tà đuôi áo dài sắc nét hơn viền chỉ sáng vàng kim; **bốt cao ngang gối bọc giáp vàng kim góc cạnh** ở đầu gối và cổ chân, có khe rãnh năng lượng mảnh phát ánh vàng chanh nhẹ ở mặt ngoài bốt.

### 9.3. Vũ khí
- **Tên & Kiểu dáng:** **Lôi Thánh Chạc Trượng (Apex Tri-Spark Scepter — 3★)** — nâng cấp thành quyền trượng phép gọn sắc nét, cân đối với dáng người nhỏ nhắn nhưng mang tầm vóc bậc 3★.
- **Cấu trúc chi tiết:**
  - *Thân trượng:* Lõi gỗ mun tối màu (`#221B33`) ốp khung vàng kim sáng (`#FFD54F`) dọc thân, bọc xoắn dải năng lượng vàng-tím phát quang (`#FFF36B` / `#A855F7`); chuôi trượng gắn đầu giáo tia sét vàng kim nhỏ.
  - *Đỉnh trượng:* **Ba nhánh chạc sét vàng kim góc cạnh (`#FFD54F`)** ôm lấy **một vòng cổ ngữ ánh sáng xoay lơ lửng** chứa lõi cầu sao trắng-vàng rực sáng (`#FFFFFF` / `#FFF36B`), liên tục phóng tia hồ quang điện vàng chanh và tím điện (`#A855F7`) giữa ba đầu chạc.
- **Thiết kế 3 góc chiếu vũ khí 3★ (`weapon_3star_3view.jpg` — Weapon-First):**
  - **Front / Elevation:** Quyền trượng dựng thẳng đứng nổi bật đỉnh 3 nhánh chạc sét vàng kim vươn sắc bén ôm vòng cổ ngữ phát sáng lơ lửng và lõi cầu sao trắng-vàng chói lòa phát tia sét tím-vàng, thân gỗ mun nẹp sườn vàng kim quấn dải năng lượng xoắn vàng-tím xuống chuôi mũi giáo tia sét.
  - **Top / Plan:** Mặt bằng nhìn từ đỉnh xuống lộ bố cục đối xứng 3 cánh `120°` của ba nhánh chạc sét vàng kim bao quanh vòng cổ ngữ tròn sáng rực và hạt sao trắng-vàng chính tâm.
  - **Side / Profile:** Mặt nghiêng cho thấy chiều sâu 3D của 3 nhánh chạc (1 nhánh chính diện + 2 nhánh lùi sau), vòng cổ ngữ lơ lửng nghiêng góc nhẹ quanh lõi cầu sao, thân trượng nẹp vàng xoắn tia sáng và chuôi giáo tia sét cân đối.
- **Armed Character Pose 3★ (`heldHand: "right"`):** Tay phải bọc giáp vàng kim (bên trái ảnh Front) cầm gọn **Lôi Thánh Chạc Trượng 3★** dựng chếch thoáng bên hông phải trong dáng A-pose, không che phủ hoa văn chỉ sét phát quang trên áo choàng 2 tầng, viên lõi tinh thể nơ cổ hay hào quang sao ba tia quanh chóp mũ; tay trái buông mở tự nhiên ở đủ 6 góc.

### 9.4. Projectile 3★ (`prop_spark_tri_bolt_comet_3star`)
- **Tên:** **Sao Chổi Tam Lôi Cực Hạn (Apex Supercharged Tri-Bolt Comet)**
- **Thiết kế 3 góc chiếu (`Front / Top / Side`):**
  - **Mặt trước (`Front Elevation`):** Tiết diện **sao 8 cánh đa tầng sắc cạnh** với lõi giáo trắng-vàng chói lòa (`#FFFEE0`), bao bọc bởi **vòng lõi sao điện xoay góc cạnh (`rotating star-ring core`)** cùng hai dải cung sét vàng chanh (`#FFE838`) và tím điện (`#9D6BFF`) xoắn đối xứng tạo biên dáng sao chổi cực kỳ uy lực.
  - **Mặt trên & Mặt bên (`Top Plan / Side Profile`):** Một **mũi giáo sét trung tâm ziczac cỡ lớn màu trắng-vàng chói**, kẹp hai bên bởi **hai luồng tia sét phụ màu vàng chanh và tím phép thuật xoắn quấn theo hình xoắn ốc (`intertwined spiraling lightning arcs`)** dọc chiều dài thân mũi tên; phía sau mũi giáo có **vòng sao điện phát sáng cắt ngang thân** và chùm mảnh tia lửa hình thoi rực sáng kéo đuôi.
- **Cảm giác chuyển động:** Vượt trội hoàn toàn về độ đồ sộ và ánh sáng so với 1★/2★ — mỗi phát bắn trông như một mũi sao chổi sấm sét xuyên phá, nhận diện tức thì sức mạnh của tướng 3★ trên toàn bản đồ.

### 9.5. Effect 3★ (`vfx_spark_tempest_supernova_3star`)
- **Tên:** **Siêu Tân Tinh Bão Tĩnh Điện (Grand Tempest Static Supernova)**
- **Thiết kế 3 góc chiếu (`Front / Side / Top`):**
  - **Mặt trên (`Top Plan`):** Vụ nổ bão điện đa tầng cực kỳ mãn nhãn: trung tâm là **vòng tròn cổ ngữ ngôi sao phát sáng trắng-vàng (`glowing runic star-circle`)**, từ đó **10–12 nhánh tia sét phân nhánh chẻ đôi dữ dội (`violent forked lightning arcs`)** màu vàng chanh pha viền tím điện bung tỏa mạnh ra tứ phía, bao ngoài cùng là **vòng chấn động tĩnh điện đứt khúc rực sáng (`outer crackling ring`)** cùng hàng loạt hạt tia lửa hình thoi phát quang lơ lửng.
  - **Mặt trước & Mặt bên (`Front / Side`):** Khối cầu bão điện đa lớp trắng-vàng & tím điện có chiều sâu hình khối rõ rệt (tâm cầu sao rực sáng, mặt phẳng vòng cổ ngữ ngang, các nhánh sét phân nhánh vươn 3 chiều và vòng hào quang ngoài bao quanh), đảm bảo khi dựng thành Voxel/3D VFX vẫn sắc cạnh, không bết khói và bùng nổ cực đã mắt.

### 9.6. Color Palette bổ sung (3★)

| Vai trò | Tên màu | Mã HEX | Tỷ lệ | Material & Ứng dụng |
| :--- | :--- | :---: | :---: | :--- |
| **Gilded Metal** | Celestial Gilded Gold | `#FFD54F` | +5% | `metal` (rough `0.22`, metal `0.90`) — Viền mũ, ốp vai cánh sét, giáp găng tay, giáp gối bốt, đỉnh trượng |
| **Emissive Filigree** | Radiant Solar Bolt | `#FFF36B` | +6% | `emissive` (rough `0.18`) — Cổ ngữ sét trên mũ, chỉ hoa văn phát quang trên áo choàng, nơ cổ & vòng cổ tay |
| **Arcane Arcs** | Luminous Arcane Violet | `#A855F7` | +5% | `emissive` (rough `0.22`) — Hồ quang điện quanh găng & gấu áo, tia xoắn kép Projectile 3★, vòng bão Effect 3★ |
| **Apex Core** | Blinding Star White | `#FFFFFF` | +4% | `emissive` (rough `0.12`) — Tâm hào quang sao 3 tia trên mũ, lõi mũi sao chổi 3★, tâm vòng cổ ngữ Supernova 3★ |
