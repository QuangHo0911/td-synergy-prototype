import type { HeroInstance } from '../core/types';
import { ECONOMY_CONFIG } from '../data/economy.data';
import { HERO_MAP } from '../data/heroes.data';

export function calculateInterest(currentGold: number): number {
  const raw = Math.floor(currentGold / ECONOMY_CONFIG.interestPerGold);
  return Math.min(ECONOMY_CONFIG.maxInterest, Math.max(0, raw));
}

export function calculateWaveReward(completedWave: number): number {
  const bonus = Math.floor((completedWave - 1) / ECONOMY_CONFIG.waveRewardStepEvery);
  return ECONOMY_CONFIG.baseWaveReward + bonus;
}

export function calculateSellValue(instance: HeroInstance): number {
  const config = HERO_MAP[instance.heroId];
  if (!config) return 0;
  const totalCost = config.cost * ECONOMY_CONFIG.starCopiesCount[instance.star];

  if (instance.location === 'bench') {
    return Math.floor(totalCost * ECONOMY_CONFIG.benchSellRefundRate);
  }
  // Placed on map -> locked position rule: 70% refund (min 1g)
  return Math.max(1, Math.floor(totalCost * ECONOMY_CONFIG.boardSellRefundRate));
}
