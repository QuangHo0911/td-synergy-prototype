import type { GameState } from '../core/GameState';
import type { GameSnapshot, HeroShape } from '../core/types';
import { ENEMIES } from '../data/enemies.data';
import { HERO_MAP } from '../data/heroes.data';
import { TRAIT_MAP } from '../data/traits.data';
import { calculateSellValue } from '../systems/EconomySystem';
import { computeEffectiveHeroStats } from '../systems/SynergySystem';

const SHAPE_SYMBOL: Record<HeroShape, string> = {
  triangle: '▲',
  circle: '●',
  square: '■',
  hexagon: '⬡',
};

export class HudController {
  private readonly state: GameState;
  private latestSnapshot!: GameSnapshot;

  // Cached DOM references
  private elWave = document.getElementById('stat-wave')!;
  private elPhase = document.getElementById('stat-phase')!;
  private elHp = document.getElementById('stat-hp')!;
  private elGold = document.getElementById('stat-gold')!;
  private elBoard = document.getElementById('stat-board')!;
  private elWavePreview = document.getElementById('next-wave-preview')!;
  private elSynergyList = document.getElementById('synergy-list')!;
  private elInspector = document.getElementById('inspector-content')!;
  private elBenchSlots = document.getElementById('bench-slots')!;
  private elBenchHint = document.getElementById('bench-hint')!;
  private elShopCards = document.getElementById('shop-cards')!;
  private elShopOdds = document.getElementById('shop-odds')!;
  private elToastContainer = document.getElementById('toast-container')!;
  private elOverlay = document.getElementById('game-overlay')!;
  private elOverlayTitle = document.getElementById('overlay-title')!;
  private elOverlaySubtitle = document.getElementById('overlay-subtitle')!;

  private btnStartWave = document.getElementById('btn-start-wave') as HTMLButtonElement;
  private btnSpeed = document.getElementById('btn-speed') as HTMLButtonElement;
  private btnRestart = document.getElementById('btn-restart') as HTMLButtonElement;
  private btnOverlayRestart = document.getElementById('btn-overlay-restart') as HTMLButtonElement;
  private btnRoll = document.getElementById('btn-roll') as HTMLButtonElement;
  private btnLock = document.getElementById('btn-lock') as HTMLButtonElement;

  constructor(state: GameState) {
    this.state = state;
    this.bindEvents();

    this.state.events.on('state:changed', (snap) => {
      this.latestSnapshot = snap;
      this.render(snap);
    });

    this.state.events.on('toast', ({ message, tone }) => {
      this.showToast(message, tone ?? 'info');
    });

    // Initial render
    this.latestSnapshot = this.state.getSnapshot();
    this.render(this.latestSnapshot);
  }

  private bindEvents(): void {
    this.btnStartWave.addEventListener('click', () => this.state.startWave());
    this.btnSpeed.addEventListener('click', () => this.state.toggleSpeed());
    this.btnRestart.addEventListener('click', () => this.state.reset());
    this.btnOverlayRestart.addEventListener('click', () => this.state.reset());
    this.btnRoll.addEventListener('click', () => this.state.rollShop());
    this.btnLock.addEventListener('click', () => this.state.toggleLockShop());

    window.addEventListener('keydown', (ev) => {
      if (ev.key === 'd' || ev.key === 'D') {
        this.state.rollShop();
      } else if (ev.key === 'f' || ev.key === 'F') {
        this.state.toggleLockShop();
      } else if (ev.key === 'Escape') {
        this.state.clearSelection();
      } else if (ev.code === 'Space' && this.latestSnapshot?.phase === 'PREP') {
        ev.preventDefault();
        this.state.startWave();
      }
    });
  }

  private render(snap: GameSnapshot): void {
    this.renderTopBar(snap);
    this.renderSynergies(snap);
    this.renderInspector(snap);
    this.renderBench(snap);
    this.renderShop(snap);
    this.renderOverlay(snap);
  }

