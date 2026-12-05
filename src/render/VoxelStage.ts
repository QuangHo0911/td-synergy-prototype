import * as THREE from 'three';
import type { HeroDragPayload } from '../core/EventBus';
import type { GameState } from '../core/GameState';
import type {
  EnemyTypeId,
  GameSnapshot,
  HeroConfig,
  OriginId,
  StarLevel,
  SynergyModifiers,
  Vec2,
} from '../core/types';
import { ENEMIES } from '../data/enemies.data';
import { HERO_MAP } from '../data/heroes.data';
import { getHeroModelBundle } from '../data/heroModels.data';
import { getEnemyModelConfig, getMapSlotSurfaceY } from '../data/worldModels.data';
import { computeEffectiveHeroStats } from '../systems/SynergySystem';
import { ActionSequencer, BASIC_ATTACK_MOVE } from './ActionSequencer';
import {
  EnemyGltfController,
  HeroGltfController,
  VoxelAssetLibrary,
} from './VoxelAssetLibrary';
import { VoxelRig } from './VoxelRig';
import { WebGL2Engine } from './WebGL2Engine';

const WORLD_SCALE = 0.02;
const TOUCH_DRAG_OFFSET_Y = 56;

interface RenderedHero {
  uid: string;
  heroId: string;
  slotIndex: number;
  mapX: number;
  mapY: number;
  anchor: THREE.Group;
  rankRing: THREE.Mesh | null;
  fallbackRig: VoxelRig | null;
  sequencer: ActionSequencer | null;
  gltf: HeroGltfController | null;
  loadToken: number;
  attackCooldown: number;
  shotCounter: number;
  wardenPulseTimer: number;
  star: StarLevel;
}

interface ActiveEnemy {
  id: number;
  typeId: EnemyTypeId;
  pathIndex: number;
  x: number;
  y: number;
  hp: number;
  maxHp: number;
  baseSpeed: number;
  armor: number;
  baseDamage: number;
  bountyGold: number;
  freezeImmune: boolean;
  radius: number;
  waypointIndex: number;
  distanceTraveled: number;
  burnTimer: number;
  burnTickAcc: number;
  slowTimer: number;
  frostStacks: number;
  freezeTimer: number;
  stunTimer: number;
  rootTimer: number;
  armorShredActive: boolean;
  dead: boolean;
  group: THREE.Group;
  modelHolder: THREE.Group;
  gltf: EnemyGltfController | null;
  fallbackMeshGroup: THREE.Group | null;
  bodyMat: THREE.MeshStandardMaterial | null;
  baseColor: number;
  statusRing: THREE.Mesh;
  hpBg: THREE.Mesh;
  hpFill: THREE.Mesh;
  hitAnimCooldown: number;
}

interface ActiveProjectile {
  x: number;
  y: number;
  vx: number;
  vy: number;
  flightY: number;
  speed: number;
  target: ActiveEnemy | null;
  targetX: number;
  targetY: number;
  sourceHeroCfg: HeroConfig;
  sourceStar: StarLevel;
  damage: number;
  isCrit: boolean;
  armorPenetration: number;
  splashRadius: number;
  pierceLeft: number;
  hitEnemyIds: Set<number>;
  triggersArtilleryStun: boolean;
  triggersVoltChain: boolean;
  obj: THREE.Object3D;
  ownsResources: boolean;
}

interface ActiveVfx {
  obj: THREE.Object3D;
  life: number;
  maxLife: number;
  growSpeed: number;
  baseScale: number;
  kind: 'ring' | 'line' | 'glb';
  ownsResources: boolean;
}

interface SpawnQueueItem {
  spawnAtMs: number;
  enemyId: EnemyTypeId;
  hpScale: number;
  pathIndex: number;
}

/**
 * 3D Voxel Stage built on Three.js + WebGL2:
 * - Dynamic Biome terrain (InstancedMesh), multi-path roads, Spawn portals & Base citadel
 * - Highlighted Special Boost Slots (+20% AS / +15% RNG / +15% DMG) + 3D Range Ring
 * - Real-time 3D Voxel Combat Loop synced with GameState (10 Maps, Synergies, Wave Completion)
 */
export class VoxelStage {
  public readonly engine: WebGL2Engine;
  public readonly camera: THREE.PerspectiveCamera;
  private readonly gameState: GameState;
  private snapshot: GameSnapshot;

  private readonly raycaster = new THREE.Raycaster();
  private readonly pointer = new THREE.Vector2();

  private readonly mapGroup = new THREE.Group();
  private readonly heroesGroup = new THREE.Group();
  private readonly combatGroup = new THREE.Group();
  private readonly vfxGroup = new THREE.Group();

  private slotMeshes: THREE.Mesh[] = [];
  private boostRingMeshes: THREE.Mesh[] = [];
  private mapFallbackGroup: THREE.Group | null = null;
  private mapGlbRoot: THREE.Object3D | null = null;
  private mapLoadToken = 0;
  private has3dMapLoaded = false;
  private rangeRingMesh: THREE.Mesh | null = null;
  private dragHologramGroup: THREE.Group | null = null;
  private dragRangeRingMesh: THREE.Mesh | null = null;
  private dragRangeRingRadius = -1;
  private dragHoveredSlotIndex: number | null = null;
  private activeDragHeroUid: string | null = null;
  private activeCanvasPointerId: number | null = null;
  private readonly dragGroundPlane = new THREE.Plane(new THREE.Vector3(0, 1, 0), -0.25);
  private readonly dragRayHitPoint = new THREE.Vector3();
  private readonly assets = new VoxelAssetLibrary();
  private readonly heroVisuals = new Map<string, RenderedHero>();

  private enemies: ActiveEnemy[] = [];
  private projectiles: ActiveProjectile[] = [];
  private vfxList: ActiveVfx[] = [];
  private spawnQueue: SpawnQueueItem[] = [];
  private waveElapsedMs = 0;
  private enemyIdCounter = 1;
  private lastTime = 0;
  private unsubscribers: (() => void)[] = [];

  // Shared reusable geometries (disposed on stage.dispose)
  private readonly projGeo = new THREE.BoxGeometry(0.18, 0.18, 0.18);
  private readonly hpBgGeo = new THREE.PlaneGeometry(0.75, 0.1);
  private readonly hpFillGeo = new THREE.PlaneGeometry(0.75, 0.1);
  private readonly hpBgMat = new THREE.MeshBasicMaterial({ color: 0x0f172a, side: THREE.DoubleSide });
  private readonly enemyStatusRingGeo = new THREE.RingGeometry(0.32, 0.44, 16);
  private readonly contactShadowGeo = new THREE.CircleGeometry(0.46, 20);
  private readonly contactShadowTex: THREE.CanvasTexture;
  private readonly contactShadowMat: THREE.MeshBasicMaterial;

  constructor(container: HTMLElement, gameState: GameState) {
    this.gameState = gameState;
    this.snapshot = gameState.getSnapshot();

    this.engine = new WebGL2Engine({
      container,
      backgroundColor: gameState.map.palette.bg,
      maxPixelRatio: 1.5,
    });

    this.contactShadowTex = this.createContactShadowTexture();
    this.contactShadowMat = new THREE.MeshBasicMaterial({
      map: this.contactShadowTex,
      transparent: true,
      opacity: 0.42,
      depthWrite: false,
    });

    const aspect = Math.max(1, container.clientWidth) / Math.max(1, container.clientHeight);
    this.camera = new THREE.PerspectiveCamera(36, aspect, 1.5, 130);
    this.fitCameraToViewport(Math.max(1, container.clientWidth), Math.max(1, container.clientHeight));
    this.engine.attachCamera(this.camera, (w, h) => this.fitCameraToViewport(w, h));

    this.setupLights();
    this.engine.scene.add(this.mapGroup, this.heroesGroup, this.combatGroup, this.vfxGroup);
    this.rebuildMapGeometry();

    this.engine.canvas.addEventListener('pointerdown', this.onPointerDown);
    this.engine.canvas.addEventListener('pointermove', this.onPointerMove);
    this.engine.canvas.addEventListener('pointerup', this.onPointerUp);
    this.engine.canvas.addEventListener('pointercancel', this.onPointerCancel);

    this.unsubscribers.push(
      this.gameState.events.on('state:changed', (snap) => {
        this.snapshot = snap;
        this.preloadActiveRosterModels();
        this.syncHeroes();
        this.updateSlotPadVisuals();
        this.updateRangeRing();
      }),
      this.gameState.events.on('map:changed', () => {
        this.clearDragPreview();
        this.clearCombatEntities();
        this.clearHeroVisuals();
        this.rebuildMapGeometry();
      }),
      this.gameState.events.on('game:reset', () => {
        this.clearDragPreview();
        this.clearCombatEntities();
        this.preloadActiveRosterModels();
        this.syncHeroes();
        this.updateSlotPadVisuals();
        this.updateRangeRing();
      }),
      this.gameState.events.on('hero:drag-start', (payload) => {
        this.handleHeroDragUpdate(payload);
      }),
      this.gameState.events.on('hero:drag-move', (payload) => {
        this.handleHeroDragUpdate(payload);
      }),
      this.gameState.events.on('hero:drag-end', (payload) => {
        this.handleHeroDragEnd(payload);
      }),
      this.gameState.events.on('wave:start', ({ waveNumber }) => {
        this.beginWaveSpawning(waveNumber);
      }),
      this.gameState.events.on('hero:merged', ({ hero }) => {
        this.assets.preloadHeroTier(hero.heroId, hero.star);
        if (hero.location === 'board') {
          const slot = this.gameState.map.buildSlots[hero.slotIndex];
          if (slot) {
            this.spawnPulseRing(slot.x, slot.y, 44, 0xfde047);
          }
        }
      }),
    );

    this.assets.preloadAllEnemies();
    this.preloadActiveRosterModels();
    this.syncHeroes();
    this.updateSlotPadVisuals();
    this.engine.renderer.setAnimationLoop(this.tick);
  }

