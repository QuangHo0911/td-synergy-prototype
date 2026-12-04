---
id: "part-animation-tooling-comparison"
title: "Part-by-Part Animation Approaches: Spine vs Engine Rigs vs Phaser Container Tweens"
object_type: "comparison"
domain: "sprite-animation-pipeline"
description: "Compare dedicated 2D skeletal tools, engine-native rigs, and code-driven Phaser Container Tweens across deformation quality, layering, and runtime cost."
when:
  - "selecting how to animate modular 2D sprite parts for a web or multi-platform game"
trust_tier: "draft"
version: "1.0.0"
source_attribution:
  - uri: "_evidence/modular-sprite-261203/sources/spine-slots-guide.txt"
    sha256: "7024529b39d885a3c0ab24a41fd0a5ef9ccc1c3c02d4b3bc8ea1061e88a06174"
  - uri: "_evidence/modular-sprite-261203/sources/spine-meshes-guide.txt"
    sha256: "a3beca358b71decf5912f45d7a9914512a4c435a09a91250b8a76fcd1ddadd9a"
  - uri: "_evidence/modular-sprite-261203/sources/phaser-docs-container.txt"
    sha256: "1be9413dedff0297d461fa4150cae41fbf8dda2a2db2c6028b8d3dc8a45a9d21"
  - uri: "_evidence/modular-sprite-261203/sources/phaser-docs-tweens.txt"
    sha256: "645fdb22da3b6c155373f08cfeecee6fece74625353351ed78a882508f4a97b1"
  - uri: "_evidence/modular-sprite-261203/sources/unity-learn-animate-2d.txt"
    sha256: "a4877f1bee43455fcf324f02abadae647a86a646e19732b67c85dca0508435a7"
  - uri: "_evidence/modular-sprite-261203/sources/unity-psd-importer.txt"
    sha256: "707b0d5d2c0e1e8b1e6a3e8951361b8b31d01145ff106dc2e504ccef8bbbe220"
link_types:
  - link_type: "cites"
    target_id: "phaser-tweens-and-layered-part-animation"
  - link_type: "cites"
    target_id: "mesh-weights-prevent-rigid-cutout-seams"
  - link_type: "cites"
    target_id: "hidden-alpha-zero-draw-call-failure-mode"
  - link_type: "cites"
    target_id: "phaser-nested-container-overhead-failure-mode"
  - link_type: "about"
    target_id: "spine-2d"
  - link_type: "about"
    target_id: "unity-2d-animation"
  - link_type: "about"
    target_id: "phaser-4"
  - link_type: "compares"
    target_id: "rigging-pivots-hierarchy-and-draw-order"
  - link_type: "depends-on"
    target_id: "modular-part-anatomy-and-painting"
---

## Purpose

So sánh 3 phương pháp diễn hoạt từng bộ phận sprite 2D (Dedicated Skeletal như Spine, Engine-native Rig như Unity/Godot, và Code-driven Phaser Container + Tweens) để chọn đúng giải pháp theo quy mô game và chi phí runtime.

## When to Use / When NOT

- **ALLOWED**: Dùng khi quyết định công cụ và kiến trúc diễn hoạt theo bộ phận cho game 2D trước khi đầu tư thời gian rig hàng loạt nhân vật.
- **NOT ALLOWED**: Không dùng để so sánh pipeline dựng phim offline hoặc mô phỏng vật lý 3D.

## Core Knowledge Content

### 1. Tách Animation theo từng bộ phận (Layered / Tweened Part Animation)

Tách diễn hoạt theo từng bộ phận độc lập — ví dụ lớp đầu chớp mắt/nhìn quanh chạy song song với thân đang thở hoặc đi, hoặc dùng Phaser Tween Manager để điều khiển mượt góc xoay, vị trí, scale từng bộ phận theo easing và yoyo — giúp tạo ra nhiều tổ hợp sinh động mà không phải vẽ thêm các clip toàn thân.
<!-- ease:claim id=phaser-tweens-and-layered-part-animation -->