  private renderTopBar(snap: GameSnapshot): void {
    const placedCount = snap.board.filter((h) => h !== null).length;
    this.elWave.textContent = `Wave ${snap.wave} / ${snap.maxWaves}`;
    this.elPhase.textContent = snap.phase === 'PREP' ? 'PREP PHASE' : snap.phase;
    this.elPhase.className = `stat-pill ${snap.phase === 'PREP' ? 'phase-prep' : 'phase-combat'}`;

    this.elHp.textContent = `❤ ${snap.baseHp} / ${snap.maxBaseHp}`;
    this.elGold.innerHTML = `🪙 ${snap.gold}g <span class="interest-hint">(+${snap.nextInterest}g lãi)</span>`;
    this.elBoard.textContent = `⚔ ${placedCount} / ${snap.board.length} Hero`;

    this.btnSpeed.textContent = `${snap.speedMultiplier}x`;
    this.btnStartWave.disabled = snap.phase !== 'PREP';
    this.btnStartWave.textContent = snap.phase === 'PREP' ? `▶ Start Wave ${snap.wave}` : 'Đang chiến đấu...';

    // Next wave preview
    const waveCfg = this.state.map.waves[snap.wave - 1];
    if (waveCfg) {
      const counts = new Map<string, number>();
      for (const g of waveCfg.groups) {
        counts.set(g.enemyId, (counts.get(g.enemyId) ?? 0) + g.count);
      }
      const parts = Array.from(counts.entries()).map(([id, cnt]) => {
        const enemy = ENEMIES[id as keyof typeof ENEMIES];
        return `${cnt}× ${enemy.name}`;
      });
      this.elWavePreview.innerHTML = `<span class="preview-label">Wave ${snap.wave}:</span> ${parts.join(' • ')}`;
    }
  }

  private renderSynergies(snap: GameSnapshot): void {
    this.elSynergyList.innerHTML = '';
    for (const item of snap.activeTraits) {
      const cfg = TRAIT_MAP[item.traitId];
      const div = document.createElement('div');
      div.className = `synergy-item ${item.activeTier > 0 ? `tier-${item.activeTier}` : 'inactive'}`;

      const thresholdsText = cfg.thresholds
        .map((t, idx) => {
          const reached = item.activeTier >= idx + 1;
          return `<span class="${reached ? 'thresh-on' : 'thresh-off'}">${t.count}</span>`;
        })
        .join(' / ');

      const activeDesc =
        item.activeTier > 0
          ? cfg.thresholds[item.activeTier - 1].summary
          : cfg.thresholds[0].summary;

      div.innerHTML = `
        <div class="synergy-head">
          <span class="synergy-name" style="color: ${item.activeTier > 0 ? cfg.color : '#cbd5e1'}">
            ${cfg.name}
          </span>
          <span class="synergy-count">${item.count} <small>(${thresholdsText})</small></span>
        </div>
        <div class="synergy-desc">${activeDesc}</div>
      `;
      this.elSynergyList.appendChild(div);
    }
  }

