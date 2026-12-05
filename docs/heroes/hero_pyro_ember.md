# Hero Visual Spec — Ember (`hero_pyro_ember`)

> **Tộc (Origin):** Hỏa (`pyro`) · **Hệ (Class):** Hộ Vệ (`warden`) · **Bậc giá:** `1g`  
> **Vai trò gameplay:** Hộ vệ Hỏa tầm gần (`range: 125`, `AS: 1.0`, `splashRadius: 52`), đặt ở khúc cua quét AoE vòng tròn & kích hào quang phá giáp.

---

## 0. Định hướng Tạo hình (Theo Dota 2 Character Art Guide)

- **Silhouette (Bóng dáng nhận diện):** Gọn gàng, chắc nịch, trọng tâm thấp kiểu võ sĩ tiên phong (`1g`). Điểm nhận diện từ góc camera Isometric/Top-Down (`TOP Y+`) là **băng đô vải kem buộc trán đính huy hiệu ngọn lửa**, **tấm áo choàng ngắn chéo 1 vai đỏ cam**, và bộ đôi **Khiên Lửa tròn/lục giác dày + Đoản đao lưỡi rộng** tạo dáng Hộ Vệ rõ rệt.
- **Value Gradient (Chuyển sắc độ Dưới → Trên):**
  - *Vùng chân & giáp ống (Tối nhất — Value 16–26%):* Giáp ống chân sắt đen, quần bó đen than và giáp hông xếp lớp màu tối.
  - *Vùng thân giữa (Trung bình — Value 38–55%):* Giáp ngực đồng sẫm, đai thừng bện và áo choàng ngắn đỏ cam.
  - *Vùng đầu, băng đô & rìa vũ khí (Sáng nhất — Value 76–95%):* Băng đô trắng kem buộc trán, huy hiệu thép sáng và rìa lửa nóng rực trên khiên & sống đao.
- **Areas of Rest vs. Detail Density:**
  - *Vùng nghỉ mắt (Areas of Rest):* Tấm áo choàng vai ngắn trơn đỏ cam, mảng giáp ngực đồng tối phẳng và quần bó tối màu.
  - *Vùng tập trung chi tiết:* Băng đô trán kèm đuôi vải bay sau gáy, dây thừng kem thắt eo, mặt khiên lửa răng cưa và lưỡi đoản đao rực hồng.

---

## 1. Đầu tóc

- **Kiểu tóc:** Tóc nâu đỏ đậm cắt ngắn kiểu wolf-cut gọn gàng, mái tỉa ngắn để lộ vầng trán khỏe khoắn, phần tóc sau gáy ngắn gọn không vướng giáp cổ.
- **Điểm nhấn Tộc (Băng đô Hỏa Vệ):** Quấn quanh trán một **dải băng đô vải lanh màu trắng kem dày** (tạo vòng sáng cực rõ từ góc top-down), chính giữa trán đính một **tấm khiên thép nhỏ chạm hình ngọn lửa cam**; hai đuôi băng đô thắt gọn buông ngắn sau gáy.
- **Khuôn mặt & Biểu cảm:** Gương mặt trẻ trung kiên định, làn da khỏe khoắn; đôi mắt đỏ cam sáng rực tinh thần chiến đấu, trên gò má trái có 2 vạch sơn chiến binh nhỏ màu đỏ son.
- **Phụ kiện đầu:** Không đeo trang sức rườm rà (đúng chất chiến binh tiên phong `1g`).

---

## 2. Quần áo

- **Giáp thân & Áo choàng ngắn (Frontline Light Armor):** Giáp ngực gọn ôm thân bằng sắt đen pha đồng tối tạo thành mảng phẳng bảo vệ; bên vai trái phủ một **tấm áo choàng ngắn ngang khuỷu tay màu đỏ cam cháy** có viền đen gọn (không dài rườm rà như Ignis hay Pyra để phân biệt ngay). Vai phải gắn một **giáp vai đơn tròn góc cạnh** bằng sắt đen viền đồng.
- **Cẳng tay:** Hai cẳng tay bọc **găng giáp sắt chịu nhiệt màu xám đen** bảo vệ cổ tay khi đỡ đòn và quét vũ khí.
- **Đai lưng & Giáp hông:** Quấn ngang eo một **dải dây thừng bện dày màu trắng kem** thắt nút vuông phía trước (điểm ngắt phân tách thân trên–thân dưới theo Value Patterning), bên dưới rủ xuống 4 phiến giáp hông xếp lớp (kusazuri) nhỏ màu đen than viền đỏ tối.
- **Quần & Giày (Grounded Base):** Quần chiến đấu ôm gọn màu đen than, bảo vệ bởi **giáp ống chân sắt đen** ôm gọn đến cổ chân và đôi giày chiến đấu đế thấp màu đen nâu chắc chắn.

