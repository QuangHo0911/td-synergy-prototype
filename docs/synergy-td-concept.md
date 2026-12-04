# Game Concept & Planning — Synergy TD

> **Trạng thái:** Đã cập nhật Bước 1 (Concept & Planning — 3D Pixel / Voxel + Ngoại hình tiến hóa theo cấp sao giữ nguyên kích thước) — Đồng bộ với `synergy-td-concept.json` (`v1.2`)

## 1. High Concept

Game Tower Defense **3D** phong cách **3D Pixel / Voxel** chơi đơn trên Web (**Three.js + WebGL2 + TypeScript 7+**) kết hợp đặt trụ khóa vị trí chiến lược (kiểu *Kingdom Rush*) với shop xoay bài, tự động gộp nâng sao Hero và kích hoạt bộ *Traits & Synergies* (kiểu *Teamfight Tactics*), vận hành trên pipeline dựng model voxel (texture & material), rigging animation và xây dựng **Move** dạng chuỗi (sequence) nhiều actions.

* **Thể loại & Chiều không gian:** Tower Defense × Auto-Battler / Synergy Builder — **3D** (3D Pixel / Voxel).
* **USP:** Kết hợp đặt trụ khóa vị trí chiến lược kiểu Tower Defense với cơ chế xoay shop, quản lý vàng và tự động gộp 3 sao kích hoạt Tộc/Hệ trong không gian 3D Pixel / Voxel có animation rigging và chuỗi Move đa hành động sắc nét.
* **Định hướng thị giác cấp sao:** Mỗi cấp sao (`1★ / 2★ / 3★`) của Hero có **hình dáng & trang bị 3D Voxel riêng biệt** nhưng **giữ nguyên kích thước đồng nhất (`1.0×`)** — không phóng to kích thước Hero theo cấp sao để đảm bảo độ gọn gàng và dễ đọc trên ô bản đồ.

## 2. Design Pillars

1. **Ứng biến trước may rủi (Controlled RNG):** Cơ chế xoay shop mang lại sự kịch tính và bất ngờ vui nhộn, nhưng người chơi luôn làm chủ cuộc chơi nhờ quản lý vàng, khóa shop và xoay đội hình hợp lý.
2. **Sức mạnh đến từ đội hình & vị trí (Synergy & Positioning):** Chiến thắng đến từ việc phối hợp các bộ *Traits & Synergies* đúng lúc và chọn vị trí đặt Hero thông minh thay vì phụ thuộc một đơn vị đơn lẻ.
3. **Vào game nhanh, mượt trên mọi trình duyệt (Instant Cross-Device Web Play):** Chơi ngay trên trình duyệt hỗ trợ WebGL2 không cần cài đặt, thao tác trực quan trên cả Desktop lẫn Mobile Web, hiểu luật ngay từ Wave 1.

## 3. Core Loop

Prep Phase (Mua/Roll Shop → Đặt Hero vào ô trống → Tự động gộp sao & kích Tộc/Hệ) → Combat Phase (Wave Start → Hero tự đánh quái theo chuỗi Move) → Wave End (Nhận vàng thưởng) → Quay lại Shop mua mới/nâng cấp → Lặp lại đến hết wave để mở map mới khó hơn.

* **Điều kiện Thắng (Win):** Thủ thành công toàn bộ các đợt quái (waves) của bản đồ hiện tại để mở khóa bản đồ mới khó hơn.
* **Điều kiện Thua (Lose):** Quái đi lọt qua tuyến phòng thủ làm máu nhà chính (Base HP) giảm về 0.

## 4. Luật lõi

* **Nâng cấp (Auto-Merge 3 bản sao):** Tự động gộp 3 bản sao cùng cấp sao (`3× 1★ → 2★ → 3★`); mỗi cấp sao biến hóa sang **hình dáng 3D Voxel khác nhau nhưng giữ nguyên kích thước chuẩn (`1.0×`, không phóng to size)**. Khi có 1 bản đang đứng trên map và đủ 2 bản còn lại ở hàng chờ/shop, Hero trên map sẽ tự nâng sao và đổi hình dáng ngay tại vị trí đang đứng; cho phép mua bản sao thứ 3 kích hoạt gộp cả khi Bench đầy.
* **Vị trí (Khóa chết sau khi đặt):** Hero sau khi đặt xuống ô trống trên map sẽ khóa chết vị trí; muốn đổi chỗ bắt buộc phải bán đi để lấy lại một phần vàng (70% trên map, 100% trên Bench) và xây lại ở ô khác.
* **Giới hạn số Hero (Natural Map Cap):** Dùng luôn số ô trống có sẵn trên bản đồ (5–8 ô tùy map) làm giới hạn tự nhiên số Hero trên sân, không có cơ chế lên cấp mở slot như TFT.
* **Tính Synergy theo Hero khác tên (Unique Rule):** Chỉ đếm các Hero khác tên đang đứng trên bản đồ để tính mốc kích hoạt Tộc/Hệ.

## 5. Target Audience & Platform

* **Target Audience:** Người chơi **solo** yêu thích chiến thuật tính toán, suy nghĩ hợp lý trước các quyết định mua/đặt/ghép để thắng game; thích các ván chơi gọn (**5–15 phút**) ngay trên trình duyệt.
* **Platform:** **Web Game** (Primary — **Three.js + WebGL2**) — hỗ trợ **Desktop Browser** (chuột + phím tắt) và **Mobile Web Responsive** (cảm ứng chạm + kéo-thả, vùng chạm tối thiểu 44px, tải ban đầu nhẹ, tối ưu draw calls voxel).

## 6. Scope (IN & OUT)

### Scope IN (Làm)
* 10 màn chơi (maps) địa hình 3D Voxel với bố cục đường đi và độ khó tăng dần.
* 9–12 Hero chia theo ma trận 3 Tộc × 3–4 Hệ để xoay bài và kích hoạt *Traits & Synergies*.
* Hệ thống Shop (Mua / Roll / Khóa / Bán) kết hợp Hàng chờ (Bench) và Auto-merge 3★.
* Tech stack **Three.js + WebGL2 + TypeScript 7+** cùng pipeline **3D Pixel / Voxel** (model + texture/material cho look & feel, rigging cho animation và build **Move** dưới dạng sequence nhiều actions).

### Scope OUT (Không làm)
* Không làm cốt truyện phức tạp hay cắt cảnh dài dòng.
* Không có hệ thống nâng cấp chỉ số RPG ngoài trận (meta-progression phức tạp).
* Không làm chế độ Online Multiplayer / PvP.
* Không làm Procedural Map Generation.
