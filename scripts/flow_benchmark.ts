import type { GameState } from '../src/core/GameState';
import type { ClassId, HeroInstance, MapConfig, OriginId } from '../src/core/types';
import { HERO_MAP } from '../src/data/heroes.data';
import { MAP_1 } from '../src/data/maps/map1.data';
import { MAP_5, MAP_9, MAP_10 } from '../src/data/maps/maps.data';
import {
  type PrepPolicy,
  type SimulationResult,
  runSingleGameSimulation,
} from '../src/sim/CombatSimulator';

// === Helper: Place a bench hero onto the best available slot ===
function pickBestSlot(
  state: GameState,
  hero: HeroInstance,
  preferBoostAndCentral: boolean,
): number {
  const snap = state.getSnapshot();
  const cfg = HERO_MAP[hero.heroId];
  const emptySlots = snap.board
    .map((h, idx) => (h === null ? idx : -1))
    .filter((idx) => idx !== -1);
  if (emptySlots.length === 0) return -1;

  if (!preferBoostAndCentral) {
    return emptySlots[0];
  }

  // Score slots by proximity to path segments + special boost synergy
  const map = state.map;
  let bestSlot = emptySlots[0];
  let bestScore = -Infinity;

  for (const idx of emptySlots) {
    const slot = map.buildSlots[idx];
    let score = 0;

    // Count how many path waypoints/midpoints fall within hero range
    let coverage = 0;
    for (const path of map.paths) {
      for (let i = 0; i < path.length - 1; i += 1) {
        const ax = path[i].x;
        const ay = path[i].y;
        const bx = path[i + 1].x;
        const by = path[i + 1].y;
        for (let t = 0; t <= 4; t += 1) {
          const px = ax + ((bx - ax) * t) / 4;
          const py = ay + ((by - ay) * t) / 4;
          if (Math.hypot(slot.x - px, slot.y - py) <= cfg.range) {
            coverage += 1;
          }
        }
      }
    }
    score += coverage * 10;

    // Boost slot matching
    if (slot.boost) {
      if (cfg.cost >= 2 || hero.star >= 2) {
        score += 45;
      } else {
        // Reserve boost slot slightly if we still have non-boost slots and this is a 1g unit
        score -= emptySlots.length > 1 ? 25 : 0;
      }
      if (slot.boost.type === 'attackSpeed' && (cfg.origin === 'volt' || cfg.heroClass === 'marksman')) {
        score += 20;
      }
      if (slot.boost.type === 'range' && (cfg.heroClass === 'marksman' || cfg.heroClass === 'mage')) {
        score += 20;
      }
      if (slot.boost.type === 'damage' && (cfg.cost === 3 || cfg.heroClass === 'artillery')) {
        score += 20;
      }
    }

    // Wardens strongly prefer closest slot to road
    if (cfg.heroClass === 'warden') {
      score += coverage * 8;
    }

    if (score > bestScore) {
      bestScore = score;
      bestSlot = idx;
    }
  }
  return bestSlot;
}

function placeAllBenchHeroes(
  state: GameState,
  preferSmartSlot: boolean,
  allowDuplicatesOnBoard: boolean,
): void {
  let guard = 0;
  while (guard++ < 12) {
    const snap = state.getSnapshot();
    const hasEmptyBoard = snap.board.some((h) => h === null);
    if (!hasEmptyBoard) break;

    const boardHeroIds = new Set(snap.board.filter(Boolean).map((h) => h!.heroId));
    // Prefer higher star, higher cost, and unique hero first
    const benchCandidates = snap.bench
      .filter((h): h is HeroInstance => h !== null)
      .sort((a, b) => {
        const aDup = boardHeroIds.has(a.heroId) ? 1 : 0;
        const bDup = boardHeroIds.has(b.heroId) ? 1 : 0;
        if (aDup !== bDup) return aDup - bDup;
        if (b.star !== a.star) return b.star - a.star;
        return HERO_MAP[b.heroId].cost - HERO_MAP[a.heroId].cost;
      });

    const candidate = allowDuplicatesOnBoard
      ? benchCandidates[0]
      : benchCandidates.find((h) => !boardHeroIds.has(h.heroId));

    if (!candidate) break;
    const slotIdx = pickBestSlot(state, candidate, preferSmartSlot);
    if (slotIdx === -1) break;
    state.selectHero(candidate.uid);
    if (!state.placeSelectedHeroOnSlot(slotIdx)) break;
  }
}

