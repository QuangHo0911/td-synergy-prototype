#!/usr/bin/env node
/**
 * Executable Hard Gate Validator for voxel-3d-model-output-contract v1.0.0.
 *
 * Enforces all 7 mandatory pillars grounded in:
 *   - knowledge/blender-voxel-asset-pipeline
 *   - knowledge/threejs-webgl2-ts-coding
 *
 * Supports 3 inspection layers (combinable):
 *   1. --manifest <path.asset.json>   (Contract manifest schema + semantic rules)
 *   2. --glb <path.glb>               (Real glTF 2.0 binary inspection: samplers, PBR, skins, TRS anims)
 *   3. --blend <path.blend>           (Real Blender 5.3+ headless inspection via inspect_blend_contract.py)
 *
 * Usage:
 *   node scripts/verify_voxel_3d_model.mjs --manifest <file.asset.json> [--glb <file.glb>] [--blend <file.blend>] [--collection <name>]
 */

import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const CONTRACT_ID = 'voxel-3d-model-output-contract';
const CONTRACT_VERSION = '1.0.0';
const BLENDER_BIN = '/Applications/Blender.app/Contents/MacOS/Blender';
const INSPECT_BLEND_SCRIPT = path.join(__dirname, 'inspect_blend_contract.py');

const REQUIRED_BONES = [
  'root',
  'pelvis',
  'torso',
  'head',
  'leftArm',
  'rightArm',
  'leftLeg',
  'rightLeg',
];

const REQUIRED_BONE_EDGES = [
  'root->pelvis',
  'pelvis->torso',
  'pelvis->leftLeg',
  'pelvis->rightLeg',
  'torso->head',
  'torso->leftArm',
  'torso->rightArm',
];

const VALID_ASSET_CLASSES = new Set([
  'rigged_character',
  'static_prop_or_terrain',
  'rigid_weapon_prop',
]);

const VALID_GAME_ROLES = new Set(['hero', 'enemy', 'boss', 'weapon', 'terrain', 'prop']);
const VALID_PALETTE_MODES = new Set(['pixel_palette_atlas', 'vertex_color', 'flat_bsdf_color']);
const VALID_SURFACE_TYPES = new Set(['matte', 'metal', 'emissive', 'stone', 'cloth', 'wood', 'gem']);
const VALID_ACTION_PHASES = new Set([
  'idle',
  'move',
  'aim',
  'windup',
  'strike',
  'recoil',
  'recover',
  'hit',
  'die',
  'cast',
]);
const VALID_CULLING_POLICIES = new Set([
  'recompute_bounding_sphere_per_frame',
  'padded_bounding_sphere',
  'frustum_culled_false',
]);
const ALLOWED_GLTF_ANIM_PATHS = new Set(['translation', 'rotation', 'scale', 'weights']);
const GLTF_NEAREST_FILTER = 9728;

function parseArgs(argv) {
  const args = { manifest: '', glb: '', blend: '', collection: '', assetClass: '' };
  for (let i = 0; i < argv.length; i += 1) {
    const flag = argv[i];
    if (flag === '--manifest') args.manifest = argv[++i] ?? '';
    else if (flag === '--glb') args.glb = argv[++i] ?? '';
    else if (flag === '--blend') args.blend = argv[++i] ?? '';
    else if (flag === '--collection') args.collection = argv[++i] ?? '';
    else if (flag === '--asset-class') args.assetClass = argv[++i] ?? '';
    else if (flag === '--help' || flag === '-h') {
      console.log(
        'Usage: node scripts/verify_voxel_3d_model.mjs --manifest <file.asset.json> [--glb <file.glb>] [--blend <file.blend>] [--collection <name>]'
      );
      process.exit(0);
    }
  }
  return args;
}

class GateCollector {
  constructor() {
    this.errors = [];
    this.warnings = [];
    this.passedChecks = 0;
  }

  check(cond, gate, message) {
    if (cond) {
      this.passedChecks += 1;
    } else {
      this.errors.push({ gate, message });
    }
  }