  private mapToWorld(x: number, y: number): THREE.Vector3 {
    const map = this.gameState.map;
    return new THREE.Vector3(
      (x - map.width * 0.5) * WORLD_SCALE,
      0,
      (y - map.height * 0.5) * WORLD_SCALE,
    );
  }

  private createContactShadowTexture(): THREE.CanvasTexture {
    const size = 64;
    const canvas = document.createElement('canvas');
    canvas.width = size;
    canvas.height = size;
    const ctx = canvas.getContext('2d');
    if (ctx) {
      const grad = ctx.createRadialGradient(size / 2, size / 2, 2, size / 2, size / 2, size / 2);
      grad.addColorStop(0, 'rgba(14, 38, 52, 0.92)');
      grad.addColorStop(0.55, 'rgba(14, 38, 52, 0.42)');
      grad.addColorStop(1, 'rgba(14, 38, 52, 0.0)');
      ctx.fillStyle = grad;
      ctx.fillRect(0, 0, size, size);
    }
    const tex = new THREE.CanvasTexture(canvas);
    tex.colorSpace = THREE.SRGBColorSpace;
    return tex;
  }

  private createContactShadowDisc(scale = 1): THREE.Mesh {
    const disc = new THREE.Mesh(this.contactShadowGeo, this.contactShadowMat);
    disc.rotation.x = -Math.PI / 2;
    disc.position.y = 0.032;
    disc.scale.setScalar(scale);
    return disc;
  }

  private setupLights(): void {
    const hemi = new THREE.HemisphereLight(0xe0f2fe, 0x1e293b, 1.15);
    const dir = new THREE.DirectionalLight(0xfffbeb, 1.45);
    dir.position.set(10, 18, 12);
    dir.castShadow = true;
    dir.shadow.mapSize.set(1024, 1024);
    dir.shadow.camera.near = 2;
    dir.shadow.camera.far = 45;
    dir.shadow.camera.left = -13;
    dir.shadow.camera.right = 13;
    dir.shadow.camera.top = 10;
    dir.shadow.camera.bottom = -10;
    dir.shadow.bias = -0.0005;
    this.engine.scene.add(hemi, dir);
  }

  private clearMapVisuals(): void {
    this.mapLoadToken += 1;
    this.has3dMapLoaded = false;

    // Detach shared GLB diorama clone WITHOUT disposing template GPU resources owned by VoxelAssetLibrary
    if (this.mapGlbRoot) {
      this.mapGroup.remove(this.mapGlbRoot);
      this.mapGlbRoot = null;
    }

    if (this.mapFallbackGroup) {
      this.mapGroup.remove(this.mapFallbackGroup);
      WebGL2Engine.disposeObject3D(this.mapFallbackGroup);
      this.mapFallbackGroup = null;
    }

    while (this.mapGroup.children.length > 0) {
      const child = this.mapGroup.children[0];
      this.mapGroup.remove(child);
      WebGL2Engine.disposeObject3D(child);
    }
    this.slotMeshes = [];
    this.boostRingMeshes = [];
  }

  private rebuildMapGeometry(): void {
    this.clearMapVisuals();

    const map = this.gameState.map;
    this.engine.scene.background = new THREE.Color(map.palette.bg);

    // All 10 Maps: Build instant procedural fallback terrain/roads/portals while the Blender 3D Voxel Diorama GLB loads
    const fallbackGroup = new THREE.Group();
    this.mapFallbackGroup = fallbackGroup;
    this.mapGroup.add(fallbackGroup);

    // 1. Biome Ground Terrain (InstancedMesh — single draw call)
    const cols = 18;
    const rows = 12;
    const tileGeo = new THREE.BoxGeometry(0.96, 0.5, 0.96);
    const tileMat = new THREE.MeshStandardMaterial({ roughness: 0.92, metalness: 0.02 });
    const instanced = new THREE.InstancedMesh(tileGeo, tileMat, cols * rows);
    instanced.receiveShadow = true;

    const dummy = new THREE.Object3D();
    const colorA = new THREE.Color(map.palette.groundA);
    const colorB = new THREE.Color(map.palette.groundB);

    let idx = 0;
    for (let r = 0; r < rows; r += 1) {
      for (let c = 0; c < cols; c += 1) {
        dummy.position.set(c - cols * 0.5 + 0.5, -0.25, r - rows * 0.5 + 0.5);
        dummy.updateMatrix();
        instanced.setMatrixAt(idx, dummy.matrix);
        instanced.setColorAt(idx, (r + c) % 2 === 0 ? colorA : colorB);
        idx += 1;
      }
    }
    instanced.instanceMatrix.needsUpdate = true;
    if (instanced.instanceColor) instanced.instanceColor.needsUpdate = true;
    fallbackGroup.add(instanced);

    // 2. Multi-Path Roads + Spawn Crystals + Base Gate (fallback only)
    const roadMat = new THREE.MeshStandardMaterial({
      color: map.palette.road,
      roughness: 0.85,
      metalness: 0.05,
    });
    const spawnPositions = new Set<string>();
    const basePositions = new Set<string>();

    for (const path of map.paths) {
      for (let i = 0; i < path.length - 1; i += 1) {
        const a = this.mapToWorld(path[i].x, path[i].y);
        const b = this.mapToWorld(path[i + 1].x, path[i + 1].y);
        const dist = a.distanceTo(b);
        if (dist < 0.01) continue;

        const segGeo = new THREE.BoxGeometry(dist + 0.72, 0.08, 0.72);
        const segMesh = new THREE.Mesh(segGeo, roadMat);
        segMesh.position.set((a.x + b.x) * 0.5, 0.04, (a.z + b.z) * 0.5);
        segMesh.rotation.y = -Math.atan2(b.z - a.z, b.x - a.x);
        segMesh.receiveShadow = true;
        fallbackGroup.add(segMesh);
      }

      const startPt = path[0];
      const startKey = `${startPt.x},${startPt.y}`;
      if (!spawnPositions.has(startKey)) {
        spawnPositions.add(startKey);
        const sp = this.mapToWorld(startPt.x + 18, startPt.y);
        const portal = new THREE.Mesh(
          new THREE.BoxGeometry(0.65, 1.0, 0.65),
          new THREE.MeshStandardMaterial({
            color: 0xef4444,
            emissive: 0xb91c1c,
            emissiveIntensity: 0.6,
            roughness: 0.4,
          }),
        );
        portal.position.set(sp.x, 0.5, sp.z);
        portal.castShadow = true;
        fallbackGroup.add(portal);
      }

      const endPt = path[path.length - 1];
      const endKey = `${endPt.x},${endPt.y}`;
      if (!basePositions.has(endKey)) {
        basePositions.add(endKey);
        const bp = this.mapToWorld(endPt.x - 18, endPt.y);
        const citadel = new THREE.Mesh(
          new THREE.BoxGeometry(0.85, 1.35, 0.85),
          new THREE.MeshStandardMaterial({
            color: 0x3b82f6,
            emissive: 0x1d4ed8,
            emissiveIntensity: 0.55,
            roughness: 0.35,
          }),
        );
        citadel.position.set(bp.x, 0.675, bp.z);
        citadel.castShadow = true;
        fallbackGroup.add(citadel);
      }
    }

    // 3. Interactive Build Slot Pads (raycast hit targets + selection/placement glow)
    const padGeo = new THREE.BoxGeometry(1.15, 0.16, 1.15);
    map.buildSlots.forEach((slot, slotIndex) => {
      const hasBoost = Boolean(slot.boost);
      const padMat = new THREE.MeshStandardMaterial({
        color: hasBoost ? slot.boost!.color : 0x334155,
        emissive: hasBoost ? slot.boost!.color : 0x0f766e,
        emissiveIntensity: hasBoost ? 0.5 : 0.25,
        roughness: 0.6,
        transparent: true,
        opacity: 1,
      });
      const mesh = new THREE.Mesh(padGeo, padMat);
      const pos = this.mapToWorld(slot.x, slot.y);
      mesh.position.set(pos.x, 0.08, pos.z);
      mesh.receiveShadow = true;
      mesh.userData = { slotIndex };
      this.slotMeshes.push(mesh);
      this.mapGroup.add(mesh);

      // Visual glowing ring around Special Boost Slots
      if (slot.boost) {
        const ring = new THREE.Mesh(
          new THREE.RingGeometry(0.68, 0.84, 24),
          new THREE.MeshBasicMaterial({
            color: slot.boost.color,
            side: THREE.DoubleSide,
            transparent: true,
            opacity: 0.85,
          }),
        );
        ring.rotation.x = -Math.PI / 2;
        ring.position.set(pos.x, 0.18, pos.z);
        ring.userData = { slotIndex };
        this.boostRingMeshes.push(ring);
        this.mapGroup.add(ring);
      }
    });

    // 4. Load the Blender 3D Voxel Diorama GLB for this map and hot-swap cleanly
    const loadToken = this.mapLoadToken;
    const mapId = map.id;
    void this.assets.instantiateMap(mapId).then((glbRoot) => {
      if (!glbRoot || this.mapLoadToken !== loadToken || this.gameState.map.id !== mapId) {
        return;
      }

      if (this.mapFallbackGroup) {
        this.mapGroup.remove(this.mapFallbackGroup);
        WebGL2Engine.disposeObject3D(this.mapFallbackGroup);
        this.mapFallbackGroup = null;
      }

      this.mapGlbRoot = glbRoot;
      glbRoot.updateMatrixWorld(true);
      glbRoot.traverse((node) => {
        if (node !== glbRoot) node.matrixAutoUpdate = false;
      });
      this.mapGroup.add(glbRoot);
      this.has3dMapLoaded = true;

      // Align interactive slot hitboxes & boost rings flush with each sculpted voxel pedestal
      this.slotMeshes.forEach((mesh, slotIndex) => {
        const surfaceY = getMapSlotSurfaceY(this.gameState.map, slotIndex, true);
        mesh.position.y = surfaceY - 0.06;
      });
      for (const ring of this.boostRingMeshes) {
        const slotIndex = ring.userData.slotIndex as number;
        const surfaceY = getMapSlotSurfaceY(this.gameState.map, slotIndex, true);
        ring.position.y = surfaceY + 0.03;
      }

      this.updateSlotPadVisuals();
      this.syncHeroes();
      this.updateRangeRing();
    });
  }

