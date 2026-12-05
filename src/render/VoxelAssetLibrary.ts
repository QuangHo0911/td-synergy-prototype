import * as THREE from 'three';
import { GLTFLoader, type GLTF } from 'three/examples/jsm/loaders/GLTFLoader.js';
import * as SkeletonUtils from 'three/examples/jsm/utils/SkeletonUtils.js';
import type { EnemyTypeId, StarLevel } from '../core/types';
import { getHeroModelBundle } from '../data/heroModels.data';
import {
  ALL_ENEMY_MODEL_CONFIGS,
  getEnemyModelConfig,
  getMapModelConfig,
} from '../data/worldModels.data';

interface CachedGltfTemplate {
  url: string;
  scene: THREE.Group;
  animations: THREE.AnimationClip[];
}

/**
 * Per-unit SkinnedMesh + AnimationMixer controller for Blender-exported 3D Voxel Heroes.
 * Implements CONTRACT.md G7.1:
 * - Dedicated AnimationMixer per hero instance
 * - Smooth crossFadeTo transitions between move_idle and move_basic_attack
 * - Scales attack clip playback cleanly with hero attackSpeed and 1x/2x gameSpeed
 * - Does NOT dispose shared template geometries/materials/textures on instance teardown
 */
export class HeroGltfController {
  public readonly root: THREE.Object3D;
  public readonly mixer: THREE.AnimationMixer;
  private readonly idleAction: THREE.AnimationAction | null;
  private readonly attackAction: THREE.AnimationAction | null;
  private readonly onMixerFinished: (e: { action: THREE.AnimationAction }) => void;
  private disposed = false;

  constructor(clonedScene: THREE.Object3D, clips: THREE.AnimationClip[]) {
    this.root = clonedScene;
    this.mixer = new THREE.AnimationMixer(clonedScene);

    const idleClip =
      THREE.AnimationClip.findByName(clips, 'move_idle') ??
      clips.find((c) => c.name.toLowerCase().includes('idle')) ??
      null;
    const attackClip =
      THREE.AnimationClip.findByName(clips, 'move_basic_attack') ??
      clips.find((c) => c.name.toLowerCase().includes('attack')) ??
      null;

    this.idleAction = idleClip ? this.mixer.clipAction(idleClip) : null;
    this.attackAction = attackClip ? this.mixer.clipAction(attackClip) : null;

    if (this.idleAction) {
      this.idleAction.setLoop(THREE.LoopRepeat, Infinity);
      this.idleAction.play();
    }
    if (this.attackAction) {
      this.attackAction.setLoop(THREE.LoopOnce, 1);
      this.attackAction.clampWhenFinished = false;
    }

    this.onMixerFinished = (ev) => {
      if (this.disposed) return;
      if (this.attackAction && ev.action === this.attackAction && this.idleAction) {
        this.idleAction.reset().setEffectiveTimeScale(1).setEffectiveWeight(1).play();
        this.attackAction.crossFadeTo(this.idleAction, 0.12, false);
      }
    };
    this.mixer.addEventListener('finished', this.onMixerFinished);
  }

  public playAttack(attackSpeed: number): void {
    if (this.disposed || !this.attackAction) return;
    const clipDuration = this.attackAction.getClip().duration || 0.8;
    const targetDuration = Math.max(0.22, Math.min(0.85, 0.88 / Math.max(0.25, attackSpeed)));
    const timeScale = Math.max(0.85, clipDuration / targetDuration);

    this.attackAction.reset();
    this.attackAction.setEffectiveTimeScale(timeScale);
    this.attackAction.setEffectiveWeight(1);
    this.attackAction.play();

    if (this.idleAction) {
      this.idleAction.crossFadeTo(this.attackAction, 0.06, false);
    }
  }

  public update(rawDtSec: number, speedMultiplier: number): void {
    if (this.disposed) return;
    this.mixer.update(rawDtSec * speedMultiplier);
  }

  public dispose(): void {
    if (this.disposed) return;
    this.disposed = true;
    this.mixer.removeEventListener('finished', this.onMixerFinished);
    this.mixer.stopAllAction();
    this.mixer.uncacheRoot(this.root);
  }
}