---

## 3. Vũ khí

- **Tên & Kiểu dáng:** **Khiên Lửa Răng Cưa & Đoản Đao Than (`Blaze Buckler & Ember Cleaver`)** — cặp vũ khí cận chiến đặc trưng của Hộ Vệ 1g.
- **Cấu trúc chi tiết:**
  - *Khiên (Tay trái nhân vật — `leftArm`):* Tấm **khiên lục giác dày** bằng sắt đen (`#252326`), mặt khiên dập nổi biểu tượng ngọn lửa đồng (`#4F3D36`) kèm đinh tán thép sáng (`#B8B5B2`); 6 cạnh ngoài của khiên gắn răng cưa ngắn nung nóng rực đỏ cam (`#FF841A`, `emissive`).
  - *Đoản đao (Tay phải nhân vật — `weapon`):* Thanh đoản đao lưỡi bản rộng ngắn gọn kiểu dao chém lửa, thân lưỡi màu thép đen (`#252326`) có **rìa chém nung đỏ cam rực (`#FF841A` → `#FFF2A6`)** như thanh sắt mới ra khỏi lò, chuôi quấn vải trắng kem (`#EDE5D5`).
- **Thiết kế 3 góc chiếu vũ khí 1★ (`weapon_3view.jpg` — `Front / Top / Side`, sinh TRƯỚC nhân vật):**
  - *Bố cục sheet 3 góc:* Đặt cặp vũ khí song song gọn gàng (Khiên Lửa bên trái khung, Đoản Đao Than bên phải khung, cùng tỷ lệ chuẩn) trên nền trắng `#FFFFFF` có đường gióng nét đứt.
  - **Front / Elevation:** Mặt chính diện khiên lục giác cân đối lộ rõ phù điêu ngọn lửa đồng chính giữa, 6 đinh tán thép sáng ở 6 góc và 6 cụm răng cưa nung cam đỏ quanh viền; bên cạnh là bản mặt rộng của Đoản Đao Than dựng thẳng mũi hướng lên (hoặc chếch nhẹ) lộ rõ thân thép đen, mép chém nung cam sáng rực và chuôi quấn dây kem.
  - **Top / Plan:** Góc chiếu từ đỉnh xuống cho thấy độ dày khối vát cạnh của tấm khiên lục giác (cùng quai đeo cẳng tay bằng sắt-da ở mặt sau) và sống lưỡi đao dày chắc thuôn mỏng dần về phía lưỡi chém nóng đỏ.
  - **Side / Profile:** Góc nghiêng của khiên cho thấy độ cong nhẹ hướng ra ngoài, quai nắm + dây đeo cẳng tay sau lưng khiên và chiều nhô của răng cưa lửa; góc nghiêng đoản đao cho thấy mặt cắt sống đao, ngạnh chắn tay nhỏ bằng đồng tối và cán cầm quấn vải trắng kem.
- **Tư thế cầm vũ khí trên Turnaround 6 góc (`heldHand: "two_handed"`, `poseStyle`):**
  - *Quy ước Trái/Phải (chống lật gương):* **Tay phải nhân vật (bên TRÁI ảnh Front)** nắm chặt chuôi **Đoản Đao Than**, hướng lưỡi chếch xuống dưới ra ngoài góc ~30° dọc bên hông phải, hoàn toàn tách khỏi chân và ngực. **Cẳng tay trái nhân vật (bên PHẢI ảnh Front)** đeo **Khiên Lửa Lục Giác** áp gọn mặt ngoài cẳng tay trái, duỗi chếch xuống ra ngoài trong dáng A-pose (không che chắn giáp ngực đồng hay dây thừng eo).
  - *Tư thế chiến đấu:* Khi tấn công xoay hông chém quét vòng tròn kết hợp đập khiên tạo sóng lửa.

---

## 4. Projectile của vũ khí

- **Tên:** **Sóng Chém Hỏa Hoàn (`prop_ember_cleave_wave`)**
- **Thiết kế 3 góc chiếu (`Front / Top / Side`):**
  - **Mặt trên (`Top Plan`):** Một **vành cung trăng khuyết sắc bén góc 140°** nằm ngang song song mặt đất: mép trước sắc lẹm màu vàng trắng sáng chói, phần thân cung màu cam rực có rìa sau răng cưa màu đỏ son kéo vệt tàn lửa ngắn.
  - **Mặt trước & Mặt bên (`Front / Side`):** Hình lưỡi sóng lửa dẹt mỏng, phần đầu hơi vểnh nhẹ tạo cảm giác đường chém sắc ngọt lướt nhanh sát mặt đất.
