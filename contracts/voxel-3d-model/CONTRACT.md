# Voxel 3D Model Output Contract (`v1.0.0`)

**Contract ID:** `voxel-3d-model-output-contract`  
**Schema:** [voxel-3d-model-output-contract.json](file:///Users/apple/game-builder/contracts/voxel-3d-model/voxel-3d-model-output-contract.json)  
**Hard Gate Validator:** [verify_voxel_3d_model.mjs](file:///Users/apple/game-builder/scripts/verify_voxel_3d_model.mjs) + [inspect_blend_contract.py](file:///Users/apple/game-builder/scripts/inspect_blend_contract.py)  
**Grounded Knowledge Packs:**
- [knowledge/blender-voxel-asset-pipeline](file:///Users/apple/game-builder/knowledge/blender-voxel-asset-pipeline/pack.json)
- [knowledge/threejs-webgl2-ts-coding](file:///Users/apple/game-builder/knowledge/threejs-webgl2-ts-coding/pack.json)

---

## 1. Quy tắc theo loại Asset (`meta.assetClass`)

Mọi 3D model tạo mới cho Synergy TD **bắt buộc** khai báo 1 trong 3 lớp sau — validator sẽ áp dụng đúng bộ luật tương ứng:

| Hạng mục | `rigged_character` (Hero / Enemy / Boss) | `static_prop_or_terrain` (Tile / Pad / Prop tĩnh) | `rigid_weapon_prop` (Vũ khí / Khiên / Mũ rời) |
|---|:---:|:---:|:---:|
| **1. Mesh, Shading & Transform Hygiene** | Bắt buộc | Bắt buộc | Bắt buộc |
| **2. Texture (`Closest` / `NearestFilter`)** | Bắt buộc | Bắt buộc | Bắt buộc |
| **3. Material (`Principled BSDF` PBR)** | Bắt buộc | Bắt buộc | Bắt buộc |
| **4. Base Skeleton / Armature** | **Bắt buộc** | **Cấm (`null`)** | **Cấm (`null`)** |
| **5. Rigging (`Empty Groups`, weight `1.0`)** | **Bắt buộc** | **Cấm (`null`)** | Chỉ `modularProps` (`unskinned: true`) |
| **6. Animation (`Actions` + `NLA Moves`)** | **Bắt buộc** | **Cấm (`null`)** | **Cấm (`null`)** |
| **7. Export `.glb` & Three.js Runtime** | `SkinnedMesh` + `AnimationMixer` | `InstancedMesh` batching | `JointAttachedMesh` |

---

## 2. Ma trận truy vết Knowledge Base (Hard Gates)

Mỗi kiểm tra cứng (Hard Gate) trong validator ánh xạ trực tiếp sang một claim đã xác minh trong `knowledge/`:

| Gate | Quy tắc cứng | Claim ID |
|---|---|---|
| **G1.1** | 100% mặt đặt `Shade Flat` (`poly.use_smooth == False`) | `blender-shade-flat-voxel-hard-edges` |
| **G1.2** | Hệ tọa độ glTF 2.0 `+Y` up, mét, mặt quay `-Y` Blender (`+Z` glTF), chân chạm `Z_min = 0` | `gltf2-right-handed-yup-meters` |
| **G1.3** | `Apply Rotation & Scale` (`scale=(1,1,1)`, `rot=(0,0,0)`) **trước** khi rig | `blender-apply-transforms-before-rigging` |
| **G1.4** | Không có negative scale; normal hướng ra ngoài | `blender-negative-scale-inverted-normals` |
| **G1.5** | Uniform scale trên root để `Object3D.lookAt()` không hỏng | `threejs-lookat-nonuniform-scale-failure` |
| **G2.1** | `Image Texture` trong Blender là `Closest`, sampler `.glb` là `NEAREST` (`9728`), Three.js là `NearestFilter` | `voxel-nearest-neighbor-texture-sampling`, `threejs-texture-magfilter-linear-default` |
| **G3.1** | Material dùng `Principled BSDF` → `pbrMetallicRoughness`, cấm Cycles-only nodes (`Shader To RGB`, OSL) | `pbr-metallic-roughness-material-model` |
| **G3.2** | `Roughness` & `Metallic` hiệu chuẩn trong `[0, 1]`; script Blender 5.3+ không gọi `mat.use_nodes = True` | `blender-principled-roughness-metallic-range`, `blender-53-material-use-nodes-deprecation` |
| **G4.1** | Cây xương chuẩn chứa đủ: `root`, `pelvis`, `torso`, `head`, `leftArm`, `rightArm`, `leftLeg`, `rightLeg` | `threejs-object3d-world-matrix-hierarchy` |
| **G4.2** | `SkinnedMesh` đặt đúng gốc Armature (identity transform) | `gltf-skinned-mesh-node-transform-ignored` |
| **G5.1** | Binding bằng `With Empty Groups`, mỗi vertex chỉ gắn đúng **1 xương** với **weight = `1.0`** (cấm `Automatic Weights`) | `blender-armature-empty-groups-explicit-assignment`, `rigid-voxel-empty-groups-vs-automatic-weights` |
| **G5.2** | Vũ khí/prop cứng gắn vào joint node, không skin | `gltf-rigid-prop-attached-to-joint-node` |
| **G6.1** | Tách Action nguyên tử (`action_windup`, `action_strike`, ...) + ghép Move trên NLA Track | `reusable-action-segments-for-move-composition`, `blender-nla-tracks-compose-action-strips` |
| **G6.2** | Blender 5.x Action Slot đúng kiểu `OBJECT`; chỉ keyframe TRS/Morph (không keyframe shader color) | `blender-slotted-action-type-mismatch`, `gltf2-animation-transform-and-morph-scope` |
| **G7.1** | Xuất `.glb` 2.0 hợp lệ; Three.js dùng `AnimationMixer` + `crossFadeTo`, xử lý `SkinnedMesh` bounding-sphere culling và `dispose()` VRAM/ImageBitmap | `gltf2-runtime-owns-move-playback-sequencing`, `threejs-animationaction-crossfade-and-schedule`, `threejs-skinnedmesh-bounding-sphere-culling-drift`, `gltf-image-bitmap-disposal-leak` |

---

## 3. Soft Gate Checklist (Kiểm duyệt thị giác trước khi chốt asset)

1. **Readability ở góc nhìn camera TD (`(0, 17, 15.5)`):** Nhìn từ xa có nhận ra ngay hình dáng (silhouette) và phân biệt được Hero/Quái với nền bản đồ trầm không?
2. **Đồng nhất tỉ lệ Voxel:** Kích thước khối voxel có khớp với bộ reference trong [synergy_td_voxel_refs.blend](file:///Users/apple/game-builder/assets/blender/synergy_td_voxel_refs.blend) và đứng gọn trên ô `1.15m × 1.15m` không?
3. **Không bị kéo dẻo khi test Pose Mode:** Xoay vai, hông, đầu 45°–90° trong Pose Mode — các cục voxel vẫn giữ nguyên hình hộp vuông sắc nét không bị méo?
4. **Nhịp Move rõ ràng:** Pha `windup` (tích lực) → `strike` (ra đòn) → `recoil/recover` (hồi thế) đọc rõ ngay cả ở tốc độ đánh cao?

---

## 4. Cách chạy Hard Gate Validator

```bash
# 1) Kiểm tra manifest .asset.json
node scripts/verify_voxel_3d_model.mjs --manifest contracts/voxel-3d-model/examples/example-hero.asset.json

# 2) Kiểm tra manifest + kiểm tra trực tiếp file .glb đã export (binary glTF 2.0 gate)
node scripts/verify_voxel_3d_model.mjs \
  --manifest assets/models/hero_pyro_striker.asset.json \
  --glb public/assets/models/hero_pyro_striker.glb

# 3) Kiểm tra đầy đủ cả 3 lớp: Manifest + File .blend (Blender 5.3 headless) + File .glb
node scripts/verify_voxel_3d_model.mjs \
  --manifest assets/models/hero_pyro_striker.asset.json \
  --blend assets/blender/heroes/hero_pyro_striker.blend \
  --glb public/assets/models/hero_pyro_striker.glb
```

Validator trả về exit code `0` khi đạt 100% Hard Gates, và exit code `1` kèm mã lỗi `[G#.#]` chi tiết nếu thiếu hoặc vi phạm bất kỳ hạng mục nào.