/**
 * Per-unit SkinnedMesh + AnimationMixer controller for Blender-exported 3D Voxel Enemies.
 * - Plays looping `move_walk` (falling back to `move_idle`) scaled by movement speed
 * - Briefly layers `move_hit` when struck without mutating shared GPU materials
 * - Does NOT dispose shared template geometries/materials/textures on instance teardown
 */
export class EnemyGltfController {
  public readonly root: THREE.Object3D;
  public readonly mixer: THREE.AnimationMixer;
  private readonly walkAction: THREE.AnimationAction | null;
  private readonly hitAction: THREE.AnimationAction | null;
  private readonly baseWalkScale: number;
  private readonly onMixerFinished: (e: { action: THREE.AnimationAction }) => void;
  private disposed = false;

  constructor(clonedScene: THREE.Object3D, clips: THREE.AnimationClip[], baseWalkScale: number) {
    this.root = clonedScene;
    this.mixer = new THREE.AnimationMixer(clonedScene);
    this.baseWalkScale = baseWalkScale;

    const walkClip =
      THREE.AnimationClip.findByName(clips, 'move_walk') ??
      clips.find((c) => c.name.toLowerCase().includes('walk')) ??
      THREE.AnimationClip.findByName(clips, 'move_idle') ??
      clips[0] ??
      null;
    const hitClip =
      THREE.AnimationClip.findByName(clips, 'move_hit') ??
      clips.find((c) => c.name.toLowerCase().includes('hit')) ??
      null;

    this.walkAction = walkClip ? this.mixer.clipAction(walkClip) : null;
    this.hitAction = hitClip ? this.mixer.clipAction(hitClip) : null;

    if (this.walkAction) {
      this.walkAction.setLoop(THREE.LoopRepeat, Infinity);
      this.walkAction.setEffectiveTimeScale(baseWalkScale);
      this.walkAction.play();
    }
    if (this.hitAction) {
      this.hitAction.setLoop(THREE.LoopOnce, 1);
      this.hitAction.clampWhenFinished = false;
    }

    this.onMixerFinished = (ev) => {
      if (this.disposed) return;
      if (this.hitAction && ev.action === this.hitAction && this.walkAction) {
        this.walkAction.reset().setEffectiveWeight(1).play();
        this.hitAction.crossFadeTo(this.walkAction, 0.08, false);
      }
    };
    this.mixer.addEventListener('finished', this.onMixerFinished);
  }

  public playHit(): void {
    if (this.disposed || !this.hitAction) return;
    this.hitAction.reset();
    this.hitAction.setEffectiveTimeScale(1.25);
    this.hitAction.setEffectiveWeight(1);
    this.hitAction.play();
    if (this.walkAction) {
      this.walkAction.crossFadeTo(this.hitAction, 0.05, false);
    }
  }

  public update(dtSec: number, moveRatio: number): void {
    if (this.disposed) return;
    if (this.walkAction) {
      this.walkAction.setEffectiveTimeScale(this.baseWalkScale * Math.max(0, moveRatio));
    }
    this.mixer.update(dtSec);
  }

  public dispose(): void {
    if (this.disposed) return;
    this.disposed = true;
    this.mixer.removeEventListener('finished', this.onMixerFinished);
    this.mixer.stopAllAction();
    this.mixer.uncacheRoot(this.root);
  }
}

/**
 * Shared GLTF 2.0 (.glb) Voxel Asset Library & VRAM Cache.
 * Enforces G2.1 & G7.1 from contracts/voxel-3d-model/CONTRACT.md:
 * - Forces NearestFilter (zero mipmap blur) on every loaded pixel-palette texture
 * - Disables SkinnedMesh frustum culling drift on animated heroes
 * - Shares cached BufferGeometry, Material, and Texture across cloned instances
 * - Properly disposes GPU resources & closes ImageBitmaps on library teardown
 */
