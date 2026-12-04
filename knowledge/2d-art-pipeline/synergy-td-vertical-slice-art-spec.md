---
id: "synergy-td-vertical-slice-art-spec"
title: "Synergy TD Vertical Slice 2D Anime Chibi Art Spec"
object_type: "decision-record"
domain: "synergy-td"
description: "Lock the lean 2D Anime Chibi asset spec and Phaser 4 integration decisions for Synergy TD Map 1 Vertical Slice."
when:
  - "producing Vertical Slice assets for Synergy TD in Phaser 4"
trust_tier: "draft"
version: "1.0.0"
source_attribution:
  - uri: "_evidence/art-pipeline-261203/sources/synergy-td-stack-verify.txt"
    sha256: "80564939468064e82069f9e0a54f17a41673a916e6f5bde6037f06afef379063"
  - uri: "_evidence/art-pipeline-261203/sources/neverknights-silhouette-readability.txt"
    sha256: "ae4616900fbb74c048d07c1e462a0280f0cd05a2b66c07cc376b7aef0f955886"
  - uri: "_evidence/art-pipeline-261203/sources/codeandweb-phaser-spritesheets.txt"
    sha256: "340e1d73f18ed4b868580820be3dcdd31274ed8adc793644aafe7f0a9cb62129"
  - uri: "_evidence/art-pipeline-261203/sources/phaser-docs-textures.txt"
    sha256: "53d6091081ee18b160344377021bef304f7680e585c7e0b1aa8c7e31efa1d4f3"
link_types:
  - link_type: "cites"
    target_id: "synergy-td-phaser4-stack-verified"
  - link_type: "cites"
    target_id: "silhouette-readability-top-down"
  - link_type: "cites"
    target_id: "value-contrast-environment-separation"
  - link_type: "cites"
    target_id: "phaser-safe-atlas-limits"
  - link_type: "about"
    target_id: "phaser-4"
  - link_type: "about"
    target_id: "texture-packer"
  - link_type: "about"
    target_id: "valve-dota2-art-guide"
  - link_type: "depends-on"
    target_id: "art-direction-readability"
  - link_type: "depends-on"
    target_id: "animation-pipeline-comparison"
  - link_type: "depends-on"
    target_id: "webgl-atlas-optimization"
---

## Purpose

Khóa bản thiết kế kỹ thuật đồ họa (Asset Spec) tinh gọn cho Vertical Slice (Map 1) của dự án Synergy TD theo phong cách 2D Anime Chibi trên Phaser 4.

## When to Use / When NOT

- **ALLOWED**: Dùng làm quy chuẩn sản xuất và tích hợp trực tiếp khi thay thế bản Greybox của dự án Synergy TD (`/Users/apple/game-builder`) sang Vertical Slice.
- **NOT ALLOWED**: Không dùng làm đặc tả cuối cho các bản mở rộng nhiều map hoặc chế độ 3D về sau khi chưa rà soát lại ngân sách VRAM.

## Core Knowledge Content

### 1. Xác nhận Stack kỹ thuật của dự án Synergy TD

Kiểm tra thực thi trực tiếp trên `package.json` xác nhận dự án `td-synergy-prototype` (v0.1.0) đang chạy trên Phaser `^4.2.1` và Vite `^6.2.0`.
<!-- ease:claim id=synergy-td-phaser4-stack-verified -->

### 2. Áp dụng nguyên tắc Readability & Value Contrast cho Anime Chibi TD

Toàn bộ 12 Hero Anime Chibi phải có silhouette riêng biệt theo Hệ (vũ khí to nổi bật tách khỏi thân) để đọc ngay ở kích thước hiển thị ~58–68px trên bản đồ.
<!-- ease:claim id=silhouette-readability-top-down -->

Nền Map 1 (thung lũng cỏ/đá) giữ tông trầm và độ bão hòa thấp, trong khi Hero dùng tông tươi theo Tộc (Hỏa/Băng/Lôi) kết hợp đổ sáng từ chân lên đầu/vũ khí và Quái dùng tông tối/lạnh để tách bạch hoàn toàn khỏi nền.
<!-- ease:claim id=value-contrast-environment-separation -->

### 3. Quy chuẩn Texture Atlas cho WebGL trên Phaser 4

Các bộ sprite (heroes, enemies, vfx) được đóng gói vào Texture Atlas có kích thước tối đa 2048×2048px (an toàn trên cả mobile lẫn desktop) kèm nén tối ưu dung lượng tải web.
<!-- ease:claim id=phaser-safe-atlas-limits -->

Decision:
| Hạng mục Asset | Quy chuẩn nguồn | Hiển thị / Kỹ thuật áp dụng trên Phaser 4 |
| :--- | :--- | :--- |
| 12 Hero Anime Chibi | 256×256px (PNG/WebP nền trong suốt, đầu tỉ lệ 1:2, viền tối rõ) | Hiển thị ~58–68px (nét trên Retina) + tái sử dụng làm portrait cho thẻ Shop & Bench; dùng chung sprite cho 1★/2★/3★ kèm tăng scale nhẹ & vòng hào quang (2★ bạc/xanh, 3★ vàng + hạt sáng) |
| 4 Quái (Grunt, Swarm, Armored, Boss) | 128×128px (Boss 256×256px), tông tối/lạnh | Tách atlas `enemies.atlas`, thêm bóng tròn dưới chân (`Shadow`) để bám đất |
| 1 Nền bản đồ (Map 1) | 860×540px hoặc 1720×1080px (@2x) | Tông trầm ít bão hòa, đường chữ S khớp tọa độ waypoints hiện tại + 6 bệ đá `BuildSlot` |
| Diễn hoạt & VFX | Hybrid: 1–2 tư thế (hoặc 4 frame) + Phaser Tweens & Particle | Nhún thở, squash-and-stretch khi đánh, đạn Hỏa/Băng/Lôi/Pháo + vòng nổ |

## Failure Modes (Mandatory)

- **Vẽ lại 3 bộ sprite riêng cho cấp 1★ / 2★ / 3★**: Làm tăng gấp 3 lần khối lượng vẽ và dung lượng atlas cho Vertical Slice; giải quyết bằng scale + vòng hào quang dưới chân và hạt sáng.
- **Quên kiểm tra ở Zoom 100% trong combat đông quái**: Nếu hiệu ứng VFX/Particle quá dày hoặc quá sáng che mất silhouette Hero/Quái, người chơi không đọc được trạng thái trận đấu.
- **Nhân vật trôi lơ lửng trên nền Map**: Không vẽ bóng tròn (drop shadow) dưới chân khiến sprite bị tách rời khỏi mặt đất khi di chuyển trên đường mòn.