  private updateSlotPadVisuals(): void {
    const selectingBench = this.snapshot.selected?.kind === 'bench';
    this.slotMeshes.forEach((mesh, slotIndex) => {
      const slot = this.gameState.map.buildSlots[slotIndex];
      if (!slot) return;
      const mat = mesh.material as THREE.MeshStandardMaterial;
      const occupied = this.snapshot.board[slotIndex];
      const isSelectedBoard =
        occupied &&
        this.snapshot.selected?.kind === 'board' &&
        this.snapshot.selected.uid === occupied.uid;

      if (isSelectedBoard) {
        mat.color.setHex(0xfef08a);
        mat.emissive.setHex(0xfacc15);
        mat.emissiveIntensity = 0.75;
        mat.opacity = this.has3dMapLoaded ? 0.65 : 1;
      } else if (!occupied && this.dragHoveredSlotIndex === slotIndex) {
        mat.color.setHex(slot.boost ? slot.boost.color : 0x4ade80);
        mat.emissive.setHex(0x86efac);
        mat.emissiveIntensity = 1.25;
        mat.opacity = this.has3dMapLoaded ? 0.85 : 1;
      } else if (!occupied && (selectingBench || this.activeDragHeroUid !== null)) {
        mat.color.setHex(slot.boost ? slot.boost.color : 0x10b981);
        mat.emissive.setHex(0x34d399);
        mat.emissiveIntensity = 0.85;
        mat.opacity = this.has3dMapLoaded ? 0.62 : 1;
      } else if (slot.boost) {
        mat.color.setHex(slot.boost.color);
        mat.emissive.setHex(slot.boost.color);
        mat.emissiveIntensity = 0.45;
        mat.opacity = this.has3dMapLoaded ? 0.14 : 1;
      } else {
        mat.color.setHex(occupied ? 0x475569 : 0x334155);
        mat.emissive.setHex(0x0f766e);
        mat.emissiveIntensity = occupied ? 0.12 : 0.25;
        mat.opacity = this.has3dMapLoaded ? 0.04 : 1;
      }
      mat.depthWrite = mat.opacity >= 0.99;
    });
  }

  private updateRangeRing(): void {
    if (this.rangeRingMesh) {
      this.vfxGroup.remove(this.rangeRingMesh);
      WebGL2Engine.disposeObject3D(this.rangeRingMesh);
      this.rangeRingMesh = null;
    }

    if (!this.snapshot.selected || this.snapshot.selected.kind !== 'board') return;
    const hero = this.snapshot.board.find((h) => h?.uid === this.snapshot.selected?.uid);
    if (!hero) return;

    const slot = this.gameState.map.buildSlots[hero.slotIndex];
    if (!slot) return;

    const stats = computeEffectiveHeroStats(hero, this.snapshot.synergyModifiers, slot.boost);
    const radiusWorld = stats.range * WORLD_SCALE;
    const ringGeo = new THREE.RingGeometry(Math.max(0.1, radiusWorld - 0.08), radiusWorld, 48);
    const ringMat = new THREE.MeshBasicMaterial({
      color: slot.boost ? slot.boost.color : 0x38bdf8,
      side: THREE.DoubleSide,
      transparent: true,
      opacity: 0.72,
    });
    const ring = new THREE.Mesh(ringGeo, ringMat);
    const pos = this.mapToWorld(slot.x, slot.y);
    const slotY = getMapSlotSurfaceY(this.gameState.map, hero.slotIndex, this.has3dMapLoaded);
    ring.rotation.x = -Math.PI / 2;
    ring.position.set(pos.x, slotY + 0.03, pos.z);
    this.vfxGroup.add(ring);
    this.rangeRingMesh = ring;
  }

  private disposeHeroVisual(visual: RenderedHero): void {
    visual.loadToken += 1;
    if (visual.gltf) {
      visual.anchor.remove(visual.gltf.root);
      visual.gltf.dispose();
      visual.gltf = null;
    }
    if (visual.fallbackRig) {
      visual.anchor.remove(visual.fallbackRig.root);
      WebGL2Engine.disposeObject3D(visual.fallbackRig.root);
      visual.fallbackRig = null;
      visual.sequencer = null;
    }
    if (visual.rankRing) {
      visual.anchor.remove(visual.rankRing);
      WebGL2Engine.disposeObject3D(visual.rankRing);
      visual.rankRing = null;
    }
    this.heroesGroup.remove(visual.anchor);
  }

  private clearHeroVisuals(): void {
    for (const visual of this.heroVisuals.values()) {
      this.disposeHeroVisual(visual);
    }
    this.heroVisuals.clear();
  }

  private preloadActiveRosterModels(): void {
    const ownedCounts = new Map<string, number>();

    for (const offer of this.snapshot.shop) {
      if (offer.heroId) {
        this.assets.preloadHeroTier(offer.heroId, 1);
      }
    }

    const owned = [...this.snapshot.bench, ...this.snapshot.board];
    for (const hero of owned) {
      if (!hero) continue;
      this.assets.preloadHeroTier(hero.heroId, hero.star);
      const key = `${hero.heroId}:${hero.star}`;
      const nextCount = (ownedCounts.get(key) ?? 0) + 1;
      ownedCounts.set(key, nextCount);
      // Proactively warm the next star tier when the player holds 2 copies (about to auto-merge)
      if (nextCount >= 2 && hero.star < 3) {
        this.assets.preloadHeroTier(hero.heroId, (hero.star + 1) as StarLevel);
      }
    }
  }

  private createRankRing(star: StarLevel): THREE.Mesh | null {
    if (star === 1) return null;
    const isThree = star === 3;
    const ring = new THREE.Mesh(
      new THREE.RingGeometry(isThree ? 0.46 : 0.43, isThree ? 0.56 : 0.51, isThree ? 6 : 24),
      new THREE.MeshBasicMaterial({
        color: isThree ? 0xfacc15 : 0x93c5fd,
        side: THREE.DoubleSide,
        transparent: true,
        opacity: isThree ? 0.85 : 0.72,
      }),
    );
    ring.rotation.x = -Math.PI / 2;
    ring.position.y = 0.025;
    return ring;
  }

  private createHeroRig(heroId: string, star: StarLevel): VoxelRig {
    const def = HERO_MAP[heroId];
    const primary =
      def?.origin === 'pyro' ? 0xef4444 : def?.origin === 'frost' ? 0x38bdf8 : 0xfacc15;
    const accent =
      def?.origin === 'pyro' ? 0xf97316 : def?.origin === 'frost' ? 0x7dd3fc : 0xc084fc;
    return new VoxelRig(
      { primary, secondary: 0x1e293b, accent },
      { star, heroClass: def?.heroClass ?? 'marksman' },
    );
  }

  private loadHeroGltfModel(visual: RenderedHero, heroId: string, star: StarLevel): void {
    const token = ++visual.loadToken;
    this.assets.preloadHeroTier(heroId, star);

    void this.assets.instantiateCharacter(heroId, star).then((ctrl) => {
      if (!ctrl) return;
      if (visual.loadToken !== token || this.heroVisuals.get(visual.uid) !== visual) {
        ctrl.dispose();
        return;
      }

      if (visual.gltf) {
        visual.anchor.remove(visual.gltf.root);
        visual.gltf.dispose();
      }
      if (visual.fallbackRig) {
        visual.anchor.remove(visual.fallbackRig.root);
        WebGL2Engine.disposeObject3D(visual.fallbackRig.root);
        visual.fallbackRig = null;
        visual.sequencer = null;
      }

      visual.gltf = ctrl;
      visual.anchor.add(ctrl.root);
    });
  }