- **Cảm giác chuyển động:** Lao cực nhanh (`600`) trong phạm vi gần (`125`), đọc rõ đây là đòn quét vũ khí cận chiến chứ không phải đạn bắn từ xa.

---

## 5. Effect của projectile

- **Tên:** **Vòng Xung Kích Nứt Giáp (`vfx_ember_sunder_ring`)**
- **Thiết kế 3 góc chiếu (`Front / Side / Top`):**
  - **Mặt trên (`Top Plan`):** Vòng chấn động đỏ cam sát mặt đất (`splashRadius: 52`) có **8 tia rãnh nứt hình chữ V hướng tỏa ra ngoài** màu vàng cam sáng, vòng ngoài là vành khói bụi nâu sẫm mỏng.
  - **Mặt trước & Mặt bên (`Front / Side`):** Làn sóng nhiệt bốc thấp sát chân quái, kèm **3–4 mảnh vụn hình lục giác vỡ màu cam vàng** bật nảy lên không trung — truyền đạt trực quan cơ chế **giảm 25% giáp** của Hệ Hộ Vệ.
- **Vai trò thị giác:** Gọn, thấp sát mặt đất để không che chắn tầm nhìn khi Ember đứng ngay khúc cua đông quái nhất bản đồ.

---

## 6. Color Palette sử dụng

| Vai trò | Tên màu | Mã HEX | Tỷ lệ | Material & Ứng dụng |
| :--- | :--- | :---: | :---: | :--- |
| **Rest Base (Dark)** | Charcoal Steel | `#252326` | 36% | `matte`/`metal` (rough `0.70`) — Quần, giáp hông, giáp chân, thân khiên/đao |
| **Rest Mid-Dark** | Dark Smoked Bronze | `#4F3D36` | 16% | `metal` (rough `0.45`, metal `0.68`) — Giáp ngực, nẹp vai, găng giáp |
| **Rest Light (Highlight)** | Hemp Cream | `#EDE5D5` | 10% | `matte` (rough `0.80`) — Băng đô trán, dây thừng eo, quấn chuôi đao |
| **Origin Primary** | Ember Red-Orange | `#CF4627` | 22% | `matte` (rough `0.76`) — Áo choàng vai ngắn, sơn mặt, viền lửa ngoài |
| **Metal Accent** | Bright Iron | `#B8B5B2` | 6% | `metal` (rough `0.32`, metal `0.80`) — Huy hiệu trán, đinh tán khiên |
| **Skin Tone** | Warm Bronze | `#C28562` | — | `matte` (rough `0.75`) — Mặt, cổ, bắp tay |
| **Emissive Accent** | Heated Forge Orange | `#FF841A` | 7% | `emissive` (rough `0.34`) — Rìa răng cưa khiên, lưỡi chém nóng, sóng xung kích |
| **Emissive Core** | Spark Yellow-White | `#FFF2A6` | 3% | `emissive` (rough `0.22`) — Mép sắc sóng chém, tia nứt giáp |

---

## 7. Checklist Input Tạo hình (Turnaround Prompt Notes — Weapon-First)

- **Quy ước Bất đối xứng (Asymmetry Lock):**
  - *Bên PHẢI nhân vật (bên TRÁI ảnh `FRONT`):* Giáp vai đơn (1★) / giáp vai sừng sắt (2★–3★), tay phải cầm **Đoản Đao Than** duỗi sạch ra ngoài không che thân.
  - *Bên TRÁI nhân vật (bên PHẢI ảnh `FRONT`):* 2 vạch sơn chiến binh đỏ son trên gò má trái, áo choàng ngắn đỏ cam bên vai trái, cẳng tay trái đeo **Khiên Lửa Lục Giác** hướng gọn ra ngoài không che giáp ngực.
