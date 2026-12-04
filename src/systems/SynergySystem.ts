import type {
  ActiveTraitState,
  HeroConfig,
  HeroInstance,
  SlotBoostConfig,
  SynergyModifiers,
  TraitId,
} from '../core/types';
import { ECONOMY_CONFIG } from '../data/economy.data';
import { HERO_MAP } from '../data/heroes.data';
import { TRAITS } from '../data/traits.data';

export function computeSynergies(board: (HeroInstance | null)[]): {
  activeTraits: ActiveTraitState[];
  modifiers: SynergyModifiers;
} {
  // Unique heroes placed on the board
  const uniqueHeroIds = new Set<string>();
  for (const h of board) {
    if (h) uniqueHeroIds.add(h.heroId);
  }

  const counts = new Map<TraitId, number>();
  for (const heroId of uniqueHeroIds) {
    const cfg = HERO_MAP[heroId];
    if (!cfg) continue;
    counts.set(cfg.origin, (counts.get(cfg.origin) ?? 0) + 1);
    counts.set(cfg.heroClass, (counts.get(cfg.heroClass) ?? 0) + 1);
  }

  const activeTraits: ActiveTraitState[] = TRAITS.map((trait) => {
    const count = counts.get(trait.id) ?? 0;
    let activeTier = 0;
    for (let i = 0; i < trait.thresholds.length; i++) {
      if (count >= trait.thresholds[i].count) {
        activeTier = i + 1;
      }
    }
    return {
      traitId: trait.id,
      count,
      activeTier,
    };
  });

  // Sort: active traits first, then higher counts
  activeTraits.sort((a, b) => {
    if (b.activeTier !== a.activeTier) return b.activeTier - a.activeTier;
    if (b.count !== a.count) return b.count - a.count;
    return 0;
  });

  const tierOf = (id: TraitId): 0 | 1 | 2 =>
    (activeTraits.find((t) => t.traitId === id)?.activeTier ?? 0) as 0 | 1 | 2;

  const modifiers: SynergyModifiers = {
    pyroTier: tierOf('pyro'),
    frostTier: tierOf('frost'),
    voltTier: tierOf('volt'),
    marksmanTier: tierOf('marksman'),
    mageTier: tierOf('mage'),
    artilleryTier: tierOf('artillery'),
    wardenTier: tierOf('warden'),
  };

  return { activeTraits, modifiers };
}

export interface EffectiveHeroStats {
  damage: number;
  attackSpeed: number;
  range: number;
  splashRadius: number;
  critChance: number;
  critMultiplier: number;
  armorPenetration: number;
}

export function computeEffectiveHeroStats(
  hero: HeroInstance,
  modifiers: SynergyModifiers,
  slotBoost?: SlotBoostConfig,
): EffectiveHeroStats {
  const cfg: HeroConfig = HERO_MAP[hero.heroId];
  let damage = cfg.damage * ECONOMY_CONFIG.starDamageMultiplier[hero.star];
  let attackSpeed = cfg.attackSpeed * ECONOMY_CONFIG.starAttackSpeedMultiplier[hero.star];
  let range = cfg.range;
  let splashRadius = cfg.splashRadius ?? 0;
  let critChance = 0;
  let critMultiplier = 1.6;
  let armorPenetration = 0;

  // Volt Origin: +20% Attack Speed at Tier 1+
  if (cfg.origin === 'volt' && modifiers.voltTier >= 1) {
    attackSpeed *= 1.2;
  }

  // Marksman Class
  if (cfg.heroClass === 'marksman') {
    if (modifiers.marksmanTier >= 1) {
      range *= 1.15;
      critChance = 0.2;
    }
    if (modifiers.marksmanTier >= 2) {
      critMultiplier = 2.0;
      armorPenetration = 0.3;
    }
  }

  // Mage Class
  if (cfg.heroClass === 'mage') {
    if (modifiers.mageTier === 1) {
      damage *= 1.2;
    } else if (modifiers.mageTier >= 2) {
      damage *= 1.35;
      if (splashRadius > 0) splashRadius *= 1.25;
    }
  }

  // Artillery Class
  if (cfg.heroClass === 'artillery') {
    if (modifiers.artilleryTier >= 1) {
      damage *= 1.15;
    }
    if (modifiers.artilleryTier >= 2 && splashRadius > 0) {
      splashRadius *= 1.3;
    }
  }

  // Special Terrain Boost Slot (Maps 8, 9, 10)
  if (slotBoost && hero.location === 'board') {
    if (slotBoost.type === 'attackSpeed') {
      attackSpeed *= 1 + slotBoost.value;
    } else if (slotBoost.type === 'range') {
      range *= 1 + slotBoost.value;
    } else if (slotBoost.type === 'damage') {
      damage *= 1 + slotBoost.value;
    }
  }

  return {
    damage: Math.round(damage),
    attackSpeed: Number(attackSpeed.toFixed(2)),
    range: Math.round(range),
    splashRadius: Math.round(splashRadius),
    critChance,
    critMultiplier,
    armorPenetration,
  };
}