  private syncHeroes(): void {
    const activeIds = new Set<string>();

    this.snapshot.board.forEach((hero, slotIndex) => {
      if (!hero) return;
      const slot = this.gameState.map.buildSlots[slotIndex];
      if (!slot) return;

      activeIds.add(hero.uid);
      let visual = this.heroVisuals.get(hero.uid);
      if (!visual) {
        const anchor = new THREE.Group();
        const fallbackRig = this.createHeroRig(hero.heroId, hero.star);
        const sequencer = new ActionSequencer(fallbackRig);
        const rankRing = this.createRankRing(hero.star);
        anchor.add(this.createContactShadowDisc(1.05));
        anchor.add(fallbackRig.root);
        if (rankRing) anchor.add(rankRing);
        this.heroesGroup.add(anchor);

        visual = {
          uid: hero.uid,
          heroId: hero.heroId,
          slotIndex,
          mapX: slot.x,
          mapY: slot.y,
          anchor,
          rankRing,
          fallbackRig,
          sequencer,
          gltf: null,
          loadToken: 0,
          attackCooldown: 0,
          shotCounter: 0,
          wardenPulseTimer: 2.5,
          star: hero.star,
        };
        this.heroVisuals.set(hero.uid, visual);
        this.loadHeroGltfModel(visual, hero.heroId, hero.star);
      } else if (visual.star !== hero.star) {
        // Upgrade seamlessly to the new star tier's distinct 3D Voxel GLB model
        visual.star = hero.star;
        if (visual.rankRing) {
          visual.anchor.remove(visual.rankRing);
          WebGL2Engine.disposeObject3D(visual.rankRing);
        }
        visual.rankRing = this.createRankRing(hero.star);
        if (visual.rankRing) visual.anchor.add(visual.rankRing);

        if (!visual.gltf && visual.fallbackRig) {
          visual.anchor.remove(visual.fallbackRig.root);
          WebGL2Engine.disposeObject3D(visual.fallbackRig.root);
          const nextFallback = this.createHeroRig(hero.heroId, hero.star);
          visual.fallbackRig = nextFallback;
          visual.sequencer = new ActionSequencer(nextFallback);
          visual.anchor.add(nextFallback.root);
        }

        this.loadHeroGltfModel(visual, hero.heroId, hero.star);
      }

      const pos = this.mapToWorld(slot.x, slot.y);
      const slotY = getMapSlotSurfaceY(this.gameState.map, slotIndex, this.has3dMapLoaded);
      visual.anchor.position.set(pos.x, slotY, pos.z);
    });

    for (const [uid, visual] of this.heroVisuals.entries()) {
      if (!activeIds.has(uid)) {
        this.disposeHeroVisual(visual);
        this.heroVisuals.delete(uid);
      }
    }
  }

  private beginWaveSpawning(waveNumber: number): void {
    const waveCfg = this.gameState.map.waves[waveNumber - 1];
    if (!waveCfg) return;

    this.spawnQueue = [];
    this.waveElapsedMs = 0;

    // Independent timeline cursor per pathIndex so dual-spawn waves emerge concurrently!
    const pathCursors = new Map<number, number>();
    for (const group of waveCfg.groups) {
      const pIdx = group.pathIndex ?? 0;
      let cursor = pathCursors.get(pIdx) ?? 300;
      if (group.delayMs) cursor += group.delayMs;
      for (let i = 0; i < group.count; i += 1) {
        this.spawnQueue.push({
          spawnAtMs: cursor,
          enemyId: group.enemyId,
          hpScale: waveCfg.hpScale,
          pathIndex: pIdx,
        });
        cursor += group.intervalMs;
      }
      pathCursors.set(pIdx, cursor);
    }

    this.spawnQueue.sort((a, b) => a.spawnAtMs - b.spawnAtMs);
  }

  private disposeEnemy(enemy: ActiveEnemy): void {
    this.combatGroup.remove(enemy.group);

    // Stop AnimationMixer and detach shared GLB root WITHOUT disposing cached template GPU resources
    if (enemy.gltf) {
      enemy.modelHolder.remove(enemy.gltf.root);
      enemy.gltf.dispose();
      enemy.gltf = null;
    }

    if (enemy.fallbackMeshGroup) {
      enemy.modelHolder.remove(enemy.fallbackMeshGroup);
      WebGL2Engine.disposeObject3D(enemy.fallbackMeshGroup);
      enemy.fallbackMeshGroup = null;
      enemy.bodyMat = null;
    }

    const statusMat = enemy.statusRing.material as THREE.Material;
    statusMat.dispose();

    const hpFillMat = enemy.hpFill.material as THREE.Material;
    hpFillMat.dispose();
  }

  private disposeProjectileVisual(p: ActiveProjectile): void {
    this.combatGroup.remove(p.obj);
    if (p.ownsResources && p.obj instanceof THREE.Mesh) {
      const mats = Array.isArray(p.obj.material) ? p.obj.material : [p.obj.material];
      for (const m of mats) m.dispose();
    }
  }

  private disposeVfxVisual(v: ActiveVfx): void {
    this.vfxGroup.remove(v.obj);
    if (v.ownsResources) {
      WebGL2Engine.disposeObject3D(v.obj);
    }
  }

  private clearCombatEntities(): void {
    for (const e of this.enemies) {
      this.disposeEnemy(e);
    }
    this.enemies = [];

    for (const p of this.projectiles) {
      this.disposeProjectileVisual(p);
    }
    this.projectiles = [];

    for (const v of this.vfxList) {
      this.disposeVfxVisual(v);
    }
    this.vfxList = [];

    this.spawnQueue = [];
    this.waveElapsedMs = 0;
  }

  private spawnEnemy(typeId: EnemyTypeId, hpScale: number, pathIndex: number): void {
    const cfg = ENEMIES[typeId];
    const modelCfg = getEnemyModelConfig(typeId);
    const paths = this.gameState.map.paths;
    const safePathIdx = pathIndex >= 0 && pathIndex < paths.length ? pathIndex : 0;
    const waypoints = paths[safePathIdx];
    const start = waypoints[0];
    const nextPt = waypoints[1] ?? start;
    const maxHp = Math.round(cfg.maxHp * hpScale);

    const group = new THREE.Group();
    const shadowScale = typeId === 'boss' ? 1.65 : typeId === 'armored' ? 1.15 : typeId === 'swarm' ? 0.72 : 0.92;
    group.add(this.createContactShadowDisc(shadowScale));
    const modelHolder = new THREE.Group();
    const initDx = nextPt.x - start.x;
    const initDy = nextPt.y - start.y;
    if (Math.hypot(initDx, initDy) > 0.01) {
      modelHolder.rotation.y = Math.atan2(initDx, initDy);
    }
    group.add(modelHolder);

    const gltf = this.assets.instantiateEnemySync(typeId);
    let fallbackMeshGroup: THREE.Group | null = null;
    let bodyMat: THREE.MeshStandardMaterial | null = null;

    if (gltf) {
      modelHolder.add(gltf.root);
    } else {
      // Lightweight fallback box while GLB finishes downloading
      fallbackMeshGroup = new THREE.Group();
      const size = Math.max(0.32, cfg.radius * WORLD_SCALE * 1.9);
      bodyMat = new THREE.MeshStandardMaterial({
        color: cfg.color,
        roughness: 0.7,
        metalness: typeId === 'armored' ? 0.45 : 0.1,
      });
      const bodyMesh = new THREE.Mesh(new THREE.BoxGeometry(size, size * 1.15, size), bodyMat);
      bodyMesh.position.y = size * 0.58;
      bodyMesh.castShadow = true;
      fallbackMeshGroup.add(bodyMesh);
      modelHolder.add(fallbackMeshGroup);
    }

    // Clean ground status ring (freeze / root / burn) — never mutates shared GLB materials
    const statusRing = new THREE.Mesh(
      this.enemyStatusRingGeo,
      new THREE.MeshBasicMaterial({
        color: 0x38bdf8,
        side: THREE.DoubleSide,
        transparent: true,
        opacity: 0.85,
      }),
    );
    statusRing.rotation.x = -Math.PI / 2;
    statusRing.position.y = 0.05;
    statusRing.scale.setScalar(typeId === 'boss' ? 1.85 : typeId === 'armored' ? 1.25 : 1.0);
    statusRing.visible = false;
    group.add(statusRing);

    // Overhead HP bar facing camera (independent of modelHolder yaw)
    const hpBarY = modelCfg.hpBarY;
    const hpBg = new THREE.Mesh(this.hpBgGeo, this.hpBgMat);
    hpBg.position.set(0, hpBarY, 0);
    hpBg.rotation.x = -0.7;

    const hpFillMat = new THREE.MeshBasicMaterial({ color: 0x22c55e, side: THREE.DoubleSide });
    const hpFill = new THREE.Mesh(this.hpFillGeo, hpFillMat);
    hpFill.position.set(0, hpBarY + 0.01, 0.01);
    hpFill.rotation.x = -0.7;
    if (typeId === 'boss') {
      hpBg.scale.set(1.5, 1.35, 1);
      hpFill.scale.set(1.5, 1.35, 1);
    }
    group.add(hpBg, hpFill);

    const wPos = this.mapToWorld(start.x, start.y);
    group.position.set(wPos.x, 0.01, wPos.z);
    this.combatGroup.add(group);

    const enemy: ActiveEnemy = {
      id: this.enemyIdCounter++,
      typeId,
      pathIndex: safePathIdx,
      x: start.x,
      y: start.y,
      hp: maxHp,
      maxHp,
      baseSpeed: cfg.speed,
      armor: cfg.armor,
      baseDamage: cfg.baseDamage,
      bountyGold: cfg.bountyGold,
      freezeImmune: Boolean(cfg.freezeImmune),
      radius: cfg.radius,
      waypointIndex: 1,
      distanceTraveled: 0,
      burnTimer: 0,
      burnTickAcc: 0,
      slowTimer: 0,
      frostStacks: 0,
      freezeTimer: 0,
      stunTimer: 0,
      rootTimer: 0,
      armorShredActive: false,
      dead: false,
      group,
      modelHolder,
      gltf,
      fallbackMeshGroup,
      bodyMat,
      baseColor: cfg.color,
      statusRing,
      hpBg,
      hpFill,
      hitAnimCooldown: 0,
    };
    this.enemies.push(enemy);

    // Hot-swap fallback box with rigged GLB if initial download was still in flight
    if (!gltf) {
      void this.assets.instantiateEnemy(typeId).then((loadedCtrl) => {
        if (!loadedCtrl) return;
        if (enemy.dead || !this.enemies.includes(enemy)) {
          loadedCtrl.dispose();
          return;
        }
        if (enemy.fallbackMeshGroup) {
          enemy.modelHolder.remove(enemy.fallbackMeshGroup);
          WebGL2Engine.disposeObject3D(enemy.fallbackMeshGroup);
          enemy.fallbackMeshGroup = null;
          enemy.bodyMat = null;
        }
        enemy.gltf = loadedCtrl;
        enemy.modelHolder.add(loadedCtrl.root);
      });
    }
  }