  warn(gate, message) {
    this.warnings.push({ gate, message });
  }
}

function isNonEmptyString(v) {
  return typeof v === 'string' && v.trim().length > 0;
}

function isPositiveNumber(v) {
  return typeof v === 'number' && Number.isFinite(v) && v > 0;
}

function isUnitRange(v) {
  return typeof v === 'number' && Number.isFinite(v) && v >= 0 && v <= 1;
}

function validateManifest(data, gates) {
  gates.check(data && typeof data === 'object', 'G0.0', 'Manifest root must be a JSON object');
  if (!data || typeof data !== 'object') return null;

  gates.check(data.$contract === CONTRACT_ID, 'G0.1', `$contract must be '${CONTRACT_ID}'`);
  gates.check(data.$version === CONTRACT_VERSION, 'G0.1', `$version must be '${CONTRACT_VERSION}'`);

  // Meta
  const meta = data.meta ?? {};
  gates.check(isNonEmptyString(meta.assetId), 'G0.2', 'meta.assetId is required');
  gates.check(isNonEmptyString(meta.displayName), 'G0.2', 'meta.displayName is required');
  gates.check(
    VALID_ASSET_CLASSES.has(meta.assetClass),
    'G0.2',
    `meta.assetClass must be one of ${[...VALID_ASSET_CLASSES].join(' | ')}`
  );
  gates.check(
    VALID_GAME_ROLES.has(meta.gameRole),
    'G0.2',
    `meta.gameRole must be one of ${[...VALID_GAME_ROLES].join(' | ')}`
  );
  gates.check(isNonEmptyString(meta.authoringTool), 'G0.2', 'meta.authoringTool is required');
  gates.check(isNonEmptyString(meta.sourceBlendPath), 'G0.2', 'meta.sourceBlendPath is required');
  gates.check(isNonEmptyString(meta.exportedGlbPath), 'G0.2', 'meta.exportedGlbPath is required');

  const assetClass = meta.assetClass;

  // Pillar 1: Mesh, Shading & Transform Hygiene
  const m = data.meshAndTopology ?? {};
  gates.check(m.shadingMode === 'Shade Flat', 'G1.1', "meshAndTopology.shadingMode must be 'Shade Flat'");
  gates.check(
    m.coordinateSystem === 'glTF2_RightHanded_YUp_Meters',
    'G1.2',
    "meshAndTopology.coordinateSystem must be 'glTF2_RightHanded_YUp_Meters'"
  );
  gates.check(m.blenderForwardAxis === '-Y', 'G1.2', "meshAndTopology.blenderForwardAxis must be '-Y'");
  gates.check(
    m.originAtGroundCenter === true,
    'G1.2',
    'meshAndTopology.originAtGroundCenter must be true'
  );
  const dims = m.dimensionsMeters ?? {};
  gates.check(
    isPositiveNumber(dims.width) && isPositiveNumber(dims.depth) && isPositiveNumber(dims.height),
    'G1.2',
    'meshAndTopology.dimensionsMeters.{width,depth,height} must all be > 0'
  );
  gates.check(
    isPositiveNumber(m.voxelGridSizeMeters),
    'G1.2',
    'meshAndTopology.voxelGridSizeMeters must be > 0'
  );
  gates.check(
    Number.isInteger(m.triangleCount) && m.triangleCount > 0,
    'G1.2',
    'meshAndTopology.triangleCount must be a positive integer'
  );
  gates.check(
    Number.isInteger(m.triangleBudgetMax) && m.triangleBudgetMax > 0,
    'G1.2',
    'meshAndTopology.triangleBudgetMax must be a positive integer'
  );
  if (Number.isInteger(m.triangleCount) && Number.isInteger(m.triangleBudgetMax)) {
    gates.check(
      m.triangleCount <= m.triangleBudgetMax,
      'G1.2',
      `meshAndTopology.triangleCount (${m.triangleCount}) exceeds triangleBudgetMax (${m.triangleBudgetMax})`
    );
  }
  gates.check(
    m.transformsAppliedBeforeRigging === true,
    'G1.3',
    'meshAndTopology.transformsAppliedBeforeRigging must be true (Ctrl+A Rotation & Scale before rig)'
  );
  gates.check(
    m.negativeScaleFreeAndNormalsOutward === true,
    'G1.4',
    'meshAndTopology.negativeScaleFreeAndNormalsOutward must be true'
  );
  gates.check(
    m.uniformRootScale === true,
    'G1.5',
    'meshAndTopology.uniformRootScale must be true (required for Three.js lookAt())'
  );

  // Pillar 2: Texture
  const tex = data.texture ?? {};
  gates.check(
    VALID_PALETTE_MODES.has(tex.paletteMode),
    'G2.1',
    `texture.paletteMode must be one of ${[...VALID_PALETTE_MODES].join(' | ')}`
  );
  gates.check(tex.uvCleanNoBleed === true, 'G2.1', 'texture.uvCleanNoBleed must be true');
  if (tex.paletteMode === 'pixel_palette_atlas') {
    gates.check(isNonEmptyString(tex.texturePath), 'G2.1', 'texture.texturePath is required for pixel_palette_atlas');
    gates.check(
      tex.blenderInterpolation === 'Closest',
      'G2.1',
      "texture.blenderInterpolation must be 'Closest'"
    );
    gates.check(tex.gltfMagFilter === 'NEAREST', 'G2.1', "texture.gltfMagFilter must be 'NEAREST'");
    gates.check(
      tex.threeJsMagFilter === 'NearestFilter',
      'G2.1',
      "texture.threeJsMagFilter must be 'NearestFilter'"
    );
    gates.check(tex.colorSpace === 'sRGB', 'G2.1', "texture.colorSpace must be 'sRGB'");
    gates.check(tex.packedInBlend === true, 'G2.1', 'texture.packedInBlend must be true');
  }

  // Pillar 3: Material
  const mat = data.material ?? {};
  gates.check(
    mat.shaderModel === 'Principled BSDF',
    'G3.1',
    "material.shaderModel must be 'Principled BSDF'"
  );
  gates.check(
    mat.gltfMaterialModel === 'pbrMetallicRoughness',
    'G3.1',
    "material.gltfMaterialModel must be 'pbrMetallicRoughness'"
  );
  gates.check(
    mat.cyclesOnlyNodesForbidden === true,
    'G3.1',
    'material.cyclesOnlyNodesForbidden must be true'
  );
  gates.check(
    mat.noDeprecatedUseNodesInScripts === true,
    'G3.2',
    'material.noDeprecatedUseNodesInScripts must be true (Blender 5.3+)'
  );
  gates.check(
    Array.isArray(mat.materials) && mat.materials.length >= 1,
    'G3.2',
    'material.materials must contain at least 1 material entry'
  );
  if (Array.isArray(mat.materials)) {
    const names = new Set();
    for (const item of mat.materials) {
      gates.check(isNonEmptyString(item?.name), 'G3.2', 'Every material entry must have a non-empty name');
      if (item?.name === 'palette') {
        gates.warn('G3.2', "Material named generic 'palette' risks collisions when appending into shared scenes");
      }
      if (isNonEmptyString(item?.name)) {
        gates.check(!names.has(item.name), 'G3.2', `Duplicate material name '${item.name}'`);
        names.add(item.name);
      }
      gates.check(
        VALID_SURFACE_TYPES.has(item?.surfaceType),
        'G3.2',
        `Material '${item?.name}' surfaceType invalid`
      );
      gates.check(
        isUnitRange(item?.roughness),
        'G3.2',
        `Material '${item?.name}' roughness must be within [0, 1]`
      );
      gates.check(
        isUnitRange(item?.metallic),
        'G3.2',
        `Material '${item?.name}' metallic must be within [0, 1]`
      );
    }
  }

  // Pillars 4, 5, 6: Branch by assetClass
  if (assetClass === 'static_prop_or_terrain') {
    gates.check(
      data.baseSkeleton === null,
      'G4.0',
      "static_prop_or_terrain must set baseSkeleton to null (no Armature)"
    );
    gates.check(
      data.riggingAndProps === null,
      'G5.0',
      "static_prop_or_terrain must set riggingAndProps to null"
    );
    gates.check(
      data.animationAndMoves === null,
      'G6.0',
      "static_prop_or_terrain must set animationAndMoves to null"
    );
  } else if (assetClass === 'rigid_weapon_prop') {
    gates.check(data.baseSkeleton === null, 'G4.0', 'rigid_weapon_prop must set baseSkeleton to null');
    gates.check(data.animationAndMoves === null, 'G6.0', 'rigid_weapon_prop must set animationAndMoves to null');
    const rp = data.riggingAndProps ?? {};
    gates.check(
      Array.isArray(rp.modularProps) && rp.modularProps.length >= 1,
      'G5.2',
      'rigid_weapon_prop must declare at least 1 modularProps entry'
    );
    if (Array.isArray(rp.modularProps)) {
      for (const prop of rp.modularProps) {
        gates.check(isNonEmptyString(prop?.attachToJoint), 'G5.2', 'modularProps.attachToJoint is required');
        gates.check(prop?.unskinned === true, 'G5.2', 'modularProps.unskinned must be true');
      }
    }
  } else if (assetClass === 'rigged_character') {
    // Pillar 4: Base Skeleton
    const skel = data.baseSkeleton;
    gates.check(skel && typeof skel === 'object', 'G4.1', 'rigged_character requires baseSkeleton object');
    const jointSet = new Set(Array.isArray(skel?.requiredJoints) ? skel.requiredJoints : []);
    if (skel && typeof skel === 'object') {
      gates.check(isNonEmptyString(skel.armatureName), 'G4.1', 'baseSkeleton.armatureName is required');
      for (const bone of REQUIRED_BONES) {
        gates.check(jointSet.has(bone), 'G4.1', `baseSkeleton.requiredJoints missing required bone '${bone}'`);
      }
      const edgeSet = new Set(Array.isArray(skel.hierarchyEdges) ? skel.hierarchyEdges : []);
      for (const edge of REQUIRED_BONE_EDGES) {
        gates.check(edgeSet.has(edge), 'G4.1', `baseSkeleton.hierarchyEdges missing required edge '${edge}'`);
      }
      gates.check(
        skel.armatureTransformsApplied === true,
        'G4.1',
        'baseSkeleton.armatureTransformsApplied must be true'
      );
      gates.check(
        skel.skinnedMeshIdentityTransformAtArmatureOrigin === true,
        'G4.2',
        'baseSkeleton.skinnedMeshIdentityTransformAtArmatureOrigin must be true'
      );
    }

    // Pillar 5: Rigging & Props
    const rig = data.riggingAndProps;
    gates.check(rig && typeof rig === 'object', 'G5.1', 'rigged_character requires riggingAndProps object');
    if (rig && typeof rig === 'object') {
      gates.check(
        rig.bindingMethod === 'With Empty Groups',
        'G5.1',
        "riggingAndProps.bindingMethod must be 'With Empty Groups'"
      );
      gates.check(
        rig.automaticWeightsForbidden === true,
        'G5.1',
        'riggingAndProps.automaticWeightsForbidden must be true'
      );
      gates.check(
        rig.rigidWeightExactOne === true,
        'G5.1',
        'riggingAndProps.rigidWeightExactOne must be true'
      );
      gates.check(
        Array.isArray(rig.limbAssignments) && rig.limbAssignments.length >= 1,
        'G5.1',
        'riggingAndProps.limbAssignments must have at least 1 assignment'
      );
      if (Array.isArray(rig.limbAssignments)) {
        for (const a of rig.limbAssignments) {
          gates.check(isNonEmptyString(a?.partName), 'G5.1', 'limbAssignments.partName is required');
          gates.check(
            jointSet.has(a?.boneName),
            'G5.1',
            `limbAssignments bone '${a?.boneName}' not found in baseSkeleton.requiredJoints`
          );
          gates.check(
            a?.weight === 1 || a?.weight === 1.0,
            'G5.1',
            `limbAssignments '${a?.partName}' weight must be exactly 1.0 (got ${a?.weight})`
          );
        }
      }
      if (Array.isArray(rig.modularProps)) {
        for (const prop of rig.modularProps) {
          gates.check(
            jointSet.has(prop?.attachToJoint),
            'G5.2',
            `modularProps '${prop?.propName}' attachToJoint '${prop?.attachToJoint}' not found in skeleton`
          );
          gates.check(prop?.unskinned === true, 'G5.2', `modularProps '${prop?.propName}' must be unskinned: true`);
        }
      }
    }

    // Pillar 6: Animation & Moves
    const anim = data.animationAndMoves;
    gates.check(anim && typeof anim === 'object', 'G6.1', 'rigged_character requires animationAndMoves object');
    if (anim && typeof anim === 'object') {
      const actionNames = new Set();
      gates.check(
        Array.isArray(anim.discreteActions) && anim.discreteActions.length >= 1,
        'G6.1',
        'animationAndMoves.discreteActions must have at least 1 atomic Action'
      );
      if (Array.isArray(anim.discreteActions)) {
        for (const act of anim.discreteActions) {
          gates.check(isNonEmptyString(act?.name), 'G6.1', 'discreteActions.name is required');
          if (isNonEmptyString(act?.name)) actionNames.add(act.name);
          gates.check(
            VALID_ACTION_PHASES.has(act?.phase),
            'G6.1',
            `discreteActions '${act?.name}' phase '${act?.phase}' invalid`
          );
          gates.check(
            Number.isInteger(act?.frameStart) &&
              Number.isInteger(act?.frameEnd) &&
              act.frameStart >= 0 &&
              act.frameEnd > act.frameStart,
            'G6.1',
            `discreteActions '${act?.name}' must have integer frameEnd > frameStart >= 0`
          );
          gates.check(typeof act?.loop === 'boolean', 'G6.1', `discreteActions '${act?.name}' loop must be boolean`);
          gates.check(
            act?.slotTargetIdType === 'OBJECT',
            'G6.2',
            `discreteActions '${act?.name}' slotTargetIdType must be 'OBJECT' (Blender 5.x Slotted Actions)`
          );
        }
      }

      gates.check(
        Array.isArray(anim.nlaMoves) && anim.nlaMoves.length >= 1,
        'G6.1',
        'animationAndMoves.nlaMoves must have at least 1 NLA Move track'
      );
      if (Array.isArray(anim.nlaMoves)) {
        for (const mv of anim.nlaMoves) {
          gates.check(isNonEmptyString(mv?.trackName), 'G6.1', 'nlaMoves.trackName is required');
          gates.check(
            Array.isArray(mv?.strips) && mv.strips.length >= 1,
            'G6.1',
            `nlaMoves '${mv?.trackName}' must contain at least 1 Action strip`
          );
          if (Array.isArray(mv?.strips)) {
            for (const s of mv.strips) {
              gates.check(
                actionNames.has(s),
                'G6.1',
                `nlaMoves '${mv?.trackName}' references unknown Action '${s}' not in discreteActions`
              );
            }
          }
        }
      }

      gates.check(
        anim.keyframeScopeTrsOrMorphOnly === true,
        'G6.2',
        'animationAndMoves.keyframeScopeTrsOrMorphOnly must be true'
      );
    }
  }

  // Pillar 7: Export & Runtime Contract
  const exp = data.exportAndRuntimeContract ?? {};
  gates.check(exp.format === 'glb', 'G7.1', "exportAndRuntimeContract.format must be 'glb'");
  gates.check(exp.gltfVersion === '2.0', 'G7.1', "exportAndRuntimeContract.gltfVersion must be '2.0'");

  const expectedStrategy =
    assetClass === 'rigged_character'
      ? 'SkinnedMesh'
      : assetClass === 'static_prop_or_terrain'
      ? 'InstancedMesh'
      : 'JointAttachedMesh';
  if (VALID_ASSET_CLASSES.has(assetClass)) {
    gates.check(
      exp.renderStrategy === expectedStrategy,
      'G7.1',
      `exportAndRuntimeContract.renderStrategy for '${assetClass}' must be '${expectedStrategy}'`
    );
  }

  if (assetClass === 'rigged_character') {
    const seq = exp.runtimeMoveSequencing ?? {};
    gates.check(
      seq.owner === 'Three.js AnimationMixer',
      'G7.1',
      "exportAndRuntimeContract.runtimeMoveSequencing.owner must be 'Three.js AnimationMixer'"
    );
    gates.check(
      seq.oneMixerPerUnit === true,
      'G7.1',
      'exportAndRuntimeContract.runtimeMoveSequencing.oneMixerPerUnit must be true'
    );
    gates.check(
      seq.transitionMethod === 'crossFadeTo',
      'G7.1',
      "exportAndRuntimeContract.runtimeMoveSequencing.transitionMethod must be 'crossFadeTo'"
    );
    gates.check(
      VALID_CULLING_POLICIES.has(exp.skinnedMeshCullingPolicy),
      'G7.1',
      `exportAndRuntimeContract.skinnedMeshCullingPolicy must be one of ${[...VALID_CULLING_POLICIES].join(' | ')}`
    );
  } else {
    gates.check(
      exp.runtimeMoveSequencing === null,
      'G7.1',
      `runtimeMoveSequencing must be null for '${assetClass}'`
    );
    gates.check(
      exp.skinnedMeshCullingPolicy === null,
      'G7.1',
      `skinnedMeshCullingPolicy must be null for '${assetClass}'`
    );
  }

  const vram = exp.vramDisposalChecklist ?? {};
  gates.check(vram.disposeGeometry === true, 'G7.1', 'vramDisposalChecklist.disposeGeometry must be true');
  gates.check(vram.disposeMaterial === true, 'G7.1', 'vramDisposalChecklist.disposeMaterial must be true');
  gates.check(
    vram.disposeTextureAndImageBitmap === true,
    'G7.1',
    'vramDisposalChecklist.disposeTextureAndImageBitmap must be true'
  );
  gates.check(
    vram.noInPlaceTextureOrMorphMutationAfterRender === true,
    'G7.1',
    'vramDisposalChecklist.noInPlaceTextureOrMorphMutationAfterRender must be true'
  );

  return assetClass;
}

