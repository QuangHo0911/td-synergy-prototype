import { EventBus } from './EventBus';
import type {
  GamePhase,
  GameSnapshot,
  HeroInstance,
  MapConfig,
  SelectedEntity,
  ShopOffer,
} from './types';
import { ECONOMY_CONFIG, getShopOddsForWave } from '../data/economy.data';
import { HERO_MAP } from '../data/heroes.data';
import {
  calculateInterest,
  calculateSellValue,
  calculateWaveReward,
} from '../systems/EconomySystem';
import { resolveAutoMerges, wouldBuyTriggerMerge } from '../systems/MergeSystem';
import { generateShopOffers } from '../systems/ShopSystem';
import { computeSynergies } from '../systems/SynergySystem';

export class GameState {
  public readonly map: MapConfig;
  public readonly events: EventBus;

  private phase: GamePhase = 'PREP';
  private wave = 1;
  private baseHp: number;
  private gold: number = ECONOMY_CONFIG.startingGold;
  private shopLocked = false;
  private shop: ShopOffer[] = [];
  private bench: (HeroInstance | null)[] = [];
  private board: (HeroInstance | null)[] = [];
  private selected: SelectedEntity | null = null;
  private speedMultiplier: 1 | 2 = 1;
  private uidCounter = 1;
  private rng: () => number;

  constructor(map: MapConfig, events: EventBus, rng: () => number = Math.random) {
    this.map = map;
    this.events = events;
    this.rng = rng;
    this.baseHp = map.baseHp;
    this.initState();
  }

  private initState(): void {
    this.phase = 'PREP';
    this.wave = 1;
    this.baseHp = this.map.baseHp;
    this.gold = ECONOMY_CONFIG.startingGold;
    this.shopLocked = false;
    this.bench = Array.from({ length: ECONOMY_CONFIG.benchSlots }, () => null);
    this.board = Array.from({ length: this.map.buildSlots.length }, () => null);
    this.selected = null;
    this.speedMultiplier = 1;
    this.shop = generateShopOffers(this.wave, this.rng);
  }

  public reset(): void {
    this.initState();
    this.events.emit('game:reset', undefined);
    this.emitState();
  }

  public getSnapshot(): GameSnapshot {
    const { activeTraits, modifiers } = computeSynergies(this.board);
    return {
      phase: this.phase,
      wave: this.wave,
      maxWaves: this.map.waves.length,
      baseHp: this.baseHp,
      maxBaseHp: this.map.baseHp,
      gold: this.gold,
      nextInterest: calculateInterest(this.gold),
      shopLocked: this.shopLocked,
      shop: this.shop.map((o) => ({ ...o })),
      bench: this.bench.map((h) => (h ? { ...h } : null)),
      board: this.board.map((h) => (h ? { ...h } : null)),
      activeTraits,
      synergyModifiers: modifiers,
      selected: this.selected ? { ...this.selected } : null,
      speedMultiplier: this.speedMultiplier,
      shopOdds: getShopOddsForWave(this.wave),
    };
  }

  public emitState(): void {
    this.events.emit('state:changed', this.getSnapshot());
  }

  public canBuyTriggerMerge(heroId: string): boolean {
    return wouldBuyTriggerMerge(heroId, this.board, this.bench);
  }

  public buyFromShop(offerIndex: number): boolean {
    if (this.phase === 'VICTORY' || this.phase === 'DEFEAT') return false;
    const offer = this.shop[offerIndex];
    if (!offer || !offer.heroId) return false;

    const cfg = HERO_MAP[offer.heroId];
    if (!cfg) return false;

    if (this.gold < cfg.cost) {
      this.events.emit('toast', { message: `Không đủ vàng (cần ${cfg.cost}g)!`, tone: 'warn' });
      return false;
    }

    const emptyBenchIdx = this.bench.findIndex((s) => s === null);
    const triggersMerge = wouldBuyTriggerMerge(cfg.id, this.board, this.bench);

    if (emptyBenchIdx === -1 && !triggersMerge) {
      this.events.emit('toast', {
        message: 'Hàng chờ (Bench) đã đầy! Hãy đặt lên map hoặc bán bớt.',
        tone: 'warn',
      });
      return false;
    }

    this.gold -= cfg.cost;
    offer.heroId = null;

    const newHero: HeroInstance = {
      uid: `hero_${this.uidCounter++}`,
      heroId: cfg.id,
      star: 1,
      location: 'bench',
      slotIndex: emptyBenchIdx !== -1 ? emptyBenchIdx : this.bench.length, // temp slot if triggering merge on full bench
    };

    if (emptyBenchIdx !== -1) {
      this.bench[emptyBenchIdx] = newHero;
    } else {
      // Temporarily append for immediate merge resolution
      this.bench.push(newHero);
    }

    const mergeResult = resolveAutoMerges(this.board, this.bench);
    // Clean up temporary bench slot if it was appended
    if (this.bench.length > ECONOMY_CONFIG.benchSlots) {
      this.bench.length = ECONOMY_CONFIG.benchSlots;
    }

    if (mergeResult.merged) {
      for (const ev of mergeResult.events) {
        const heroName = HERO_MAP[ev.hero.heroId]?.name ?? ev.hero.heroId;
        this.events.emit('hero:merged', ev);
        this.events.emit('toast', {
          message: `✨ ${heroName} đã gộp lên ${ev.newStar}★!`,
          tone: 'success',
        });
      }
      // If selected hero was consumed by merge, clear selection
      if (this.selected && !this.findHeroByUid(this.selected.uid)) {
        this.selected = null;
      }
    } else {
      // Auto-select newly purchased hero in Prep Phase so player can click map slot right away
      this.selected = { kind: 'bench', uid: newHero.uid };
    }

    this.emitState();
    return true;
  }