  private updateEnemies(dtSec: number): void {
    const paths = this.gameState.map.paths;
    const mods = this.snapshot.synergyModifiers;

    const wardenAuras: { x: number; y: number; range: number }[] = [];
    if (mods.wardenTier >= 1) {
      for (const hero of this.snapshot.board) {
        if (!hero) continue;
        const cfg = HERO_MAP[hero.heroId];
        if (cfg.heroClass === 'warden') {
          const slot = this.gameState.map.buildSlots[hero.slotIndex];
          const stats = computeEffectiveHeroStats(hero, mods, slot.boost);
          wardenAuras.push({ x: slot.x, y: slot.y, range: stats.range });
        }
      }
    }

    for (let i = this.enemies.length - 1; i >= 0; i -= 1) {
      const e = this.enemies[i];
      if (e.dead) {
        this.disposeEnemy(e);
        this.enemies.splice(i, 1);
        continue;
      }

      if (e.hitAnimCooldown > 0) e.hitAnimCooldown = Math.max(0, e.hitAnimCooldown - dtSec);
      if (e.slowTimer > 0) e.slowTimer = Math.max(0, e.slowTimer - dtSec);
      if (e.freezeTimer > 0) e.freezeTimer = Math.max(0, e.freezeTimer - dtSec);
      if (e.stunTimer > 0) e.stunTimer = Math.max(0, e.stunTimer - dtSec);
      if (e.rootTimer > 0) e.rootTimer = Math.max(0, e.rootTimer - dtSec);

      if (e.burnTimer > 0) {
        e.burnTimer = Math.max(0, e.burnTimer - dtSec);
        e.burnTickAcc += dtSec;
        if (e.burnTickAcc >= 0.5) {
          e.burnTickAcc -= 0.5;
          this.applyDamage(e, 3, 'magic', 0, 'pyro');
          if (e.dead) {
            this.disposeEnemy(e);
            this.enemies.splice(i, 1);
            continue;
          }
        }
      }

      e.armorShredActive = wardenAuras.some((w) => Math.hypot(e.x - w.x, e.y - w.y) <= w.range);

      let speed = e.baseSpeed;
      if (e.freezeTimer > 0 || e.stunTimer > 0 || e.rootTimer > 0) {
        speed = 0;
      } else if (e.slowTimer > 0) {
        speed *= e.freezeImmune ? 0.9 : 0.8;
      }

      const waypoints = paths[e.pathIndex];
      if (speed > 0 && e.waypointIndex < waypoints.length) {
        const targetPt: Vec2 = waypoints[e.waypointIndex];
        const dx = targetPt.x - e.x;
        const dy = targetPt.y - e.y;
        const dist = Math.hypot(dx, dy);
        const step = speed * dtSec;

        if (dist > 0.01) {
          const desiredYaw = Math.atan2(dx, dy);
          let deltaYaw = desiredYaw - e.modelHolder.rotation.y;
          while (deltaYaw > Math.PI) deltaYaw -= Math.PI * 2;
          while (deltaYaw < -Math.PI) deltaYaw += Math.PI * 2;
          e.modelHolder.rotation.y += deltaYaw * Math.min(1, dtSec * 14);
        }

        if (dist <= step) {
          e.x = targetPt.x;
          e.y = targetPt.y;
          e.distanceTraveled += dist;
          e.waypointIndex += 1;
        } else {
          e.x += (dx / dist) * step;
          e.y += (dy / dist) * step;
          e.distanceTraveled += step;
        }
      }

      if (e.waypointIndex >= waypoints.length) {
        this.gameState.damageBase(e.baseDamage);
        this.disposeEnemy(e);
        this.enemies.splice(i, 1);
        continue;
      }

      const wPos = this.mapToWorld(e.x, e.y);
      e.group.position.set(wPos.x, 0.01, wPos.z);

      // Drive skeletal walk/hit AnimationMixer synced with speed & CC status
      if (e.gltf) {
        const moveRatio = e.baseSpeed > 0 ? speed / e.baseSpeed : 0;
        e.gltf.update(dtSec, moveRatio);
      }

      // Visual status feedback via ground status ring (plus fallback bodyMat if not yet swapped)
      const ringMat = e.statusRing.material as THREE.MeshBasicMaterial;
      if (e.freezeTimer > 0) {
        e.statusRing.visible = true;
        ringMat.color.setHex(0x38bdf8);
        if (e.bodyMat) {
          e.bodyMat.emissive.setHex(0x38bdf8);
          e.bodyMat.emissiveIntensity = 0.7;
        }
      } else if (e.rootTimer > 0) {
        e.statusRing.visible = true;
        ringMat.color.setHex(0x34d399);
        if (e.bodyMat) {
          e.bodyMat.emissive.setHex(0x34d399);
          e.bodyMat.emissiveIntensity = 0.65;
        }
      } else if (e.burnTimer > 0) {
        e.statusRing.visible = true;
        ringMat.color.setHex(0xf97316);
        if (e.bodyMat) {
          e.bodyMat.emissive.setHex(0xf97316);
          e.bodyMat.emissiveIntensity = 0.55;
        }
      } else if (e.slowTimer > 0) {
        e.statusRing.visible = true;
        ringMat.color.setHex(0x7dd3fc);
        if (e.bodyMat) {
          e.bodyMat.emissive.setHex(0x000000);
          e.bodyMat.emissiveIntensity = 0;
        }
      } else {
        e.statusRing.visible = false;
        if (e.bodyMat) {
          e.bodyMat.emissive.setHex(0x000000);
          e.bodyMat.emissiveIntensity = 0;
        }
      }

      const ratio = Math.max(0.01, e.hp / e.maxHp);
      const hpWidthScale = e.typeId === 'boss' ? 1.5 : 1.0;
      e.hpFill.scale.x = ratio * hpWidthScale;
      const hpMat = e.hpFill.material as THREE.MeshBasicMaterial;
      hpMat.color.setHex(ratio > 0.5 ? 0x22c55e : ratio > 0.25 ? 0xfacc15 : 0xef4444);
    }
  }

  private updateHeroes(dtSec: number): void {
    const mods: SynergyModifiers = this.snapshot.synergyModifiers;

    for (const hero of this.snapshot.board) {
      if (!hero) continue;
      const rt = this.heroVisuals.get(hero.uid);
      if (!rt) continue;

      const cfg = HERO_MAP[hero.heroId];
      const slot = this.gameState.map.buildSlots[hero.slotIndex];
      const stats = computeEffectiveHeroStats(hero, mods, slot?.boost);

      if (cfg.heroClass === 'warden' && mods.wardenTier >= 2) {
        rt.wardenPulseTimer -= dtSec;
        if (rt.wardenPulseTimer <= 0) {
          const inRange = this.enemies.filter(
            (e) => !e.dead && Math.hypot(rt.mapX - e.x, rt.mapY - e.y) <= stats.range,
          );
          if (inRange.length > 0) {
            rt.wardenPulseTimer = 5.0;
            this.spawnPulseRing(rt.mapX, rt.mapY, stats.range, 0x34d399);
            for (const t of inRange) {
              if (!t.freezeImmune) t.rootTimer = Math.max(t.rootTimer, 1.5);
            }
          }
        }
      }

      rt.attackCooldown -= dtSec;
      if (rt.attackCooldown > 0) continue;

      // "First" targeting: enemy furthest along its path within range
      let bestTarget: ActiveEnemy | null = null;
      let maxDist = -1;
      for (const e of this.enemies) {
        if (e.dead) continue;
        const d = Math.hypot(rt.mapX - e.x, rt.mapY - e.y);
        if (d <= stats.range && e.distanceTraveled > maxDist) {
          maxDist = e.distanceTraveled;
          bestTarget = e;
        }
      }

      if (!bestTarget) continue;

      rt.attackCooldown = 1 / stats.attackSpeed;
      rt.shotCounter += 1;

      // Turn hero toward target & trigger attack Move (Blender GLB AnimationMixer or fallback sequencer)
      const hWorld = this.mapToWorld(rt.mapX, rt.mapY);
      const tWorld = this.mapToWorld(bestTarget.x, bestTarget.y);
      rt.anchor.rotation.y = Math.atan2(tWorld.x - hWorld.x, tWorld.z - hWorld.z);
      if (rt.gltf) {
        rt.gltf.playAttack(stats.attackSpeed);
      } else {
        rt.sequencer?.play(BASIC_ATTACK_MOVE);
      }

      const isCrit = stats.critChance > 0 && Math.random() < stats.critChance;
      const finalDmg = Math.round(stats.damage * (isCrit ? stats.critMultiplier : 1));
      const triggersArtilleryStun =
        cfg.heroClass === 'artillery' && mods.artilleryTier >= 2 && rt.shotCounter % 3 === 0;
      const triggersVoltChain =
        cfg.origin === 'volt' && mods.voltTier >= 2 && rt.shotCounter % 3 === 0;

      const angle = Math.atan2(bestTarget.y - rt.mapY, bestTarget.x - rt.mapX);
      const vx = Math.cos(angle) * cfg.projectileSpeed;
      const vy = Math.sin(angle) * cfg.projectileSpeed;
      const flightY = cfg.heroClass === 'warden' ? 0.2 : 0.72;

      const glbProj = this.assets.instantiateProjectileSync(cfg.id, hero.star);
      let obj: THREE.Object3D;
      let ownsResources = false;
      if (glbProj) {
        obj = glbProj;
        if (isCrit) obj.scale.multiplyScalar(1.16);
      } else {
        const projMat = new THREE.MeshBasicMaterial({ color: isCrit ? 0xfef08a : cfg.color });
        const fallbackMesh = new THREE.Mesh(this.projGeo, projMat);
        if (cfg.heroClass === 'artillery') fallbackMesh.scale.setScalar(1.45);
        obj = fallbackMesh;
        ownsResources = true;
      }

      obj.position.set(hWorld.x, flightY, hWorld.z);
      obj.rotation.y = Math.atan2(vx, vy);
      this.combatGroup.add(obj);

      this.projectiles.push({
        x: rt.mapX,
        y: rt.mapY,
        vx,
        vy,
        flightY,
        speed: cfg.projectileSpeed,
        target: bestTarget,
        targetX: bestTarget.x,
        targetY: bestTarget.y,
        sourceHeroCfg: cfg,
        sourceStar: hero.star,
        damage: finalDmg,
        isCrit,
        armorPenetration: isCrit ? stats.armorPenetration : 0,
        splashRadius: stats.splashRadius,
        pierceLeft: cfg.pierceCount ?? 1,
        hitEnemyIds: new Set<number>(),
        triggersArtilleryStun,
        triggersVoltChain,
        obj,
        ownsResources,
      });
    }
  }

