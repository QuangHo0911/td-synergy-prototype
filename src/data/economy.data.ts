import type { HeroCost, StarLevel } from '../core/types';

export const ECONOMY_CONFIG = {
  startingGold: 10,
  shopSlots: 4,
  benchSlots: 6,
  rollCost: 2,
  baseWaveReward: 6,
  waveRewardStepEvery: 3, // +1g every 3 waves
  interestPerGold: 10, // +1g per 10g saved
  maxInterest: 3, // max +3g
  benchSellRefundRate: 1.0, // 100% refund on bench
  boardSellRefundRate: 0.7, // 70% refund once placed on board
  starDamageMultiplier: {
    1: 1.0,
    2: 1.65,
    3: 2.5,
  } as Record<StarLevel, number>,
  starAttackSpeedMultiplier: {
    1: 1.0,
    2: 1.1,
    3: 1.18,
  } as Record<StarLevel, number>,
  starCopiesCount: {
    1: 1,
    2: 3,
    3: 9,
  } as Record<StarLevel, number>,
};

export function getShopOddsForWave(wave: number): Record<HeroCost, number> {
  if (wave <= 3) {
    return { 1: 75, 2: 25, 3: 0 };
  }
  if (wave <= 6) {
    return { 1: 50, 2: 40, 3: 10 };
  }
  return { 1: 30, 2: 45, 3: 25 };
}