- **Sheet Vũ khí 3 góc (`3-View Orthographic`, sinh TRƯỚC từng bậc sao):** `weapon_3view.jpg` (1★), `weapon_2star_3view.jpg` (2★), `weapon_3star_3view.jpg` (3★) — đủ 3 góc `Front (Elevation)`, `Top (Plan)`, `Side (Profile)` cho cả Khiên Lửa và Đoản Đao.
- **Sheet Nhân vật 6 góc có vũ khí (`6-View Orthographic Turnaround`):** `character_6view.jpg` (1★), `character_2star_6view.jpg` (2★), `character_3star_6view.jpg` (3★) — đủ 6 góc `Front (Z+)`, `Left (X-)`, `Back (Z-)`, `Right (X+)`, `Top (Y+)`, `Bottom (Y-)`; dáng A-pose chắc nịch gọn gàng, đeo đúng cặp vũ khí tương ứng của từng bậc sao mà không che khuất giáp ngực hay dây thừng eo.
- **Sheet Projectile & Effect 3 góc (đã có):** `projectile_3view.jpg` / `projectile_2star_3view.jpg` / `projectile_3star_3view.jpg` (Sóng Chém Hỏa Hoàn) và `effect_3view.jpg` / `effect_2star_3view.jpg` / `effect_3star_3view.jpg` (Vòng Xung Kích Nứt Giáp).

---

## 8. Nâng cấp 2 Sao (2★ — Hỏa Vệ Tiên Phong)

> **Định hướng Tạo hình (Theo Dota 2 Character Art Guide):**  
> - **Silhouette Escalation (Top-Down `TOP Y+`):** Mở rộng rõ rệt độ bề thế của vai và đầu so với 1★ nhờ **giáp vai phải có sừng sắt góc cạnh**, **áo choàng chiến đấu xếp 2 tầng dày dặn bên vai trái** kèm khóa đồng rèn, và **tấm giáp trán đính huy hiệu ngọn lửa đồng-thép lớn hơn** vươn trên nền băng đô trắng kem.  
> - **Value Gradient (Dưới → Trên):** Giữ nguyên trọng tâm tối nặng ở chân (`#252326` quần & giáp ống bọc mũi đồng, Value 16–28%) → tăng độ tương phản sắc nét ở thân giữa nhờ giáp ngực đồng sẫm nẹp thép sáng (`#CFCBC6`, Value 42–65%) → tập trung điểm sáng nhất vào băng đô trắng kem và huy hiệu trán kim loại sáng (Value 78–92%).  
> - **Areas of Rest:** Giữ phẳng mảng ngực giữa của giáp đồng, bề mặt lớp trên áo choàng đỏ cam và ống quần đen than để mọi chi tiết gia cố (nẹp thép, đinh tán, gai cẳng tay, 3 tầng kusazuri) đọc rõ mà không gây rối mắt ở góc camera Top-Down.

### 8.1. Đầu tóc
- **Kiểu tóc & Khuôn mặt:** Giữ nguyên mái tóc wolf-cut nâu đỏ đậm cắt gọn, làn da đồng khỏe khoắn (`#C28562`), đôi mắt đỏ cam sắc bén và 2 vạch sơn chiến binh đỏ son trên gò má trái của bản 1★ để đảm bảo tính liên tục nhận diện.
- **Giáp trán & Huy hiệu 2★:** Trên nền dải băng đô vải lanh trắng kem (`#EDE5D5`), thay tấm thép nhỏ 1★ bằng **tấm giáp trán sắt rèn góc cạnh ôm gọn sống trán (armored forehead guard)** đính **huy hiệu ngọn lửa đúc đồng-thép kích thước lớn hơn**, có gờ vát nổi bắt sáng; hai đuôi băng đô sau gáy thắt gọn, dài và sắc nét hơn bản 1★.

### 8.2. Quần áo
- **Áo choàng vai trái & Giáp vai phải:** Tấm áo choàng vai trái nâng cấp thành **áo choàng chiến đấu 2 tầng (fuller layered red-orange battle capelet)** với lớp ngoài đỏ cam cháy (`#CF4627`) phủ lên lớp lót đỏ sẫm (`#9E2D18`), cố định trước xương đòn bằng **khóa vai đồng rèn (`#B8783A`)**. Vai phải nâng cấp mạnh từ giáp tròn đơn lên **giáp vai sắt sừng góc cạnh 2 lớp (angular horned iron pauldron)** nẹp viền thép rèn sáng (`#CFCBC6`).
- **Giáp ngực & Cẳng tay:** Giáp thân nâng cấp thành **giáp ngực samurai phân mảnh gia cố màu đồng sẫm (`#4F3D36`)** với viền nẹp thép rèn sáng hơn (`#CFCBC6`) phân tách mảng rõ ràng. Hai cẳng tay mang **giáp cẳng tay hạng nặng có gai thép ngắn (heavier spiked forearm vambraces)** kết hợp găng chiến đấu bọc đốt ngón bằng thép đen.
- **Đai lưng, Giáp hông & Giáp chân:** Dây thừng bện màu kem dày dặn hơn, bổ sung khuy đồng giữ nút thắt trước eo. Giáp hông nâng cấp thành **bộ kusazuri 3 tầng xếp lớp gia cố** màu đen than viền đỏ cam và đinh tán thép; quần chiến đấu tối màu kết hợp **dây đai giáp đùi tối màu** và **giáp ống chân nặng bọc mũi đồng ở đầu gối & cổ chân (bronze-capped greaves)** nối liền giày chiến đấu đế thấp vững chãi.

