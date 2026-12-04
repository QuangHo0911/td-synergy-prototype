import Phaser from 'phaser';
import type { GameState } from '../core/GameState';
import type {
  EnemyTypeId,
  GameSnapshot,
  HeroConfig,
  HeroInstance,
  SynergyModifiers,
  Vec2,
} from '../core/types';
import { ENEMIES } from '../data/enemies.data';
import { HERO_MAP } from '../data/heroes.data';
import { computeEffectiveHeroStats } from '../systems/SynergySystem';
import {
  IGNIS_ARROW_FRAME,
  IGNIS_ATLAS_KEY,
  IGNIS_ATTACK03_ANIM,
  IGNIS_IDLE_ANIM,
  PYRA_ATLAS_KEY,
  PYRA_ATTACK_ANIM,
  PYRA_IDLE_ANIM,
  PYRA_IMPACT_ANIM,
  PYRA_PROJECTILE_ANIM,
} from './BootScene';

type ProjectileVisualKind = 'circle' | 'ignis-arrow' | 'pyra-fireball';

interface AnimatedHeroSpec {
  atlasKey: string;
  initialFrame: string;
  idleAnim: string;
  attackAnim: string;
  fireFrame: string;
  baseAnimDurSec: number;
  muzzleOffsetX: number;
  muzzleOffsetY: number;
  projectileVisual: Exclude<ProjectileVisualKind, 'circle'>;
}

const ANIMATED_HERO_SPECS: Partial<Record<string, AnimatedHeroSpec>> = {
  ignis: {
    atlasKey: IGNIS_ATLAS_KEY,
    initialFrame: 'ignis_idle_0',
    idleAnim: IGNIS_IDLE_ANIM,
    attackAnim: IGNIS_ATTACK03_ANIM,
    fireFrame: 'ignis_attack03_7',
    baseAnimDurSec: 0.9, // 9 frames at 10 FPS
    muzzleOffsetX: 16,
    muzzleOffsetY: -2,
    projectileVisual: 'ignis-arrow',
  },
  pyra: {
    atlasKey: PYRA_ATLAS_KEY,
    initialFrame: 'pyra_idle_0',
    idleAnim: PYRA_IDLE_ANIM,
    attackAnim: PYRA_ATTACK_ANIM,
    fireFrame: 'pyra_attack_3', // frame index 3: large fiery sword slash arc
    baseAnimDurSec: 0.6, // 6 frames at 10 FPS
    muzzleOffsetX: 20,
    muzzleOffsetY: -2,
    projectileVisual: 'pyra-fireball',
  },
};

interface ActiveEnemy {
  id: number;
  typeId: EnemyTypeId;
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
  // Status effects
  burnTimer: number;
  burnTickAcc: number;
  hitFlashTimer: number;
  slowTimer: number;
  frostStacks: number;
  freezeTimer: number;
  stunTimer: number;
  rootTimer: number;
  armorShredActive: boolean;
  dead: boolean;
  // Visuals
  baseColor: number;
  body: Phaser.GameObjects.Container;
  circle: Phaser.GameObjects.Arc;
  hpBarBg: Phaser.GameObjects.Rectangle;
  hpBarFill: Phaser.GameObjects.Rectangle;
  statusGfx: Phaser.GameObjects.Graphics;
}

interface ActiveProjectile {
  x: number;
  y: number;
  vx: number;
  vy: number;
  speed: number;
  target: ActiveEnemy | null;
  targetX: number;
  targetY: number;
  sourceHeroCfg: HeroConfig;
  damage: number;
  isCrit: boolean;
  armorPenetration: number;
  splashRadius: number;
  pierceLeft: number;
  hitEnemyIds: Set<number>;
  triggersArtilleryStun: boolean;
  triggersVoltChain: boolean;
  projectileVisual: ProjectileVisualKind;
  gfx: Phaser.GameObjects.Arc | Phaser.GameObjects.Image | Phaser.GameObjects.Sprite;
}

interface PendingAnimatedShot {
  target: ActiveEnemy | null;
  targetX: number;
  targetY: number;
  cfg: HeroConfig;
  range: number;
  damage: number;
  isCrit: boolean;
  armorPenetration: number;
  splashRadius: number;
  triggersArtilleryStun: boolean;
  triggersVoltChain: boolean;
  fired: boolean;
}

interface BoardHeroRuntime {
  uid: string;
  heroId: string;
  renderedStar: number;
  slotIndex: number;
  x: number;
  y: number;
  attackCooldown: number;
  shotCounter: number;
  wardenPulseTimer: number;
  container: Phaser.GameObjects.Container;
  sprite?: Phaser.GameObjects.Sprite;
  animSpec?: AnimatedHeroSpec;
  attackBaseTimeScale: number;
  pendingShot?: PendingAnimatedShot | null;
}

interface SpawnQueueItem {
  spawnAtMs: number;
  enemyId: EnemyTypeId;
  hpScale: number;
}

export class GameScene extends Phaser.Scene {
  private gameState!: GameState;
  private snapshot!: GameSnapshot;

  private slotGraphics = new Map<number, Phaser.GameObjects.Graphics>();
  private rangeCircle!: Phaser.GameObjects.Graphics;
  private vfxGraphics!: Phaser.GameObjects.Graphics;

  private boardRuntimes = new Map<string, BoardHeroRuntime>();
  private enemies: ActiveEnemy[] = [];
  private projectiles: ActiveProjectile[] = [];
  private spawnQueue: SpawnQueueItem[] = [];
  private waveElapsedMs = 0;
  private enemyIdCounter = 1;
  private unsubscribers: (() => void)[] = [];

  constructor() {
    super('GameScene');
  }

  public bindGameState(state: GameState): void {
    this.gameState = state;
  }