function validateGlb(glbPath, assetClass, gates) {
  if (!fs.existsSync(glbPath)) {
    gates.check(false, 'G7.1', `GLB file not found: ${glbPath}`);
    return;
  }
  const buf = fs.readFileSync(glbPath);
  gates.check(buf.length >= 20, 'G7.1', `GLB file too small (${buf.length} bytes)`);
  if (buf.length < 20) return;

  const magic = buf.readUInt32LE(0);
  const version = buf.readUInt32LE(4);
  const totalLen = buf.readUInt32LE(8);
  gates.check(magic === 0x46546c67, 'G7.1', 'Invalid GLB magic header (expected glTF)');
  gates.check(version === 2, 'G7.1', `Invalid GLB version ${version} (expected 2)`);
  gates.check(totalLen <= buf.length, 'G7.1', `Truncated GLB file (header=${totalLen}, actual=${buf.length})`);

  const chunk0Len = buf.readUInt32LE(12);
  const chunk0Type = buf.readUInt32LE(16);
  gates.check(chunk0Type === 0x4e4f534a, 'G7.1', 'First GLB chunk is not JSON');
  if (chunk0Type !== 0x4e4f534a) return;

  const gltf = JSON.parse(buf.subarray(20, 20 + chunk0Len).toString('utf8'));
  const nodes = gltf.nodes ?? [];
  const meshes = gltf.meshes ?? [];
  const materials = gltf.materials ?? [];
  const samplers = gltf.samplers ?? [];
  const skins = gltf.skins ?? [];
  const animations = gltf.animations ?? [];

  gates.check(meshes.length > 0, 'G1.0', 'GLB contains 0 meshes');
  gates.check(materials.length > 0, 'G3.1', 'GLB contains 0 materials');

  // G2.1: Every texture sampler uses NEAREST magFilter
  for (let i = 0; i < samplers.length; i += 1) {
    const s = samplers[i];
    gates.check(
      s.magFilter === GLTF_NEAREST_FILTER,
      'G2.1',
      `GLB sampler[${i}] magFilter=${s.magFilter} (must be 9728 / NEAREST for crisp voxel palettes)`
    );
  }

  // G3.1: Materials use pbrMetallicRoughness
  for (let i = 0; i < materials.length; i += 1) {
    const mat = materials[i];
    gates.check(
      mat.pbrMetallicRoughness && typeof mat.pbrMetallicRoughness === 'object',
      'G3.1',
      `GLB material[${i}] ('${mat.name ?? 'unnamed'}') missing pbrMetallicRoughness`
    );
  }

  // Normals present on all primitives
  for (const mesh of meshes) {
    for (const prim of mesh.primitives ?? []) {
      gates.check(
        prim.attributes && typeof prim.attributes.NORMAL === 'number',
        'G1.1',
        `GLB mesh '${mesh.name ?? 'unnamed'}' primitive missing NORMAL attribute`
      );
    }
  }

  if (assetClass === 'static_prop_or_terrain' || assetClass === 'rigid_weapon_prop') {
    gates.check(skins.length === 0, 'G4.0', `GLB for '${assetClass}' must contain 0 skins (found ${skins.length})`);
    gates.check(
      animations.length === 0,
      'G6.0',
      `GLB for '${assetClass}' must contain 0 animations (found ${animations.length})`
    );
  } else if (assetClass === 'rigged_character') {
    gates.check(skins.length >= 1, 'G4.1', 'GLB for rigged_character must contain at least 1 skin');
    gates.check(animations.length >= 1, 'G6.1', 'GLB for rigged_character must contain at least 1 animation');

    // Check required joint names across all skins
    const jointNames = new Set();
    for (const skin of skins) {
      for (const jIdx of skin.joints ?? []) {
        if (nodes[jIdx]?.name) jointNames.add(nodes[jIdx].name);
      }
    }
    for (const bone of REQUIRED_BONES) {
      gates.check(jointNames.has(bone), 'G4.1', `GLB skin joints missing required bone '${bone}'`);
    }

    // Check skinned mesh primitives have JOINTS_0 & WEIGHTS_0 and node has identity TRS
    for (const node of nodes) {
      if (typeof node.skin === 'number' && typeof node.mesh === 'number') {
        const t = node.translation ?? [0, 0, 0];
        const r = node.rotation ?? [0, 0, 0, 1];
        const s = node.scale ?? [1, 1, 1];
        const idT = t.every((v) => Math.abs(v) < 1e-3);
        const idR = Math.abs(r[0]) < 1e-3 && Math.abs(r[1]) < 1e-3 && Math.abs(r[2]) < 1e-3 && Math.abs(Math.abs(r[3]) - 1) < 1e-3;
        const idS = s.every((v) => Math.abs(v - 1) < 1e-3);
        gates.check(
          idT && idR && idS,
          'G4.2',
          `GLB skinned mesh node '${node.name ?? 'unnamed'}' must have identity TRS at Armature origin`
        );

        const mesh = meshes[node.mesh];
        for (const prim of mesh?.primitives ?? []) {
          gates.check(
            typeof prim.attributes?.JOINTS_0 === 'number' && typeof prim.attributes?.WEIGHTS_0 === 'number',
            'G5.1',
            `GLB skinned mesh '${mesh?.name ?? 'unnamed'}' missing JOINTS_0 / WEIGHTS_0`
          );
        }
      }
    }

    // G6.2: Animation channels only target TRS or weights
    for (const anim of animations) {
      for (const ch of anim.channels ?? []) {
        const targetPath = ch?.target?.path;
        gates.check(
          ALLOWED_GLTF_ANIM_PATHS.has(targetPath),
          'G6.2',
          `GLB animation '${anim.name ?? 'unnamed'}' targets unsupported path '${targetPath}' (only TRS/weights allowed)`
        );
      }
    }
  }
}

