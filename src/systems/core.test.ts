import fs from 'node:fs';
import path from 'node:path';
import { describe, expect, it } from 'vitest';
import { EventBus } from '../core/EventBus';
import { GameState } from '../core/GameState';
import type { HeroInstance } from '../core/types';
import { ECONOMY_CONFIG } from '../data/economy.data';
import { HEROES } from '../data/heroes.data';
import { ALL_HERO_MODEL_ASSET_IDS, ALL_HERO_MODEL_BUNDLES, getHeroModelBundle } from '../data/heroModels.data';
import {
  ALL_ENEMY_MODEL_CONFIGS,
  ALL_MAP_MODEL_CONFIGS,
  ALL_WORLD_MODEL_ASSET_IDS,
  getEnemyModelConfig,
  getMapModelConfig,
  getMapSlotSurfaceY,
} from '../data/worldModels.data';
import { MAP_1 } from '../data/maps/map1.data';
import { ALL_MAPS, BOOST_ATTACK_SPEED, BOOST_DAMAGE, BOOST_RANGE, getMapByNumber } from '../data/maps/maps.data';
import { calculateInterest, calculateSellValue } from './EconomySystem';
import { resolveAutoMerges } from './MergeSystem';
import { SaveSystem, calculateStarsForHp, type StorageLike } from './SaveSystem';
import { computeEffectiveHeroStats, computeSynergies } from './SynergySystem';
import { VoxelRig } from '../render/VoxelRig';

function createMemoryStorage(): StorageLike {
  const store = new Map<string, string>();
  return {
    getItem: (k) => store.get(k) ?? null,
    setItem: (k, v) => {
      store.set(k, v);
    },
    removeItem: (k) => {
      store.delete(k);
    },
  };
}

describe('Core Systems (Lean GDD Verification)', () => {
  it('calculates interest accurately (+1g per 10g, max +3g)', () => {
    expect(calculateInterest(9)).toBe(0);
    expect(calculateInterest(10)).toBe(1);
    expect(calculateInterest(25)).toBe(2);
    expect(calculateInterest(30)).toBe(3);
    expect(calculateInterest(99)).toBe(3);
  });

  it('refunds 100% on bench and 70% floor on board', () => {
    const benchHero: HeroInstance = {
      uid: 'b1',
      heroId: 'raiden', // 3g
      star: 1,
      location: 'bench',
      slotIndex: 0,
    };
    const boardHero: HeroInstance = {
      uid: 'm1',
      heroId: 'raiden', // 3g * 3 copies = 9g -> 70% = 6.3 -> 6g
      star: 2,
      location: 'board',
      slotIndex: 0,
    };
    expect(calculateSellValue(benchHero)).toBe(3);
    expect(calculateSellValue(boardHero)).toBe(6);
  });

  it('auto-merges 3 copies and preserves board slot position', () => {
    const board: (HeroInstance | null)[] = [
      null,
      { uid: 'h_board', heroId: 'ignis', star: 1, location: 'board', slotIndex: 1 },
      null,
    ];
    const bench: (HeroInstance | null)[] = [
      { uid: 'h_b1', heroId: 'ignis', star: 1, location: 'bench', slotIndex: 0 },
      { uid: 'h_b2', heroId: 'ignis', star: 1, location: 'bench', slotIndex: 1 },
    ];

    const res = resolveAutoMerges(board, bench);
    expect(res.merged).toBe(true);
    expect(board[1]?.uid).toBe('h_board');
    expect(board[1]?.star).toBe(2);
    expect(bench[0]).toBeNull();
    expect(bench[1]).toBeNull();
  });

  it('counts only UNIQUE heroes on board for Traits & Synergies', () => {
    const board: (HeroInstance | null)[] = [
      { uid: '1', heroId: 'ignis', star: 1, location: 'board', slotIndex: 0 }, // pyro + marksman
      { uid: '2', heroId: 'ignis', star: 1, location: 'board', slotIndex: 1 }, // duplicate!
      { uid: '3', heroId: 'pyra', star: 1, location: 'board', slotIndex: 2 }, // pyro + mage
    ];

    const { modifiers } = computeSynergies(board);
    // 2 unique Pyro heroes (ignis + pyra) -> Pyro tier 1 active
    expect(modifiers.pyroTier).toBe(1);
    // Only 1 unique Marksman (ignis duplicate ignored) -> Marksman tier 0
    expect(modifiers.marksmanTier).toBe(0);
  });

  it('prevents moving/overwriting locked heroes on board and transitions waves cleanly', () => {
    const bus = new EventBus();
    const save = new SaveSystem(null);
    const state = new GameState(MAP_1, bus, () => 0, save); // deterministic roll -> always tier 1 first hero (ignis)
    const snap0 = state.getSnapshot();
    expect(snap0.gold).toBe(10);
    expect(snap0.board.length).toBe(6);

    // Buy 2 heroes -> place first on slot 0 -> try placing second on slot 0 (should fail)
    expect(state.buyFromShop(0)).toBe(true);
    expect(state.placeSelectedHeroOnSlot(0)).toBe(true);
    expect(state.buyFromShop(1)).toBe(true);
    expect(state.placeSelectedHeroOnSlot(0)).toBe(false); // locked slot!
    expect(state.placeSelectedHeroOnSlot(1)).toBe(true);

    // Start and complete wave 1
    expect(state.startWave()).toBe(true);
    expect(state.getSnapshot().phase).toBe('COMBAT');
    state.completeWave();
    const snap2 = state.getSnapshot();
    expect(snap2.phase).toBe('PREP');
    expect(snap2.wave).toBe(2);
    expect(snap2.gold).toBe(8 + 6); // 10 - 2 + 6 wave reward + 0 interest
  });
});