  public create(): void {
    this.cameras.main.setBackgroundColor('#0f172a');

    this.drawMapBackground();
    this.createBuildSlots();

    this.rangeCircle = this.add.graphics().setDepth(15);
    this.vfxGraphics = this.add.graphics().setDepth(40);

    // Click empty space to clear selection
    this.input.on('pointerdown', (_pointer: Phaser.Input.Pointer, currentlyOver: Phaser.GameObjects.GameObject[]) => {
      if (currentlyOver.length === 0) {
        this.gameState.clearSelection();
      }
    });

    this.unsubscribers.push(
      this.gameState.events.on('state:changed', (snap) => {
        this.snapshot = snap;
        this.syncBoardVisuals();
        this.redrawSlotHighlights();
        this.redrawRangeIndicator();
      }),
      this.gameState.events.on('wave:start', ({ waveNumber }) => {
        this.beginWaveSpawning(waveNumber);
      }),
      this.gameState.events.on('hero:merged', ({ hero }) => {
        if (hero.location === 'board') {
          const rt = this.boardRuntimes.get(hero.uid);
          if (rt) {
            this.tweens.add({
              targets: rt.container,
              scaleX: 1.38,
              scaleY: 1.38,
              duration: 160,
              yoyo: true,
              ease: 'Back.easeOut',
            });
            this.spawnFloatingText(rt.x, rt.y - 26, `★ ${hero.star}★ UP!`, '#fde047');
          }
        }
      }),
      this.gameState.events.on('game:reset', () => {
        this.clearCombatEntities();
      }),
    );

    // Initial sync
    this.snapshot = this.gameState.getSnapshot();
    this.syncBoardVisuals();
    this.redrawSlotHighlights();

    this.events.once(Phaser.Scenes.Events.SHUTDOWN, () => {
      for (const unsub of this.unsubscribers) unsub();
      this.unsubscribers = [];
    });
  }

  private drawMapBackground(): void {
    const map = this.gameState.map;
    const g = this.add.graphics().setDepth(0);

    // Subtle tactical grid
    g.lineStyle(1, 0x1e293b, 0.7);
    for (let x = 0; x <= map.width; x += 40) {
      g.lineBetween(x, 0, x, map.height);
    }
    for (let y = 0; y <= map.height; y += 40) {
      g.lineBetween(0, y, map.width, y);
    }

    // Road outer border
    const pts = map.waypoints;
    g.lineStyle(46, 0x1e293b, 1);
    g.beginPath();
    g.moveTo(pts[0].x, pts[0].y);
    for (let i = 1; i < pts.length; i++) g.lineTo(pts[i].x, pts[i].y);
    g.strokePath();

    // Road inner surface
    g.lineStyle(36, 0x334155, 1);
    g.beginPath();
    g.moveTo(pts[0].x, pts[0].y);
    for (let i = 1; i < pts.length; i++) g.lineTo(pts[i].x, pts[i].y);
    g.strokePath();

    // Center dashed guide line
    g.lineStyle(2, 0x475569, 0.85);
    g.beginPath();
    g.moveTo(pts[0].x, pts[0].y);
    for (let i = 1; i < pts.length; i++) g.lineTo(pts[i].x, pts[i].y);
    g.strokePath();

    // Start Portal badge
    const start = pts[0];
    this.add
      .rectangle(start.x + 34, start.y, 62, 26, 0x7f1d1d, 0.9)
      .setStrokeStyle(2, 0xef4444)
      .setDepth(5);
    this.add
      .text(start.x + 34, start.y, 'SPAWN', {
        fontSize: '11px',
        fontStyle: 'bold',
        color: '#fecaca',
      })
      .setOrigin(0.5)
      .setDepth(6);

    // Base Gate badge
    const end = pts[pts.length - 1];
    this.add
      .rectangle(end.x - 34, end.y, 60, 30, 0x1e3a8a, 0.95)
      .setStrokeStyle(2, 0x60a5fa)
      .setDepth(5);
    this.add
      .text(end.x - 34, end.y, 'BASE', {
        fontSize: '12px',
        fontStyle: 'bold',
        color: '#bfdbfe',
      })
      .setOrigin(0.5)
      .setDepth(6);
  }

  private createBuildSlots(): void {
    for (const slot of this.gameState.map.buildSlots) {
      const gfx = this.add.graphics().setDepth(8);
      this.slotGraphics.set(slot.index, gfx);

      this.add
        .text(slot.x, slot.y + 30, slot.label, {
          fontSize: '11px',
          color: '#94a3b8',
        })
        .setOrigin(0.5)
        .setDepth(9);

      const hitZone = this.add
        .zone(slot.x, slot.y, 56, 56)
        .setInteractive({ useHandCursor: true })
        .setDepth(25);

      hitZone.on('pointerdown', () => {
        const occupied = this.snapshot.board[slot.index];
        if (this.snapshot.selected?.kind === 'bench' && !occupied) {
          this.gameState.placeSelectedHeroOnSlot(slot.index);
        } else if (occupied) {
          this.gameState.selectHero(occupied.uid);
        } else {
          this.gameState.events.emit('toast', {
            message: 'Hãy mua & chọn 1 Hero ở Hàng chờ (Bench) trước để đặt vào ô này!',
            tone: 'info',
          });
        }
      });
    }
  }

  private redrawSlotHighlights(): void {
    const selectingBench = this.snapshot.selected?.kind === 'bench';
    for (const slot of this.gameState.map.buildSlots) {
      const gfx = this.slotGraphics.get(slot.index);
      if (!gfx) continue;
      gfx.clear();

      const occupied = this.snapshot.board[slot.index];
      const isSelectedBoard =
        occupied && this.snapshot.selected?.kind === 'board' && this.snapshot.selected.uid === occupied.uid;

      if (occupied) {
        gfx.fillStyle(0x1e293b, 0.95);
        gfx.lineStyle(isSelectedBoard ? 3 : 2, isSelectedBoard ? 0xfef08a : 0x64748b, 1);
      } else if (selectingBench) {
        gfx.fillStyle(0x064e3b, 0.75);
        gfx.lineStyle(3, 0x34d399, 1);
      } else {
        gfx.fillStyle(0x1e293b, 0.65);
        gfx.lineStyle(2, 0x475569, 0.9);
      }

      gfx.fillCircle(slot.x, slot.y, 24);
      gfx.strokeCircle(slot.x, slot.y, 24);
    }
  }

