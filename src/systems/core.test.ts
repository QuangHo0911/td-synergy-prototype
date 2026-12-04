import { describe, expect, it } from 'vitest';
import { EventBus } from '../core/EventBus';
import { GameState } from '../core/GameState';
import { MAP_1 } from '../data/maps/map1.data';
import { calculateInterest, calculateSellValue } from './EconomySystem';
import { resolveAutoMerges } from './MergeSystem';
import { computeSynergies } from './SynergySystem';
import type { HeroInstance } from '../core/types';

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
      { uid: '3', heroId: 'pyra', star: 1, location: 'board', slotIndex: 2 },  // pyro + mage
    ];

    const { modifiers } = computeSynergies(board);
    // 2 unique Pyro heroes (ignis + pyra) -> Pyro tier 1 active
    expect(modifiers.pyroTier).toBe(1);
    // Only 1 unique Marksman (ignis duplicate ignored) -> Marksman tier 0
    expect(modifiers.marksmanTier).toBe(0);
  });

  it('prevents moving/overwriting locked heroes on board and transitions waves cleanly', () => {
    const bus = new EventBus();
    const state = new GameState(MAP_1, bus, () => 0); // deterministic roll -> always tier 1 first hero (ignis)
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