export class VoxelAssetLibrary {
  private readonly loader = new GLTFLoader();
  private readonly loaded = new Map<string, CachedGltfTemplate>();
  private readonly pending = new Map<string, Promise<CachedGltfTemplate | null>>();
  private readonly failed = new Set<string>();
  private disposed = false;

  public load(url: string): Promise<CachedGltfTemplate | null> {
    if (this.disposed || this.failed.has(url)) {
      return Promise.resolve(null);
    }
    const existing = this.loaded.get(url);
    if (existing) {
      return Promise.resolve(existing);
    }
    const inflight = this.pending.get(url);
    if (inflight) {
      return inflight;
    }

    const promise = new Promise<CachedGltfTemplate | null>((resolve) => {
      this.loader.load(
        url,
        (gltf: GLTF) => {
          this.pending.delete(url);
          if (this.disposed) {
            this.disposeTemplateScene(gltf.scene);
            resolve(null);
            return;
          }

          this.prepareTemplateScene(gltf.scene);
          const entry: CachedGltfTemplate = {
            url,
            scene: gltf.scene,
            animations: gltf.animations ?? [],
          };
          this.loaded.set(url, entry);
          resolve(entry);
        },
        undefined,
        (err) => {
          this.pending.delete(url);
          this.failed.add(url);
          console.warn(`[VoxelAssetLibrary] Failed to load GLB "${url}":`, err);
          resolve(null);
        },
      );
    });

    this.pending.set(url, promise);
    return promise;
  }

  public preloadHeroTier(heroId: string, star: StarLevel): void {
    if (this.disposed) return;
    const bundle = getHeroModelBundle(heroId, star);
    if (!bundle) return;
    void this.load(bundle.characterUrl);
    void this.load(bundle.projectileUrl);
    void this.load(bundle.fxUrl);
  }

  public preloadAllEnemies(): void {
    if (this.disposed) return;
    for (const cfg of ALL_ENEMY_MODEL_CONFIGS) {
      void this.load(cfg.url);
    }
  }

  private cloneEnemyFromTemplate(enemyId: EnemyTypeId, tpl: CachedGltfTemplate): EnemyGltfController {
    const cfg = getEnemyModelConfig(enemyId);
    const cloned = SkeletonUtils.clone(tpl.scene);
    cloned.scale.setScalar(cfg.scale);
    cloned.traverse((node) => {
      if (node instanceof THREE.SkinnedMesh) {
        node.frustumCulled = false;
        node.castShadow = true;
        node.receiveShadow = true;
      } else if (node instanceof THREE.Mesh) {
        node.castShadow = true;
        node.receiveShadow = true;
      }
    });
    return new EnemyGltfController(cloned, tpl.animations, cfg.walkAnimScale);
  }

  public instantiateEnemySync(enemyId: EnemyTypeId): EnemyGltfController | null {
    const cfg = getEnemyModelConfig(enemyId);
    const tpl = this.loaded.get(cfg.url);
    if (!tpl) {
      void this.load(cfg.url);
      return null;
    }
    return this.cloneEnemyFromTemplate(enemyId, tpl);
  }

  public async instantiateEnemy(enemyId: EnemyTypeId): Promise<EnemyGltfController | null> {
    const cfg = getEnemyModelConfig(enemyId);
    const tpl = await this.load(cfg.url);
    if (!tpl || this.disposed) return null;
    return this.cloneEnemyFromTemplate(enemyId, tpl);
  }

  public async instantiateMap(mapId: string): Promise<THREE.Object3D | null> {
    const cfg = getMapModelConfig(mapId);
    if (!cfg) return null;
    const tpl = await this.load(cfg.url);
    if (!tpl || this.disposed) return null;

    const clone = tpl.scene.clone(true);
    clone.position.y = cfg.deckOffsetY;
    clone.traverse((node) => {
      if (node instanceof THREE.Mesh) {
        node.castShadow = true;
        node.receiveShadow = true;
      }
    });
    return clone;
  }