  private renderInspector(snap: GameSnapshot): void {
    if (!snap.selected) {
      this.elInspector.className = 'inspector-empty';
      this.elInspector.innerHTML = `
        <p>1. Mua Hero ở <b>Shop</b> bên dưới (phím tắt <code>D</code> để Roll).</p>
        <p>2. Click Hero ở <b>Bench</b>, rồi click vào <b>ô tròn xanh trên bản đồ</b> để đặt.</p>
        <p>3. Gom <b>3 bản sao</b> giống nhau sẽ tự gộp lên <b>2★ / 3★</b>.</p>
        <p>4. Hero đã đặt sẽ <b>khóa vị trí</b>. Bấm <code>Space</code> để bắt đầu Wave.</p>
      `;
      return;
    }

    const hero = this.state.findHeroByUid(snap.selected.uid);
    if (!hero) return;

    const cfg = HERO_MAP[hero.heroId];
    const originTrait = TRAIT_MAP[cfg.origin];
    const classTrait = TRAIT_MAP[cfg.heroClass];
    const stats = computeEffectiveHeroStats(hero, snap.synergyModifiers);
    const sellValue = calculateSellValue(hero);

    this.elInspector.className = 'inspector-card';
    this.elInspector.innerHTML = `
      <div class="insp-header">
        <span class="insp-icon" style="color: ${cfg.cssColor}">${SHAPE_SYMBOL[cfg.shape]}</span>
        <div>
          <div class="insp-name">${cfg.name} <span class="stars">${'★'.repeat(hero.star)}</span></div>
          <div class="insp-badges">
            <span class="tag" style="border-color: ${originTrait.color}; color: ${originTrait.color}">${originTrait.shortTag}</span>
            <span class="tag" style="border-color: ${classTrait.color}; color: ${classTrait.color}">${classTrait.shortTag}</span>
            <span class="tag tag-loc">${hero.location === 'board' ? `Ô ${hero.slotIndex + 1} (Khóa)` : 'Hàng chờ'}</span>
          </div>
        </div>
      </div>
      <p class="insp-role">${cfg.roleSummary}</p>
      <div class="insp-stats">
        <div><span>Sát thương:</span> <b>${stats.damage}</b> (${cfg.damageType === 'magic' ? 'Phép' : 'Vật lý'})</div>
        <div><span>Tốc đánh:</span> <b>${stats.attackSpeed}/s</b></div>
        <div><span>Tầm đánh:</span> <b>${stats.range}px</b></div>
        ${stats.splashRadius > 0 ? `<div><span>Nổ lan (AoE):</span> <b>${stats.splashRadius}px</b></div>` : ''}
        ${stats.critChance > 0 ? `<div><span>Chí mạng:</span> <b>${Math.round(stats.critChance * 100)}% (×${stats.critMultiplier})</b></div>` : ''}
      </div>
      <div class="insp-actions">
        ${hero.location === 'bench' ? `<div class="place-prompt">👉 Click vào 1 ô tròn xanh trên bản đồ để đặt!</div>` : ''}
        <button id="btn-sell-selected" class="btn btn-danger">
          💰 Bán Hero (+${sellValue}g — ${hero.location === 'bench' ? '100%' : '70%'})
        </button>
      </div>
    `;

    document.getElementById('btn-sell-selected')?.addEventListener('click', () => {
      this.state.sellHero(hero.uid);
    });
  }

  private renderBench(snap: GameSnapshot): void {
    this.elBenchSlots.innerHTML = '';
    const hasSelectedBench = snap.selected?.kind === 'bench';
    this.elBenchHint.textContent = hasSelectedBench
      ? 'Đang chọn Hero → Click ô xanh trên bản đồ!'
      : 'Click chọn để đặt • Chuột phải để bán nhanh (100%)';

    snap.bench.forEach((hero, idx) => {
      const slot = document.createElement('div');
      const isSelected = hero && snap.selected?.uid === hero.uid;
      slot.className = `bench-slot ${hero ? 'filled' : 'empty'} ${isSelected ? 'selected' : ''}`;

      if (!hero) {
        slot.innerHTML = `<span class="slot-num">${idx + 1}</span>`;
      } else {
        const cfg = HERO_MAP[hero.heroId];
        slot.style.borderColor = isSelected ? '#fde047' : cfg.cssColor;
        slot.innerHTML = `
          <div class="bench-stars">${'★'.repeat(hero.star)}</div>
          <div class="bench-shape" style="color: ${cfg.cssColor}">${SHAPE_SYMBOL[cfg.shape]}</div>
          <div class="bench-name">${cfg.name}</div>
        `;
        slot.addEventListener('click', () => this.state.selectHero(hero.uid));
        slot.addEventListener('contextmenu', (ev) => {
          ev.preventDefault();
          this.state.sellHero(hero.uid);
        });
      }

      this.elBenchSlots.appendChild(slot);
    });
  }