### 8.3. Vũ khí
- **Tên cặp vũ khí 2★:** **Khiên Lửa Răng Cưa Gia Cố & Đoản Đao Than Rèn Kỹ (`Reinforced Blaze Buckler & Tempered Ember Cleaver`)**
- **Khiên Lửa Răng Cưa Gia Cố (Reinforced Blaze Buckler):** Tấm khiên lục giác mở rộng bản mặt và độ dày, thêm khung gờ thép sáng vát cạnh (`#CFCBC6`) ở 6 góc, biểu tượng ngọn lửa đồng (`#B8783A`) chính giữa đúc nổi sắc nét hơn, các răng cưa nung đỏ cam (`#FF9526`) dài và sắc bén hơn.
- **Đoản Đao Than Rèn Kỹ (Tempered Ember Cleaver):** Bản lưỡi dày hơn với rãnh thoát nhiệt dọc sống đao, mép chém nung đỏ cam (`#FF9526` → `#FFF2A6`) tỏa nhiệt rộng hơn và bổ sung ngạnh chắn tay đúc đồng rèn (`#B8783A`).
- **Thiết kế 3 góc chiếu vũ khí 2★ (`weapon_2star_3view.jpg` — `Front / Top / Side`, sinh TRƯỚC `character_2star_6view.jpg`):**
  - **Front / Elevation:** Mặt khiên lục giác lớn hơn bản 1★ với khung nẹp thép sáng vát góc ở 6 cạnh, biểu tượng ngọn lửa đồng đúc nổi sắc nét chính giữa và 6 cụm răng cưa nung cam rực dài hơn; bên cạnh là Đoản Đao Than Rèn Kỹ bản lưỡi rộng hơn, nổi bật rãnh thoát nhiệt dọc thân thép đen, lưỡi chém rực cam sáng và ngạnh chắn tay đồng rèn góc cạnh.
  - **Top / Plan:** Hiện rõ bề dày hai tầng của thân khiên + vành nẹp thép sáng, hệ dây đai + tay nắm gia cố mặt sau, và độ dày chắc của sống đao rãnh nhiệt cùng ngạnh chắn đồng loe ngang.
  - **Side / Profile:** Góc nghiêng khiên thể hiện khối giáp mặt lồi góc cạnh, độ nhô của răng cưa nóng chảy và quai đeo cẳng tay thép-da; góc nghiêng đao hiện rõ mặt cắt ngạnh chắn đồng rèn, sống lưỡi dày và chuôi quấn vải kem có núm đồng.
- **Tư thế cầm vũ khí 2★ (`heldHand: "two_handed"`, `poseStyle`):** Cẳng tay trái (bên PHẢI ảnh Front) mang **Khiên Lửa Răng Cưa Gia Cố** áp ngoài cẳng tay duỗi chếch ra ngoài; tay phải (bên TRÁI ảnh Front) cầm **Đoản Đao Than Rèn Kỹ** hướng mũi chếch xuống dưới ra ngoài trong dáng A-pose sạch sẽ, không che khuất giáp ngực phân mảnh hay 3 tầng kusazuri.

### 8.4. Projectile 2★
- **Tên:** **Sóng Chém Song Nhẫn Hỏa Hoàn (`prop_ember_cleave_wave_2star`)**
- **Thiết kế 3 góc chiếu (`Front / Top / Side`):**
  - **Mặt trên (`Top Plan`):** Vành cung trăng khuyết lửa mở rộng góc quét (~160°) với **cấu trúc hai lưỡi song song sắc lẹm (wider dual-edged blazing crescent cleave wave)** — mép tiên phong vàng trắng rực (`#FFF4B8`), đường gân sáng thứ hai chạy song song bên trong thân sóng cam nóng (`#FF9526`), và rìa sau có **các gai lửa răng cưa sắc nhọn hơn hẳn (sharper serrated embers)** kéo vệt tàn lửa dài dọc hai đầu cánh cung.
  - **Mặt trước & Mặt bên (`Front / Side`):** Dạng lưỡi sóng lửa dẹt 2 lớp sắc gọn, dày và uy lực hơn bản 1★ với mũi sóng hơi vểnh tạo lực chém lướt sát mặt đất.

