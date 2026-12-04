import type { GameState } from '../src/core/GameState';
import type { ClassId, HeroInstance, MapConfig, OriginId } from '../src/core/types';
import { ECONOMY_CONFIG } from '../src/data/economy.data';
import { HERO_MAP } from '../src/data/heroes.data';
import { MAP_1 } from '../src/data/maps/map1.data';
import { MAP_2, MAP_3, MAP_5, MAP_9, MAP_10 } from '../src/data/maps/maps.data';
import { type PrepPolicy, runSingleGameSimulation } from '../src/sim/CombatSimulator';

function pickBestSlot(state: GameState, hero: HeroInstance, smart: boolean): number {
  const snap = state.getSnapshot();
  const cfg = HERO_MAP[hero.heroId];
  const empty = snap.board.map((h, i) => (h === null ? i : -1)).filter((i) => i !== -1);
  if (empty.length === 0) return -1;
  if (!smart) return empty[0];

  const map = state.map;
  let best = empty[0];
  let bestScore = -Infinity;
  for (const idx of empty) {
    const slot = map.buildSlots[idx];
    let coverage = 0;
    for (const path of map.paths) {
      for (let i = 0; i < path.length - 1; i += 1) {
        for (let t = 0; t <= 4; t += 1) {
          const px = path[i].x + ((path[i + 1].x - path[i].x) * t) / 4;
          const py = path[i].y + ((path[i + 1].y - path[i].y) * t) / 4;
          if (Math.hypot(slot.x - px, slot.y - py) <= cfg.range) coverage += 1;
        }
      }
    }
    let score = coverage * 10;
    if (slot.boost) {
      score += cfg.cost >= 2 || hero.star >= 2 ? 45 : empty.length > 1 ? -25 : 0;
      if (slot.boost.type === 'attackSpeed' && (cfg.origin === 'volt' || cfg.heroClass === 'marksman')) score += 20;
      if (slot.boost.type === 'range' && (cfg.heroClass === 'marksman' || cfg.heroClass === 'mage')) score += 20;
      if (slot.boost.type === 'damage' && (cfg.cost === 3 || cfg.heroClass === 'artillery')) score += 20;
    }
    if (cfg.heroClass === 'warden') score += coverage * 8;
    if (score > bestScore) {
      bestScore = score;
      best = idx;
    }
  }
  return best;
}

function placeAll(state: GameState, smart: boolean, allowDup: boolean): void {
  let guard = 0;
  while (guard++ < 12) {
    const snap = state.getSnapshot();
    if (!snap.board.some((h) => h === null)) break;
    const onBoard = new Set(snap.board.filter(Boolean).map((h) => h!.heroId));
    const cands = snap.bench
      .filter((h): h is HeroInstance => h !== null)
      .sort((a, b) => {
        const ad = onBoard.has(a.heroId) ? 1 : 0;
        const bd = onBoard.has(b.heroId) ? 1 : 0;
        if (ad !== bd) return ad - bd;
        if (b.star !== a.star) return b.star - a.star;
        return HERO_MAP[b.heroId].cost - HERO_MAP[a.heroId].cost;
      });
    const pick = allowDup ? cands[0] : cands.find((h) => !onBoard.has(h.heroId));
    if (!pick) break;
    const slotIdx = pickBestSlot(state, pick, smart);
    if (slotIdx === -1) break;
    state.selectHero(pick.uid);
    if (!state.placeSelectedHeroOnSlot(slotIdx)) break;
  }
}

const policyRandom: PrepPolicy = (state) => {
  for (const o of state.getSnapshot().shop) {
    if (o.heroId && state.getSnapshot().gold >= HERO_MAP[o.heroId].cost) state.buyFromShop(o.index);
  }
  placeAll(state, false, true);
  return 0;
};

function makeMonoOrigin(origin: OriginId): PrepPolicy {
  return (state) => {
    let rolls = 0;
    const buy = () => {
      const offers = state
        .getSnapshot()
        .shop.filter((o) => o.heroId && HERO_MAP[o.heroId].origin === origin)
        .sort((a, b) => (state.canBuyTriggerMerge(b.heroId!) ? 1 : 0) - (state.canBuyTriggerMerge(a.heroId!) ? 1 : 0));
      for (const o of offers) {
        if (state.getSnapshot().gold >= HERO_MAP[o.heroId!].cost) state.buyFromShop(o.index);
      }
      placeAll(state, false, state.getSnapshot().wave >= 3);
    };
    buy();
    while (rolls < 10 && state.getSnapshot().gold >= 4) {
      if (!state.rollShop()) break;
      rolls += 1;
      buy();
    }
    if (state.getSnapshot().board.every((h) => h === null)) {
      for (const o of state.getSnapshot().shop) {
        if (o.heroId && state.getSnapshot().gold >= HERO_MAP[o.heroId].cost) {
          state.buyFromShop(o.index);
          placeAll(state, false, true);
          break;
        }
      }
    }
    return rolls;
  };
}

