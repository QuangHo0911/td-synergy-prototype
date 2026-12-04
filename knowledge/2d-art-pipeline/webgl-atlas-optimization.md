---
id: "webgl-atlas-optimization"
title: "WebGL Texture Atlas Packing & Phaser Preload Integration"
object_type: "guide"
domain: "game-art-pipeline"
description: "Pack 2D sprites into safe WebGL texture atlases with trim, padding, extrude, compression, and Phaser BootScene preloading."
when:
  - "exporting 2D sprites for Phaser WebGL games"
  - "fixing sprite bleeding, slow startup loads, or ETC2 alpha artifacts"
trust_tier: "draft"
version: "1.0.0"
source_attribution:
  - uri: "_evidence/art-pipeline-261203/sources/unity-sprite-atlas.txt"
    sha256: "d4f6a21f70564d002886a78b765d192d54cb3f8e7dbe1cd90d9a7ec226e0370d"
  - uri: "_evidence/art-pipeline-261203/sources/codeandweb-phaser-spritesheets.txt"
    sha256: "340e1d73f18ed4b868580820be3dcdd31274ed8adc793644aafe7f0a9cb62129"
  - uri: "_evidence/art-pipeline-261203/sources/codeandweb-texture-settings.txt"
    sha256: "565f08834358a0cfa35ab46bd7764f3f495542a56c9c8db3c2f7ac9e49514f27"
  - uri: "_evidence/art-pipeline-261203/sources/phaser-docs-textures.txt"
    sha256: "53d6091081ee18b160344377021bef304f7680e585c7e0b1aa8c7e31efa1d4f3"
  - uri: "_evidence/art-pipeline-261203/sources/phaser-docs-loader.txt"
    sha256: "c6d83bacd0283f9e1678a622ff62af47af630f73c27a77f4993df259bb6b1b41"
link_types:
  - link_type: "cites"
    target_id: "texture-atlas-reduces-draw-calls"
  - link_type: "cites"
    target_id: "atlas-padding-prevents-bleeding"
  - link_type: "cites"
    target_id: "phaser-safe-atlas-limits"
  - link_type: "cites"
    target_id: "phaser-boot-scene-preload-progress"
  - link_type: "cites"
    target_id: "etc2-alpha-blending-failure-mode"
  - link_type: "about"
    target_id: "texture-packer"
  - link_type: "about"
    target_id: "phaser-4"
---

## Purpose

Hướng dẫn đóng gói Sprite thành Texture Atlas đạt chuẩn WebGL (Trim, Padding, Extrude, giới hạn kích thước, nén dung lượng) và nạp qua BootScene trong Phaser.

## When to Use / When NOT

- **ALLOWED**: Dùng ở Giai đoạn 4 (Export & Optimization) và Giai đoạn 5 (Engine Integration) khi đưa tài nguyên 2D vào Phaser WebGL.
- **NOT ALLOWED**: Không áp dụng cho ảnh nền khổ rất lớn độc lập không nên nhét chung atlas với sprite lặp lại nhiều lần.

## Core Knowledge Content

### 1. Gom Texture Atlas để giảm Draw Calls & HTTP Requests

Gộp nhiều sprite rời thành một Texture Atlas duy nhất cho phép GPU dựng toàn bộ sprite trong cùng atlas với số lần đổi texture (draw call) tối thiểu và giảm mạnh số lượng HTTP request khi tải game web.
<!-- ease:claim id=texture-atlas-reduces-draw-calls -->

### 2. Chống lỗi lem viền (Texture Bleeding) bằng Padding & Extrude

Khi đóng gói atlas cho OpenGL/WebGL, cần đặt Shape Padding tối thiểu 2px giữa các sprite để tránh GPU lấy nhầm pixel từ sprite kế cận, đồng thời bật Extrude để lặp lại viền pixel ngoài cùng mà không làm đổi kích thước sprite, loại bỏ hiện tượng nhấp nháy cạnh khi scale hoặc di chuyển lẻ pixel.
<!-- ease:claim id=atlas-padding-prevents-bleeding -->

### 3. Giới hạn kích thước Atlas an toàn & Tối ưu dung lượng tải

Kích thước texture tối đa phụ thuộc phần cứng thiết bị (kiểm tra qua `renderer.getMaxTextureSize()`), với ngưỡng an toàn là 2048px cho mobile và 4096px cho desktop; kết hợp tối ưu nén như PNG-8 indexed trên TexturePacker giúp giảm tới 70% dung lượng (ví dụ từ 390kb xuống 115kb) mà giữ gần nguyên chất lượng hiển thị.
<!-- ease:claim id=phaser-safe-atlas-limits -->

### 4. Preload trong BootScene & Thanh tiến trình tải

Hệ thống Loader của Phaser phát ra các sự kiện theo dõi tiến độ tải file (hoàn tất, lỗi, phần trăm tiến trình) để dựng thanh loading bar trong BootScene trước khi chuyển sang màn chơi chính.
<!-- ease:claim id=phaser-boot-scene-preload-progress -->

### 5. Lưu ý kỹ thuật khi dùng Texture nén ETC2 trong Phaser

Texture nén ETC2 có lỗi hiển thị pixel bán trong suốt trong Phaser vì đặc tả WebGL bỏ qua cờ `UNPACK_PREMULTIPLY_ALPHA_WEBGL` trên compressed texture trong khi blend mode mặc định của Phaser giả định premultiplied alpha.
<!-- ease:claim id=etc2-alpha-blending-failure-mode -->

## Failure Modes (Mandatory)

- **Texture Bleeding / Đường viền lạ quanh sprite**: Xảy ra khi đóng gói atlas với `padding = 0` và không bật `extrude`. Khắc phục bằng `--padding 2 --extrude 1 --trim-mode Trim`.
- **Tràn giới hạn VRAM / đen hình trên thiết bị di động**: Tạo atlas 4096×4096 hoặc 8192×8192 trên GPU mobile chỉ hỗ trợ tối đa 2048×2048 sẽ gây lỗi render; luôn giữ mỗi trang atlas ≤ 2048×2048 (hoặc dùng MultiAtlas).
- **Quầng màu sai ở pixel bán trong suốt khi bật ETC2**: Bắt buộc ghi đè blend mode sang straight-alpha hoặc dùng WebP/PNG-8 cho Web game nếu chưa cần GPU compressed texture KTX.