### 8.5. Effect 2★
- **Tên:** **Song Hoàn Xung Kích Nứt Giáp (`vfx_ember_sunder_ring_2star`)**
- **Thiết kế 3 góc chiếu (`Front / Side / Top`):**
  - **Mặt trên (`Top Plan`):** Nâng cấp thành **vòng xung kích đôi phá giáp sát mặt đất (stronger double-ring armor-sunder ground burst)** gồm vòng lõi vàng cam với 10–12 tia nứt hình chữ V nhọn hơn tỏa đều, bao ngoài bởi vòng chấn động thứ hai màu đỏ son kèm vành khói bụi đậm nét hơn.
  - **Mặt trước & Mặt bên (`Front / Side`):** Luồng lửa bùng thấp gai góc và dày hơn quanh chân mục tiêu, hất tung **6–7 mảnh giáp lục giác vỡ viền nung cam sáng (more flying glowing hex shards)** ở nhiều độ cao khác nhau, thể hiện rõ sức mạnh phá giáp gia tăng.

### 8.6. Color Palette bổ sung (2★)

| Vai trò | Tên màu | Mã HEX | Tỷ lệ bổ sung | Material & Ứng dụng |
| :--- | :--- | :---: | :---: | :--- |
| **Trim Upgrade** | Forged Steel Trim | `#CFCBC6` | +5% | `metal` (rough `0.28`, metal `0.85`) — Viền giáp vai sừng, nẹp giáp ngực, giáp trán |
| **Bronze Accent** | Burnished Clasp Bronze | `#B8783A` | +4% | `metal` (rough `0.36`, metal `0.78`) — Khóa áo choàng, huy hiệu ngọn lửa, mũi gối giáp ống |
| **Cape Underlayer** | Deep Ember Rust | `#9E2D18` | +3% | `matte` (rough `0.78`) — Lớp lót dưới áo choàng 2 tầng, rìa bóng sóng lửa |
| **Emissive Boost** | Bright Sear Orange | `#FF9526` | +3% | `emissive` (rough `0.30`) — Gân sóng lửa 2★, rìa mảnh lục giác nứt giáp |

---

## 9. Nâng cấp 3 Sao (3★ — Xích Viêm Bất Khuất)

> **Định hướng Tạo hình (Theo Dota 2 Character Art Guide):**  
> - **Silhouette Escalation (Top-Down `TOP Y+`):** Đạt tầm vóc chiến tướng bất khuất nhờ **vương miện ngọn lửa phát sáng trắng vàng trên trán** kèm **dải lửa năng lượng bay sau đuôi băng đô**, **giáp vai phải sừng mạ vàng-thép mở rộng** và **áo choàng chiến đấu viền quầng lửa phát sáng rực rỡ** ôm vai trái.  
> - **Value Gradient & Luminance Hierarchy:** Giữ phần giáp chân tối màu làm nền vững (Value 18–26%), đưa ánh sáng tự phát (`emissive`) có kiểm soát dọc theo các **mạch cổ ngữ dung nham trên giáp ngực, giáp vai, găng tay, kusazuri** và dồn độ chói cao nhất (Value 95–100%) lên **vương miện lửa trên trán, đôi mắt hổ phách phát sáng và viền lửa gấu áo choàng** để nhìn từ trên cao lập tức nhận ra đơn vị 3★ tối thượng.  
> - **Areas of Rest:** Duy trì mảng thép đen và đồng tối phẳng giữa các đường mạch cổ ngữ phát sáng cùng quần bó đen than nhằm giữ độ tương phản sắc nét, tránh hiện tượng "cháy sáng" mất khối.

### 9.1. Đầu tóc
- **Kiểu tóc & Ánh mắt:** Giữ nguyên gương mặt kiên định và kiểu tóc wolf-cut nâu đỏ đậm đặc trưng (lọn tóc sắc nét hơn với ánh hắt vàng cam nhẹ ở rìa); đôi mắt chuyển sang **ánh hổ phách vàng kim phát sáng (`#FFC83D`)**, 2 vạch sơn chiến binh đỏ son trên gò má trái sắc nét nổi bật.
- **Vương miện Hỏa Ấn Phát Sáng:** Băng đô trắng kem được nâng cấp bằng **khung trán vàng-thép đỡ vương miện ngọn lửa bừng sáng trắng vàng (`#FFF9D6` → `#FFD84D`)** ngay chính giữa trán; hai dải đuôi băng đô thắt sau gáy có **vệt năng lượng lửa đang cháy (burning headband energy wisps)** ở phần chóp, tạo tiêu điểm ánh sáng hoàn hảo trên góc `TOP (Y+)`.