function makeMonoClass(heroClass: ClassId): PrepPolicy {
  return (state) => {
    let rolls = 0;
    const buy = () => {
      const offers = state
        .getSnapshot()
        .shop.filter((o) => o.heroId && HERO_MAP[o.heroId].heroClass === heroClass)
        .sort((a, b) => (state.canBuyTriggerMerge(b.heroId!) ? 1 : 0) - (state.canBuyTriggerMerge(a.heroId!) ? 1 : 0));
      for (const o of offers) {
        if (state.getSnapshot().gold >= HERO_MAP[o.heroId!].cost) state.buyFromShop(o.index);
      }
      placeAll(state, false, state.getSnapshot().wave >= 3);
    };
    buy();
    while (rolls < 10 && state.getSnapshot().gold >= 4) {
      if (!state.rollShop()) break;
      rolls += 1;
      buy();
    }
    if (state.getSnapshot().board.every((h) => h === null)) {
      for (const o of state.getSnapshot().shop) {
        if (o.heroId && state.getSnapshot().gold >= HERO_MAP[o.heroId].cost) {
          state.buyFromShop(o.index);
          placeAll(state, false, true);
          break;
        }
      }
    }
    return rolls;
  };
}

const policyTactical: PrepPolicy = (state) => {
  let rolls = 0;
  const s0 = state.getSnapshot();
  const wave = s0.wave;
  const resistOrigin = state.map.elementalResistance?.origin;
  const hasBoss = state.map.waves[wave - 1]?.groups.some((g) => g.enemyId === 'boss') ?? false;
  const desperate = s0.baseHp <= 12 || wave >= s0.maxWaves - 1 || hasBoss;
  const floor = wave === 1 ? 0 : desperate ? 0 : wave <= 4 ? 10 : 20;

  const scoreOffer = (heroId: string): number => {
    const snap = state.getSnapshot();
    const cfg = HERO_MAP[heroId];
    let score = cfg.cost * 7;
    if (state.canBuyTriggerMerge(heroId)) score += 68;
    const copies =
      snap.board.filter((h) => h?.heroId === heroId).length +
      snap.bench.filter((h) => h?.heroId === heroId).length;
    if (copies === 1) score += 22;
    if (copies >= 2) score += 36;

    // Respect Biome Elemental Resistance! Avoid building main carry of resisted origin
    if (resistOrigin && cfg.origin === resistOrigin) {
      // Still allow Frost utility slightly for slow, otherwise heavily penalize resisted origin
      score -= cfg.origin === 'frost' ? 18 : 34;
    } else if (resistOrigin) {
      score += 14;
    }

    const onBoard = new Set(snap.board.filter(Boolean).map((h) => h!.heroId));
    if (!onBoard.has(heroId)) {
      const oc = snap.activeTraits.find((t) => t.traitId === cfg.origin)?.count ?? 0;
      const cc = snap.activeTraits.find((t) => t.traitId === cfg.heroClass)?.count ?? 0;
      if (oc === 1 || oc === 3) score += 26;
      if (cc === 1 || cc === 2) score += 24;
    }
    if (cfg.cost === 3) score += 16;
    if (heroId === 'pyra' || heroId === 'freya' || heroId === 'tesla') score += 12;
    return score;
  };

  const evalShop = (gFloor: number) => {
    let cur = state.getSnapshot();
    if (cur.bench.filter(Boolean).length >= 5) {
      const boardIds = new Set(cur.board.filter(Boolean).map((h) => h!.heroId));
      const worst = cur.bench
        .filter((h): h is HeroInstance => h !== null && h.star === 1 && !boardIds.has(h.heroId))
        .sort((a, b) => HERO_MAP[a.heroId].cost - HERO_MAP[b.heroId].cost)[0];
      if (worst) state.sellHero(worst.uid);
    }
    cur = state.getSnapshot();
    const ranked = cur.shop
      .filter((o) => o.heroId !== null)
      .map((o) => ({ offer: o, score: scoreOffer(o.heroId!) }))
      .sort((a, b) => b.score - a.score);
    for (const item of ranked) {
      const cfg = HERO_MAP[item.offer.heroId!];
      const latest = state.getSnapshot();
      const placed = latest.board.filter(Boolean).length;
      const mustBuy = placed < Math.min(latest.board.length, wave + 1) || state.canBuyTriggerMerge(cfg.id);
      if (item.score < 20 && !mustBuy) continue;
      if (latest.gold >= cfg.cost && (mustBuy || latest.gold - cfg.cost >= gFloor)) {
        state.buyFromShop(item.offer.index);
      }
    }
    placeAll(state, true, false);
  };

  evalShop(floor);
  const maxRolls = desperate ? 10 : 4;
  while (rolls < maxRolls) {
    const latest = state.getSnapshot();
    if (latest.gold < 2 || (!desperate && latest.gold - 2 < floor)) break;
    if (!state.rollShop()) break;
    rolls += 1;
    evalShop(floor);
  }
  return rolls;
};