// === 9 Playstyle Policies ===

/** 1. Mindless Random (Skill ~1.0): buys whatever is affordable, places blindly, never rolls strategically */
const policyMindlessRandom: PrepPolicy = (state) => {
  const snap = state.getSnapshot();
  for (const offer of snap.shop) {
    if (!offer.heroId) continue;
    if (state.getSnapshot().gold >= HERO_MAP[offer.heroId].cost) {
      state.buyFromShop(offer.index);
    }
  }
  placeAllBenchHeroes(state, false, true);
  return 0;
};

/** 2. Brainless Spam 1g Carry (e.g. Ignis/Spark 3★ hyper-roll, ignores traits) */
function makePolicyHyperRollSingle(targetHeroIds: string[]): PrepPolicy {
  const targetSet = new Set(targetHeroIds);
  return (state) => {
    let rolls = 0;
    const maxRollsPerWave = 8;

    const buyMatching = () => {
      const snap = state.getSnapshot();
      for (const offer of snap.shop) {
        if (!offer.heroId) continue;
        const cfg = HERO_MAP[offer.heroId];
        const curGold = state.getSnapshot().gold;
        if (curGold < cfg.cost) continue;
        // Always buy target hero; or if board is empty on wave 1, buy any 1g
        if (targetSet.has(offer.heroId)) {
          state.buyFromShop(offer.index);
        }
      }
      placeAllBenchHeroes(state, false, true);
    };

    buyMatching();
    while (rolls < maxRollsPerWave && state.getSnapshot().gold >= 3) {
      if (!state.rollShop()) break;
      rolls += 1;
      buyMatching();
    }

    // Fallback on Wave 1 so bot places at least 1 hero
    if (state.getSnapshot().board.every((h) => h === null)) {
      for (const offer of state.getSnapshot().shop) {
        if (offer.heroId && state.getSnapshot().gold >= HERO_MAP[offer.heroId].cost) {
          state.buyFromShop(offer.index);
          placeAllBenchHeroes(state, false, true);
          break;
        }
      }
    }
    return rolls;
  };
}

/** 3-5. Spam Mono-Origin (Pyro / Frost / Volt) chasing 4/4 + 3★ */
function makePolicyMonoOrigin(origin: OriginId): PrepPolicy {
  return (state) => {
    let rolls = 0;
    const maxRolls = 10;

    const buyAndPlace = () => {
      const snap = state.getSnapshot();
      // Sort offers: prioritize merges, then matching origin
      const offers = snap.shop
        .filter((o) => o.heroId && HERO_MAP[o.heroId].origin === origin)
        .sort((a, b) => {
          const am = state.canBuyTriggerMerge(a.heroId!) ? 1 : 0;
          const bm = state.canBuyTriggerMerge(b.heroId!) ? 1 : 0;
          if (bm !== am) return bm - am;
          return HERO_MAP[b.heroId!].cost - HERO_MAP[a.heroId!].cost;
        });

      for (const offer of offers) {
        if (state.getSnapshot().gold >= HERO_MAP[offer.heroId!].cost) {
          state.buyFromShop(offer.index);
        }
      }

      // First place unique heroes of that origin; after wave 3 allow duplicates to fill remaining slots
      placeAllBenchHeroes(state, false, state.getSnapshot().wave >= 3);
    };

    buyAndPlace();

    // Spam roll aggressively without saving interest (typical "no-thinking spam")
    while (rolls < maxRolls && state.getSnapshot().gold >= 4) {
      if (!state.rollShop()) break;
      rolls += 1;
      buyAndPlace();
    }

    // If still empty board on wave 1, buy anything affordable to survive
    if (state.getSnapshot().board.every((h) => h === null)) {
      for (const offer of state.getSnapshot().shop) {
        if (offer.heroId && state.getSnapshot().gold >= HERO_MAP[offer.heroId].cost) {
          state.buyFromShop(offer.index);
          placeAllBenchHeroes(state, false, true);
          break;
        }
      }
    }
    return rolls;
  };
}