  private syncBoardVisuals(): void {
    const currentUids = new Set<string>();

    for (const hero of this.snapshot.board) {
      if (!hero) continue;
      currentUids.add(hero.uid);

      const slot = this.gameState.map.buildSlots[hero.slotIndex];
      const existing = this.boardRuntimes.get(hero.uid);
      if (existing) {
        // Only rebuild hero visuals when star level changes so active animations are not interrupted
        if (existing.renderedStar !== hero.star) {
          existing.renderedStar = hero.star;
          this.rebuildHeroContainer(existing, hero);
        }
      } else {
        const container = this.add.container(slot.x, slot.y).setDepth(20);
        const rt: BoardHeroRuntime = {
          uid: hero.uid,
          heroId: hero.heroId,
          renderedStar: hero.star,
          slotIndex: hero.slotIndex,
          x: slot.x,
          y: slot.y,
          attackCooldown: 0,
          shotCounter: 0,
          wardenPulseTimer: 2.5,
          container,
          attackBaseTimeScale: 1,
          pendingShot: null,
        };
        this.rebuildHeroContainer(rt, hero);
        this.boardRuntimes.set(hero.uid, rt);
      }
    }

    // Remove sold/consumed board heroes
    for (const [uid, rt] of this.boardRuntimes.entries()) {
      if (!currentUids.has(uid)) {
        rt.pendingShot = null;
        rt.container.destroy();
        this.boardRuntimes.delete(uid);
      }
    }
  }

  private rebuildHeroContainer(rt: BoardHeroRuntime, hero: HeroInstance): void {
    const container = rt.container;
    container.removeAll(true);
    rt.sprite = undefined;
    rt.animSpec = undefined;
    rt.attackBaseTimeScale = 1;
    rt.pendingShot = null;

    const cfg = HERO_MAP[hero.heroId];
    const scale = hero.star === 1 ? 1.0 : hero.star === 2 ? 1.15 : 1.3;

    // Animated pixel-art sprite heroes (Ignis, Pyra) in a flat 1-level Container
    const animSpec = ANIMATED_HERO_SPECS[hero.heroId];
    if (animSpec && this.textures.exists(animSpec.atlasKey)) {
      const spriteScale = 2.4 * scale;

      // Layer 0: Ground shadow + 2★/3★ aura ring (hidden via setVisible(false) when unused)
      const shadow = this.add.ellipse(0, 12, 28 * scale, 10 * scale, 0x020617, 0.55);
      const auraColor = hero.star === 3 ? 0xfde047 : 0x38bdf8;
      const aura = this.add
        .ellipse(0, 12, 38 * scale, 15 * scale, auraColor, 0.16)
        .setStrokeStyle(1.5, auraColor, 0.85)
        .setVisible(hero.star >= 2);

      // Layer 1: Pixel-art hero sprite anchored at foot baseline (50, 57) in 100x100 source frame
      const sprite = this.add
        .sprite(0, 12, animSpec.atlasKey, animSpec.initialFrame)
        .setOrigin(0.5, 0.57)
        .setScale(spriteScale);

      sprite.on(
        Phaser.Animations.Events.ANIMATION_UPDATE,
        (anim: Phaser.Animations.Animation, frame: Phaser.Animations.AnimationFrame) => {
          if (
            anim.key === animSpec.attackAnim &&
            frame.textureFrame === animSpec.fireFrame &&
            rt.pendingShot &&
            !rt.pendingShot.fired
          ) {
            this.releasePendingAnimatedShot(rt);
          }
        },
      );

      sprite.on(
        Phaser.Animations.Events.ANIMATION_COMPLETE,
        (anim: Phaser.Animations.Animation) => {
          if (anim.key === animSpec.attackAnim) {
            if (rt.pendingShot && !rt.pendingShot.fired) {
              this.releasePendingAnimatedShot(rt);
            }
            rt.pendingShot = null;
            rt.attackBaseTimeScale = 1;
            sprite.anims.timeScale = this.snapshot ? this.snapshot.speedMultiplier : 1;
            sprite.play(animSpec.idleAnim, true);
          }
        },
      );

      sprite.play(animSpec.idleAnim);
      rt.sprite = sprite;
      rt.animSpec = animSpec;

      const starsText = '★'.repeat(hero.star);
      const starLabel = this.add
        .text(0, -28 * scale, starsText, {
          fontSize: hero.star === 3 ? '13px' : '11px',
          fontStyle: 'bold',
          color: hero.star === 3 ? '#fde047' : hero.star === 2 ? '#fcd34d' : '#e2e8f0',
          stroke: '#0f172a',
          strokeThickness: 3,
        })
        .setOrigin(0.5);

      container.add([shadow, aura, sprite, starLabel]);
      return;
    }

    const g = this.add.graphics();
    const r = 15 * scale;

    g.fillStyle(cfg.color, 1);
    g.lineStyle(2.5, hero.star === 3 ? 0xfef08a : 0xf8fafc, 1);

    if (cfg.shape === 'triangle') {
      g.beginPath();
      g.moveTo(0, -r);
      g.lineTo(r * 0.95, r * 0.85);
      g.lineTo(-r * 0.95, r * 0.85);
      g.closePath();
      g.fillPath();
      g.strokePath();
    } else if (cfg.shape === 'circle') {
      g.fillCircle(0, 0, r * 0.92);
      g.strokeCircle(0, 0, r * 0.92);
    } else if (cfg.shape === 'square') {
      g.fillRoundedRect(-r * 0.85, -r * 0.85, r * 1.7, r * 1.7, 4);
      g.strokeRoundedRect(-r * 0.85, -r * 0.85, r * 1.7, r * 1.7, 4);
    } else {
      // hexagon (Warden)
      g.beginPath();
      for (let i = 0; i < 6; i++) {
        const angle = (Math.PI / 3) * i - Math.PI / 6;
        const px = Math.cos(angle) * r;
        const py = Math.sin(angle) * r;
        if (i === 0) g.moveTo(px, py);
        else g.lineTo(px, py);
      }
      g.closePath();
      g.fillPath();
      g.strokePath();
    }

    const starsText = '★'.repeat(hero.star);
    const starLabel = this.add
      .text(0, -r - 10, starsText, {
        fontSize: hero.star === 3 ? '13px' : '11px',
        fontStyle: 'bold',
        color: hero.star === 3 ? '#fde047' : hero.star === 2 ? '#fcd34d' : '#e2e8f0',
        stroke: '#0f172a',
        strokeThickness: 3,
      })
      .setOrigin(0.5);

    const nameLabel = this.add
      .text(0, 0, cfg.name.slice(0, 3).toUpperCase(), {
        fontSize: '9px',
        fontStyle: 'bold',
        color: '#0f172a',
      })
      .setOrigin(0.5);

    container.add([g, nameLabel, starLabel]);
  }