const STRATEGIES: { id: string; label: string; policy: PrepPolicy }[] = [
  { id: 'random', label: 'Random (Bừa)', policy: policyRandom },
  { id: 'mono_pyro', label: 'Mono-Pyro (Hỏa 4)', policy: makeMonoOrigin('pyro') },
  { id: 'mono_frost', label: 'Mono-Frost (Băng 4)', policy: makeMonoOrigin('frost') },
  { id: 'mono_volt', label: 'Mono-Volt (Lôi 4)', policy: makeMonoOrigin('volt') },
  { id: 'mono_mage', label: 'Mono-Mage (Pháp Sư)', policy: makeMonoClass('mage') },
  { id: 'mono_marks', label: 'Mono-Marksman', policy: makeMonoClass('marksman') },
  { id: 'tactical', label: 'Tactical (Chơi chuẩn)', policy: policyTactical },
];

const ALL_BENCH_MAPS: MapConfig[] = [MAP_1, MAP_2, MAP_3, MAP_5, MAP_9, MAP_10];
const filterNums = process.env.MAPS ? process.env.MAPS.split(',').map(Number) : null;
const MAPS: MapConfig[] = filterNums
  ? ALL_BENCH_MAPS.filter((m) => filterNums.includes(m.mapNumber))
  : ALL_BENCH_MAPS;
const RUNS = 35;

function setScaling(dmg2: number, dmg3: number, as2: number, as3: number): void {
  ECONOMY_CONFIG.starDamageMultiplier[2] = dmg2;
  ECONOMY_CONFIG.starDamageMultiplier[3] = dmg3;
  ECONOMY_CONFIG.starAttackSpeedMultiplier[2] = as2;
  ECONOMY_CONFIG.starAttackSpeedMultiplier[3] = as3;
}

function runVariant(label: string, dmg2: number, dmg3: number, as2: number, as3: number) {
  setScaling(dmg2, dmg3, as2, as3);
  const out: Record<string, Record<string, { win: number; close: number; hpWin: number; stars3: number }>> = {};
  for (const map of MAPS) {
    out[map.id] = {};
    for (const s of STRATEGIES) {
      let wins = 0;
      let close = 0;
      let hpSum = 0;
      let s3 = 0;
      for (let i = 0; i < RUNS; i += 1) {
        const res = runSingleGameSimulation(map, s.policy, 20000 + i * 6553);
        if (res.won) {
          wins += 1;
          hpSum += res.baseHp;
          if (res.baseHp < 18) close += 1;
          if (res.stars === 3) s3 += 1;
        }
      }
      out[map.id][s.id] = {
        win: Number(((wins / RUNS) * 100).toFixed(1)),
        close: Number(((close / RUNS) * 100).toFixed(1)),
        hpWin: wins > 0 ? Number((hpSum / wins).toFixed(1)) : 0,
        stars3: Number(((s3 / RUNS) * 100).toFixed(1)),
      };
    }
  }
  console.log(`\n*** ${label} ***`);
  return out;
}

const resA = runVariant('VARIANT A: Giữ 3★ CŨ (2★: 1.80×/1.12× | 3★: 3.20×/1.25× = 4.0× DPS)', 1.8, 3.2, 1.12, 1.25);
const resB = runVariant('VARIANT B: Hạ 3★ MỚI (2★: 1.65×/1.10× | 3★: 2.50×/1.18× = 2.95× DPS)', 1.65, 2.5, 1.1, 1.18);

// Restore locked defaults (2★: 1.65x/1.10x | 3★: 2.50x/1.18x = 2.95x DPS)
setScaling(1.65, 2.5, 1.1, 1.18);

console.log('\n================ SO SÁNH A/B TRỰC TIẾP (Win% | Close-Call% | HP khi thắng) ================');
for (const map of MAPS) {
  const resistTag = map.elementalResistance ? map.elementalResistance.label : 'Không kháng';
  console.log(`\n>>> MAP ${map.mapNumber}: ${map.name} (${map.waves.length}W | ${resistTag})`);
  console.log('Strategy'.padEnd(24) + 'Variant A (3★=4.0×)'.padEnd(28) + 'Variant B (3★=2.95×)'.padEnd(28) + 'Delta Win%');
  console.log('-'.repeat(92));
  for (const s of STRATEGIES) {
    const a = resA[map.id][s.id];
    const b = resB[map.id][s.id];
    const delta = (b.win - a.win).toFixed(1);
    const aTxt = `${a.win}% (Close ${a.close}%, HP ${a.hpWin})`;
    const bTxt = `${b.win}% (Close ${b.close}%, HP ${b.hpWin})`;
    console.log(
      s.label.padEnd(24) + aTxt.padEnd(28) + bTxt.padEnd(28) + `${Number(delta) >= 0 ? '+' : ''}${delta}%`,
    );
  }
}