/** 6-8. Spam Mono-Class (Marksman / Mage / Artillery) chasing 3/3 + 3★ */
function makePolicyMonoClass(heroClass: ClassId): PrepPolicy {
  return (state) => {
    let rolls = 0;
    const maxRolls = 10;

    const buyAndPlace = () => {
      const snap = state.getSnapshot();
      const offers = snap.shop
        .filter((o) => o.heroId && HERO_MAP[o.heroId].heroClass === heroClass)
        .sort((a, b) => {
          const am = state.canBuyTriggerMerge(a.heroId!) ? 1 : 0;
          const bm = state.canBuyTriggerMerge(b.heroId!) ? 1 : 0;
          if (bm !== am) return bm - am;
          return HERO_MAP[b.heroId!].cost - HERO_MAP[a.heroId!].cost;
        });

      for (const offer of offers) {
        if (state.getSnapshot().gold >= HERO_MAP[offer.heroId!].cost) {
          state.buyFromShop(offer.index);
        }
      }
      placeAllBenchHeroes(state, false, state.getSnapshot().wave >= 3);
    };

    buyAndPlace();
    while (rolls < maxRolls && state.getSnapshot().gold >= 4) {
      if (!state.rollShop()) break;
      rolls += 1;
      buyAndPlace();
    }

    if (state.getSnapshot().board.every((h) => h === null)) {
      for (const offer of state.getSnapshot().shop) {
        if (offer.heroId && state.getSnapshot().gold >= HERO_MAP[offer.heroId].cost) {
          state.buyFromShop(offer.index);
          placeAllBenchHeroes(state, false, true);
          break;
        }
      }
    }
    return rolls;
  };
}

/** 9. Greedy Econ + High-Cost Goodstuff (saves 30g, buys highest cost, ignores synergies) */
const policyGreedyEconNoSynergy: PrepPolicy = (state) => {
  let rolls = 0;
  const buyBestCost = (goldFloor: number) => {
    const snap = state.getSnapshot();
    const offers = snap.shop
      .filter((o) => o.heroId !== null)
      .sort((a, b) => HERO_MAP[b.heroId!].cost - HERO_MAP[a.heroId!].cost);
    for (const offer of offers) {
      const cost = HERO_MAP[offer.heroId!].cost;
      if (state.getSnapshot().gold - cost >= goldFloor || state.getSnapshot().board.filter(Boolean).length < 2) {
        state.buyFromShop(offer.index);
      }
    }
    placeAllBenchHeroes(state, false, true);
  };

  const snap0 = state.getSnapshot();
  const floor = snap0.wave <= 2 ? 0 : snap0.wave <= 6 ? 20 : 10;
  buyBestCost(floor);
  while (rolls < 6 && state.getSnapshot().gold - 2 >= floor && snap0.wave >= 5) {
    if (!state.rollShop()) break;
    rolls += 1;
    buyBestCost(floor);
  }
  return rolls;
};