  private updateProjectiles(dtSec: number): void {
    for (let i = this.projectiles.length - 1; i >= 0; i -= 1) {
      const p = this.projectiles[i];

      if (p.target && !p.target.dead && p.pierceLeft === 1) {
        p.targetX = p.target.x;
        p.targetY = p.target.y;
        const angle = Math.atan2(p.targetY - p.y, p.targetX - p.x);
        p.vx = Math.cos(angle) * p.speed;
        p.vy = Math.sin(angle) * p.speed;
      }

      p.x += p.vx * dtSec;
      p.y += p.vy * dtSec;
      const wPos = this.mapToWorld(p.x, p.y);
      p.obj.position.set(wPos.x, p.flightY, wPos.z);
      p.obj.rotation.y = Math.atan2(p.vx, p.vy);

      if (
        p.x < -50 ||
        p.x > this.gameState.map.width + 50 ||
        p.y < -50 ||
        p.y > this.gameState.map.height + 50
      ) {
        this.disposeProjectileVisual(p);
        this.projectiles.splice(i, 1);
        continue;
      }

      let hitEnemy: ActiveEnemy | null = null;
      if (p.target && !p.target.dead && !p.hitEnemyIds.has(p.target.id)) {
        if (Math.hypot(p.x - p.target.x, p.y - p.target.y) <= p.target.radius + 10) {
          hitEnemy = p.target;
        }
      }
      if (!hitEnemy) {
        for (const e of this.enemies) {
          if (e.dead || p.hitEnemyIds.has(e.id)) continue;
          if (Math.hypot(p.x - e.x, p.y - e.y) <= e.radius + 10) {
            hitEnemy = e;
            break;
          }
        }
      }

      if (hitEnemy) {
        p.hitEnemyIds.add(hitEnemy.id);
        this.resolveProjectileImpact(p, hitEnemy);
        p.pierceLeft -= 1;
        if (p.pierceLeft <= 0) {
          this.disposeProjectileVisual(p);
          this.projectiles.splice(i, 1);
        } else {
          p.target = null;
        }
      } else if (
        p.pierceLeft === 1 &&
        (!p.target || p.target.dead) &&
        Math.hypot(p.x - p.targetX, p.y - p.targetY) <= 14
      ) {
        if (p.splashRadius > 0) this.applySplashDamage(p, p.targetX, p.targetY);
        this.disposeProjectileVisual(p);
        this.projectiles.splice(i, 1);
      }
    }
  }

  private resolveProjectileImpact(p: ActiveProjectile, primary: ActiveEnemy): void {
    const mods = this.snapshot.synergyModifiers;
    const impactYaw = Math.atan2(p.vx, p.vy);
    if (p.splashRadius > 0) {
      this.applySplashDamage(p, primary.x, primary.y, impactYaw);
    } else {
      this.spawnHeroImpactFx(p.sourceHeroCfg, p.sourceStar, primary.x, primary.y, 0, impactYaw);
      this.applyDamage(
        primary,
        p.damage,
        p.sourceHeroCfg.damageType,
        p.armorPenetration,
        p.sourceHeroCfg.origin,
      );
      this.applyOriginOnHit(primary, p.sourceHeroCfg.origin, mods);
    }

    if (p.triggersVoltChain) {
      this.triggerChainLightning(primary, Math.round(p.damage * 0.65));
    }
  }

  private applySplashDamage(
    p: ActiveProjectile,
    cx: number,
    cy: number,
    impactYaw?: number,
  ): void {
    const mods = this.snapshot.synergyModifiers;
    this.spawnHeroImpactFx(p.sourceHeroCfg, p.sourceStar, cx, cy, p.splashRadius, impactYaw);
    for (const e of this.enemies) {
      if (e.dead) continue;
      if (Math.hypot(cx - e.x, cy - e.y) <= p.splashRadius + e.radius) {
        this.applyDamage(
          e,
          p.damage,
          p.sourceHeroCfg.damageType,
          p.armorPenetration,
          p.sourceHeroCfg.origin,
        );
        this.applyOriginOnHit(e, p.sourceHeroCfg.origin, mods);
        if (p.triggersArtilleryStun && !e.freezeImmune) {
          e.stunTimer = Math.max(e.stunTimer, 0.4);
        }
      }
    }
  }

  private applyOriginOnHit(enemy: ActiveEnemy, origin: HeroConfig['origin'], mods: SynergyModifiers): void {
    if (enemy.dead) return;
    if (origin === 'pyro' && mods.pyroTier >= 1) {
      enemy.burnTimer = 3.0;
    }
    if (origin === 'frost' && mods.frostTier >= 1) {
      enemy.slowTimer = 2.0;
      if (mods.frostTier >= 2 && !enemy.freezeImmune) {
        enemy.frostStacks += 1;
        if (enemy.frostStacks >= 4) {
          enemy.frostStacks = 0;
          enemy.freezeTimer = Math.max(enemy.freezeTimer, 1.2);
          this.spawnPulseRing(enemy.x, enemy.y, 26, 0x38bdf8);
        }
      }
    }
  }

  private triggerChainLightning(startEnemy: ActiveEnemy, chainDmg: number): void {
    const candidates = this.enemies
      .filter((e) => !e.dead && e.id !== startEnemy.id)
      .sort(
        (a, b) =>
          Math.hypot(startEnemy.x - a.x, startEnemy.y - a.y) -
          Math.hypot(startEnemy.x - b.x, startEnemy.y - b.y),
      )
      .slice(0, 3);

    const pts: THREE.Vector3[] = [this.mapToWorld(startEnemy.x, startEnemy.y).setY(0.6)];
    let prevX = startEnemy.x;
    let prevY = startEnemy.y;

    for (const t of candidates) {
      if (Math.hypot(prevX - t.x, prevY - t.y) > 195) break;
      this.applyDamage(t, chainDmg, 'magic', 0, 'volt');
      pts.push(this.mapToWorld(t.x, t.y).setY(0.6));
      prevX = t.x;
      prevY = t.y;
    }

    if (pts.length >= 2) {
      const lineGeo = new THREE.BufferGeometry().setFromPoints(pts);
      const lineMat = new THREE.LineBasicMaterial({ color: 0xfef08a, transparent: true, opacity: 1 });
      const line = new THREE.Line(lineGeo, lineMat);
      this.vfxGroup.add(line);
      this.vfxList.push({
        obj: line,
        life: 0.18,
        maxLife: 0.18,
        growSpeed: 0,
        baseScale: 1,
        kind: 'line',
        ownsResources: true,
      });
    }
  }