  public async instantiateCharacter(heroId: string, star: StarLevel): Promise<HeroGltfController | null> {
    const bundle = getHeroModelBundle(heroId, star);
    if (!bundle) return null;
    const tpl = await this.load(bundle.characterUrl);
    if (!tpl || this.disposed) return null;

    const cloned = SkeletonUtils.clone(tpl.scene);
    cloned.scale.setScalar(bundle.characterScale);
    cloned.traverse((node) => {
      if (node instanceof THREE.SkinnedMesh) {
        // Prevent SkinnedMesh bounding-sphere culling drift during attacks/idle
        node.frustumCulled = false;
        node.castShadow = true;
        node.receiveShadow = true;
      } else if (node instanceof THREE.Mesh) {
        node.castShadow = true;
        node.receiveShadow = true;
      }
    });

    return new HeroGltfController(cloned, tpl.animations);
  }

  /**
   * Synchronously clones a preloaded Projectile 3D Voxel model if cached;
   * triggers background load on cache miss so subsequent shots use the 3D model.
   */
  public instantiateProjectileSync(heroId: string, star: StarLevel): THREE.Object3D | null {
    const bundle = getHeroModelBundle(heroId, star);
    if (!bundle) return null;
    const tpl = this.loaded.get(bundle.projectileUrl);
    if (!tpl) {
      void this.load(bundle.projectileUrl);
      return null;
    }

    const clone = tpl.scene.clone(true);
    clone.scale.setScalar(bundle.projectileScale);
    clone.traverse((node) => {
      if (node instanceof THREE.Mesh) {
        node.castShadow = true;
        node.receiveShadow = false;
      }
    });
    return clone;
  }

  /**
   * Synchronously clones a preloaded Impact FX 3D Voxel model if cached;
   * triggers background load on cache miss so subsequent impacts use the 3D model.
   */
  public instantiateFxSync(heroId: string, star: StarLevel): THREE.Object3D | null {
    const bundle = getHeroModelBundle(heroId, star);
    if (!bundle) return null;
    const tpl = this.loaded.get(bundle.fxUrl);
    if (!tpl) {
      void this.load(bundle.fxUrl);
      return null;
    }

    const clone = tpl.scene.clone(true);
    clone.traverse((node) => {
      if (node instanceof THREE.Mesh) {
        node.castShadow = false;
        node.receiveShadow = false;
      }
    });
    return clone;
  }

  private prepareTemplateScene(scene: THREE.Group): void {
    const seenTextures = new Set<THREE.Texture>();
    scene.traverse((node) => {
      if (!(node instanceof THREE.Mesh)) return;
      const mats = Array.isArray(node.material) ? node.material : [node.material];
      for (const mat of mats) {
        for (const value of Object.values(mat)) {
          if (value instanceof THREE.Texture && !seenTextures.has(value)) {
            seenTextures.add(value);
            // Enforce crisp voxel palette sampling (G2.1)
            value.magFilter = THREE.NearestFilter;
            value.minFilter = THREE.NearestFilter;
            value.generateMipmaps = false;
            value.needsUpdate = true;
          }
        }
      }
    });
  }

  private disposeTemplateScene(root: THREE.Object3D): void {
    const geometries = new Set<THREE.BufferGeometry>();
    const materials = new Set<THREE.Material>();
    const textures = new Set<THREE.Texture>();

    root.traverse((node) => {
      if (node instanceof THREE.Mesh || node instanceof THREE.InstancedMesh) {
        geometries.add(node.geometry);
        const mats = Array.isArray(node.material) ? node.material : [node.material];
        for (const mat of mats) {
          materials.add(mat);
          for (const value of Object.values(mat)) {
            if (value instanceof THREE.Texture) {
              textures.add(value);
            }
          }
        }
      }
    });

    for (const tex of textures) {
      const img = tex.image as { close?: () => void } | undefined;
      if (img && typeof img.close === 'function') {
        img.close();
      }
      tex.dispose();
    }
    for (const mat of materials) mat.dispose();
    for (const geo of geometries) geo.dispose();
  }

  public dispose(): void {
    this.disposed = true;
    for (const tpl of this.loaded.values()) {
      this.disposeTemplateScene(tpl.scene);
    }
    this.loaded.clear();
    this.pending.clear();
    this.failed.clear();
  }
}