describe('10-Map Progression, Special Boost Slots & SaveSystem', () => {
  it('defines all 10 handcrafted maps with valid paths, Biome gold scaling, and Special Boost Slots on Maps 8-10', () => {
    expect(ALL_MAPS).toHaveLength(10);

    ALL_MAPS.forEach((m, idx) => {
      expect(m.mapNumber).toBe(idx + 1);
      expect(m.paths.length).toBeGreaterThanOrEqual(1);
      expect(m.startingGold).toBeGreaterThanOrEqual(10);
      expect(m.startingGold).toBeLessThanOrEqual(16);
      expect(m.waves.length).toBeGreaterThanOrEqual(7);

      // Every wave group pathIndex must point to a real path on that map
      for (const w of m.waves) {
        for (const g of w.groups) {
          const pIdx = g.pathIndex ?? 0;
          expect(pIdx).toBeGreaterThanOrEqual(0);
          expect(pIdx).toBeLessThan(m.paths.length);
        }
      }
    });

    // Verify Biome starting gold scaling (10 -> 16g)
    expect(getMapByNumber(1)?.startingGold).toBe(10);
    expect(getMapByNumber(4)?.startingGold).toBe(12);
    expect(getMapByNumber(8)?.startingGold).toBe(14);
    expect(getMapByNumber(10)?.startingGold).toBe(16);

    // Verify Special Boost Slots on Map 8, 9, 10
    const m8Boosts = getMapByNumber(8)!.buildSlots.filter((s) => Boolean(s.boost));
    expect(m8Boosts).toHaveLength(1);
    expect(m8Boosts[0].boost?.type).toBe('attackSpeed');

    const m9Boosts = getMapByNumber(9)!.buildSlots.filter((s) => Boolean(s.boost));
    expect(m9Boosts).toHaveLength(2);
    expect(m9Boosts.map((s) => s.boost?.type).sort()).toEqual(['attackSpeed', 'range']);

    const m10Boosts = getMapByNumber(10)!.buildSlots.filter((s) => Boolean(s.boost));
    expect(m10Boosts).toHaveLength(1);
    expect(m10Boosts[0].boost?.type).toBe('damage');

    // Verify locked star scaling (2★: 1.65x/1.10x, 3★: 2.50x/1.18x = 2.95x DPS)
    expect(ECONOMY_CONFIG.starDamageMultiplier[2]).toBe(1.65);
    expect(ECONOMY_CONFIG.starAttackSpeedMultiplier[2]).toBe(1.1);
    expect(ECONOMY_CONFIG.starDamageMultiplier[3]).toBe(2.5);
    expect(ECONOMY_CONFIG.starAttackSpeedMultiplier[3]).toBe(1.18);
    expect(
      Number(
        (ECONOMY_CONFIG.starDamageMultiplier[3] * ECONOMY_CONFIG.starAttackSpeedMultiplier[3]).toFixed(2),
      ),
    ).toBe(2.95);

    // Verify Biome Elemental Resistance (Biome 2 Frost, Biome 3 Pyro, Biome 4 Volt)
    expect(getMapByNumber(1)?.elementalResistance).toBeUndefined();
    expect(getMapByNumber(4)?.elementalResistance?.origin).toBe('frost');
    expect(getMapByNumber(5)?.elementalResistance?.reduction).toBe(0.35);
    expect(getMapByNumber(7)?.elementalResistance?.origin).toBe('pyro');
    expect(getMapByNumber(9)?.elementalResistance?.origin).toBe('pyro');
    expect(getMapByNumber(10)?.elementalResistance?.origin).toBe('volt');
  });

  it('applies Special Boost Slot multipliers to placed board heroes only', () => {
    const emptyMods = computeSynergies([]).modifiers;
    const boardHero: HeroInstance = {
      uid: 'h1',
      heroId: 'ignis',
      star: 1,
      location: 'board',
      slotIndex: 2,
    };
    const benchHero: HeroInstance = {
      uid: 'h2',
      heroId: 'ignis',
      star: 1,
      location: 'bench',
      slotIndex: 0,
    };

    const baseStats = computeEffectiveHeroStats(boardHero, emptyMods);
    const asBoosted = computeEffectiveHeroStats(boardHero, emptyMods, BOOST_ATTACK_SPEED);
    const rngBoosted = computeEffectiveHeroStats(boardHero, emptyMods, BOOST_RANGE);
    const dmgBoosted = computeEffectiveHeroStats(boardHero, emptyMods, BOOST_DAMAGE);
    const benchWithBoost = computeEffectiveHeroStats(benchHero, emptyMods, BOOST_DAMAGE);

    expect(asBoosted.attackSpeed).toBeGreaterThan(baseStats.attackSpeed);
    expect(rngBoosted.range).toBe(Math.round(baseStats.range * 1.15));
    expect(dmgBoosted.damage).toBe(Math.round(baseStats.damage * 1.15));
    // Bench heroes never receive board slot boosts
    expect(benchWithBoost.damage).toBe(baseStats.damage);
  });

  it('calculates 1-3 star ratings by remaining HP and persists linear map unlocks in storage', () => {
    expect(calculateStarsForHp(20, 20)).toBe(3);
    expect(calculateStarsForHp(18, 20)).toBe(3);
    expect(calculateStarsForHp(17, 20)).toBe(2);
    expect(calculateStarsForHp(10, 20)).toBe(2);
    expect(calculateStarsForHp(9, 20)).toBe(1);

    const storage = createMemoryStorage();
    const save1 = new SaveSystem(storage);
    expect(save1.isMapUnlocked(1)).toBe(true);
    expect(save1.isMapUnlocked(2)).toBe(false);

    const res1 = save1.recordVictory(1, 'map1', 2);
    expect(res1.unlockedNewMap).toBe(2);
    expect(save1.getStarsForMap('map1')).toBe(2);

    // Lower star replay must NOT overwrite higher star record
    save1.recordVictory(1, 'map1', 1);
    expect(save1.getStarsForMap('map1')).toBe(2);

    // Higher star replay upgrades record & persists across reload
    save1.recordVictory(1, 'map1', 3);
    const saveReloaded = new SaveSystem(storage);
    expect(saveReloaded.isMapUnlocked(2)).toBe(true);
    expect(saveReloaded.getStarsForMap('map1')).toBe(3);
    expect(saveReloaded.getTotalStars()).toBe(3);
  });

  it('switches maps cleanly via loadMap and unlocks next map upon clearing final wave', () => {
    const bus = new EventBus();
    const storage = createMemoryStorage();
    const save = new SaveSystem(storage);
    const state = new GameState(MAP_1, bus, () => 0, save);

    const map8 = getMapByNumber(8)!;
    state.loadMap(map8);
    expect(state.getSnapshot().mapNumber).toBe(8);
    expect(state.getSnapshot().gold).toBe(14);
    expect(state.getSnapshot().board.length).toBe(5);

    // Load Map 1 and clear all waves to verify Victory + 3★ + Map 2 unlock
    state.loadMap(MAP_1);
    expect(state.buyFromShop(0)).toBe(true);
    expect(state.placeSelectedHeroOnSlot(0)).toBe(true);

    for (let w = 0; w < MAP_1.waves.length; w += 1) {
      expect(state.startWave()).toBe(true);
      state.completeWave();
    }

    const finalSnap = state.getSnapshot();
    expect(finalSnap.phase).toBe('VICTORY');
    expect(finalSnap.earnedStars).toBe(3);
    expect(finalSnap.save.unlockedMap).toBe(2);
    expect(finalSnap.save.starsByMap[MAP_1.id]).toBe(3);
  });

  it('gives 1★, 2★, and 3★ heroes distinct Voxel forms while keeping identical 1.0x unit scale', () => {
    const palette = { primary: 0xef4444, secondary: 0x1e293b, accent: 0xf97316 };
    const countMeshes = (rig: VoxelRig): number => {
      let count = 0;
      rig.root.traverse((obj) => {
        if (obj.type === 'Mesh') count += 1;
      });
      return count;
    };

    const rig1 = new VoxelRig(palette, { star: 1, heroClass: 'marksman' });
    const rig2 = new VoxelRig(palette, { star: 2, heroClass: 'marksman' });
    const rig3 = new VoxelRig(palette, { star: 3, heroClass: 'marksman' });

    // Constant unit scale (1.0x) across all star tiers — NO size inflation!
    for (const rig of [rig1, rig2, rig3]) {
      expect(rig.root.scale.x).toBe(1);
      expect(rig.root.scale.y).toBe(1);
      expect(rig.root.scale.z).toBe(1);
    }

    // Distinct star forms & progressively richer Voxel silhouette geometry
    expect(rig1.formName).toBe('base');
    expect(rig2.formName).toBe('veteran');
    expect(rig3.formName).toBe('ascended');
    expect(countMeshes(rig2)).toBeGreaterThan(countMeshes(rig1));
    expect(countMeshes(rig3)).toBeGreaterThan(countMeshes(rig2));
  });

  it('maps all 12 heroes × 3 star tiers (108 GLB models) to valid binary glTF 2.0 files on disk', () => {
    expect(ALL_HERO_MODEL_BUNDLES).toHaveLength(HEROES.length * 3);
    expect(new Set(ALL_HERO_MODEL_ASSET_IDS).size).toBe(108);

    const modelsDir = path.resolve(process.cwd(), 'public/assets/models');
    for (const hero of HEROES) {
      for (const star of [1, 2, 3] as const) {
        const bundle = getHeroModelBundle(hero.id, star);
        expect(bundle).toBeDefined();
        expect(bundle!.characterScale).toBe(1.0);

        for (const assetId of [bundle!.characterAssetId, bundle!.projectileAssetId, bundle!.fxAssetId]) {
          const filePath = path.join(modelsDir, `${assetId}.glb`);
          expect(fs.existsSync(filePath), `Missing GLB: ${filePath}`).toBe(true);
          const header = fs.readFileSync(filePath).subarray(0, 8);
          // glTF 2.0 binary magic 'glTF' (0x46546C67) and version 2
          expect(header.readUInt32LE(0)).toBe(0x46546c67);
          expect(header.readUInt32LE(4)).toBe(2);
        }
      }
    }
  });

  it('maps all 4 enemies and 10 diorama maps (14 GLB models) to valid binary glTF 2.0 files on disk', () => {
    expect(ALL_ENEMY_MODEL_CONFIGS).toHaveLength(4);
    expect(ALL_MAP_MODEL_CONFIGS).toHaveLength(10);
    expect(new Set(ALL_WORLD_MODEL_ASSET_IDS).size).toBe(14);

    const modelsDir = path.resolve(process.cwd(), 'public/assets/models');
    for (const enemyId of ['grunt', 'swarm', 'armored', 'boss'] as const) {
      const cfg = getEnemyModelConfig(enemyId);
      const filePath = path.join(modelsDir, `${cfg.assetId}.glb`);
      expect(fs.existsSync(filePath), `Missing enemy GLB: ${filePath}`).toBe(true);
      const header = fs.readFileSync(filePath).subarray(0, 8);
      expect(header.readUInt32LE(0)).toBe(0x46546c67);
      expect(header.readUInt32LE(4)).toBe(2);
    }

    for (const map of ALL_MAPS) {
      const cfg = getMapModelConfig(map.id);
      expect(cfg).toBeDefined();
      expect(cfg!.deckOffsetY).toBe(-1.2);
      const filePath = path.join(modelsDir, `${cfg!.assetId}.glb`);
      expect(fs.existsSync(filePath), `Missing map GLB: ${filePath}`).toBe(true);
      const header = fs.readFileSync(filePath).subarray(0, 8);
      expect(header.readUInt32LE(0)).toBe(0x46546c67);
      expect(header.readUInt32LE(4)).toBe(2);
    }

    // Elevated special boost slots on Maps 8, 9, 10 sit above standard 0.20m pedestals
    expect(getMapSlotSurfaceY(ALL_MAPS[0], 0, true)).toBe(0.2);
    expect(getMapSlotSurfaceY(ALL_MAPS[7], 2, true)).toBe(0.6);
    expect(getMapSlotSurfaceY(ALL_MAPS[8], 4, true)).toBe(0.8);
    expect(getMapSlotSurfaceY(ALL_MAPS[9], 6, true)).toBe(0.6);
  });
});
