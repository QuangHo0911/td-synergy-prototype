---
id: "art-direction-readability"
title: "Art Direction, Silhouette Readability & Value Contrast"
object_type: "concept"
domain: "game-art-pipeline"
description: "Establish top-down character readability using silhouette black-fill tests, vertical value gradients, and background separation before final art."
when:
  - "defining character art direction for top-down or tower defense games"
  - "auditing hero and enemy sprites that blend into combat backgrounds"
trust_tier: "draft"
version: "1.0.0"
source_attribution:
  - uri: "_evidence/art-pipeline-261203/sources/gamedeveloper-valve-dota2-art.txt"
    sha256: "969e70ca25375725cb8543630e0e99eae5f7b37cd66dad4abfd6942316c2a264"
  - uri: "_evidence/art-pipeline-261203/sources/gamedeveloper-valve-art-gameplay.txt"
    sha256: "4329f84021c1700127749b0e14cbaeeeb707ba9cf6b281e99a4cf552062a9dd8"
  - uri: "_evidence/art-pipeline-261203/sources/neverknights-silhouette-readability.txt"
    sha256: "ae4616900fbb74c048d07c1e462a0280f0cd05a2b66c07cc376b7aef0f955886"
link_types:
  - link_type: "cites"
    target_id: "silhouette-readability-top-down"
  - link_type: "cites"
    target_id: "value-contrast-environment-separation"
  - link_type: "cites"
    target_id: "pose-gaps-and-detail-restraint"
  - link_type: "about"
    target_id: "valve-dota2-art-guide"
---

## Purpose

Khóa nguyên tắc Art Direction và khả năng đọc hình (Readability > Detail) cho game 2D góc nhìn từ trên xuống trước khi bước vào sản xuất asset hàng loạt.

## When to Use / When NOT

- **ALLOWED**: Dùng ở Giai đoạn 1 (Art Direction & Style Guide) và Giai đoạn 2 (Key Screen Mockup) khi thiết kế Hero, Quái và Bản đồ cho game Tower Defense / MOBA / Top-down.
- **NOT ALLOWED**: Không áp dụng cho tranh minh họa tĩnh cỡ lớn (splash art) nơi chi tiết cận cảnh quan trọng hơn khả năng nhận diện trong 0.5 giây ở zoom 100%.

## Core Knowledge Content

### 1. Silhouette Readability & Bài test Đổ bóng đen (Black Fill Test)

Trong các game có nhiều nhân vật chiến đấu cùng lúc như Dota 2, mỗi đơn vị phải có diện mạo riêng biệt để người chơi nhận ra danh tính ngay lập tức giữa giao tranh hỗn loạn.
<!-- ease:claim id=silhouette-readability-top-down -->

### 2. Value Contrast & Tách nền môi trường (Environment Separation)

Theo kinh nghiệm sản xuất của Valve (Team Fortress 2 / Dota 2), dải sáng-tối (value gradient) của nhân vật nên tối hơn ở phần chân và sáng/tương phản dần lên thân trên và đầu để kéo mắt người chơi vào khu vực hành động quan trọng nhất; đồng thời cần đặt sprite thử trực tiếp lên nền bản đồ tối/rối nhất để chỉnh chênh lệch sáng-tối thay vì vẽ thêm chi tiết bên trong.
<!-- ease:claim id=value-contrast-environment-separation -->

### 3. Bố cục dáng đứng & Khoảng hở (Pose Gaps)

Vũ khí, tay và phụ kiện cần đặt tách khỏi thân để tạo khoảng hở nền giúp silhouette đọc rõ ở kích thước nhỏ; tránh nhồi chi tiết khắp nơi gây nhiễu thị giác.
<!-- ease:claim id=pose-gaps-and-detail-restraint -->

## Failure Modes (Mandatory)

- **Lẫn nhân vật vào nền hoặc đàn quái**: Như playtest ban đầu của Left 4 Dead ghi nhận, khi nhân vật thiếu silhouette và màu sắc tách biệt so với đàn quái, người chơi mất định hướng và bắn loạn xạ. Khắc phục bằng cách chạy lại Black Fill Test ở zoom 100% và giảm độ bão hòa/tương phản của nền bản đồ trước khi sửa chi tiết nhỏ.
- **Chữa silhouette yếu bằng shading**: Đổ bóng chỉ tạo khối 3D chứ không sửa được hình khối phẳng khó nhận diện; nếu ở chế độ đen 100% hai Hero trông giống nhau thì phải đổi dáng đứng hoặc hình dáng vũ khí.