  private redrawRangeIndicator(): void {
    this.rangeCircle.clear();
    if (!this.snapshot.selected || this.snapshot.selected.kind !== 'board') return;

    const hero = this.snapshot.board.find((h) => h?.uid === this.snapshot.selected?.uid);
    if (!hero) return;

    const slot = this.gameState.map.buildSlots[hero.slotIndex];
    const stats = computeEffectiveHeroStats(hero, this.snapshot.synergyModifiers);

    this.rangeCircle.fillStyle(0x38bdf8, 0.08);
    this.rangeCircle.lineStyle(1.5, 0x38bdf8, 0.65);
    this.rangeCircle.fillCircle(slot.x, slot.y, stats.range);
    this.rangeCircle.strokeCircle(slot.x, slot.y, stats.range);
  }

  private beginWaveSpawning(waveNumber: number): void {
    const waveCfg = this.gameState.map.waves[waveNumber - 1];
    if (!waveCfg) return;

    this.spawnQueue = [];
    this.waveElapsedMs = 0;

    let cursorMs = 300;
    for (const group of waveCfg.groups) {
      if (group.delayMs) cursorMs += group.delayMs;
      for (let i = 0; i < group.count; i++) {
        this.spawnQueue.push({
          spawnAtMs: cursorMs,
          enemyId: group.enemyId,
          hpScale: waveCfg.hpScale,
        });
        cursorMs += group.intervalMs;
      }
    }
  }

  private clearCombatEntities(): void {
    for (const e of this.enemies) {
      e.body.destroy();
    }
    this.enemies = [];
    for (const p of this.projectiles) {
      p.gfx.destroy();
    }
    this.projectiles = [];
    this.spawnQueue = [];
    this.waveElapsedMs = 0;
    this.resetHeroCombatAnimations();
  }

  private resetHeroCombatAnimations(): void {
    for (const rt of this.boardRuntimes.values()) {
      rt.pendingShot = null;
      rt.attackBaseTimeScale = 1;
      if (rt.sprite && rt.animSpec) {
        rt.sprite.anims.timeScale = 1;
        rt.sprite.play(rt.animSpec.idleAnim, true);
      }
    }
  }

  public override update(_time: number, rawDelta: number): void {
    if (!this.snapshot || this.snapshot.phase !== 'COMBAT') return;

    const dtMs = Math.min(rawDelta, 50) * this.snapshot.speedMultiplier;
    const dtSec = dtMs / 1000;

    this.waveElapsedMs += dtMs;
    this.processSpawnQueue();
    this.updateEnemies(dtSec);
    this.updateHeroes(dtSec);
    this.updateProjectiles(dtSec);

    // Check wave completion
    if (
      this.snapshot.phase === 'COMBAT' &&
      this.spawnQueue.length === 0 &&
      this.enemies.length === 0
    ) {
      // Clear lingering projectiles cleanly
      for (const p of this.projectiles) p.gfx.destroy();
      this.projectiles = [];
      this.resetHeroCombatAnimations();
      this.gameState.completeWave();
    }
  }

  private processSpawnQueue(): void {
    while (this.spawnQueue.length > 0 && this.spawnQueue[0].spawnAtMs <= this.waveElapsedMs) {
      const next = this.spawnQueue.shift()!;
      this.spawnEnemy(next.enemyId, next.hpScale);
    }
  }

  private spawnEnemy(typeId: EnemyTypeId, hpScale: number): void {
    const cfg = ENEMIES[typeId];
    const start = this.gameState.map.waypoints[0];
    const maxHp = Math.round(cfg.maxHp * hpScale);

    const container = this.add.container(start.x, start.y).setDepth(18);
    const circle = this.add.circle(0, 0, cfg.radius, cfg.color).setStrokeStyle(2, cfg.strokeColor);
    const statusGfx = this.add.graphics();

    const barWidth = Math.max(24, cfg.radius * 2.1);
    const hpBarBg = this.add.rectangle(0, -cfg.radius - 8, barWidth, 4, 0x0f172a);
    const hpBarFill = this.add
      .rectangle(-barWidth / 2, -cfg.radius - 8, barWidth, 4, 0x22c55e)
      .setOrigin(0, 0.5);

    container.add([circle, statusGfx, hpBarBg, hpBarFill]);

    if (typeId === 'armored') {
      const shieldTxt = this.add
        .text(0, 0, '🛡', { fontSize: '10px' })
        .setOrigin(0.5);
      container.add(shieldTxt);
    } else if (typeId === 'boss') {
      const bossTxt = this.add
        .text(0, 0, 'BOSS', { fontSize: '9px', fontStyle: 'bold', color: '#fef08a' })
        .setOrigin(0.5);
      container.add(bossTxt);
    }

    this.enemies.push({
      id: this.enemyIdCounter++,
      typeId,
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
      hitFlashTimer: 0,
      slowTimer: 0,
      frostStacks: 0,
      freezeTimer: 0,
      stunTimer: 0,
      rootTimer: 0,
      armorShredActive: false,
      dead: false,
      baseColor: cfg.color,
      body: container,
      circle,
      hpBarBg,
      hpBarFill,
      statusGfx,
    });
  }

