---
id: "modular-part-anatomy-and-painting"
title: "Modular 2D Sprite Anatomy, Joint Overpaint & Style Locks"
object_type: "concept"
domain: "sprite-animation-pipeline"
description: "Prepare style-consistent 2D character body parts on separate layers with hidden-area overpaint, rounded joints, straight neutral pose, and safe resolution headroom."
when:
  - "splitting a 2D character into separate body parts before rigging or animation"
  - "preventing exposed joint gaps, broken outlines, or pixelation during rotation"
trust_tier: "draft"
version: "1.0.0"
source_attribution:
  - uri: "_evidence/modular-sprite-261203/sources/spine-cut-assets-blog.txt"
    sha256: "652a24607628a680bbcd0f3438d6db6a10cb597ef123ba5e7aee3574b65ba540"
  - uri: "_evidence/modular-sprite-261203/sources/unity-learn-animate-2d.txt"
    sha256: "a4877f1bee43455fcf324f02abadae647a86a646e19732b67c85dca0508435a7"
  - uri: "_evidence/modular-sprite-261203/sources/unity-psd-importer.txt"
    sha256: "707b0d5d2c0e1e8b1e6a3e8951361b8b31d01145ff106dc2e504ccef8bbbe220"
link_types:
  - link_type: "cites"
    target_id: "modular-parts-require-joint-overpaint"
  - link_type: "cites"
    target_id: "part-separation-outlines-and-layers"
  - link_type: "cites"
    target_id: "straight-neutral-resolution-and-style-locks"
  - link_type: "about"
    target_id: "cutout-rig-standard"
  - link_type: "about"
    target_id: "spine-2d"
  - link_type: "about"
    target_id: "unity-2d-animation"
---

## Purpose

Chuẩn hóa quy trình vẽ và tách nhân vật 2D thành các bộ phận riêng biệt (modular parts) đồng nhất style trước khi gắn khớp hoặc diễn hoạt, tránh hở khớp, đứt viền và vỡ hình khi xoay.

## When to Use / When NOT

- **ALLOWED**: Dùng trước khi vẽ hoặc cắt layer PSD/PNG cho nhân vật 2D có diễn hoạt theo từng bộ phận (đầu, thân, tay, vũ khí, chân, tóc, áo choàng).
- **NOT ALLOWED**: Không áp dụng cho sprite vẽ nguyên khối frame-by-frame không tách bộ phận hoặc hiệu ứng pixel art siêu nhỏ (16×16px) nơi xoay mượt làm hỏng lưới pixel.

## Core Knowledge Content

### 1. Vẽ bù phần che khuất (Overpaint) & Bo tròn đầu khớp

Khi tách nhân vật thành từng bộ phận rời, bắt buộc phải vẽ đầy đủ cả phần bị bộ phận khác che khuất ở tư thế nghỉ (như phần tóc sau gáy hoặc vai dưới giáp), bo tròn đầu nối ở các khớp xoay (vai, khuỷu, gối) gần dạng hình tròn để xoay góc lớn không lộ khe hở, đồng thời dựng nhân vật ở tư thế trung tính với tay chân duỗi thẳng.
<!-- ease:claim id=modular-parts-require-joint-overpaint -->

### 2. Nguyên tắc tách lớp (Layer Separation) & Tách mặt Trước/Sau

Mỗi bộ phận cần chuyển động độc lập phải nằm trên một layer riêng biệt; đặc biệt các phần vừa đi phía trước vừa đi phía sau thân (như áo choàng, tóc dài, khăn quàng) phải tách thành 2 layer trước và sau riêng, và toàn bộ file PSD/PSB phân lớp có thể nạp trực tiếp vào engine để giữ nguyên vị trí setup pose.
<!-- ease:claim id=part-separation-outlines-and-layers -->

### 3. Giữ bộ phận thẳng trục & Dư độ phân giải chống răng cưa

Các bộ phận cần uốn cong nên vẽ thẳng và đặt theo trục ngang/dọc (tránh đặt chéo gây lãng phí diện tích Texture Atlas), đồng thời vẽ ở độ phân giải cao hơn nhẹ so với tỉ lệ hiển thị thực tế (PPU) vì khi bộ phận xoay hoặc co giãn trong game, độ phân giải sát nút sẽ gây răng cưa và vỡ nét.
<!-- ease:claim id=straight-neutral-resolution-and-style-locks -->

Derived:
| Nhóm bộ phận chuẩn | Cách tách & Vẽ bù | Mục đích diễn hoạt |
| :--- | :--- | :--- |
| Đầu + Tóc sau + Biểu cảm | Tách `hair_back` ra sau thân; vẽ tròn phần cổ chìm dưới cằm | Gật/nghiêng đầu, chớp mắt, lắc tóc |
| Thân (`torso`) + Hông (`hip`) | Vẽ đủ vùng vai dưới tay và hông dưới giáp | Nhún thở idle, nghiêng người khi tấn công |
| Tay cầm vũ khí + Vũ khí | Đầu vai bo tròn; giữ viền nét ở cả hai phía vùng giao khớp | Vung vũ khí, giật lùi (recoil), đổi vũ khí theo Hệ |
| Tay phụ / Khiên & Chân | Tách tay/chân trước (`front`) và sau (`back`) riêng layer | Đứng tấn, vung khiên, bước đi |

## Failure Modes (Mandatory)

- **Lộ khe hở trắng/nền ở khớp khi xoay**: Xảy ra khi cắt thẳng từ ảnh nguyên khối mà không vẽ bù phần che khuất và không bo tròn đầu khớp.
- **Mất nét viền hoặc dính khối ở phong cách Anime có outline**: Nếu bỏ viền ở đoạn giao khớp vai/khuỷu, khi xoay góc rộng cẳng tay sẽ bị hòa vào cánh tay trên hoặc hở nét; cần khóa cùng độ dày nét viền và màu ánh sáng (ambient occlusion trung tính) cho mọi bộ phận.
- **Vẽ chi bị cong sẵn hoặc xoay chéo trên canvas**: Khi uốn ngược chiều sẽ méo hình nặng và chiếm diện tích hình chữ nhật lớn bất thường khi đóng gói vào Texture Atlas.
