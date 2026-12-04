---
id: "rigging-pivots-hierarchy-and-draw-order"
title: "Part Rigging: Pivots, Parent-Child Hierarchy, Draw Order & Mesh Weights"
object_type: "guide"
domain: "sprite-animation-pipeline"
description: "Rig modular 2D sprite parts using hip-rooted hierarchies, joint pivots, decoupled draw order, runtime part swapping, and lean weighted meshes."
when:
  - "assembling modular 2D character parts into a skeletal rig or hierarchical container"
  - "configuring draw order, swapping weapons/expressions, or bending hair and cloaks"
trust_tier: "draft"
version: "1.0.0"
source_attribution:
  - uri: "_evidence/modular-sprite-261203/sources/spine-bones-guide.txt"
    sha256: "7032a858e040496cf005513ff6fb0d5a87d7eb2ff5f473490726210decfce624"
  - uri: "_evidence/modular-sprite-261203/sources/spine-meshes-guide.txt"
    sha256: "a3beca358b71decf5912f45d7a9914512a4c435a09a91250b8a76fcd1ddadd9a"
  - uri: "_evidence/modular-sprite-261203/sources/godot-cutout-animation.txt"
    sha256: "5aa6a3ff52889378b8e051e2199071f58e0e5cd08925577515c0f7e23d0ca0c6"
  - uri: "_evidence/modular-sprite-261203/sources/godot-2d-skeletons.txt"
    sha256: "1dca87ff67f955731d195697acb2eacfbc5d0db2876c6bec6a33904a4c6a35ef"
  - uri: "_evidence/modular-sprite-261203/sources/unity-2d-sprite-swap.txt"
    sha256: "6ada6e26d7bf1b2912182350bb121c775bfe6da08cda2f6554533d64297c416a"
  - uri: "_evidence/modular-sprite-261203/sources/unity-learn-animate-2d.txt"
    sha256: "a4877f1bee43455fcf324f02abadae647a86a646e19732b67c85dca0508435a7"
  - uri: "_evidence/modular-sprite-261203/sources/phaser-docs-container.txt"
    sha256: "1be9413dedff0297d461fa4150cae41fbf8dda2a2db2c6028b8d3dc8a45a9d21"
link_types:
  - link_type: "cites"
    target_id: "parent-child-hierarchy-drives-limbs"
  - link_type: "cites"
    target_id: "pivot-placement-controls-natural-rotation"
  - link_type: "cites"
    target_id: "draw-order-and-attachment-swapping"
  - link_type: "cites"
    target_id: "mesh-weights-prevent-rigid-cutout-seams"
  - link_type: "cites"
    target_id: "mesh-vertex-budget-optimization"
  - link_type: "about"
    target_id: "cutout-rig-standard"
  - link_type: "about"
    target_id: "spine-2d"
  - link_type: "about"
    target_id: "unity-2d-animation"
  - link_type: "about"
    target_id: "phaser-4"
  - link_type: "depends-on"
    target_id: "modular-part-anatomy-and-painting"
---

## Purpose

Hướng dẫn lắp ráp các bộ phận sprite 2D thành hệ thống khớp hoàn chỉnh gồm cây phân cấp cha-con, tâm xoay (pivot), thứ tự lớp vẽ (draw order), hoán đổi bộ phận và lưới biến dạng (mesh weights).

## When to Use / When NOT

- **ALLOWED**: Dùng khi rig nhân vật 2D trong Spine, Godot, Unity 2D Animation hoặc lắp ráp cây Container trong Phaser 4.
- **NOT ALLOWED**: Không áp dụng cho các đối tượng tĩnh không có bộ phận chuyển động liên kết với nhau.

## Core Knowledge Content

### 1. Cây phân cấp Cha – Con (Parent-Child Hierarchy)

Hệ thống khớp 2D luôn tổ chức thành cây phân cấp đi từ một nút gốc duy nhất (`root` → `hip` → `torso` → `arm` → `hand` → `weapon`); mọi biến đổi vị trí, góc xoay hay tỉ lệ của nút cha đều tự động truyền xuống toàn bộ bộ phận con — nguyên tắc này áp dụng đồng nhất từ Spine bone tree tới Phaser Container.
<!-- ease:claim id=parent-child-hierarchy-drives-limbs -->

### 2. Đặt tâm xoay (Pivot / Origin) đúng khớp giải phẫu

Thông thường hông (`hip`) đóng vai trò gốc chuyển động thân người, còn tâm xoay (pivot/offset) của từng bộ phận phải đặt chính xác tại vị trí khớp nối (vai, khuỷu, cổ, cán vũ khí); riêng trong Phaser Container, tâm biến đổi luôn cố định tại `[0, 0]` cục bộ nên mọi bộ phận con phải định vị xung quanh gốc khớp đó.
<!-- ease:claim id=pivot-placement-controls-natural-rotation -->

### 3. Tách Thứ tự lớp vẽ (Draw Order) & Hoán đổi bộ phận (Attachment / Sprite Swap)

Thứ tự hiển thị trước-sau phải tách khỏi cây kế thừa chuyển động (bằng Slot trong Spine hoặc RemoteTransform2D trong Godot) để tay sau nằm phía sau thân nhưng vẫn đi theo chuyển động của thân; đồng thời cơ chế Slot / Sprite Swap cho phép thay vũ khí, bàn tay hoặc biểu cảm ngay lúc chạy trên cùng một bộ khung rig.
<!-- ease:claim id=draw-order-and-attachment-swapping -->

### 4. Lưới biến dạng (Mesh) & Trọng số xương (Weights) cho phần mềm dẻo

Để tránh cảm giác cứng đơ như "búp bê giấy cắt dán", các phần mềm dẻo (áo choàng, tóc dài, váy, thân uốn) được gắn lưới đa giác (mesh) có trọng số xương từ `0` đến `1` giúp đỉnh lưới uốn cong mượt theo chuyển động xương.
<!-- ease:claim id=mesh-weights-prevent-rigid-cutout-seams -->

### 5. Tối ưu số đỉnh lưới (Vertex Budget)

Cần giữ số lượng đỉnh (vertices) ở mức tối thiểu và chỉ thêm đỉnh nội bộ ở đúng vùng uốn gập, vừa giảm chi phí tính toán CPU mỗi frame vừa giúp phân bố trọng số xương sạch và tránh gấp khúc đa giác.
<!-- ease:claim id=mesh-vertex-budget-optimization -->

## Failure Modes (Mandatory)

- **Đặt pivot sai tâm (mặc định ở giữa ảnh)**: Khi xoay cánh tay hoặc vũ khí, bộ phận sẽ xoay quanh bụng tay thay vì xoay quanh khớp vai/cán, làm bung khớp ngay lập tức.
- **Trộn lẫn thứ tự vẽ với cây cha-con**: Nếu kéo tay sau lên trên thân trong scene tree để vẽ phía sau mà không dùng Slot/RemoteTransform, tay sau sẽ đứt liên kết và không đi theo khi thân nhún hoặc nghiêng.
- **Quá nhiều đỉnh mesh hoặc quên tô trọng số cho đỉnh nội bộ**: Làm tăng tải CPU cho skinning và khiến bề mặt sprite bị xé tam giác hoặc đứng yên một điểm kỳ dị khi uốn cong.