  private updateEnemies(dtSec: number): void {
    const waypoints = this.gameState.map.waypoints;
    const mods = this.snapshot.synergyModifiers;

    // Collect Warden positions for Armor Shred Aura (Warden Tier 1+)
    const wardenAuras: { x: number; y: number; range: number }[] = [];
    if (mods.wardenTier >= 1) {
      for (const hero of this.snapshot.board) {
        if (!hero) continue;
        const cfg = HERO_MAP[hero.heroId];
        if (cfg.heroClass === 'warden') {
          const slot = this.gameState.map.buildSlots[hero.slotIndex];
          const stats = computeEffectiveHeroStats(hero, mods);
          wardenAuras.push({ x: slot.x, y: slot.y, range: stats.range });
        }
      }
    }

    for (let i = this.enemies.length - 1; i >= 0; i--) {
      const e = this.enemies[i];
      if (e.dead) {
        e.body.destroy();
        this.enemies.splice(i, 1);
        continue;
      }

      // Tick status timers
      if (e.hitFlashTimer > 0) e.hitFlashTimer = Math.max(0, e.hitFlashTimer - dtSec);
      if (e.slowTimer > 0) e.slowTimer = Math.max(0, e.slowTimer - dtSec);
      if (e.freezeTimer > 0) e.freezeTimer = Math.max(0, e.freezeTimer - dtSec);
      if (e.stunTimer > 0) e.stunTimer = Math.max(0, e.stunTimer - dtSec);
      if (e.rootTimer > 0) e.rootTimer = Math.max(0, e.rootTimer - dtSec);

      // Pyro Burn DoT
      if (e.burnTimer > 0) {
        e.burnTimer = Math.max(0, e.burnTimer - dtSec);
        e.burnTickAcc += dtSec;
        if (e.burnTickAcc >= 0.5) {
          e.burnTickAcc -= 0.5;
          this.applyDamage(e, 3, 'magic', 0, false, false);
          if (e.dead) {
            e.body.destroy();
            this.enemies.splice(i, 1);
            continue;
          }
        }
      }

      // Check Warden Armor Shred Aura
      e.armorShredActive = wardenAuras.some(
        (w) => Phaser.Math.Distance.Between(e.x, e.y, w.x, w.y) <= w.range,
      );

      // Compute movement speed
      let speed = e.baseSpeed;
      if (e.freezeTimer > 0 || e.stunTimer > 0 || e.rootTimer > 0) {
        speed = 0;
      } else if (e.slowTimer > 0) {
        const slowFactor = e.freezeImmune ? 0.9 : 0.8; // Boss takes 50% slow effect
        speed *= slowFactor;
      }

      // Advance along waypoints
      if (speed > 0 && e.waypointIndex < waypoints.length) {
        const targetPt: Vec2 = waypoints[e.waypointIndex];
        const dx = targetPt.x - e.x;
        const dy = targetPt.y - e.y;
        const dist = Math.hypot(dx, dy);
        const step = speed * dtSec;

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

      // Reached Base -> leak!
      if (e.waypointIndex >= waypoints.length) {
        this.spawnFloatingText(e.x - 24, e.y - 16, `-${e.baseDamage} HP`, '#f87171');
        this.gameState.damageBase(e.baseDamage);
        e.body.destroy();
        this.enemies.splice(i, 1);
        continue;
      }

      // Update enemy visual position & status rings
      e.body.setPosition(e.x, e.y);
      const hpRatio = Math.max(0, e.hp / e.maxHp);
      const barWidth = Math.max(24, e.radius * 2.1);
      e.hpBarFill.width = barWidth * hpRatio;
      e.hpBarFill.fillColor = hpRatio > 0.5 ? 0x22c55e : hpRatio > 0.25 ? 0xfacc15 : 0xef4444;

      // Red hit-flash / burn tint feedback on enemy body (never tinting shadows)
      if (e.hitFlashTimer > 0) {
        e.circle.setFillStyle(0xef4444, 1);
      } else if (e.burnTimer > 0) {
        e.circle.setFillStyle(0xf87171, 1);
      } else {
        e.circle.setFillStyle(e.baseColor, 1);
      }

      e.statusGfx.clear();
      if (e.hitFlashTimer > 0) {
        e.statusGfx.fillStyle(0xef4444, 0.34);
        e.statusGfx.fillCircle(0, 0, e.radius + 2);
      } else if (e.burnTimer > 0) {
        e.statusGfx.fillStyle(0xef4444, 0.18);
        e.statusGfx.fillCircle(0, 0, e.radius + 1);
      }
      if (e.freezeTimer > 0) {
        e.statusGfx.lineStyle(3, 0x38bdf8, 0.95);
        e.statusGfx.strokeCircle(0, 0, e.radius + 4);
      } else if (e.rootTimer > 0) {
        e.statusGfx.lineStyle(3, 0x34d399, 0.95);
        e.statusGfx.strokeCircle(0, 0, e.radius + 4);
      } else if (e.burnTimer > 0 || e.hitFlashTimer > 0) {
        e.statusGfx.lineStyle(2, e.hitFlashTimer > 0 ? 0xef4444 : 0xf97316, 0.95);
        e.statusGfx.strokeCircle(0, 0, e.radius + 3);
      }
    }
  }

  private updateHeroes(dtSec: number): void {
    const mods: SynergyModifiers = this.snapshot.synergyModifiers;

    for (const hero of this.snapshot.board) {
      if (!hero) continue;
      const rt = this.boardRuntimes.get(hero.uid);
      if (!rt) continue;

      const cfg = HERO_MAP[hero.heroId];
      const stats = computeEffectiveHeroStats(hero, mods);

      // Keep animated hero playback speed synced with 1x/2x toggle
      if (rt.sprite && rt.animSpec) {
        const isAttacking = rt.sprite.anims.currentAnim?.key === rt.animSpec.attackAnim;
        rt.sprite.anims.timeScale =
          (isAttacking ? rt.attackBaseTimeScale : 1) * this.snapshot.speedMultiplier;
      }

      // Warden Tier 2: Every 5s shockwave Root 1.5s to enemies in range
      if (cfg.heroClass === 'warden' && mods.wardenTier >= 2) {
        rt.wardenPulseTimer -= dtSec;
        if (rt.wardenPulseTimer <= 0) {
          const inRange = this.enemies.filter(
            (e) => !e.dead && Phaser.Math.Distance.Between(rt.x, rt.y, e.x, e.y) <= stats.range,
          );
          if (inRange.length > 0) {
            rt.wardenPulseTimer = 5.0;
            this.drawPulseRing(rt.x, rt.y, stats.range, 0x34d399);
            for (const target of inRange) {
              if (!target.freezeImmune) {
                target.rootTimer = Math.max(target.rootTimer, 1.5);
              }
            }
            this.spawnFloatingText(rt.x, rt.y - 20, 'ROOT!', '#34d399');
          }
        }
      }

      rt.attackCooldown -= dtSec;
      if (rt.attackCooldown > 0) continue;

      // Acquire target furthest along path ("First" targeting)
      let bestTarget: ActiveEnemy | null = null;
      let maxDistTraveled = -1;
      for (const e of this.enemies) {
        if (e.dead) continue;
        const d = Phaser.Math.Distance.Between(rt.x, rt.y, e.x, e.y);
        if (d <= stats.range && e.distanceTraveled > maxDistTraveled) {
          maxDistTraveled = e.distanceTraveled;
          bestTarget = e;
        }
      }

      if (!bestTarget) continue;

      rt.attackCooldown = 1 / stats.attackSpeed;
      rt.shotCounter += 1;

      const isCrit = stats.critChance > 0 && Math.random() < stats.critChance;
      const finalDmg = Math.round(stats.damage * (isCrit ? stats.critMultiplier : 1));
      const triggersArtilleryStun =
        cfg.heroClass === 'artillery' && mods.artilleryTier >= 2 && rt.shotCounter % 3 === 0;
      const triggersVoltChain =
        cfg.origin === 'volt' && mods.voltTier >= 2 && rt.shotCounter % 3 === 0;

      // Animated pixel-art heroes (Ignis, Pyra) sync projectile release to their active attack frame
      if (rt.sprite && rt.animSpec) {
        if (rt.pendingShot && !rt.pendingShot.fired) {
          this.releasePendingAnimatedShot(rt);
        }
        rt.sprite.setFlipX(bestTarget.x < rt.x);
        const attackIntervalSec = 1 / stats.attackSpeed;
        const animSpeed = Math.max(1.0, rt.animSpec.baseAnimDurSec / (attackIntervalSec * 0.92));
        rt.attackBaseTimeScale = animSpeed;
        rt.sprite.anims.timeScale = animSpeed * this.snapshot.speedMultiplier;

        rt.pendingShot = {
          target: bestTarget,
          targetX: bestTarget.x,
          targetY: bestTarget.y,
          cfg,
          range: stats.range,
          damage: finalDmg,
          isCrit,
          armorPenetration: isCrit ? stats.armorPenetration : 0,
          splashRadius: stats.splashRadius,
          triggersArtilleryStun,
          triggersVoltChain,
          fired: false,
        };
        rt.sprite.play(rt.animSpec.attackAnim);
        continue;
      }

      // Subtle fire recoil animation for greybox vector heroes
      this.tweens.add({
        targets: rt.container,
        scaleX: 1.14,
        scaleY: 1.14,
        duration: 60,
        yoyo: true,
      });

      // Spawn projectile
      this.spawnProjectile({
        fromX: rt.x,
        fromY: rt.y,
        target: bestTarget,
        targetX: bestTarget.x,
        targetY: bestTarget.y,
        cfg,
        damage: finalDmg,
        isCrit,
        armorPenetration: isCrit ? stats.armorPenetration : 0,
        splashRadius: stats.splashRadius,
        triggersArtilleryStun,
        triggersVoltChain,
        projectileVisual: 'circle',
      });
    }
  }

  private releasePendingAnimatedShot(rt: BoardHeroRuntime): void {
    const shot = rt.pendingShot;
    const spec = rt.animSpec;
    if (!shot || !spec || shot.fired) return;
    shot.fired = true;

    let target = shot.target;
    let targetX = shot.targetX;
    let targetY = shot.targetY;

    if (target && !target.dead) {
      targetX = target.x;
      targetY = target.y;
    } else {
      // Re-acquire furthest living enemy still in range if original target died during wind-up
      let fallback: ActiveEnemy | null = null;
      let maxDist = -1;
      for (const e of this.enemies) {
        if (e.dead) continue;
        const d = Phaser.Math.Distance.Between(rt.x, rt.y, e.x, e.y);
        if (d <= shot.range && e.distanceTraveled > maxDist) {
          maxDist = e.distanceTraveled;
          fallback = e;
        }
      }
      target = fallback;
      if (fallback) {
        targetX = fallback.x;
        targetY = fallback.y;
      }
    }

    const facingLeft = targetX < rt.x;
    rt.sprite?.setFlipX(facingLeft);

    const starFactor = rt.renderedStar === 1 ? 1.0 : rt.renderedStar === 2 ? 1.15 : 1.3;
    const offsetX = (facingLeft ? -spec.muzzleOffsetX : spec.muzzleOffsetX) * starFactor;
    const offsetY = spec.muzzleOffsetY * starFactor;

    this.spawnProjectile({
      fromX: rt.x + offsetX,
      fromY: rt.y + offsetY,
      target,
      targetX,
      targetY,
      cfg: shot.cfg,
      damage: shot.damage,
      isCrit: shot.isCrit,
      armorPenetration: shot.armorPenetration,
      splashRadius: shot.splashRadius,
      triggersArtilleryStun: shot.triggersArtilleryStun,
      triggersVoltChain: shot.triggersVoltChain,
      projectileVisual: this.textures.exists(spec.atlasKey) ? spec.projectileVisual : 'circle',
    });
  }

  private spawnProjectile(params: {
    fromX: number;
    fromY: number;
    target: ActiveEnemy | null;
    targetX: number;
    targetY: number;
    cfg: HeroConfig;
    damage: number;
    isCrit: boolean;
    armorPenetration: number;
    splashRadius: number;
    triggersArtilleryStun: boolean;
    triggersVoltChain: boolean;
    projectileVisual: ProjectileVisualKind;
  }): void {
    const {
      fromX,
      fromY,
      target,
      targetX,
      targetY,
      cfg,
      damage,
      isCrit,
      armorPenetration,
      splashRadius,
      triggersArtilleryStun,
      triggersVoltChain,
      projectileVisual,
    } = params;

    const angle = Phaser.Math.Angle.Between(fromX, fromY, targetX, targetY);
    let gfx: Phaser.GameObjects.Arc | Phaser.GameObjects.Image | Phaser.GameObjects.Sprite;

    if (projectileVisual === 'ignis-arrow') {
      gfx = this.add
        .image(fromX, fromY, IGNIS_ATLAS_KEY, IGNIS_ARROW_FRAME)
        .setScale(1.85)
        .setRotation(angle)
        .setTint(0xffedd5)
        .setDepth(30);
    } else if (projectileVisual === 'pyra-fireball') {
      const fireball = this.add
        .sprite(fromX, fromY, PYRA_ATLAS_KEY, 'pyra_projectile_0')
        .setOrigin(0.5, 0.5)
        .setScale(1.75)
        .setRotation(angle)
        .setDepth(30);
      fireball.anims.timeScale = this.snapshot.speedMultiplier;
      fireball.play(PYRA_PROJECTILE_ANIM);
      gfx = fireball;
    } else {
      gfx = this.add
        .circle(fromX, fromY, cfg.heroClass === 'artillery' ? 6 : 4, cfg.color)
        .setStrokeStyle(1.5, 0xffffff)
        .setDepth(30);
    }

    this.projectiles.push({
      x: fromX,
      y: fromY,
      vx: Math.cos(angle) * cfg.projectileSpeed,
      vy: Math.sin(angle) * cfg.projectileSpeed,
      speed: cfg.projectileSpeed,
      target,
      targetX,
      targetY,
      sourceHeroCfg: cfg,
      damage,
      isCrit,
      armorPenetration,
      splashRadius,
      pierceLeft: cfg.pierceCount ?? 1,
      hitEnemyIds: new Set<number>(),
      triggersArtilleryStun,
      triggersVoltChain,
      projectileVisual,
      gfx,
    });
  }

  private spawnPyraImpactVfx(x: number, y: number): void {
    if (!this.textures.exists(PYRA_ATLAS_KEY)) return;
    const impact = this.add
      .sprite(x, y, PYRA_ATLAS_KEY, 'pyra_impact_0')
      .setOrigin(0.5, 0.65)
      .setScale(2.5)
      .setDepth(42);
    impact.anims.timeScale = this.snapshot.speedMultiplier;
    impact.once(Phaser.Animations.Events.ANIMATION_COMPLETE, () => {
      impact.destroy();
    });
    impact.play(PYRA_IMPACT_ANIM);
  }

  private updateProjectiles(dtSec: number): void {
    for (let i = this.projectiles.length - 1; i >= 0; i--) {
      const p = this.projectiles[i];

      // Homing onto living target (unless piercing projectile passing through)
      if (p.target && !p.target.dead && p.pierceLeft === 1) {
        p.targetX = p.target.x;
        p.targetY = p.target.y;
        const angle = Phaser.Math.Angle.Between(p.x, p.y, p.targetX, p.targetY);
        p.vx = Math.cos(angle) * p.speed;
        p.vy = Math.sin(angle) * p.speed;
      }

      p.x += p.vx * dtSec;
      p.y += p.vy * dtSec;
      p.gfx.setPosition(p.x, p.y);
      if (p.projectileVisual !== 'circle') {
        p.gfx.setRotation(Math.atan2(p.vy, p.vx));
      }
      if (p.gfx instanceof Phaser.GameObjects.Sprite) {
        p.gfx.anims.timeScale = this.snapshot.speedMultiplier;
      }

      // Out of bounds cleanup
      if (
        p.x < -40 ||
        p.x > this.gameState.map.width + 40 ||
        p.y < -40 ||
        p.y > this.gameState.map.height + 40
      ) {
        p.gfx.destroy();
        this.projectiles.splice(i, 1);
        continue;
      }

      // Check collision with enemies
      let hitEnemy: ActiveEnemy | null = null;
      if (p.target && !p.target.dead && !p.hitEnemyIds.has(p.target.id)) {
        if (Phaser.Math.Distance.Between(p.x, p.y, p.target.x, p.target.y) <= p.target.radius + 8) {
          hitEnemy = p.target;
        }
      }
      if (!hitEnemy) {
        for (const e of this.enemies) {
          if (e.dead || p.hitEnemyIds.has(e.id)) continue;
          if (Phaser.Math.Distance.Between(p.x, p.y, e.x, e.y) <= e.radius + 8) {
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
          p.gfx.destroy();
          this.projectiles.splice(i, 1);
        } else {
          // Piercing shot continues straight in current direction
          p.target = null;
        }
      } else if (
        p.pierceLeft === 1 &&
        (!p.target || p.target.dead) &&
        Phaser.Math.Distance.Between(p.x, p.y, p.targetX, p.targetY) <= 12
      ) {
        // Reached dead target's last position
        if (p.splashRadius > 0) {
          this.applySplashDamage(p, p.targetX, p.targetY);
        }
        p.gfx.destroy();
        this.projectiles.splice(i, 1);
      }
    }
  }

  private resolveProjectileImpact(p: ActiveProjectile, primary: ActiveEnemy): void {
    const mods = this.snapshot.synergyModifiers;
    const origin = p.sourceHeroCfg.origin;

    if (p.splashRadius > 0) {
      this.applySplashDamage(p, primary.x, primary.y);
    } else {
      if (p.projectileVisual === 'pyra-fireball') {
        this.spawnPyraImpactVfx(primary.x, primary.y);
        primary.hitFlashTimer = Math.max(primary.hitFlashTimer, 0.28);
      }
      this.applyDamage(primary, p.damage, p.sourceHeroCfg.damageType, p.armorPenetration, p.isCrit, true);
      this.applyOriginOnHit(primary, origin, mods);
    }

    // Volt Tier 2: Chain Lightning to 3 nearest enemies
    if (p.triggersVoltChain) {
      this.triggerChainLightning(primary, Math.round(p.damage * 0.65));
    }
  }

  private applySplashDamage(p: ActiveProjectile, cx: number, cy: number): void {
    const mods = this.snapshot.synergyModifiers;
    this.drawPulseRing(cx, cy, p.splashRadius, p.sourceHeroCfg.color);
    if (p.projectileVisual === 'pyra-fireball') {
      this.spawnPyraImpactVfx(cx, cy);
    }

    for (const e of this.enemies) {
      if (e.dead) continue;
      if (Phaser.Math.Distance.Between(cx, cy, e.x, e.y) <= p.splashRadius + e.radius) {
        if (p.projectileVisual === 'pyra-fireball') {
          e.hitFlashTimer = Math.max(e.hitFlashTimer, 0.28);
        }
        this.applyDamage(e, p.damage, p.sourceHeroCfg.damageType, p.armorPenetration, p.isCrit, false);
        this.applyOriginOnHit(e, p.sourceHeroCfg.origin, mods);
        if (p.triggersArtilleryStun && !e.freezeImmune) {
          e.stunTimer = Math.max(e.stunTimer, 0.4);
        }
      }
    }
  }

  private applyOriginOnHit(enemy: ActiveEnemy, origin: HeroConfig['origin'], mods: SynergyModifiers): void {
    if (enemy.dead) return;

    // Pyro Tier 1+: Burn 3s
    if (origin === 'pyro' && mods.pyroTier >= 1) {
      enemy.burnTimer = 3.0;
    }

    // Frost Tier 1+: Slow 20% 2s; Tier 2: Every 4 hits Freeze 1.2s
    if (origin === 'frost' && mods.frostTier >= 1) {
      enemy.slowTimer = 2.0;
      if (mods.frostTier >= 2 && !enemy.freezeImmune) {
        enemy.frostStacks += 1;
        if (enemy.frostStacks >= 4) {
          enemy.frostStacks = 0;
          enemy.freezeTimer = Math.max(enemy.freezeTimer, 1.2);
          this.spawnFloatingText(enemy.x, enemy.y - 18, 'FREEZE!', '#38bdf8');
        }
      }
    }
  }

  private triggerChainLightning(startEnemy: ActiveEnemy, chainDmg: number): void {
    const candidates = this.enemies
      .filter((e) => !e.dead && e.id !== startEnemy.id)
      .sort(
        (a, b) =>
          Phaser.Math.Distance.Between(startEnemy.x, startEnemy.y, a.x, a.y) -
          Phaser.Math.Distance.Between(startEnemy.x, startEnemy.y, b.x, b.y),
      )
      .slice(0, 3);

    if (candidates.length === 0) return;

    let prevX = startEnemy.x;
    let prevY = startEnemy.y;
    const points: Vec2[] = [{ x: prevX, y: prevY }];

    for (const target of candidates) {
      if (Phaser.Math.Distance.Between(prevX, prevY, target.x, target.y) > 190) break;
      this.applyDamage(target, chainDmg, 'magic', 0, false, false);
      points.push({ x: target.x, y: target.y });
      prevX = target.x;
      prevY = target.y;
    }

    if (points.length >= 2) {
      const bolt = this.add.graphics().setDepth(42);
      bolt.lineStyle(2.5, 0xfef08a, 1);
      bolt.beginPath();
      bolt.moveTo(points[0].x, points[0].y);
      for (let i = 1; i < points.length; i++) {
        bolt.lineTo(points[i].x, points[i].y);
      }
      bolt.strokePath();
      this.tweens.add({
        targets: bolt,
        alpha: 0,
        duration: 180,
        onComplete: () => bolt.destroy(),
      });
    }
  }

  private applyDamage(
    enemy: ActiveEnemy,
    rawDamage: number,
    damageType: 'physical' | 'magic',
    armorPenetration: number,
    isCrit: boolean,
    showNumber: boolean,
  ): void {
    if (enemy.dead) return;

    let effectiveDamage = rawDamage;
    if (damageType === 'physical') {
      let effectiveArmor = enemy.armor;
      if (enemy.armorShredActive) effectiveArmor = Math.max(0, effectiveArmor - 0.25);
      effectiveArmor = Math.max(0, effectiveArmor * (1 - armorPenetration));
      effectiveDamage = rawDamage * (1 - effectiveArmor);
    }

    // Frost Tier 2 bonus: frozen enemies take +20% damage
    if (enemy.freezeTimer > 0) {
      effectiveDamage *= 1.2;
    }

    const dmg = Math.max(1, Math.round(effectiveDamage));
    enemy.hp -= dmg;

    if (showNumber || isCrit) {
      this.spawnFloatingText(
        enemy.x + Phaser.Math.Between(-8, 8),
        enemy.y - enemy.radius - 10,
        isCrit ? `CRIT ${dmg}!` : `${dmg}`,
        isCrit ? '#fde047' : damageType === 'magic' ? '#e879f9' : '#f8fafc',
      );
    }

    if (enemy.hp <= 0) {
      enemy.dead = true;
      const wasBurning = enemy.burnTimer > 0;
      const deathX = enemy.x;
      const deathY = enemy.y;

      if (enemy.bountyGold > 0) {
        this.gameState.addBountyGold(enemy.bountyGold);
        this.spawnFloatingText(deathX, deathY - 22, `+${enemy.bountyGold}g`, '#fbbf24');
      }

      // Pyro Tier 2: Burning enemies explode on death!
      if (wasBurning && this.snapshot.synergyModifiers.pyroTier >= 2) {
        this.drawPulseRing(deathX, deathY, 68, 0xf97316);
        this.spawnFloatingText(deathX, deathY - 8, 'BOOM!', '#fb923c');
        for (const other of this.enemies) {
          if (!other.dead && Phaser.Math.Distance.Between(deathX, deathY, other.x, other.y) <= 68) {
            this.applyDamage(other, 45, 'magic', 0, false, false);
          }
        }
      }
    }
  }

  private drawPulseRing(x: number, y: number, radius: number, color: number): void {
    const ring = this.add.circle(x, y, radius, color, 0.22).setStrokeStyle(2, color, 0.9).setDepth(35);
    this.tweens.add({
      targets: ring,
      alpha: 0,
      scaleX: 1.15,
      scaleY: 1.15,
      duration: 240,
      onComplete: () => ring.destroy(),
    });
  }

  private spawnFloatingText(x: number, y: number, text: string, color: string): void {
    const label = this.add
      .text(x, y, text, {
        fontSize: '12px',
        fontStyle: 'bold',
        color,
        stroke: '#0f172a',
        strokeThickness: 3,
      })
      .setOrigin(0.5)
      .setDepth(50);

    this.tweens.add({
      targets: label,
      y: y - 24,
      alpha: 0,
      duration: 550,
      ease: 'Cubic.easeOut',
      onComplete: () => label.destroy(),
    });
  }
}
