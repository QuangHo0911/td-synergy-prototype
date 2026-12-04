---
id: "synergy-td-flow-rules-and-map-application"
title: "Applying Flow Channel & TD Design Rules to Synergy TD (10 Maps)"
object_type: "decision-record"
domain: "synergy-td"
description: "Concrete design decisions mapping Flow Channel, Interesting Decisions, Total Information, and Sawtooth Pacing onto Synergy TD's 3x4 Trait matrix, economy/interest loop, and 10-map progression."
when:
  - "designing or balancing Synergy TD's 10 maps, wave hpScale, shop economy, or trait counterplay"
trust_tier: "draft"
version: "1.0.0"
source_attribution:
  - uri: "_evidence/td-flow-261204/sources/jenova-chen-flow-intro.txt"
    sha256: "39c0140a3df680935f75e958ea0d269ab188d8547876327334d8fcce6675d35d"
  - uri: "_evidence/td-flow-261204/sources/jenova-chen-flow-design.txt"
    sha256: "3d5d6fe92467dfa444e91eb72433fdb0d1a7e1b267e938abeeb7226c7bb9b520"
  - uri: "_evidence/td-flow-261204/sources/fortress-of-doors-td.txt"
    sha256: "ef6355c94e11670cbc50b9c4fc3577724e512ecb69ff3c806b817bab31aa3c92"
  - uri: "_evidence/td-flow-261204/sources/schreiber-intransitive.txt"
    sha256: "d7c5c4d8ea089e9201ac789c9625787948a5eb46cb0509fc843684bdcf98f8b1"
  - uri: "_evidence/td-flow-261204/sources/level-design-book-pacing.txt"
    sha256: "a6c98b8c71ba30e89943b93e6bfd31bffcf2c30bb2b1f2b1e06e140a613e59e4"
link_types:
  - link_type: "cites"
    target_id: "flow-channel-challenge-skill-balance"
  - link_type: "cites"
    target_id: "player-centric-dda-embedded-choices"
  - link_type: "cites"
    target_id: "td-total-information-for-thinking"
  - link_type: "cites"
    target_id: "intransitive-counterplay-mechanics"
  - link_type: "cites"
    target_id: "sawtooth-pacing-tension-and-release"
  - link_type: "about"
    target_id: "csikszentmihalyi-flow-channel"
  - link_type: "about"
    target_id: "jenova-chen-game-flow"
  - link_type: "about"
    target_id: "td-counterplay-and-economy"
  - link_type: "about"
    target_id: "sawtooth-pacing-curve"
  - link_type: "depends-on"
    target_id: "flow-channel-and-dynamic-difficulty"
  - link_type: "depends-on"
    target_id: "td-core-design-rules-and-interesting-decisions"
  - link_type: "depends-on"
    target_id: "difficulty-curves-pacing-and-failure-modes"
---

## Purpose

Chuyển hóa trực tiếp các quy luật **Flow Channel**, **Player-Centric DDA**, **Total Information**, **Intransitive Counterplay** và **Sawtooth Pacing** thành quyết định thiết kế áp dụng cho **Synergy TD** (12 Hero, 3 Tộc × 4 Hệ, 10 Màn chơi chia 4 Biomes).

## When to Use / When NOT

- **ALLOWED**: Dùng làm kim chỉ nam khi thiết kế chi tiết Map 2 → Map 10, tinh chỉnh thông số `hpScale`, cân bằng kinh tế Shop/Lãi suất, và kiểm tra UX trong `/Users/apple/game-builder`.
- **NOT ALLOWED**: Không phá vỡ các luật lõi đã khóa trong `docs/GDD.md` (khóa chết vị trí trên map, giới hạn theo số ô bản đồ, auto-merge 3 bản sao, miễn phí không ads/IAP).

## Core Knowledge Content

### 1. Giữ người chơi trong Kênh Flow (A1 → A4) qua 10 Màn chơi

Mọi bản đồ và kịch bản wave của Synergy TD phải giữ cân bằng giữa **kỹ năng học được** và **độ khó tăng dần**, tránh để người chơi bị tụt sang Boredom (vì lặp lại y hệt Map 1) hay văng sang Anxiety (vì quái tăng máu đột ngột không có lời giải chiến thuật).
<!-- ease:claim id=flow-channel-challenge-skill-balance -->

### 2. Nhúng Player-Centric DDA vào cơ chế Kinh tế & Chấm sao