/** 10. Tactical Counterplay + Economy + Boost-Slot Optimization (High Skill) */
const policyTacticalCounterplay: PrepPolicy = (state) => {
  let rolls = 0;
  const snap0 = state.getSnapshot();
  const wave = snap0.wave;
  const hp = snap0.baseHp;
  const maxWaves = snap0.maxWaves;

  // Dynamic economy floor: preserve interest 10g/20g in mid-game, spend down on Boss/Final waves or low HP
  const upcomingWave = state.map.waves[wave - 1];
  const hasBoss = upcomingWave?.groups.some((g) => g.enemyId === 'boss') ?? false;
  const isDesperate = hp <= 12 || wave >= maxWaves - 1 || hasBoss;
  const goldFloor = wave === 1 ? 0 : isDesperate ? 0 : wave <= 4 ? 10 : 20;

  // Core balanced dream roster: Frost + Volt + Mage + Marksman + Artillery + Warden counterplay
  // Covers Swarm (Frost slow + Tesla/Kael/Glacia AoE + Volt chain), Armored (Spark/Pyra/Glacia magic + Boreal/Aegis shred), Boss (Raiden/Freya crit)
  const scoreOffer = (heroId: string): number => {
    const snap = state.getSnapshot();
    const cfg = HERO_MAP[heroId];
    let score = cfg.cost * 6;

    // Huge bonus for completing a 2★ or 3★ merge!
    if (state.canBuyTriggerMerge(heroId)) {
      score += 65;
    }

    // Count existing copies on board/bench for pair building
    const copies =
      snap.board.filter((h) => h?.heroId === heroId).length +
      snap.bench.filter((h) => h?.heroId === heroId).length;
    if (copies === 1) score += 22;
    if (copies >= 2) score += 35;

    // Synergy completion value
    const onBoardIds = new Set(snap.board.filter(Boolean).map((h) => h!.heroId));
    if (!onBoardIds.has(heroId)) {
      const originCount = snap.activeTraits.find((t) => t.traitId === cfg.origin)?.count ?? 0;
      const classCount = snap.activeTraits.find((t) => t.traitId === cfg.heroClass)?.count ?? 0;
      if (originCount === 1 || originCount === 3) score += 26; // completes 2 or 4 origin!
      if (classCount === 1 || classCount === 2) score += 24; // completes 2 or 3 class!
    }

    // Balanced counterplay roles: prioritize Frost/Volt + AoE + Magic + Boss Killer
    if (heroId === 'glacia' || heroId === 'raiden' || heroId === 'tesla' || heroId === 'aegis') {
      score += 18;
    }
    if (heroId === 'freya' || heroId === 'pyra' || heroId === 'boreal') {
      score += 14;
    }
    if (heroId === 'spark' || heroId === 'kael') {
      score += 12;
    }

    return score;
  };

  const evaluateShopAndPlace = (floor: number) => {
    // Sell low-value 1★ bench bloat if bench is nearly full and we need gold/space
    let cur = state.getSnapshot();
    const benchFilled = cur.bench.filter(Boolean).length;
    if (benchFilled >= 5) {
      const boardIds = new Set(cur.board.filter(Boolean).map((h) => h!.heroId));
      const worstBench = cur.bench
        .filter((h): h is HeroInstance => h !== null && h.star === 1 && !boardIds.has(h.heroId))
        .sort((a, b) => HERO_MAP[a.heroId].cost - HERO_MAP[b.heroId].cost)[0];
      if (worstBench) state.sellHero(worstBench.uid);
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
      if (item.score < 22 && !mustBuy) continue;
      if (latest.gold >= cfg.cost && (mustBuy || latest.gold - cfg.cost >= floor)) {
        state.buyFromShop(item.offer.index);
      }
    }

    // Smart placement onto boost slots & high-coverage spots (never waste slot on duplicate when unique available)
    placeAllBenchHeroes(state, true, false);
  };

  evaluateShopAndPlace(goldFloor);

  // Roll smartly when above economy floor (or desperately on boss/late waves)
  const maxRolls = isDesperate ? 10 : 4;
  while (rolls < maxRolls) {
    const latest = state.getSnapshot();
    const canRoll = latest.gold >= 2 && (isDesperate || latest.gold - 2 >= goldFloor);
    if (!canRoll) break;
    if (!state.rollShop()) break;
    rolls += 1;
    evaluateShopAndPlace(goldFloor);
  }

  // Replace weak 1★ 1g hero on board with strong 2★/3g hero waiting on bench if board is full and late game
  const endCheck = state.getSnapshot();
  if (wave >= 6 && endCheck.board.every((h) => h !== null)) {
    const strongBench = endCheck.bench
      .filter((h): h is HeroInstance => h !== null && (h.star >= 2 || HERO_MAP[h.heroId].cost === 3))
      .sort((a, b) => b.star * 10 + HERO_MAP[b.heroId].cost - (a.star * 10 + HERO_MAP[a.heroId].cost))[0];
    const weakBoard = endCheck.board
      .filter((h): h is HeroInstance => h !== null && h.star === 1 && HERO_MAP[h.heroId].cost === 1)
      .sort((a, b) => a.slotIndex - b.slotIndex)[0];
    if (strongBench && weakBoard) {
      const freedSlot = weakBoard.slotIndex;
      state.sellHero(weakBoard.uid);
      state.selectHero(strongBench.uid);
      state.placeSelectedHeroOnSlot(freedSlot);
    }
  }

  return rolls;
};