### 9.2. Quần áo (kèm Hiệu ứng ánh sáng)
- **Mạch Cổ Ngữ Dung Nham Phát Sáng (Luminous Molten Rune Seams):** Toàn bộ **giáp ngực samurai phân mảnh**, **giáp vai sừng**, **giáp cẳng tay có gai** và **3 tầng giáp hông kusazuri** được khắc chìm các **đường mạch cổ ngữ phát sáng màu cam dung nham & vàng kim (`#FF7A14` / `#FFD84D`)** chạy dọc các đường gân và rãnh giáp, tỏa vầng sáng năng lượng trực tiếp trên trang phục.
- **Áo Choàng Viền Quầng Lửa (Ember-Rimmed Capelet):** Áo choàng chiến đấu 2 tầng bất đối xứng bên vai trái được nâng cấp viền cổ mạ vàng-thép, khóa vai đồng-vàng đính lõi lửa sáng, và toàn bộ gấu áo choàng tỏa **hiệu ứng viền lửa tàn phát sáng rực rỡ (glowing fiery ember aura)** ôm gọn đường cong áo choàng.
- **Viền Vàng-Thép & Giáp Chân:** Toàn bộ nẹp thép 2★ trên giáp vai sừng mở rộng, giáp ngực và mũi gối giáp ống được nâng cấp thành **viền vàng kim pha sắt rèn (`#E6B85C`)**; nút thắt dây thừng trắng kem ở eo gắn thêm ấn khóa lửa vàng rực, trong khi giáp ống chân đen than điểm xuyết đường mạch dung nham mảnh chạy dọc sống ống quyển.

### 9.3. Vũ khí
- **Tên cặp vũ khí 3★:** **Khiên Xích Viêm Bất Khuất & Đoản Đao Xích Viêm (`Apex Sun-Blaze Buckler & Solar Ember Cleaver`)**
- **Khiên Xích Viêm Bất Khuất (Apex Sun-Blaze Buckler):** Khiên lục giác hạng nặng nẹp vàng-thép (`#E6B85C`), mặt khiên khắc mạch cổ ngữ dung nham (`#FF7A14`) tỏa từ biểu tượng ngọn lửa trắng vàng (`#FFF9D6` / `#FFD84D`) trung tâm; 6 cạnh răng cưa hóa thành lưỡi lửa rắn nung trắng vàng rực chói.
- **Đoản Đao Xích Viêm (Solar Ember Cleaver):** Thân đao thép đen rực sáng các đường mạch dung nham (`#FF7A14`) dọc rãnh lưỡi, toàn bộ mép chém cháy rực lõi trắng vàng (`#FFF9D6`), chắn tay chạm hình ngọn lửa vàng rèn (`#E6B85C`).
- **Thiết kế 3 góc chiếu vũ khí 3★ (`weapon_3star_3view.jpg` — `Front / Top / Side`, sinh TRƯỚC `character_3star_6view.jpg`):**
  - **Front / Elevation:** Mặt khiên lục giác hạng nặng với khung viền vàng-thép sắc cạnh, biểu tượng ngọn lửa trắng vàng rực tâm tỏa 6 nhánh mạch cổ ngữ dung nham ra các góc và 6 cụm răng cưa hóa lưỡi lửa rắn rực sáng; bên cạnh là Đoản Đao Xích Viêm có chắn tay chạm hình ngọn lửa vàng rèn, thân lưỡi khắc mạch cổ ngữ cam rực và toàn bộ mép chém bùng sáng lõi trắng vàng.
  - **Top / Plan:** Cho thấy tầng giáp nổi mạ vàng-thép trên mặt khiên, độ nhô sắc bén của các lưỡi lửa rắn 6 cạnh, quai đeo cẳng tay bọc thép đen-vàng phía sau, cùng sống đao dày khắc rãnh dung nham và chắn tay ngọn lửa vàng mở rộng.
  - **Side / Profile:** Mặt nghiêng khiên rõ độ dày khối lục giác nhiều tầng, ánh sáng tỏa ra từ tâm và răng cưa lửa; mặt nghiêng đao thể hiện đường vát lưỡi sắc lẹm, chắn tay chạm lửa vàng và chuôi bọc vải kem đính núm khóa lửa vàng rực.