Thay vì tự động chỉnh ngầm máu quái, Synergy TD nhúng cơ chế tự điều chỉnh độ khó trực tiếp vào lựa chọn của người chơi: người chơi muốn an toàn có thể xả vàng sớm và chấp nhận qua màn **1★–2★**, còn người chơi kỹ năng cao có thể **tích mốc 10g–30g ăn lãi (tham lam rủi ro cao)** để săn đội hình 3★ và chinh phục **3★ hoàn hảo (≥18/20 HP)**.
<!-- ease:claim id=player-centric-dda-embedded-choices -->

### 3. Minh bạch Thông tin ở Prep Phase & Chống Bẫy Lock-and-Key

Bản đồ cố định không cuộn, hiển thị sẵn **dự báo thành phần wave kế tiếp**, vòng tầm đánh và bảng chỉ số thực tế sau buff để mọi nước đi đều là bài toán tư duy có căn cứ thay vì đoán mò.
<!-- ease:claim id=td-total-information-for-thinking -->

Bộ 12 Hero (3 Tộc × 4 Hệ) giữ quy mô gọn để tránh bội thực và tạo mạng lưới **khắc chế vòng tròn (intransitive)** đa phương án thay vì Lock-and-Key: Bầy Đàn (Swarm) bị khắc chế bởi cả Băng, Lôi lẫn Pháo Thủ; Giáp Nặng (Armored) bị khắc chế bởi cả Pháp Sư, Hỏa lẫn Hộ Vệ; còn Hộ Vệ tầm ngắn (Warden) được bù trừ bất lợi tầm đánh bằng AoE cận chiến, hào quang giảm 25% giáp và xung kích trói chân 1.5s đặt tại các khúc cua chữ S.
<!-- ease:claim id=intransitive-counterplay-mechanics -->

### 4. Áp dụng Sawtooth Pacing & Teach–Test–Twist cho 4 Biomes (10 Maps)

Mỗi bản đồ xen kẽ rõ rệt pha nghỉ tư duy (**Prep Phase**) với cao trào chiến đấu (**Combat Phase**), và trong chuỗi wave phải có nhịp căng–nghỉ (2 wave khởi động → wave kiểm tra khắc chế → wave thở/tích tiền → Mini-Boss → cao trào Boss cuối) thay vì ép căng thẳng liên tục.
<!-- ease:claim id=sawtooth-pacing-tension-and-release -->

Decision:
| Cụm Map (Biome) | Vai trò trong Chu kỳ Flow | Đòn bẩy biến đổi (Twist) |
| :--- | :--- | :--- |
| **Map 1–3** *(Thung Lũng Cỏ)* | **Teach** (A1 → A4 sơ cấp) | 1 đường chữ S, 6 ô; dạy lần lượt Shop/Merge, Swarm, Armored và Boss. |
| **Map 4–6** *(Đỉnh Băng Giá)* | **Test + Spatial Twist** | 2 cổng Spawn hoặc ngã rẽ hội tụ, 6–7 ô; buộc chọn chia hỏa lực hay gom AoE ở giao điểm. |
| **Map 7–9** *(Hầm Mỏ Dung Nham)* | **Economy Twist** | Bóp giới hạn xuống 5–6 ô trên đường ngắn/khúc cua gấp; ép tích lãi & ghép 2★–3★ sớm. |
| **Map 10** *(Thành Cổ Sấm Sét)* | **Mastery Climax** | 2 cổng Spawn, 8 ô mở khóa tổ hợp mốc cao (4 Tộc + 3 Hệ), nhiều đợt Boss có nhịp nghỉ xen giữa. |

## Failure Modes (Mandatory)

- **Tăng độ khó Map 2–10 chỉ bằng nhân `hpScale`:** Biến các màn sau thành bản sao kéo dài gây Boredom thay vì mở ra bài toán địa hình và kinh tế mới.
- **Shop RNG gây thua oan không cứu được ở Wave 1–3:** Nếu người chơi roll xui mà không có đủ Hero 1g giá rẻ hoặc thiếu nút Khóa Shop / bán Bench hoàn 100%, họ sẽ rơi ngay vào Anxiety ở đầu trận.
- **Hộ Vệ (Warden) yếu hơn Xạ Thủ ở mọi ô:** Nếu đặt ô xây dựng quá xa khúc cua hoặc sát thương/phá giáp của Hộ Vệ quá thấp, tầm đánh vượt trội của Xạ Thủ sẽ vô hiệu hóa toàn bộ Hệ Hộ Vệ.
