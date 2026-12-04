---
id: "td-core-design-rules-and-interesting-decisions"
title: "Tower Defense Core Design Rules: Focus, Counterplay & Interesting Decisions"
object_type: "guide"
domain: "td-game-design"
description: "Actionable rules for making Tower Defense genuinely strategic and engaging: focus over stress, total information, time control, interesting tradeoffs, and intransitive vs transitive balance."
when:
  - "designing Tower Defense rules, tower archetypes, enemy counters, economy tradeoffs, or UI controls"
trust_tier: "draft"
version: "1.0.0"
source_attribution:
  - uri: "_evidence/td-flow-261204/sources/fortress-of-doors-td.txt"
    sha256: "ef6355c94e11670cbc50b9c4fc3577724e512ecb69ff3c806b817bab31aa3c92"
  - uri: "_evidence/td-flow-261204/sources/schreiber-flow-decisions.txt"
    sha256: "87dc69434bd79e4a78ee71acd5c550d49e4b61629d2a7c16cbb7b5d39831c336"
  - uri: "_evidence/td-flow-261204/sources/schreiber-intransitive.txt"
    sha256: "d7c5c4d8ea089e9201ac789c9625787948a5eb46cb0509fc843684bdcf98f8b1"
  - uri: "_evidence/td-flow-261204/sources/schreiber-transitive.txt"
    sha256: "991d68585da725ffed3c6cb6a3018c153b644f8b60429b60a60e8b3d575ce96a"
  - uri: "_evidence/td-flow-261204/sources/sirlin-balance.txt"
    sha256: "7801025cde3a5de5a514f2d7392b58481839a3839133eeccc743391b45e936dc"
link_types:
  - link_type: "cites"
    target_id: "td-focus-over-frantic-stress"
  - link_type: "cites"
    target_id: "td-total-information-for-thinking"
  - link_type: "cites"
    target_id: "td-total-time-control-fairness"
  - link_type: "cites"
    target_id: "interesting-decisions-no-dominant-strategy"
  - link_type: "cites"
    target_id: "intransitive-counterplay-mechanics"
  - link_type: "cites"
    target_id: "td-combines-intransitive-and-transitive"
  - link_type: "about"
    target_id: "interesting-decisions-framework"
  - link_type: "about"
    target_id: "td-counterplay-and-economy"
---

## Purpose

Hệ thống hóa các **luật thiết kế cốt lõi (Core Design Rules)** giúp một game Tower Defense đạt độ sâu chiến thuật cao, công bằng và cuốn hút người chơi liên tục đưa ra những quyết định đáng giá.

## When to Use / When NOT

- **ALLOWED**: Dùng làm bộ tiêu chuẩn khi thiết kế hệ thống trụ/Hero, chủng loại quái, hệ thống kinh tế, giao diện thông tin và quyền điều khiển thời gian cho game Tower Defense.
- **NOT ALLOWED**: Không áp dụng máy móc quy tắc "không phản xạ / không thao tác tay" cho các game TD lai hành động casual (như *Plants vs. Zombies*) nếu thiết kế cốt lõi chủ động lấy phản xạ nhặt tài nguyên làm trọng tâm.

## Core Knowledge Content

### 1. Giải phóng sự tập trung để thử thách tư duy (Focus > Frantic Stress)

Khác với RTS đòi hỏi thao tác đa nhiệm tốc độ cao, sức mạnh của Tower Defense nằm ở việc **để người chơi tập trung tối đa (LET them focus)**—hạn chế gánh nặng cuộn bản đồ và nhiễu thị giác—nhờ đó nhà thiết kế có thể đẩy độ khó tư duy chiến thuật lên rất cao mà không làm người chơi hoảng loạn.
<!-- ease:claim id=td-focus-over-frantic-stress -->

### 2. Minh bạch thông tin tuyệt đối (Total Information)

Cung cấp đầy đủ thông tin trạng thái (chỉ số trụ/Hero, tầm đánh, máu & giáp quái, dự báo thành phần wave tiếp theo, con số hiệu ứng cụ thể) giúp trò chơi trở thành bài kiểm tra **TƯ DUY (Thinking)** thay vì bắt người chơi đoán mò hay học thuộc công thức ẩn.
<!-- ease:claim id=td-total-information-for-thinking -->

### 3. Kiểm soát thời gian toàn diện (Total Time Control)

Cho phép người chơi tạm dừng (vẫn xem/ra quyết định được) và tăng tốc (`1x/2x/4x`) vừa giúp loại bỏ cảm giác chờ đợi nhàm chán khi đội hình đã đủ mạnh, vừa cho nhà thiết kế tự do tạo ra các tình huống chiến thuật phức tạp và công bằng hơn.
<!-- ease:claim id=td-total-time-control-fairness -->

### 4. Thiết kế "Quyết định Thú vị" & Chống Chiến thuật Thống trị (Interesting Decisions)

Một quyết định chỉ thực sự cuốn hút khi chứa **sự đánh đổi (tradeoff)** thực sự—chọn lợi ích này đồng nghĩa từ bỏ lợi ích khác (ngắn hạn vs. dài hạn, an toàn vs. rủi ro cao, vị trí này vs. vị trí kia)—và phải có nhiều phương án khả thi thay vì một chiến thuật duy nhất luôn thắng.
<!-- ease:claim id=interesting-decisions-no-dominant-strategy -->

### 5. Kết hợp Khắc chế Vòng tròn (Intransitive) và Đường cong Nâng cấp (Transitive)

- **Intransitive (Khắc chế kiểu Kéo–Búa–Bao):** Quan hệ khắc chế vòng tròn (nổ lan trị bầy đàn, phép/phá giáp trị giáp nặng, làm chậm trị quái nhanh) đóng vai trò "phanh khẩn cấp" ngăn một chiến thuật đơn lẻ thống trị toàn game vì mọi chiến thuật mạnh đều có điểm yếu bị khắc chế.
<!-- ease:claim id=intransitive-counterplay-mechanics -->
- **Transitive (Đường cong chi phí – sức mạnh):** Song song với khắc chế theo chủng loại (intransitive), các trụ trong Tower Defense còn nâng cấp tuyến tính lên phiên bản mạnh hơn với chi phí tài nguyên tăng dần (transitive), tạo nên bài toán quản lý kinh tế giữa **xây rộng** và **xây sâu**.
<!-- ease:claim id=td-combines-intransitive-and-transitive -->

## Failure Modes (Mandatory)

- **Ẩn thông tin sóng quái và chỉ số hiệu ứng:** Buộc người chơi phải thua oan ở lần chơi đầu chỉ để ghi nhớ wave sau có quái gì (chuyển từ *Thinking* sang *Memorization*), đẩy họ vào vùng Anxiety.
- **Một chiến thuật thống trị duy nhất (Dominant Strategy):** Nếu chỉ cần spam 1 loại trụ/đội hình duy nhất là vượt qua mọi màn chơi mà không cần đọc tình huống, mọi lựa chọn còn lại trở nên vô nghĩa và người chơi nhanh chóng rơi vào Boredom.
- **Thiếu nút tăng tốc hoặc không cho suy nghĩ ở Prep Phase:** Gây mệt mỏi ở các wave dễ (Boredom) hoặc bấm nhầm dẫn đến thua không đáng ở wave gấp (Anxiety).