  private applyDamage(
    enemy: ActiveEnemy,
    rawDamage: number,
    damageType: 'physical' | 'magic',
    armorPenetration: number,
    sourceOrigin?: OriginId,
  ): void {
    if (enemy.dead) return;

    let effectiveDamage = rawDamage;
    if (damageType === 'physical') {
      let effectiveArmor = enemy.armor;
      if (enemy.armorShredActive) effectiveArmor = Math.max(0, effectiveArmor - 0.25);
      effectiveArmor = Math.max(0, effectiveArmor * (1 - armorPenetration));
      effectiveDamage = rawDamage * (1 - effectiveArmor);
    }

    // Biome Elemental Resistance (breaks Mono-Origin spam)
    const resist = this.gameState.map.elementalResistance;
    if (resist && sourceOrigin === resist.origin) {
      effectiveDamage *= 1 - resist.reduction;
    }

    if (enemy.freezeTimer > 0) effectiveDamage *= 1.2;

    enemy.hp -= Math.max(1, Math.round(effectiveDamage));
    if (enemy.hp > 0 && enemy.gltf && enemy.hitAnimCooldown <= 0) {
      enemy.gltf.playHit();
      enemy.hitAnimCooldown = 0.55;
    }
    if (enemy.hp <= 0) {
      enemy.dead = true;
      const wasBurning = enemy.burnTimer > 0;
      const dx = enemy.x;
      const dy = enemy.y;

      if (enemy.bountyGold > 0) {
        this.gameState.addBountyGold(enemy.bountyGold);
      }

      if (wasBurning && this.snapshot.synergyModifiers.pyroTier >= 2) {
        this.spawnPulseRing(dx, dy, 68, 0xf97316);
        for (const other of this.enemies) {
          if (!other.dead && Math.hypot(dx - other.x, dy - other.y) <= 68) {
            this.applyDamage(other, 45, 'magic', 0, 'pyro');
          }
        }
      }
    }
  }

  private spawnHeroImpactFx(
    heroCfg: HeroConfig,
    star: StarLevel,
    mapX: number,
    mapY: number,
    splashRadiusPx: number,
    yaw?: number,
  ): void {
    const glbFx = this.assets.instantiateFxSync(heroCfg.id, star);
    const bundle = getHeroModelBundle(heroCfg.id, star);
    if (!glbFx || !bundle) {
      if (splashRadiusPx > 0) {
        this.spawnPulseRing(mapX, mapY, splashRadiusPx, heroCfg.color);
      }
      return;
    }

    const pos = this.mapToWorld(mapX, mapY);
    const baseScale =
      splashRadiusPx > 0
        ? Math.max(bundle.fxBaseScale, splashRadiusPx * WORLD_SCALE * 0.92)
        : bundle.fxBaseScale;

    glbFx.position.set(pos.x, 0.12, pos.z);
    glbFx.rotation.y = yaw ?? Math.random() * Math.PI * 2;
    glbFx.scale.setScalar(baseScale * 0.35);
    this.vfxGroup.add(glbFx);

    const duration = splashRadiusPx > 0 ? 0.44 : 0.34;
    this.vfxList.push({
      obj: glbFx,
      life: duration,
      maxLife: duration,
      growSpeed: 0,
      baseScale,
      kind: 'glb',
      ownsResources: false,
    });
  }

  private spawnPulseRing(mapX: number, mapY: number, radiusPx: number, color: number): void {
    const r = Math.max(0.25, radiusPx * WORLD_SCALE);
    const ring = new THREE.Mesh(
      new THREE.RingGeometry(r * 0.72, r, 24),
      new THREE.MeshBasicMaterial({
        color,
        side: THREE.DoubleSide,
        transparent: true,
        opacity: 0.7,
      }),
    );
    const pos = this.mapToWorld(mapX, mapY);
    ring.rotation.x = -Math.PI / 2;
    ring.position.set(pos.x, 0.2, pos.z);
    this.vfxGroup.add(ring);
    this.vfxList.push({
      obj: ring,
      life: 0.24,
      maxLife: 0.24,
      growSpeed: 0.8,
      baseScale: 1,
      kind: 'ring',
      ownsResources: true,
    });
  }

  private updateVfx(dtSec: number): void {
    for (let i = this.vfxList.length - 1; i >= 0; i -= 1) {
      const v = this.vfxList[i];
      v.life -= dtSec;
      if (v.life <= 0) {
        this.disposeVfxVisual(v);
        this.vfxList.splice(i, 1);
      } else if (v.kind === 'glb') {
        const progress = 1 - v.life / v.maxLife;
        let scaleFactor: number;
        if (progress < 0.22) {
          // Crisp pop-in burst
          scaleFactor = 0.35 + (progress / 0.22) * 0.73;
        } else if (progress < 0.68) {
          // Hold peak impact silhouette
          scaleFactor = 1.08 - ((progress - 0.22) / 0.46) * 0.08;
        } else {
          // Clean shrink-out dissolve (no shared material mutation!)
          scaleFactor = Math.max(0.05, 1.0 - ((progress - 0.68) / 0.32) * 0.95);
        }
        v.obj.scale.setScalar(v.baseScale * scaleFactor);
      } else {
        const ratio = v.life / v.maxLife;
        if (v.growSpeed > 0) v.obj.scale.addScalar(v.growSpeed * dtSec);
        const mat = (v.obj as THREE.Mesh).material as THREE.Material & { opacity?: number };
        if (mat && typeof mat.opacity === 'number') mat.opacity = ratio * 0.75;
      }
    }
  }

  private raycastStageAtScreenPoint(
    clientX: number,
    clientY: number,
    pointerType: string,
    applyTouchOffset: boolean,
  ): {
    inCanvas: boolean;
    slotIndex: number | null;
    worldPos: THREE.Vector3 | null;
  } {
    const rect = this.engine.canvas.getBoundingClientRect();
    const effectiveY =
      applyTouchOffset && pointerType === 'touch' ? clientY - TOUCH_DRAG_OFFSET_Y : clientY;

    const inCanvas =
      clientX >= rect.left &&
      clientX <= rect.right &&
      effectiveY >= rect.top &&
      effectiveY <= rect.bottom;

    if (!inCanvas || rect.width <= 0 || rect.height <= 0) {
      return { inCanvas: false, slotIndex: null, worldPos: null };
    }

    this.pointer.x = ((clientX - rect.left) / rect.width) * 2 - 1;
    this.pointer.y = -((effectiveY - rect.top) / rect.height) * 2 + 1;
    this.raycaster.setFromCamera(this.pointer, this.camera);

    const hits = this.raycaster.intersectObjects(this.slotMeshes, false);
    const directSlot = hits[0]?.object.userData?.slotIndex as number | undefined;
    if (directSlot !== undefined) {
      const slot = this.gameState.map.buildSlots[directSlot];
      const pos = slot ? this.mapToWorld(slot.x, slot.y) : null;
      if (pos) {
        pos.y = getMapSlotSurfaceY(this.gameState.map, directSlot, this.has3dMapLoaded);
      }
      return { inCanvas: true, slotIndex: directSlot, worldPos: pos };
    }

    const groundHit = this.raycaster.ray.intersectPlane(this.dragGroundPlane, this.dragRayHitPoint);
    if (!groundHit) {
      return { inCanvas: true, slotIndex: null, worldPos: null };
    }

    // Generous magnetic snap to nearest empty build pad on touch drag (reduces finger precision error)
    const snapRadius = pointerType === 'touch' ? 1.15 : 0.72;
    let nearestSlot: number | null = null;
    let nearestDist = snapRadius;
    for (let i = 0; i < this.gameState.map.buildSlots.length; i += 1) {
      if (this.snapshot.board[i] !== null) continue;
      const slot = this.gameState.map.buildSlots[i];
      const pos = this.mapToWorld(slot.x, slot.y);
      const dist = Math.hypot(pos.x - groundHit.x, pos.z - groundHit.z);
      if (dist < nearestDist) {
        nearestDist = dist;
        nearestSlot = i;
      }
    }

    if (nearestSlot !== null) {
      const slot = this.gameState.map.buildSlots[nearestSlot];
      const pos = this.mapToWorld(slot.x, slot.y);
      pos.y = getMapSlotSurfaceY(this.gameState.map, nearestSlot, this.has3dMapLoaded);
      return { inCanvas: true, slotIndex: nearestSlot, worldPos: pos };
    }

    return { inCanvas: true, slotIndex: null, worldPos: groundHit.clone() };
  }

  private ensureDragHologram(colorHex: number): THREE.Group {
    if (!this.dragHologramGroup) {
      const group = new THREE.Group();
      const base = new THREE.Mesh(
        new THREE.CylinderGeometry(0.42, 0.5, 0.14, 16),
        new THREE.MeshBasicMaterial({
          color: colorHex,
          transparent: true,
          opacity: 0.45,
        }),
      );
      base.position.y = 0.08;
      base.name = 'holo-base';

      const body = new THREE.Mesh(
        new THREE.BoxGeometry(0.56, 0.92, 0.56),
        new THREE.MeshBasicMaterial({
          color: colorHex,
          transparent: true,
          opacity: 0.42,
        }),
      );
      body.position.y = 0.62;
      body.name = 'holo-body';

      const crown = new THREE.Mesh(
        new THREE.OctahedronGeometry(0.24, 0),
        new THREE.MeshBasicMaterial({
          color: 0xffffff,
          transparent: true,
          opacity: 0.75,
        }),
      );
      crown.position.y = 1.28;
      crown.name = 'holo-crown';

      group.add(base, body, crown);
      this.vfxGroup.add(group);
      this.dragHologramGroup = group;
    }

    for (const child of this.dragHologramGroup.children) {
      if (child.name === 'holo-base' || child.name === 'holo-body') {
        const mat = (child as THREE.Mesh).material as THREE.MeshBasicMaterial;
        mat.color.setHex(colorHex);
      }
    }
    return this.dragHologramGroup;
  }