  private renderShop(snap: GameSnapshot): void {
    this.btnRoll.disabled = snap.gold < 2 || snap.phase === 'VICTORY' || snap.phase === 'DEFEAT';
    this.btnLock.textContent = snap.shopLocked ? '🔒 Đã khóa' : '🔓 Khóa';
    this.btnLock.className = `btn ${snap.shopLocked ? 'btn-warn' : 'btn-secondary'}`;

    this.elShopOdds.textContent = `1g: ${snap.shopOdds[1]}% | 2g: ${snap.shopOdds[2]}% | 3g: ${snap.shopOdds[3]}%`;

    this.elShopCards.innerHTML = '';
    snap.shop.forEach((offer) => {
      const card = document.createElement('button');
      card.type = 'button';

      if (!offer.heroId) {
        card.className = 'shop-card sold';
        card.disabled = true;
        card.innerHTML = `<span class="sold-text">ĐÃ MUA</span>`;
      } else {
        const cfg = HERO_MAP[offer.heroId];
        const originTrait = TRAIT_MAP[cfg.origin];
        const classTrait = TRAIT_MAP[cfg.heroClass];
        const triggersMerge = this.state.canBuyTriggerMerge(cfg.id);
        const canAfford = snap.gold >= cfg.cost;

        card.className = `shop-card cost-${cfg.cost} ${triggersMerge ? 'merge-hint' : ''} ${!canAfford ? 'unaffordable' : ''}`;
        card.style.borderTopColor = cfg.cssColor;
        card.innerHTML = `
          ${triggersMerge ? '<span class="merge-badge">★ GỘP SAO!</span>' : ''}
          <div class="card-top">
            <span class="card-shape" style="color: ${cfg.cssColor}">${SHAPE_SYMBOL[cfg.shape]}</span>
            <span class="card-name">${cfg.name}</span>
            <span class="card-cost">🪙 ${cfg.cost}g</span>
          </div>
          <div class="card-traits">
            <span style="color: ${originTrait.color}">${originTrait.shortTag}</span> •
            <span style="color: ${classTrait.color}">${classTrait.shortTag}</span>
          </div>
          <div class="card-mini-stat">DMG ${cfg.damage} • AS ${cfg.attackSpeed} • RNG ${cfg.range}</div>
        `;
        card.addEventListener('click', () => this.state.buyFromShop(offer.index));
      }

      this.elShopCards.appendChild(card);
    });
  }

  private renderOverlay(snap: GameSnapshot): void {
    if (snap.phase === 'VICTORY') {
      this.elOverlay.classList.remove('hidden');
      this.elOverlayTitle.textContent = '🏆 CHIẾN THẮNG!';
      this.elOverlaySubtitle.textContent = `Bạn đã thủ thành công toàn bộ ${snap.maxWaves} Wave với ${snap.baseHp}/${snap.maxBaseHp} HP nhà chính!`;
    } else if (snap.phase === 'DEFEAT') {
      this.elOverlay.classList.remove('hidden');
      this.elOverlayTitle.textContent = '💀 THẤT BẠI';
      this.elOverlaySubtitle.textContent = `Nhà chính thất thủ tại Wave ${snap.wave}/${snap.maxWaves}. Thử phối hợp lại Tộc/Hệ khác nhé!`;
    } else {
      this.elOverlay.classList.add('hidden');
    }
  }

  private showToast(message: string, tone: 'info' | 'success' | 'warn' | 'error'): void {
    const toast = document.createElement('div');
    toast.className = `toast toast-${tone}`;
    toast.textContent = message;
    this.elToastContainer.appendChild(toast);

    window.setTimeout(() => {
      toast.classList.add('fade-out');
      window.setTimeout(() => toast.remove(), 300);
    }, 2300);
  }
}