// === Build a 10-Wave Standard Single-Lane Benchmark Map (Map 1 extended to 10 waves) ===
const STANDARD_10W_MAP: MapConfig = {
  ...MAP_1,
  id: 'bench_10w_single',
  name: 'Chuẩn 10 Wave (1 Đường Chữ S)',
  startingGold: 10,
  waves: [
    ...MAP_1.waves,
    {
      waveNumber: 8,
      title: 'Tổng công kích Giáp & Bầy đàn',
      hpScale: 2.6,
      groups: [
        { enemyId: 'armored', count: 8, intervalMs: 1100 },
        { enemyId: 'swarm', count: 18, intervalMs: 360, delayMs: 800 },
      ],
    },
    {
      waveNumber: 9,
      title: 'Song Trùm tiền tuyến',
      hpScale: 3.0,
      groups: [
        { enemyId: 'boss', count: 2, intervalMs: 3600 },
        { enemyId: 'grunt', count: 12, intervalMs: 750, delayMs: 900 },
      ],
    },
    {
      waveNumber: 10,
      title: 'Đại Trùm Wave 10',
      hpScale: 3.5,
      groups: [
        { enemyId: 'boss', count: 2, intervalMs: 3200 },
        { enemyId: 'armored', count: 8, intervalMs: 1050, delayMs: 900 },
        { enemyId: 'swarm', count: 20, intervalMs: 320, delayMs: 900 },
      ],
    },
  ],
};

interface StrategyDef {
  id: string;
  label: string;
  skillTier: number; // 1..10 cognitive/decision complexity for Csikszentmihalyi X-axis
  policy: PrepPolicy;
}

const STRATEGIES: StrategyDef[] = [
  { id: 'random', label: '1. Chơi bừa (Random)', skillTier: 1.5, policy: policyMindlessRandom },
  {
    id: 'spam_1g',
    label: '2. Spam 1 tướng 1g (Ignis 3★)',
    skillTier: 2.5,
    policy: makePolicyHyperRollSingle(['ignis', 'spark']),
  },
  { id: 'mono_pyro', label: '3. Spam 1 Tộc: Hỏa (Pyro 4)', skillTier: 4.0, policy: makePolicyMonoOrigin('pyro') },
  { id: 'mono_frost', label: '4. Spam 1 Tộc: Băng (Frost 4)', skillTier: 4.0, policy: makePolicyMonoOrigin('frost') },
  { id: 'mono_volt', label: '5. Spam 1 Tộc: Lôi (Volt 4)', skillTier: 4.0, policy: makePolicyMonoOrigin('volt') },
  {
    id: 'mono_marksman',
    label: '6. Spam 1 Hệ: Xạ Thủ (Marksman)',
    skillTier: 4.5,
    policy: makePolicyMonoClass('marksman'),
  },
  { id: 'mono_mage', label: '7. Spam 1 Hệ: Pháp Sư (Mage)', skillTier: 4.5, policy: makePolicyMonoClass('mage') },
  {
    id: 'mono_artillery',
    label: '8. Spam 1 Hệ: Pháo Thủ (Artillery)',
    skillTier: 4.5,
    policy: makePolicyMonoClass('artillery'),
  },
  {
    id: 'greedy_econ',
    label: '9. Chỉ tích lãi + mua tướng đắt',
    skillTier: 6.0,
    policy: policyGreedyEconNoSynergy,
  },
  {
    id: 'tactical',
    label: '10. Chiến thuật chuẩn (Econ+Counter)',
    skillTier: 8.5,
    policy: policyTacticalCounterplay,
  },
];

interface StrategySummary {
  id: string;
  label: string;
  skillTier: number;
  runs: number;
  winRate: number;
  perfect3StarRate: number;
  closeCallWinRate: number; // won with 1..17 HP (tension!)
  avgWave: number;
  avgHpAll: number;
  avgHpOnWin: number;
  reach3StarRate: number; // % runs that actually forged at least one 3★ hero
  avg2StarEnd: number;
  avg3StarEnd: number;
  waveAvgLoss: number[];
}

