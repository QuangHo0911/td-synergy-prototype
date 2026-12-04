---
id: "animation-pipeline-comparison"
title: "2D Animation Pipeline: Frame-by-Frame vs Skeletal Rigging"
object_type: "comparison"
domain: "game-art-pipeline"
description: "Compare frame-by-frame sprite sheets against skeletal cutout rigging (Spine, Unity 2D Animation) and indie hybrid approaches."
when:
  - "choosing between sprite sheets, skeletal animation, and hybrid tweens for a 2D game"
trust_tier: "draft"
version: "1.0.0"
source_attribution:
  - uri: "_evidence/art-pipeline-261203/sources/esoteric-spine-in-depth.txt"
    sha256: "bb6c50326eccf19035ccabaf2b4b3c4935bf45b0a7d3645bbe6ef658862b8f41"
  - uri: "_evidence/art-pipeline-261203/sources/unity-2d-animation-manual.txt"
    sha256: "4b66ef07bcdf2e6be883cfdf8aa6f23c90dee2b2b083b9a6c2577b94bd4a0594"
  - uri: "_evidence/art-pipeline-261203/sources/phaser-docs-textures.txt"
    sha256: "53d6091081ee18b160344377021bef304f7680e585c7e0b1aa8c7e31efa1d4f3"
link_types:
  - link_type: "cites"
    target_id: "skeletal-vs-frame-animation-tradeoff"
  - link_type: "cites"
    target_id: "skeletal-attachment-reuse"
  - link_type: "about"
    target_id: "spine-2d"
  - link_type: "about"
    target_id: "phaser-4"
  - link_type: "compares"
    target_id: "webgl-atlas-optimization"
  - link_type: "depends-on"
    target_id: "art-direction-readability"
---

## Purpose

So sánh hai hướng diễn hoạt 2D chủ đạo (Frame-by-Frame Sprite Sheet vs Skeletal / Cut-out Rigging) và cách chọn phương án gọn nhẹ cho game web indie.

## When to Use / When NOT

- **ALLOWED**: Dùng ở Giai đoạn 3 (Animation Pipeline) khi chốt quy trình vẽ/rig cho nhân vật 2D trước khi sản xuất hàng loạt frame.
- **NOT ALLOWED**: Không dùng để đánh giá pipeline 3D mesh/rigging hoặc motion capture.

## Core Knowledge Content

### 1. Frame-by-Frame (Sprite Sheet) vs Skeletal / Cut-out (Spine / Unity 2D Animation)

Diễn hoạt truyền thống theo từng khung hình (frame-by-frame) yêu cầu lưu một ảnh riêng cho mỗi frame nên dung lượng texture tăng nhanh theo số động tác, trong khi diễn hoạt xương (skeletal/cutout như Spine hay Unity 2D Animation) chỉ lưu dữ liệu chuyển động xương rất nhỏ nên gói được nhiều hoạt ảnh hơn trên cùng dung lượng bộ nhớ.
<!-- ease:claim id=skeletal-vs-frame-animation-tradeoff -->

### 2. Khả năng tái sử dụng Skin / Vũ khí & Chi phí tích hợp

Với kiến trúc gắn ảnh lên xương (attachments), đội ngũ có thể hoán đổi vũ khí, trang bị hoặc tái sử dụng bộ animation cho nhiều nhân vật khác nhau mà không phải vẽ lại từng frame; tuy nhiên hướng này đòi hỏi công cụ rig chuyên dụng và runtime plugin tương thích với game engine.
<!-- ease:claim id=skeletal-attachment-reuse -->

Derived:
| Tiêu chí | Frame-by-Frame (Sprite Sheet) | Skeletal / Cut-out (Spine / DragonBones) | Hybrid Indie (Sprite 1-4 frame + Phaser Tweens) |
| :--- | :--- | :--- | :--- |
| Hỗ trợ gốc trên Phaser 4 | 100% gốc (không cần plugin ngoài) | Cần runtime plugin bổ sung | 100% gốc bằng Sprite + Tweens |
| Dung lượng texture | Cao nếu nhiều động tác & độ phân giải lớn | Rất thấp (dùng dữ liệu xương) | Rất nhẹ cho Vertical Slice Web |
| Tốc độ ra Vertical Slice | Nhanh nếu giữ ít frame | Chậm ban đầu do tốn công tách layer & rig | Nhanh nhất cho đội indie / solo dev |

## Failure Modes (Mandatory)

- **Bùng nổ dung lượng WebGL với Sprite Sheet quá nhiều frame**: Vẽ 24-30 frame/động tác ở độ phân giải cao cho hàng chục nhân vật dễ vượt giới hạn kích thước Texture Atlas và kéo dài thời gian tải trang.
- **Hiệu ứng "búp bê giấy" ở Skeletal animation**: Rigging sơ sài mà không kết hợp mesh deformation hoặc chuyển động theo đường cong mượt sẽ khiến nhân vật xoay khớp cứng đơ.
- **Kẹt tiến độ ở khâu diễn hoạt**: Với Vertical Slice của game Tower Defense góc nhìn nhỏ, đầu tư rig xương đầy đủ ngay từ đầu thường làm chậm ngày có bản chơi thử so với dùng sprite ít tư thế kết hợp Phaser Tweens (nhún thở, squash-and-stretch).