function validateBlend(blendPath, assetClass, collection, gates) {
  if (!fs.existsSync(blendPath)) {
    gates.check(false, 'G0.0', `.blend file not found: ${blendPath}`);
    return;
  }
  if (!fs.existsSync(BLENDER_BIN)) {
    gates.check(false, 'G0.0', `Blender binary not found at ${BLENDER_BIN}`);
    return;
  }
  const cmdArgs = [
    '--background',
    '--python-exit-code',
    '1',
    blendPath,
    '--python',
    INSPECT_BLEND_SCRIPT,
    '--',
    '--asset-class',
    assetClass,
  ];
  if (collection) {
    cmdArgs.push('--collection', collection);
  }
  const out = execFileSync(BLENDER_BIN, cmdArgs, { encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe'] });
  const startMarker = 'CONTRACT_BLEND_JSON_START';
  const endMarker = 'CONTRACT_BLEND_JSON_END';
  const sIdx = out.indexOf(startMarker);
  const eIdx = out.indexOf(endMarker);
  if (sIdx === -1 || eIdx === -1) {
    gates.check(false, 'G0.0', 'Failed to parse JSON report from Blender inspector');
    return;
  }
  const report = JSON.parse(out.slice(sIdx + startMarker.length, eIdx).trim());
  if (report.passed) {
    gates.passedChecks += 1;
  } else {
    for (const err of report.errors) {
      gates.check(false, err.gate, `[.blend] ${err.message}`);
    }
  }
  for (const w of report.warnings ?? []) {
    gates.warn(w.gate, `[.blend] ${w.message}`);
  }
}

function main() {
  const args = parseArgs(process.argv.slice(2));
  if (!args.manifest && !args.glb && !args.blend) {
    console.error('Error: Provide at least one of --manifest, --glb, or --blend');
    process.exit(1);
  }

  const gates = new GateCollector();
  let assetClass = args.assetClass;

  if (args.manifest) {
    const raw = fs.readFileSync(args.manifest, 'utf8');
    const manifest = JSON.parse(raw);
    const manifestClass = validateManifest(manifest, gates);
    if (!assetClass && manifestClass) assetClass = manifestClass;
  }

  if (!assetClass && (args.glb || args.blend)) {
    gates.check(false, 'G0.2', 'Provide --asset-class (or --manifest) when validating --glb or --blend');
  }

  if (args.glb && assetClass) {
    validateGlb(args.glb, assetClass, gates);
  }

  if (args.blend && assetClass) {
    validateBlend(args.blend, assetClass, args.collection, gates);
  }

  const status = gates.errors.length === 0 ? 'PASS' : 'FAIL';
  console.log(`\n=== VOXEL 3D MODEL OUTPUT CONTRACT (${CONTRACT_VERSION}) : ${status} ===`);
  console.log(`Passed checks: ${gates.passedChecks} | Errors: ${gates.errors.length} | Warnings: ${gates.warnings.length}`);

  if (gates.warnings.length > 0) {
    console.log('\nWarnings:');
    for (const w of gates.warnings) {
      console.log(`  [WARN ${w.gate}] ${w.message}`);
    }
  }

  if (gates.errors.length > 0) {
    console.log('\nFailures:');
    for (const e of gates.errors) {
      console.log(`  [FAIL ${e.gate}] ${e.message}`);
    }
    process.exit(1);
  }

  process.exit(0);
}

main();