function runSuite(map: MapConfig, runsPerStrategy: number): StrategySummary[] {
  const summaries: StrategySummary[] = [];

  for (const strat of STRATEGIES) {
    const results: SimulationResult[] = [];
    for (let i = 0; i < runsPerStrategy; i += 1) {
      results.push(runSingleGameSimulation(map, strat.policy, 10000 + i * 7919));
    }

    const wins = results.filter((r) => r.won);
    const perfectWins = wins.filter((r) => r.stars === 3);
    const closeCallWins = wins.filter((r) => r.baseHp < 18 && r.baseHp > 0);
    const reached3 = results.filter((r) => r.maxStarAchieved === 3);

    const waveAvgLoss: number[] = [];
    for (let w = 0; w < map.waves.length; w += 1) {
      const wEntries = results
        .map((r) => r.waveResults[w])
        .filter((wr): wr is NonNullable<typeof wr> => Boolean(wr));
      const avgLoss =
        wEntries.length > 0
          ? wEntries.reduce((s, e) => s + e.hpLost, 0) / wEntries.length
          : 0;
      waveAvgLoss.push(Number(avgLoss.toFixed(2)));
    }

    summaries.push({
      id: strat.id,
      label: strat.label,
      skillTier: strat.skillTier,
      runs: runsPerStrategy,
      winRate: Number(((wins.length / runsPerStrategy) * 100).toFixed(1)),
      perfect3StarRate: Number(((perfectWins.length / runsPerStrategy) * 100).toFixed(1)),
      closeCallWinRate: Number(((closeCallWins.length / runsPerStrategy) * 100).toFixed(1)),
      avgWave: Number(
        (results.reduce((s, r) => s + r.finalWave, 0) / runsPerStrategy).toFixed(2),
      ),
      avgHpAll: Number(
        (results.reduce((s, r) => s + r.baseHp, 0) / runsPerStrategy).toFixed(1),
      ),
      avgHpOnWin:
        wins.length > 0
          ? Number((wins.reduce((s, r) => s + r.baseHp, 0) / wins.length).toFixed(1))
          : 0,
      reach3StarRate: Number(((reached3.length / runsPerStrategy) * 100).toFixed(1)),
      avg2StarEnd: Number(
        (results.reduce((s, r) => s + r.twoStarCountAtEnd, 0) / runsPerStrategy).toFixed(2),
      ),
      avg3StarEnd: Number(
        (results.reduce((s, r) => s + r.threeStarCountAtEnd, 0) / runsPerStrategy).toFixed(2),
      ),
      waveAvgLoss,
    });
  }

  return summaries;
}

function printSuite(title: string, map: MapConfig, summaries: StrategySummary[]): void {
  console.log(`\n====================================================================`);
  console.log(`${title} (${map.waves.length} waves | ${map.buildSlots.length} slots | ${map.paths.length} lane(s) | ${map.startingGold}g start)`);
  console.log(`====================================================================`);
  console.log(
    'Strategy'.padEnd(37) +
      'Win%'.padStart(7) +
      '3★Map%'.padStart(8) +
      'Close%'.padStart(8) +
      'AvgW'.padStart(7) +
      'HP(Win)'.padStart(9) +
      'Got3★%'.padStart(8) +
      '2★/3★'.padStart(9),
  );
  console.log('-'.repeat(93));
  for (const s of summaries) {
    console.log(
      s.label.padEnd(37) +
        `${s.winRate}%`.padStart(7) +
        `${s.perfect3StarRate}%`.padStart(8) +
        `${s.closeCallWinRate}%`.padStart(8) +
        `${s.avgWave}`.padStart(7) +
        `${s.avgHpOnWin}`.padStart(9) +
        `${s.reach3StarRate}%`.padStart(8) +
        `${s.avg2StarEnd}/${s.avg3StarEnd}`.padStart(9),
    );
  }

  console.log('\nAvg HP lost per wave (Sawtooth Tension Profile):');
  for (const s of summaries) {
    const waveStr = s.waveAvgLoss.map((v, idx) => `W${idx + 1}:${v.toFixed(1)}`).join(' ');
    console.log(`  ${s.id.padEnd(15)} -> ${waveStr}`);
  }
}

const RUNS = 40;
const s10Single = runSuite(STANDARD_10W_MAP, RUNS);
printSuite('BENCHMARK A — 10-WAVE STANDARD 1-LANE (Map 1 địa hình chữ S mở rộng 10W)', STANDARD_10W_MAP, s10Single);

const sMap9 = runSuite(MAP_9, RUNS);
printSuite('BENCHMARK B — MAP 9 NGUYÊN BẢN (10 Wave thực tế, 2 cổng, 6 ô + 2 Boost)', MAP_9, sMap9);

const sMap1 = runSuite(MAP_1, RUNS);
printSuite('BENCHMARK C — MAP 1 NGUYÊN BẢN (Early Game — 7 Wave)', MAP_1, sMap1);

const sMap5 = runSuite(MAP_5, RUNS);
printSuite('BENCHMARK D — MAP 5 NGUYÊN BẢN (Mid Game — 8 Wave, 2 cổng)', MAP_5, sMap5);

const sMap10 = runSuite(MAP_10, RUNS);
printSuite('BENCHMARK E — MAP 10 NGUYÊN BẢN (Grand Finale — 12 Wave, 8 ô + Boost)', MAP_10, sMap10);
