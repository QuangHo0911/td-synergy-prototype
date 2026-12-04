---
id: "difficulty-curves-pacing-and-failure-modes"
title: "Tower Defense Pacing Curves, Wave Rhythm & Design Failure Modes"
object_type: "guide"
domain: "td-game-design"
description: "How to structure tension-and-release pacing (sawtooth curves, teach-test-twist) and avoid classic TD Flow-breakers (lock-and-key enemies, range dominance, tower bloat, static difficulty)."
when:
  - "planning wave sequences, multi-map difficulty curves, or auditing TD mechanics for frustration and boredom traps"
trust_tier: "draft"
version: "1.0.0"
source_attribution:
  - uri: "_evidence/td-flow-261204/sources/level-design-book-pacing.txt"
    sha256: "a6c98b8c71ba30e89943b93e6bfd31bffcf2c30bb2b1f2b1e06e140a613e59e4"
  - uri: "_evidence/td-flow-261204/sources/fortress-of-doors-td.txt"
    sha256: "ef6355c94e11670cbc50b9c4fc3577724e512ecb69ff3c806b817bab31aa3c92"
  - uri: "_evidence/td-flow-261204/sources/schreiber-flow-decisions.txt"
    sha256: "87dc69434bd79e4a78ee71acd5c550d49e4b61629d2a7c16cbb7b5d39831c336"
link_types:
  - link_type: "cites"
    target_id: "sawtooth-pacing-tension-and-release"
  - link_type: "cites"
    target_id: "td-teach-test-twist-pacing"
  - link_type: "cites"
    target_id: "fm-uninteresting-decisions-waste-time"
  - link_type: "cites"
    target_id: "fm-td-lock-and-key-enemies"
  - link_type: "cites"
    target_id: "fm-td-range-dominance-weak-melee"
  - link_type: "cites"
    target_id: "fm-td-pointless-tower-bloat"
  - link_type: "about"
    target_id: "sawtooth-pacing-curve"
  - link_type: "about"
    target_id: "td-counterplay-and-economy"
---

## Purpose

Hướng dẫn thiết kế **nhịp điệu căng–nghỉ (Sawtooth Pacing)**, cấu trúc học–kiểm tra–biến tấu (**Teach–Test–Twist**) qua từng wave và từng màn chơi, đồng thời điểm mặt 4 cái bẫy phổ biến nhất làm gãy trạng thái Flow trong game Tower Defense.

## When to Use / When NOT

- **ALLOWED**: Dùng khi thiết kế kịch bản từng wave trong một màn, sắp xếp đường cong độ khó qua nhiều màn/biomes, hoặc rà soát lý do vì sao một màn TD bị người chơi bỏ dở.
- **NOT ALLOWED**: Không biến cấu trúc pacing thành đường thẳng tăng dần đơn điệu (mỗi wave chỉ nhân thêm % máu quái mà không đổi nhịp hay cấu trúc chiến thuật).

## Core Knowledge Content

### 1. Nhịp điệu Căng – Nghỉ (Sawtooth Pacing: Tension & Release)

Con người sẽ nhanh chóng bị "lì cảm giác" nếu cường độ căng thẳng bị kéo dài liên tục. Vì vậy, thiết kế màn chơi cần xen kẽ **đỉnh cao trào (high intensity)** với **khoảng nghỉ hồi phục (downtime / palette cleanser)**—chẳng hạn nhịp nghỉ Prep Phase giữa các wave hoặc một wave nhẹ để người chơi thu hoạch vàng/nâng cấp ngay trước đợt Boss.
<!-- ease:claim id=sawtooth-pacing-tension-and-release -->

### 2. Chu kỳ Học – Kiểm tra – Biến tấu (Teach → Test → Twist)

Đối với các game nặng về đối đầu chiến thuật theo từng đợt (encounter-heavy), nên thiết kế từng tình huống đối đầu độc lập rồi sắp xếp theo mô thức **Teach → Test → Twist**: giới thiệu 1 loại quái hoặc địa hình mới ở quy mô an toàn (*Teach*), kiểm tra khả năng ứng dụng ở áp lực cao hơn (*Test*), rồi kết hợp nhiều yếu tố xung khắc như Bầy đàn + Giáp nặng hoặc 2 cổng Spawn hội tụ (*Twist*) để buộc người chơi sáng tạo lại bố cục.
<!-- ease:claim id=td-teach-test-twist-pacing -->

## Failure Modes (Mandatory)

- **Quyết định Vô nghĩa / Hiển nhiên / Mù quáng (Uninteresting Decisions):** Các lựa chọn không ảnh hưởng kết quả (meaningless), luôn có 1 đáp án đúng tuyệt đối (obvious), hoặc thiếu thông tin nên thành đoán mò (blind) đều làm lãng phí thời gian của người chơi và phá hủy Flow.
<!-- ease:claim id=fm-uninteresting-decisions-waste-time -->
- **Quái "Ổ khóa & Chìa khóa" (Lock-and-Key Enemies):** Quái miễn nhiễm hoàn toàn mọi đòn đánh trừ đúng 1 loại trụ duy nhất (điển hình là quái bay chỉ trụ phòng không bắn được) biến game thành "bài kiểm tra nộp thuế tiền" cứng nhắc, tước đi khả năng xoay xở sáng tạo của người chơi. Thay vào đó, mọi quái khó (như Giáp Nặng) phải có **từ 2–3 cách xử lý khác nhau** (VD: sát thương phép, thiêu đốt, phá giáp, hoặc chí mạng xuyên giáp).
<!-- ease:claim id=fm-td-lock-and-key-enemies -->
- **Trụ Tầm xa Áp đảo làm phế Trụ Cận chiến (Range Dominance):** Chỉ số **Tầm đánh (Range)** tự nó giải quyết đồng thời cả độ phủ bản đồ lẫn thời gian bắn liên tục (uptime DPS). Nếu không bù đắp mạnh cho trụ tầm ngắn bằng sát thương bùng nổ, AoE dày, phá giáp hoặc khống chế (CC), người chơi sẽ bỏ qua hoàn toàn nhóm cận chiến.
<!-- ease:claim id=fm-td-range-dominance-weak-melee -->
- **Bội thực Chủng loại Trụ (Pointless Tower Bloat):** Nhồi nhét quá nhiều loại trụ (VD: 24+ loại) gần như chắc chắn khiến một nửa bị lép vế hoàn toàn hoặc co lại thành trụ chuyên dụng cực hẹp (dẫn ngược về bẫy Lock-and-Key). Hãy giữ số lượng đơn vị gọn, mỗi đơn vị có vai trò rõ ràng và khác biệt.
<!-- ease:claim id=fm-td-pointless-tower-bloat -->
