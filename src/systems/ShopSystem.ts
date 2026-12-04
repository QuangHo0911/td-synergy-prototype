import type { HeroCost, ShopOffer } from '../core/types';
import { ECONOMY_CONFIG, getShopOddsForWave } from '../data/economy.data';
import { HEROES_BY_COST } from '../data/heroes.data';

export function rollHeroCost(wave: number, rng: () => number = Math.random): HeroCost {
  const odds = getShopOddsForWave(wave);
  const roll = rng() * 100;
  if (roll < odds[1]) return 1;
  if (roll < odds[1] + odds[2]) return 2;
  return 3;
}

export function generateShopOffers(wave: number, rng: () => number = Math.random): ShopOffer[] {
  const offers: ShopOffer[] = [];
  for (let i = 0; i < ECONOMY_CONFIG.shopSlots; i++) {
    const tier = rollHeroCost(wave, rng);
    const pool = HEROES_BY_COST[tier];
    const picked = pool[Math.floor(rng() * pool.length)];
    offers.push({ index: i, heroId: picked.id });
  }
  return offers;
}