### 2. Giới hạn biến dạng mềm (Mesh Deformation vs Cut-out Cứng)

Các công cụ skeletal chuyên dụng (Spine Pro, Unity 2D Animation, Godot Skeleton2D) hỗ trợ gắn lưới đa giác (mesh) để uốn cong tóc, áo choàng và thân người mượt mà theo trọng số xương, trong khi giải pháp cắt dán thuần transform (xoay/tịnh tiến/scale sprite rời) không biến dạng được bên trong ảnh.
<!-- ease:claim id=mesh-weights-prevent-rigid-cutout-seams -->

### 3. Bẫy hiệu năng khi ẩn bộ phận bằng Alpha = 0

Ẩn một bộ phận/vũ khí bằng cách đặt `alpha = 0` không tiết kiệm chi phí vẽ vì đa số game engine vẫn tiêu tốn công sức dựng ảnh trong suốt tương đương ảnh đang hiện; cần tháo attachment hoặc tắt visibility thực sự.
<!-- ease:claim id=hidden-alpha-zero-draw-call-failure-mode -->

### 4. Bẫy hiệu năng Phaser Nested Container & Hạn chế Import PSD

Trong Phaser, lồng nhiều lớp Container cho nhân vật có nhiều khớp sẽ nhân chi phí xử lý lên từng phần tử con, làm mất linh hoạt depth sorting và không cho phép mask trên child; tương tự, khi nhập PSD/PSB tự động vào engine như Unity PSD Importer, các layer effects, blend modes và layer opacity của Photoshop sẽ bị bỏ qua.
<!-- ease:claim id=phaser-nested-container-overhead-failure-mode -->

Derived:
| Tiêu chí | Spine / DragonBones (Skeletal chuyên dụng) | Unity 2D / Godot Skeleton2D (Engine-native) | Phaser Container (nông 1 cấp) + Tweens / Bake Atlas |
| :--- | :--- | :--- | :--- |
| Biến dạng mềm (Mesh/Weights) | Xuất sắc (FFD, weights, IK, physics) | Tốt, tích hợp trực tiếp trong editor | Không có mesh deform (chỉ xoay/scale/dịch chuyển) |
| Chi phí runtime WebGL (nhiều đơn vị) | Cần plugin runtime ngoài; CPU skinning theo số xương | Chạy native trong Unity/Godot | Cực nhẹ nếu giữ Container phẳng 1 cấp hoặc bake ra Sprite Sheet |
| Khả năng đổi vũ khí/skin theo Tộc-Hệ | Rất mạnh (Skins + Slots) | Mạnh (Sprite Library + Sprite Swap) | Dễ làm bằng đổi frame texture trong cùng Texture Atlas |
| Phù hợp cho Vertical Slice Phaser 4 | Nặng chi phí license & tích hợp ban đầu | Không phải engine Phaser | Tối ưu nhất cho giai đoạn đầu (tốc độ cao, 0 plugin ngoài) |

## Failure Modes (Mandatory)

- **Lồng Container quá sâu trong Phaser (3–4 cấp khớp cho hàng chục unit)**: Gây tụt FPS và lỗi tương tác input/mask; chỉ nên giữ tối đa 1 Container gốc phẳng (flat parts) hoặc bake animation từ công cụ rig thành Sprite Sheet Atlas.
- **Ẩn vũ khí/hiệu ứng bằng `alpha = 0`**: Lãng phí fill-rate GPU trong các wave đông quái; phải dùng `setVisible(false)` hoặc gỡ attachment.
- **Dùng Photoshop Blend Modes / Layer Effects chưa rasterize**: Khi chạy script tự động tách layer PSD sang sprite, hiệu ứng bị mất hoàn toàn khiến style sai lệch so với bản vẽ gốc.
