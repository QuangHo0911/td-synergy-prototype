import { EventBus } from '../core/EventBus';
import { GameState } from '../core/GameState';
import type {
  EnemyTypeId,
  HeroConfig,
  MapConfig,
  OriginId,
  SynergyModifiers,
  Vec2,
} from '../core/types';
import { ENEMIES } from '../data/enemies.data';
import { HERO_MAP } from '../data/heroes.data';
import { SaveSystem } from '../systems/SaveSystem';
import { computeEffectiveHeroStats } from '../systems/SynergySystem';

export function createSeededRng(seed: number): () => number {
  let state = seed >>> 0;
  return () => {
    state = (state + 0x6d2b79f5) >>> 0;
    let t = Math.imul(state ^ (state >>> 15), 1 | state);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

interface SimEnemy {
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
}

interface SimProjectile {
  x: number;
  y: number;
  vx: number;
  vy: number;
  speed: number;
  target: SimEnemy | null;
  targetX: number;
  targetY: number;
  sourceHeroCfg: HeroConfig;
  damage: number;
  armorPenetration: number;
  splashRadius: number;
  pierceLeft: number;
  hitEnemyIds: Set<number>;
  triggersArtilleryStun: boolean;
  triggersVoltChain: boolean;
}

interface SimHeroRuntime {
  uid: string;
  attackCooldown: number;
  shotCounter: number;
  wardenPulseTimer: number;
}

interface SpawnQueueItem {
  spawnAtMs: number;
  enemyId: EnemyTypeId;
  hpScale: number;
  pathIndex: number;
}

export interface WaveResult {
  waveNumber: number;
  hpBefore: number;
  hpAfter: number;
  hpLost: number;
  goldAfter: number;
  boardCount: number;
  twoStarCount: number;
  threeStarCount: number;
  defeated: boolean;
}

export interface SimulationResult {
  won: boolean;
  finalWave: number;
  maxWaves: number;
  baseHp: number;
  stars: 0 | 1 | 2 | 3;
  maxStarAchieved: 1 | 2 | 3;
  threeStarCountAtEnd: number;
  twoStarCountAtEnd: number;
  totalRolls: number;
  totalHpLost: number;
  waveResults: WaveResult[];
}

export type PrepPolicy = (state: GameState, rng: () => number, meta: { rollsDone: number }) => number;

/**
 * Headless 1:1 mirror of VoxelStage's real-time combat physics & synergy rules.
 * Runs deterministic fixed-timestep (dt = 1/30s) waves for Monte Carlo balance testing.
 */
export function runSingleGameSimulation(
  map: MapConfig,
  policy: PrepPolicy,
  seed: number,
): SimulationResult {
  const rng = createSeededRng(seed);
  const bus = new EventBus();
  const save = new SaveSystem(null);
  const state = new GameState(map, bus, rng, save);

  let enemyIdCounter = 1;
  let totalRolls = 0;
  let maxStarAchieved: 1 | 2 | 3 = 1;
  const waveResults: WaveResult[] = [];
  const heroRuntime = new Map<string, SimHeroRuntime>();

  const dtSec = 1 / 30;
  const maxWaveSimSeconds = 180;

  for (let wIdx = 0; wIdx < map.waves.length; wIdx += 1) {
    const snapBefore = state.getSnapshot();
    if (snapBefore.phase === 'VICTORY' || snapBefore.phase === 'DEFEAT') break;

    // 1. Run player prep policy (buy, roll, place, sell, lock)
    const rollsThisWave = policy(state, rng, { rollsDone: totalRolls });
    totalRolls += rollsThisWave;

    // Ensure at least 1 hero placed if policy failed to place any (try buying cheapest affordable)
    let snap = state.getSnapshot();
    if (snap.board.every((h) => h === null)) {
      for (const offer of snap.shop) {
        if (offer.heroId && HERO_MAP[offer.heroId].cost <= snap.gold) {
          state.buyFromShop(offer.index);
          state.placeSelectedHeroOnSlot(0);
          break;
        }
      }
      snap = state.getSnapshot();
    }

    // Track max star
    for (const h of snap.board) {
      if (h && h.star > maxStarAchieved) maxStarAchieved = h.star;
    }

    const hpBefore = snap.baseHp;
    if (!state.startWave()) {
      // No hero could be placed -> immediate defeat
      waveResults.push({
        waveNumber: snap.wave,
        hpBefore,
        hpAfter: 0,
        hpLost: hpBefore,
        goldAfter: snap.gold,
        boardCount: 0,
        twoStarCount: 0,
        threeStarCount: 0,
        defeated: true,
      });
      return {
        won: false,
        finalWave: snap.wave,
        maxWaves: map.waves.length,
        baseHp: 0,
        stars: 0,
        maxStarAchieved,
        threeStarCountAtEnd: 0,
        twoStarCountAtEnd: 0,
        totalRolls,
        totalHpLost: map.baseHp,
        waveResults,
      };
    }

    // 2. Build wave spawn queue (exact same logic as VoxelStage.beginWaveSpawning)
    const waveCfg = map.waves[wIdx];
    const spawnQueue: SpawnQueueItem[] = [];
    const pathCursors = new Map<number, number>();
    for (const group of waveCfg.groups) {
      const pIdx = group.pathIndex ?? 0;
      let cursor = pathCursors.get(pIdx) ?? 300;
      if (group.delayMs) cursor += group.delayMs;
      for (let i = 0; i < group.count; i += 1) {
        spawnQueue.push({
          spawnAtMs: cursor,
          enemyId: group.enemyId,
          hpScale: waveCfg.hpScale,
          pathIndex: pIdx,
        });
        cursor += group.intervalMs;
      }
      pathCursors.set(pIdx, cursor);
    }
    spawnQueue.sort((a, b) => a.spawnAtMs - b.spawnAtMs);

    const enemies: SimEnemy[] = [];
    const projectiles: SimProjectile[] = [];
    let waveElapsedMs = 0;

    // Reset per-wave hero cooldowns gracefully
    const combatSnap = state.getSnapshot();
    for (const h of combatSnap.board) {
      if (h && !heroRuntime.has(h.uid)) {
        heroRuntime.set(h.uid, {
          uid: h.uid,
          attackCooldown: 0,
          shotCounter: 0,
          wardenPulseTimer: 2.5,
        });
      }
    }

    const applyDamage = (
      enemy: SimEnemy,
      rawDamage: number,
      damageType: 'physical' | 'magic',
      armorPenetration: number,
      mods: SynergyModifiers,
      sourceOrigin?: OriginId,
    ): void => {
      if (enemy.dead) return;
      let effectiveDamage = rawDamage;
      if (damageType === 'physical') {
        let effectiveArmor = enemy.armor;
        if (enemy.armorShredActive) effectiveArmor = Math.max(0, effectiveArmor - 0.25);
        effectiveArmor = Math.max(0, effectiveArmor * (1 - armorPenetration));
        effectiveDamage = rawDamage * (1 - effectiveArmor);
      }
      const resist = map.elementalResistance;
      if (resist && sourceOrigin === resist.origin) {
        effectiveDamage *= 1 - resist.reduction;
      }
      if (enemy.freezeTimer > 0) effectiveDamage *= 1.2;

      enemy.hp -= Math.max(1, Math.round(effectiveDamage));
      if (enemy.hp <= 0) {
        enemy.dead = true;
        const wasBurning = enemy.burnTimer > 0;
        const dx = enemy.x;
        const dy = enemy.y;

        if (enemy.bountyGold > 0) {
          state.addBountyGold(enemy.bountyGold);
        }

        if (wasBurning && mods.pyroTier >= 2) {
          for (const other of enemies) {
            if (!other.dead && Math.hypot(dx - other.x, dy - other.y) <= 68) {
              applyDamage(other, 45, 'magic', 0, mods, 'pyro');
            }
          }
        }
      }
    };

    const applyOriginOnHit = (
      enemy: SimEnemy,
      origin: HeroConfig['origin'],
      mods: SynergyModifiers,
    ): void => {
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
          }
        }
      }
    };

    const applySplashDamage = (
      p: SimProjectile,
      cx: number,
      cy: number,
      mods: SynergyModifiers,
    ): void => {
      for (const e of enemies) {
        if (e.dead) continue;
        if (Math.hypot(cx - e.x, cy - e.y) <= p.splashRadius + e.radius) {
          applyDamage(
            e,
            p.damage,
            p.sourceHeroCfg.damageType,
            p.armorPenetration,
            mods,
            p.sourceHeroCfg.origin,
          );
          applyOriginOnHit(e, p.sourceHeroCfg.origin, mods);
          if (p.triggersArtilleryStun && !e.freezeImmune) {
            e.stunTimer = Math.max(e.stunTimer, 0.4);
          }
        }
      }
    };

    const triggerChainLightning = (
      startEnemy: SimEnemy,
      chainDmg: number,
      mods: SynergyModifiers,
    ): void => {
      const candidates = enemies
        .filter((e) => !e.dead && e.id !== startEnemy.id)
        .sort(
          (a, b) =>
            Math.hypot(startEnemy.x - a.x, startEnemy.y - a.y) -
            Math.hypot(startEnemy.x - b.x, startEnemy.y - b.y),
        )
        .slice(0, 3);

      let prevX = startEnemy.x;
      let prevY = startEnemy.y;
      for (const t of candidates) {
        if (Math.hypot(prevX - t.x, prevY - t.y) > 195) break;
        applyDamage(t, chainDmg, 'magic', 0, mods, 'volt');
        prevX = t.x;
        prevY = t.y;
      }
    };

    // 3. Step fixed-dt combat loop
    let simTime = 0;
    const mods = combatSnap.synergyModifiers;
    const boardHeroes = combatSnap.board
      .filter((h): h is NonNullable<typeof h> => h !== null)
      .map((hero) => {
        const slot = map.buildSlots[hero.slotIndex];
        const cfg = HERO_MAP[hero.heroId];
        const stats = computeEffectiveHeroStats(hero, mods, slot.boost);
        const rt = heroRuntime.get(hero.uid)!;
        return { hero, slot, cfg, stats, rt };
      });

    const wardenAuras =
      mods.wardenTier >= 1
        ? boardHeroes
            .filter((b) => b.cfg.heroClass === 'warden')
            .map((b) => ({ x: b.slot.x, y: b.slot.y, range: b.stats.range }))
        : [];

    while (simTime < maxWaveSimSeconds) {
      simTime += dtSec;
      waveElapsedMs += dtSec * 1000;

      // Spawn enemies due
      while (spawnQueue.length > 0 && spawnQueue[0].spawnAtMs <= waveElapsedMs) {
        const item = spawnQueue.shift()!;
        const cfg = ENEMIES[item.enemyId];
        const safePathIdx = item.pathIndex >= 0 && item.pathIndex < map.paths.length ? item.pathIndex : 0;
        const start = map.paths[safePathIdx][0];
        const maxHp = Math.round(cfg.maxHp * item.hpScale);
        enemies.push({
          id: enemyIdCounter++,
          typeId: item.enemyId,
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
        });
      }

      // Update enemies
      for (let i = enemies.length - 1; i >= 0; i -= 1) {
        const e = enemies[i];
        if (e.dead) {
          enemies.splice(i, 1);
          continue;
        }
        if (e.slowTimer > 0) e.slowTimer = Math.max(0, e.slowTimer - dtSec);
        if (e.freezeTimer > 0) e.freezeTimer = Math.max(0, e.freezeTimer - dtSec);
        if (e.stunTimer > 0) e.stunTimer = Math.max(0, e.stunTimer - dtSec);
        if (e.rootTimer > 0) e.rootTimer = Math.max(0, e.rootTimer - dtSec);

        if (e.burnTimer > 0) {
          e.burnTimer = Math.max(0, e.burnTimer - dtSec);
          e.burnTickAcc += dtSec;
          if (e.burnTickAcc >= 0.5) {
            e.burnTickAcc -= 0.5;
            applyDamage(e, 3, 'magic', 0, mods, 'pyro');
            if (e.dead) {
              enemies.splice(i, 1);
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

        const waypoints = map.paths[e.pathIndex];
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

        if (e.waypointIndex >= waypoints.length) {
          state.damageBase(e.baseDamage);
          enemies.splice(i, 1);
          if (state.getSnapshot().phase === 'DEFEAT') break;
        }
      }

      if (state.getSnapshot().phase === 'DEFEAT') break;

      // Update heroes
      for (const b of boardHeroes) {
        if (b.cfg.heroClass === 'warden' && mods.wardenTier >= 2) {
          b.rt.wardenPulseTimer -= dtSec;
          if (b.rt.wardenPulseTimer <= 0) {
            const inRange = enemies.filter(
              (e) => !e.dead && Math.hypot(b.slot.x - e.x, b.slot.y - e.y) <= b.stats.range,
            );
            if (inRange.length > 0) {
              b.rt.wardenPulseTimer = 5.0;
              for (const t of inRange) {
                if (!t.freezeImmune) t.rootTimer = Math.max(t.rootTimer, 1.5);
              }
            }
          }
        }

        b.rt.attackCooldown -= dtSec;
        if (b.rt.attackCooldown > 0) continue;

        let bestTarget: SimEnemy | null = null;
        let maxDist = -1;
        for (const e of enemies) {
          if (e.dead) continue;
          const d = Math.hypot(b.slot.x - e.x, b.slot.y - e.y);
          if (d <= b.stats.range && e.distanceTraveled > maxDist) {
            maxDist = e.distanceTraveled;
            bestTarget = e;
          }
        }
        if (!bestTarget) continue;

        b.rt.attackCooldown = 1 / b.stats.attackSpeed;
        b.rt.shotCounter += 1;

        const isCrit = b.stats.critChance > 0 && rng() < b.stats.critChance;
        const finalDmg = Math.round(b.stats.damage * (isCrit ? b.stats.critMultiplier : 1));
        const triggersArtilleryStun =
          b.cfg.heroClass === 'artillery' && mods.artilleryTier >= 2 && b.rt.shotCounter % 3 === 0;
        const triggersVoltChain =
          b.cfg.origin === 'volt' && mods.voltTier >= 2 && b.rt.shotCounter % 3 === 0;

        const angle = Math.atan2(bestTarget.y - b.slot.y, bestTarget.x - b.slot.x);
        projectiles.push({
          x: b.slot.x,
          y: b.slot.y,
          vx: Math.cos(angle) * b.cfg.projectileSpeed,
          vy: Math.sin(angle) * b.cfg.projectileSpeed,
          speed: b.cfg.projectileSpeed,
          target: bestTarget,
          targetX: bestTarget.x,
          targetY: bestTarget.y,
          sourceHeroCfg: b.cfg,
          damage: finalDmg,
          armorPenetration: isCrit ? b.stats.armorPenetration : 0,
          splashRadius: b.stats.splashRadius,
          pierceLeft: b.cfg.pierceCount ?? 1,
          hitEnemyIds: new Set<number>(),
          triggersArtilleryStun,
          triggersVoltChain,
        });
      }

      // Update projectiles
      for (let i = projectiles.length - 1; i >= 0; i -= 1) {
        const p = projectiles[i];
        if (p.target && !p.target.dead && p.pierceLeft === 1) {
          p.targetX = p.target.x;
          p.targetY = p.target.y;
          const angle = Math.atan2(p.targetY - p.y, p.targetX - p.x);
          p.vx = Math.cos(angle) * p.speed;
          p.vy = Math.sin(angle) * p.speed;
        }
        p.x += p.vx * dtSec;
        p.y += p.vy * dtSec;

        if (p.x < -50 || p.x > map.width + 50 || p.y < -50 || p.y > map.height + 50) {
          projectiles.splice(i, 1);
          continue;
        }

        let hitEnemy: SimEnemy | null = null;
        if (p.target && !p.target.dead && !p.hitEnemyIds.has(p.target.id)) {
          if (Math.hypot(p.x - p.target.x, p.y - p.target.y) <= p.target.radius + 10) {
            hitEnemy = p.target;
          }
        }
        if (!hitEnemy) {
          for (const e of enemies) {
            if (e.dead || p.hitEnemyIds.has(e.id)) continue;
            if (Math.hypot(p.x - e.x, p.y - e.y) <= e.radius + 10) {
              hitEnemy = e;
              break;
            }
          }
        }

        if (hitEnemy) {
          p.hitEnemyIds.add(hitEnemy.id);
          if (p.splashRadius > 0) {
            applySplashDamage(p, hitEnemy.x, hitEnemy.y, mods);
          } else {
            applyDamage(
              hitEnemy,
              p.damage,
              p.sourceHeroCfg.damageType,
              p.armorPenetration,
              mods,
              p.sourceHeroCfg.origin,
            );
            applyOriginOnHit(hitEnemy, p.sourceHeroCfg.origin, mods);
          }
          if (p.triggersVoltChain) {
            triggerChainLightning(hitEnemy, Math.round(p.damage * 0.65), mods);
          }
          p.pierceLeft -= 1;
          if (p.pierceLeft <= 0) {
            projectiles.splice(i, 1);
          } else {
            p.target = null;
          }
        } else if (
          p.pierceLeft === 1 &&
          (!p.target || p.target.dead) &&
          Math.hypot(p.x - p.targetX, p.y - p.targetY) <= 14
        ) {
          if (p.splashRadius > 0) applySplashDamage(p, p.targetX, p.targetY, mods);
          projectiles.splice(i, 1);
        }
      }

      if (spawnQueue.length === 0 && enemies.length === 0) {
        state.completeWave();
        break;
      }
    }

    const snapAfter = state.getSnapshot();
    const boardFilled = snapAfter.board.filter((h): h is NonNullable<typeof h> => h !== null);
    const twoStarCount = boardFilled.filter((h) => h.star === 2).length;
    const threeStarCount = boardFilled.filter((h) => h.star === 3).length;

    waveResults.push({
      waveNumber: wIdx + 1,
      hpBefore,
      hpAfter: snapAfter.baseHp,
      hpLost: Math.max(0, hpBefore - snapAfter.baseHp),
      goldAfter: snapAfter.gold,
      boardCount: boardFilled.length,
      twoStarCount,
      threeStarCount,
      defeated: snapAfter.phase === 'DEFEAT',
    });

    if (snapAfter.phase === 'DEFEAT' || snapAfter.phase === 'VICTORY') {
      break;
    }
  }

  const endSnap = state.getSnapshot();
  const boardEnd = endSnap.board.filter((h): h is NonNullable<typeof h> => h !== null);
  return {
    won: endSnap.phase === 'VICTORY',
    finalWave: endSnap.wave,
    maxWaves: map.waves.length,
    baseHp: endSnap.baseHp,
    stars: endSnap.earnedStars,
    maxStarAchieved,
    threeStarCountAtEnd: boardEnd.filter((h) => h.star === 3).length,
    twoStarCountAtEnd: boardEnd.filter((h) => h.star === 2).length,
    totalRolls,
    totalHpLost: map.baseHp - endSnap.baseHp,
    waveResults,
  };
}