- **Tư thế cầm vũ khí 3★ (`heldHand: "two_handed"`, `poseStyle`):** Giữ đúng dáng A-pose tối thượng sạch sẽ — cẳng tay trái (bên PHẢI ảnh Front) mang **Khiên Xích Viêm Bất Khuất** chếch gọn ra ngoài, tay phải (bên TRÁI ảnh Front) nắm chặt **Đoản Đao Xích Viêm** hạ chếch xuống ngoài hông phải, để lộ trọn vẹn mạch cổ ngữ dung nham trên giáp ngực, nút thắt eo khóa vàng và áo choàng viền quầng lửa.

### 9.4. Projectile 3★
- **Tên:** **Song Trảm Thái Dương Hỏa Hoàn (`prop_ember_sun_crescent_3star` — Apex Blazing Sun-Crescent Twin Slash)**
- **Thiết kế 3 góc chiếu (`Front / Top / Side`):**
  - **Mặt trên (`Top Plan`):** Nâng cấp ngoạn mục thành **cặp sóng trăng khuyết lửa xếp chồng đôi góc rộng 180° sắc như dao cạo (massive double-stacked 180° razor firelight shock-crescents)** — lưỡi trong chói lòa màu trắng vàng (`#FFF9D6` / `#FFD84D`), sóng ngoài rực đỏ son răng cưa dữ dội (`#E63B19`), kết hợp **các mào lửa vàng kim xoáy cuộn (swirling golden flame crests)** và **chùm tia lửa bắn tỏa dày đặc (flying spark plumes)** dọc theo hai cánh sóng.
  - **Mặt trước & Mặt bên (`Front / Side`):** Hiện rõ cấu trúc **2 tầng lưỡi sóng lửa xếp chồng song song theo chiều dọc** với lõi sáng trắng vàng cực sắc, nối với nhau bằng vệt lửa xoáy và chùm tia lửa vút ngược ra sau, tạo cảm giác đòn quét uy lực đỉnh điểm.

### 9.5. Effect 3★
- **Tên:** **Đại Bạo Nứt Giáp Dung Nham (`vfx_ember_molten_nova_3star` — Grand Molten Sunder Nova)**
- **Thiết kế 3 góc chiếu (`Front / Side / Top`):**
  - **Mặt trên (`Top Plan`):** **Ấn trận nứt vỡ hình bát giác rực sáng vàng trắng trải rộng trên mặt đất (wide blazing golden-white octagonal fracture seal)**, dọc chu vi bùng lên **vành tường lửa dung nham cam răng cưa (erupting molten-orange jagged flame walls)**, bao ngoài bởi **vòng sóng xung kích phát sáng thứ cấp (secondary glowing shockwave ring)** sắc nét.
  - **Mặt trước & Mặt bên (`Front / Side`):** Vành tường lửa răng cưa dựng thành vương miện lửa bao quanh khu vực nổ, kèm vụ nổ thẳng đứng ngoạn mục tung lên **nhiều lớp mảnh giáp lục giác vỡ phát sáng rực rỡ màu vàng cam (luminous shattered golden-orange hex armor plates)** cùng tia lửa và luồng nhiệt bốc cao.

### 9.6. Color Palette bổ sung (3★)

| Vai trò | Tên màu | Mã HEX | Tỷ lệ bổ sung | Material & Ứng dụng |
| :--- | :--- | :---: | :---: | :--- |
| **Gilded Trim** | Gilded Gold-Iron | `#E6B85C` | +6% | `metal` (rough `0.24`, metal `0.88`) — Viền giáp vai sừng, nẹp giáp ngực, khóa eo, mũi giáp ống |
| **Outfit Emissive** | Molten Rune Orange | `#FF7A14` | +6% | `emissive` (rough `0.25`) — Mạch cổ ngữ trên giáp, viền quầng lửa áo choàng, tường lửa 3★ |
| **Emissive Glow** | Luminous Gold | `#FFD84D` | +5% | `emissive` (rough `0.20`) — Đuôi lửa băng đô, mào lửa xoáy projectile 3★, mảnh giáp lục giác rực |
| **Apex Core** | Blinding White-Gold | `#FFF9D6` | +4% | `emissive` (rough `0.15`) — Lõi vương miện ngọn lửa trên trán, lưỡi trong sóng 180°, ấn bát giác |
| **Eye Glow** | Glowing Amber-Gold | `#FFC436` | — | `emissive` (rough `0.20`) — Ánh mắt phát sáng 3★ |
