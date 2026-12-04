---
id: "synergy-td-chibi-part-pipeline-spec"
title: "Synergy TD Anime Chibi Modular Part & Animation Spec"
object_type: "decision-record"
domain: "synergy-td"
description: "Lock the lean modular body-part breakdown and shallow Phaser 4 Container + Tween animation architecture for Synergy TD's 12 Anime Chibi heroes."
when:
  - "building modular Anime Chibi hero sprites and part-level animations in Synergy TD"
trust_tier: "draft"
version: "1.0.0"
source_attribution:
  - uri: "_evidence/modular-sprite-261203/sources/synergy-td-hero-matrix.txt"
    sha256: "1512d2f9019ea1c21bb1bb1b25756bc1f068db93004ad880e7039eec4c818320"
  - uri: "_evidence/modular-sprite-261203/sources/spine-cut-assets-blog.txt"
    sha256: "652a24607628a680bbcd0f3438d6db6a10cb597ef123ba5e7aee3574b65ba540"
  - uri: "_evidence/modular-sprite-261203/sources/phaser-docs-container.txt"
    sha256: "1be9413dedff0297d461fa4150cae41fbf8dda2a2db2c6028b8d3dc8a45a9d21"
  - uri: "_evidence/modular-sprite-261203/sources/phaser-docs-tweens.txt"
    sha256: "645fdb22da3b6c155373f08cfeecee6fece74625353351ed78a882508f4a97b1"
link_types:
  - link_type: "cites"
    target_id: "synergy-td-modular-hero-matrix-verified"
  - link_type: "cites"
    target_id: "modular-parts-require-joint-overpaint"
  - link_type: "cites"
    target_id: "phaser-tweens-and-layered-part-animation"
  - link_type: "cites"
    target_id: "phaser-nested-container-overhead-failure-mode"
  - link_type: "about"
    target_id: "phaser-4"
  - link_type: "about"
    target_id: "cutout-rig-standard"
  - link_type: "depends-on"
    target_id: "modular-part-anatomy-and-painting"
  - link_type: "depends-on"
    target_id: "rigging-pivots-hierarchy-and-draw-order"
  - link_type: "depends-on"
    target_id: "part-animation-tooling-comparison"
---

## Purpose

Khóa quy chuẩn tách bộ phận và diễn hoạt từng bộ phận cho 12 Hero Anime Chibi của Synergy TD trên Phaser 4 sao cho vừa tái sử dụng được cấu trúc 3 Tộc × 4 Hệ, vừa giữ hiệu năng WebGL mượt mà không cần runtime plugin nặng.

## When to Use / When NOT

- **ALLOWED**: Dùng trực tiếp khi dựng asset bộ phận rời (modular sprites) và viết controller animation cho Hero/Boss trong `/Users/apple/game-builder`.
- **NOT ALLOWED**: Không áp dụng để dựng rig 15–20 xương phức tạp cho các quái Swarm nhỏ di chuyển hàng chục con cùng lúc (quái nhỏ nên dùng 1 sprite nguyên khối + Phaser Tweens hoặc Sprite Sheet 2–4 frame).

## Core Knowledge Content

### 1. Cấu trúc Ma trận 12 Hero (3 Tộc × 4 Hệ) hỗ trợ Modular Parts

Kiểm chứng trực tiếp từ `src/data/heroes.data.ts` xác nhận Synergy TD có đúng 12 Hero chia đều theo 3 Tộc (`pyro`, `frost`, `volt`) và 4 Hệ (`marksman`, `mage`, `artillery`, `warden`), cho phép chuẩn hóa bộ khung dáng & vị trí khớp theo 4 Hệ và đổi bảng màu/phụ kiện theo 3 Tộc.
<!-- ease:claim id=synergy-td-modular-hero-matrix-verified -->

### 2. Chuẩn vẽ bộ phận cho Chibi (Vẽ bù khớp + Giữ thẳng trục)

Mỗi bộ phận rời của Hero Anime Chibi (đầu, thân, tay cầm vũ khí, tay phụ/khiên, vũ khí/pháo, phụ kiện sau lưng) phải được vẽ bù phần bị che khuất và bo tròn vùng khớp xoay ở vai/cổ để khi nhún thở, xoay ngắm bắn hoặc giật lùi không bao giờ lộ khe hở.
<!-- ease:claim id=modular-parts-require-joint-overpaint -->

### 3. Kiến trúc Diễn hoạt bằng Phaser 4 Tweens trên Container phẳng

Thay vì lồng nhiều tầng Container gây đội chi phí transform và phá depth sorting trong Phaser, mỗi Hero trên bản đồ chỉ dùng **1 `Phaser.GameObjects.Container` gốc duy nhất (nông 1 cấp)** chứa 5–6 sprite bộ phận cùng chung Texture Atlas `heroes.atlas`.
<!-- ease:claim id=phaser-nested-container-overhead-failure-mode -->

Các chuyển động theo bộ phận (thân nhún thở, đầu gật nhẹ, tay vũ khí xoay ngắm mục tiêu và giật lùi khi bắn, áo choàng/hào quang nhấp nhô) được điều phối song song bằng `Phaser.Tweens` độc lập cho từng bộ phận.
<!-- ease:claim id=phaser-tweens-and-layered-part-animation -->

Decision:
| Lớp Draw Order (từ dưới lên) | Tên bộ phận (`frame`) | Tâm xoay (`origin`) | Diễn hoạt Phaser Tweens áp dụng |
| :--- | :--- | :--- | :--- |
| 0 | `shadow` + `aura_2star/3star` | `(0.5, 0.5)` | Xoay chậm / nhịp scale nhẹ cho Hero 2★ & 3★ |
| 1 | `back_cloak_or_hair` (tùy chọn) | `(0.5, 0.15)` | Đung đưa `angle` ±4° lệch pha với thân (secondary motion) |
| 2 | `body` (thân + chân gắn gọn Chibi) | `(0.5, 0.9)` | Nhún thở idle `scaleY: 0.96 ↔ 1.03` (yoyo, `Sine.easeInOut`) |
| 3 | `head` (đầu tỉ lệ 1:2) | `(0.5, 0.85)` | Nhấp nhô `y` ±2px + nghiêng nhẹ khi đánh |
| 4 | `offhand` (khiên / cầu phép) | `(0.5, 0.5)` | Đưa ra trước khi Warden đánh hoặc Mage niệm phép |
| 5 | `weapon_arm` (tay cầm cung/nỏ/gậy/pháo) | `(0.25, 0.5)` tại khớp vai | Xoay nhẹ hướng mục tiêu + giật lùi (`recoil`) & hồi vị khi bắn |

## Failure Modes (Mandatory)

- **Lồng Container con cho từng khớp vai/khuỷu/bàn tay trên 6 Hero + 40 Quái**: Đẩy cao chi phí tính ma trận transform mỗi frame trong Phaser WebGL; luôn giữ cấu trúc Container phẳng 1 cấp và dùng tọa độ offset tính theo tâm khớp.
- **Quên tắt `visible` khi ẩn phụ kiện/hào quang (chỉ set `alpha = 0`)**: Gây lãng phí draw call & fill-rate; luôn dùng `setVisible(false)` cho hào quang 2★/3★ hoặc bộ phận không dùng.
- **Vẽ vũ khí liền khối vào thân**: Mất khả năng làm hiệu ứng giật lùi (recoil) khi Xạ Thủ/Pháo Thủ khai hỏa hoặc xoay trượng khi Pháp Sư tung chiêu.