  private updateDragRangeRing(worldPos: THREE.Vector3, radiusWorld: number, colorHex: number): void {
    const quantizedRadius = Math.round(radiusWorld * 100) / 100;
    if (!this.dragRangeRingMesh || Math.abs(this.dragRangeRingRadius - quantizedRadius) > 0.02) {
      if (this.dragRangeRingMesh) {
        this.vfxGroup.remove(this.dragRangeRingMesh);
        WebGL2Engine.disposeObject3D(this.dragRangeRingMesh);
        this.dragRangeRingMesh = null;
      }
      const ringGeo = new THREE.RingGeometry(Math.max(0.12, quantizedRadius - 0.08), quantizedRadius, 48);
      const ringMat = new THREE.MeshBasicMaterial({
        color: colorHex,
        side: THREE.DoubleSide,
        transparent: true,
        opacity: 0.65,
      });
      const ring = new THREE.Mesh(ringGeo, ringMat);
      ring.rotation.x = -Math.PI / 2;
      this.vfxGroup.add(ring);
      this.dragRangeRingMesh = ring;
      this.dragRangeRingRadius = quantizedRadius;
    }

    const mat = this.dragRangeRingMesh.material as THREE.MeshBasicMaterial;
    mat.color.setHex(colorHex);
    this.dragRangeRingMesh.position.set(worldPos.x, worldPos.y + 0.04, worldPos.z);
    this.dragRangeRingMesh.visible = true;
  }

  private clearDragPreview(): void {
    this.activeDragHeroUid = null;
    this.dragHoveredSlotIndex = null;
    if (this.dragHologramGroup) {
      this.vfxGroup.remove(this.dragHologramGroup);
      WebGL2Engine.disposeObject3D(this.dragHologramGroup);
      this.dragHologramGroup = null;
    }
    if (this.dragRangeRingMesh) {
      this.vfxGroup.remove(this.dragRangeRingMesh);
      WebGL2Engine.disposeObject3D(this.dragRangeRingMesh);
      this.dragRangeRingMesh = null;
      this.dragRangeRingRadius = -1;
    }
    this.updateSlotPadVisuals();
  }

  private handleHeroDragUpdate(payload: HeroDragPayload): void {
    const hero = this.gameState.findHeroByUid(payload.heroUid);
    if (!hero || hero.location !== 'bench') {
      this.clearDragPreview();
      return;
    }

    this.activeDragHeroUid = hero.uid;
    const hit = this.raycastStageAtScreenPoint(payload.clientX, payload.clientY, payload.pointerType, true);
    if (!hit.inCanvas || !hit.worldPos) {
      this.dragHoveredSlotIndex = null;
      if (this.dragHologramGroup) this.dragHologramGroup.visible = false;
      if (this.dragRangeRingMesh) this.dragRangeRingMesh.visible = false;
      this.updateSlotPadVisuals();
      return;
    }

    const validEmptySlot = hit.slotIndex !== null && this.snapshot.board[hit.slotIndex] === null;
    this.dragHoveredSlotIndex = validEmptySlot ? hit.slotIndex : null;

    const slotBoost = validEmptySlot && hit.slotIndex !== null
      ? this.gameState.map.buildSlots[hit.slotIndex]?.boost
      : undefined;
    const stats = computeEffectiveHeroStats(hero, this.snapshot.synergyModifiers, slotBoost);
    const heroCfg = HERO_MAP[hero.heroId];
    const tintColor = validEmptySlot
      ? (slotBoost ? slotBoost.color : heroCfg?.color ?? 0x4ade80)
      : 0xef4444;

    const holo = this.ensureDragHologram(tintColor);
    holo.visible = true;
    holo.position.copy(hit.worldPos);
    this.updateDragRangeRing(hit.worldPos, stats.range * WORLD_SCALE, tintColor);
    this.updateSlotPadVisuals();
  }

  private handleHeroDragEnd(payload: HeroDragPayload): void {
    if (!payload.cancelled) {
      const hit = this.raycastStageAtScreenPoint(payload.clientX, payload.clientY, payload.pointerType, true);
      if (hit.inCanvas && hit.slotIndex !== null) {
        if (this.snapshot.selected?.uid !== payload.heroUid) {
          this.gameState.selectHero(payload.heroUid);
        }
        const selectAfterPlace = window.innerWidth >= 1024;
        this.gameState.placeSelectedHeroOnSlot(hit.slotIndex, selectAfterPlace);
      }
    }
    this.clearDragPreview();
  }

  private readonly onPointerDown = (event: PointerEvent): void => {
    if (event.pointerType === 'mouse' && event.button !== 0) return;

    this.activeCanvasPointerId = event.pointerId;
    try {
      this.engine.canvas.setPointerCapture(event.pointerId);
    } catch {
      // Ignore synthetic events without active pointer id
    }

    const hit = this.raycastStageAtScreenPoint(event.clientX, event.clientY, event.pointerType, false);
    const slotIndex = hit.slotIndex;
    if (slotIndex === null) {
      this.gameState.clearSelection();
      return;
    }

    const occupied = this.snapshot.board[slotIndex];
    if (this.snapshot.selected?.kind === 'bench' && !occupied) {
      const selectAfterPlace = window.innerWidth >= 1024;
      this.gameState.placeSelectedHeroOnSlot(slotIndex, selectAfterPlace);
    } else if (occupied) {
      this.gameState.selectHero(occupied.uid);
    } else {
      const boost = this.gameState.map.buildSlots[slotIndex]?.boost;
      this.gameState.events.emit('toast', {
        message: boost
          ? `Ô cường hóa (${boost.label}) — Hãy chọn 1 Hero ở Bench để đặt vào đây!`
          : 'Hãy mua & chọn 1 Hero ở Hàng chờ (Bench) trước để đặt vào ô này!',
        tone: 'info',
      });
    }
  };

  private readonly onPointerMove = (event: PointerEvent): void => {
    if (this.activeDragHeroUid !== null) return;
    if (this.snapshot.selected?.kind !== 'bench') {
      if (this.dragHoveredSlotIndex !== null) {
        this.dragHoveredSlotIndex = null;
        this.updateSlotPadVisuals();
      }
      return;
    }

    const hit = this.raycastStageAtScreenPoint(event.clientX, event.clientY, event.pointerType, false);
    const nextHover =
      hit.slotIndex !== null && this.snapshot.board[hit.slotIndex] === null ? hit.slotIndex : null;
    if (nextHover !== this.dragHoveredSlotIndex) {
      this.dragHoveredSlotIndex = nextHover;
      this.updateSlotPadVisuals();
    }
  };

  private readonly onPointerUp = (event: PointerEvent): void => {
    if (this.activeCanvasPointerId !== event.pointerId) return;
    this.activeCanvasPointerId = null;
    try {
      if (this.engine.canvas.hasPointerCapture(event.pointerId)) {
        this.engine.canvas.releasePointerCapture(event.pointerId);
      }
    } catch {
      // Safe fallback
    }
  };

  private readonly onPointerCancel = (event: PointerEvent): void => {
    if (this.activeCanvasPointerId !== event.pointerId) return;
    this.activeCanvasPointerId = null;
    this.dragHoveredSlotIndex = null;
    this.updateSlotPadVisuals();
  };

  private fitCameraToViewport(width: number, height: number): void {
    const aspect = Math.max(0.4, width / Math.max(1, height));
    const targetAspect = 1.48;
    const zoomOut = aspect < targetAspect ? Math.min(2.15, targetAspect / aspect) : 1;
    this.camera.position.set(0, 19.2 * zoomOut, 16.0 * zoomOut);
    this.camera.lookAt(0, 0.25, 0.2);
  }

  private readonly tick = (timeMs: number): void => {
    const rawDt =
      this.lastTime === 0 ? 0.016 : Math.max(0, Math.min(0.05, (timeMs - this.lastTime) / 1000));
    this.lastTime = timeMs;
    const speed = this.snapshot.speedMultiplier;
    const dtSec = rawDt * speed;

    for (const visual of this.heroVisuals.values()) {
      if (visual.gltf) {
        visual.gltf.update(rawDt, speed);
      } else if (visual.sequencer) {
        visual.sequencer.update(rawDt, speed);
      }
    }

    if (this.snapshot.phase === 'COMBAT') {
      this.waveElapsedMs += dtSec * 1000;
      while (this.spawnQueue.length > 0 && this.spawnQueue[0].spawnAtMs <= this.waveElapsedMs) {
        const next = this.spawnQueue.shift()!;
        this.spawnEnemy(next.enemyId, next.hpScale, next.pathIndex);
      }

      this.updateEnemies(dtSec);
      this.updateHeroes(dtSec);
      this.updateProjectiles(dtSec);

      if (
        this.snapshot.phase === 'COMBAT' &&
        this.spawnQueue.length === 0 &&
        this.enemies.length === 0
      ) {
        for (const p of this.projectiles) {
          this.disposeProjectileVisual(p);
        }
        this.projectiles = [];
        this.gameState.completeWave();
      }
    }

    this.updateVfx(dtSec);
    this.engine.render(this.camera);
  };

  public dispose(): void {
    for (const unsub of this.unsubscribers) unsub();
    this.unsubscribers = [];
    this.engine.canvas.removeEventListener('pointerdown', this.onPointerDown);
    this.engine.canvas.removeEventListener('pointermove', this.onPointerMove);
    this.engine.canvas.removeEventListener('pointerup', this.onPointerUp);
    this.engine.canvas.removeEventListener('pointercancel', this.onPointerCancel);
    this.clearDragPreview();
    this.clearCombatEntities();
    this.clearHeroVisuals();
    this.clearMapVisuals();
    this.assets.dispose();
    this.projGeo.dispose();
    this.hpBgGeo.dispose();
    this.hpFillGeo.dispose();
    this.hpBgMat.dispose();
    this.enemyStatusRingGeo.dispose();
    this.contactShadowGeo.dispose();
    this.contactShadowMat.dispose();
    this.contactShadowTex.dispose();
    this.engine.dispose();
  }
}