  public rollShop(): boolean {
    if (this.phase === 'VICTORY' || this.phase === 'DEFEAT') return false;
    if (this.gold < ECONOMY_CONFIG.rollCost) {
      this.events.emit('toast', {
        message: `Cần ${ECONOMY_CONFIG.rollCost}g để Roll shop!`,
        tone: 'warn',
      });
      return false;
    }

    this.gold -= ECONOMY_CONFIG.rollCost;
    this.shopLocked = false;
    this.shop = generateShopOffers(this.wave, this.rng);
    this.emitState();
    return true;
  }

  public toggleLockShop(): void {
    if (this.phase === 'VICTORY' || this.phase === 'DEFEAT') return;
    this.shopLocked = !this.shopLocked;
    this.emitState();
  }

  public selectHero(uid: string): void {
    const hero = this.findHeroByUid(uid);
    if (!hero) {
      this.selected = null;
    } else if (this.selected?.uid === uid) {
      this.selected = null;
    } else {
      this.selected = { kind: hero.location, uid: hero.uid };
    }
    this.emitState();
  }

  public clearSelection(): void {
    if (this.selected !== null) {
      this.selected = null;
      this.emitState();
    }
  }

  /**
   * Places the currently selected Bench hero onto an empty board slot.
   * Per locked design rules: once placed on the board, a hero CANNOT be moved.
   */
  public placeSelectedHeroOnSlot(slotIndex: number): boolean {
    if (this.phase === 'VICTORY' || this.phase === 'DEFEAT') return false;
    if (!this.selected || this.selected.kind !== 'bench') return false;
    if (slotIndex < 0 || slotIndex >= this.board.length) return false;

    if (this.board[slotIndex] !== null) {
      this.events.emit('toast', {
        message: 'Ô này đã có Hero! (Hero đã đặt không thể đổi chỗ, chỉ có thể bán)',
        tone: 'warn',
      });
      return false;
    }

    const hero = this.findHeroByUid(this.selected.uid);
    if (!hero || hero.location !== 'bench') return false;

    // Move from bench to board (permanently locked at slotIndex)
    this.bench[hero.slotIndex] = null;
    hero.location = 'board';
    hero.slotIndex = slotIndex;
    this.board[slotIndex] = hero;

    // Select placed hero so player can inspect its range & synergies
    this.selected = { kind: 'board', uid: hero.uid };
    this.emitState();
    return true;
  }

  public sellHero(uid: string): boolean {
    if (this.phase === 'VICTORY' || this.phase === 'DEFEAT') return false;
    const hero = this.findHeroByUid(uid);
    if (!hero) return false;

    const refund = calculateSellValue(hero);
    const heroName = HERO_MAP[hero.heroId]?.name ?? hero.heroId;

    if (hero.location === 'board') {
      this.board[hero.slotIndex] = null;
    } else {
      this.bench[hero.slotIndex] = null;
    }

    this.gold += refund;
    if (this.selected?.uid === uid) {
      this.selected = null;
    }

    this.events.emit('toast', {
      message: `Đã bán ${heroName} (${hero.star}★) nhận +${refund}g`,
      tone: 'info',
    });
    this.emitState();
    return true;
  }

  public startWave(): boolean {
    if (this.phase !== 'PREP') return false;

    const placedCount = this.board.filter((h) => h !== null).length;
    if (placedCount === 0) {
      this.events.emit('toast', {
        message: 'Hãy đặt ít nhất 1 Hero lên bản đồ trước khi bắt đầu Wave!',
        tone: 'warn',
      });
      return false;
    }

    this.phase = 'COMBAT';
    this.events.emit('wave:start', { waveNumber: this.wave });
    this.emitState();
    return true;
  }

  public addBountyGold(amount: number): void {
    if (amount <= 0) return;
    this.gold += amount;
    this.emitState();
  }

  public damageBase(amount: number): void {
    if (this.phase !== 'COMBAT') return;
    this.baseHp = Math.max(0, this.baseHp - amount);
    if (this.baseHp <= 0) {
      this.phase = 'DEFEAT';
      this.events.emit('toast', { message: 'Nhà chính đã thất thủ!', tone: 'error' });
    }
    this.emitState();
  }

  public completeWave(): void {
    if (this.phase !== 'COMBAT') return;

    if (this.wave >= this.map.waves.length) {
      this.phase = 'VICTORY';
      this.events.emit('toast', { message: '🎉 Chiến thắng toàn bộ 7 Wave!', tone: 'success' });
      this.emitState();
      return;
    }

    const interest = calculateInterest(this.gold);
    const waveReward = calculateWaveReward(this.wave);
    this.gold += waveReward + interest;

    const finishedWave = this.wave;
    this.wave += 1;
    this.phase = 'PREP';

    if (!this.shopLocked) {
      this.shop = generateShopOffers(this.wave, this.rng);
    } else {
      this.shopLocked = false; // unlock after preserving across 1 wave
    }

    this.events.emit('wave:ended', {
      waveNumber: finishedWave,
      waveReward,
      interest,
    });
    this.events.emit('toast', {
      message: `Qua Wave ${finishedWave}! +${waveReward}g thưởng${interest > 0 ? ` (+${interest}g lãi)` : ''}`,
      tone: 'success',
    });
    this.emitState();
  }

  public toggleSpeed(): void {
    this.speedMultiplier = this.speedMultiplier === 1 ? 2 : 1;
    this.emitState();
  }

  public findHeroByUid(uid: string): HeroInstance | null {
    for (const h of this.board) {
      if (h && h.uid === uid) return h;
    }
    for (const h of this.bench) {
      if (h && h.uid === uid) return h;
    }
    return null;
  }
}
