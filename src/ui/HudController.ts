import type { GameState } from '../core/GameState';
import type { GameSnapshot, HeroShape } from '../core/types';
import { ENEMIES } from '../data/enemies.data';
import { HERO_MAP } from '../data/heroes.data';
import { ALL_MAPS, getMapByNumber } from '../data/maps/maps.data';
import { TRAIT_MAP } from '../data/traits.data';
import { calculateSellValue } from '../systems/EconomySystem';
import { TOTAL_MAPS } from '../systems/SaveSystem';
import { computeEffectiveHeroStats } from '../systems/SynergySystem';

const SHAPE_SYMBOL: Record<HeroShape, string> = {
  triangle: '▲',
  circle: '●',
  square: '■',
  hexagon: '⬡',
};

const DRAG_THRESHOLD_PX = 8;
const TOUCH_GHOST_OFFSET_Y = 56;
const MOUSE_GHOST_OFFSET_Y = 24;
const MOBILE_BREAKPOINT_PX = 1024;

type MobileSheetMode = 'none' | 'synergy' | 'inspector';

interface ActiveBenchDrag {
  pointerId: number;
  pointerType: string;
  heroUid: string;
  startX: number;
  startY: number;
  isDragging: boolean;
}

export class HudController {
  private readonly state: GameState;
  private latestSnapshot!: GameSnapshot;
  private mapSelectOpen = false;
  private activeMobileSheet: MobileSheetMode = 'none';
  private activeBenchDrag: ActiveBenchDrag | null = null;
  private lastSelectedBoardUid: string | null = null;

  // Cached DOM references
  private btnMapSelect = document.getElementById('btn-map-select') as HTMLButtonElement;
  private btnMobileSynergy = document.getElementById('btn-mobile-synergy') as HTMLButtonElement;
  private btnMobileInspector = document.getElementById('btn-mobile-inspector') as HTMLButtonElement;
  private btnCloseSynergySheet = document.getElementById('btn-close-synergy-sheet') as HTMLButtonElement;
  private btnCloseInspectorSheet = document.getElementById('btn-close-inspector-sheet') as HTMLButtonElement;
  private elMobileSheetBackdrop = document.getElementById('mobile-sheet-backdrop')!;
  private elSynergyPanel = document.getElementById('synergy-panel')!;
  private elInspectorPanel = document.getElementById('inspector-panel')!;
  private elDragGhostPill = document.getElementById('drag-ghost-pill')!;

  private elWave = document.getElementById('stat-wave')!;
  private elPhase = document.getElementById('stat-phase')!;
  private elHp = document.getElementById('stat-hp')!;
  private elGold = document.getElementById('stat-gold')!;
  private elBoard = document.getElementById('stat-board')!;
  private elWavePreview = document.getElementById('next-wave-preview')!;
  private elSynergyList = document.getElementById('synergy-list')!;
  private elMapHint = document.getElementById('map-hint-banner')!;
  private elInspector = document.getElementById('inspector-content')!;
  private elBenchSlots = document.getElementById('bench-slots')!;
  private elBenchHint = document.getElementById('bench-hint')!;
  private elShopCards = document.getElementById('shop-cards')!;
  private elShopOdds = document.getElementById('shop-odds')!;
  private elToastContainer = document.getElementById('toast-container')!;

  private elOverlay = document.getElementById('game-overlay')!;
  private elOverlayStars = document.getElementById('overlay-stars')!;
  private elOverlayTitle = document.getElementById('overlay-title')!;
  private elOverlaySubtitle = document.getElementById('overlay-subtitle')!;
  private btnOverlayNext = document.getElementById('btn-overlay-next') as HTMLButtonElement;
  private btnOverlayRestart = document.getElementById('btn-overlay-restart') as HTMLButtonElement;
  private btnOverlayMaps = document.getElementById('btn-overlay-maps') as HTMLButtonElement;

  private elMapSelectOverlay = document.getElementById('map-select-overlay')!;
  private elMapSelectSummary = document.getElementById('map-select-summary')!;
  private elMapSelectGrid = document.getElementById('map-select-grid')!;
  private btnCloseMapSelect = document.getElementById('btn-close-map-select') as HTMLButtonElement;
  private btnResetSave = document.getElementById('btn-reset-save') as HTMLButtonElement;

  private btnStartWave = document.getElementById('btn-start-wave') as HTMLButtonElement;
  private btnSpeed = document.getElementById('btn-speed') as HTMLButtonElement;
  private btnRestart = document.getElementById('btn-restart') as HTMLButtonElement;
  private btnRoll = document.getElementById('btn-roll') as HTMLButtonElement;
  private btnLock = document.getElementById('btn-lock') as HTMLButtonElement;

  constructor(state: GameState) {
    this.state = state;
    this.bindEvents();

    this.state.events.on('state:changed', (snap) => {
      this.latestSnapshot = snap;
      this.syncMobileInspectorAutoOpen(snap);
      this.render(snap);
    });

    this.state.events.on('toast', ({ message, tone }) => {
      this.showToast(message, tone ?? 'info');
    });

    this.latestSnapshot = this.state.getSnapshot();
    this.render(this.latestSnapshot);
  }

  private isMobileViewport(): boolean {
    return window.innerWidth < MOBILE_BREAKPOINT_PX;
  }

  private setMobileSheet(mode: MobileSheetMode): void {
    this.activeMobileSheet = mode;
    const isSynergyOpen = mode === 'synergy';
    const isInspectorOpen = mode === 'inspector';
    const anyOpen = isSynergyOpen || isInspectorOpen;

    this.elSynergyPanel.classList.toggle('sheet-open', isSynergyOpen);
    this.elInspectorPanel.classList.toggle('sheet-open', isInspectorOpen);
    this.elMobileSheetBackdrop.classList.toggle('hidden', !anyOpen);

    this.btnMobileSynergy.classList.toggle('is-active', isSynergyOpen);
    this.btnMobileSynergy.setAttribute('aria-expanded', String(isSynergyOpen));
    this.btnMobileInspector.classList.toggle('is-active', isInspectorOpen);
    this.btnMobileInspector.setAttribute('aria-expanded', String(isInspectorOpen));
  }

  private toggleMobileSheet(target: 'synergy' | 'inspector'): void {
    this.setMobileSheet(this.activeMobileSheet === target ? 'none' : target);
  }

  private syncMobileInspectorAutoOpen(snap: GameSnapshot): void {
    const selectedBoardUid = snap.selected?.kind === 'board' ? snap.selected.uid : null;
    if (this.isMobileViewport()) {
      if (selectedBoardUid && selectedBoardUid !== this.lastSelectedBoardUid) {
        this.setMobileSheet('inspector');
      } else if (!snap.selected && this.activeMobileSheet === 'inspector') {
        this.setMobileSheet('none');
      }
    }
    this.lastSelectedBoardUid = selectedBoardUid;
  }

  private bindEvents(): void {
    this.btnMapSelect.addEventListener('click', () => {
      this.setMobileSheet('none');
      this.openMapSelect();
    });
    this.btnCloseMapSelect.addEventListener('click', () => this.closeMapSelect());
    this.btnResetSave.addEventListener('click', () => {
      if (window.confirm('Đặt lại toàn bộ tiến trình mở khóa map & sao đã lưu?')) {
        this.state.resetSaveProgress();
        this.state.loadMap(ALL_MAPS[0]);
      }
    });

    // ADR-UI-02: Single-level mobile bottom sheets with explicit Close (X) & backdrop dismissal
    this.btnMobileSynergy.addEventListener('click', () => this.toggleMobileSheet('synergy'));
    this.btnMobileInspector.addEventListener('click', () => this.toggleMobileSheet('inspector'));
    this.btnCloseSynergySheet.addEventListener('click', () => this.setMobileSheet('none'));
    this.btnCloseInspectorSheet.addEventListener('click', () => this.setMobileSheet('none'));
    this.elMobileSheetBackdrop.addEventListener('click', () => this.setMobileSheet('none'));

    this.btnStartWave.addEventListener('click', () => {
      this.setMobileSheet('none');
      this.state.startWave();
    });
    this.btnSpeed.addEventListener('click', () => this.state.toggleSpeed());
    this.btnRestart.addEventListener('click', () => {
      this.setMobileSheet('none');
      this.state.reset();
    });
    this.btnOverlayRestart.addEventListener('click', () => this.state.reset());
    this.btnOverlayMaps.addEventListener('click', () => this.openMapSelect());
    this.btnOverlayNext.addEventListener('click', () => {
      const next = getMapByNumber(this.latestSnapshot.mapNumber + 1);
      if (next) this.state.loadMap(next);
    });

    this.btnRoll.addEventListener('click', () => this.state.rollShop());
    this.btnLock.addEventListener('click', () => this.state.toggleLockShop());

    // ADR-UI-04: Unified W3C Pointer Events on persistent bench container (supports both Tap-to-Place & Drag-and-Drop)
    this.elBenchSlots.addEventListener('pointerdown', this.onBenchPointerDown);
    this.elBenchSlots.addEventListener('pointermove', this.onBenchPointerMove);
    this.elBenchSlots.addEventListener('pointerup', this.onBenchPointerUp);
    this.elBenchSlots.addEventListener('pointercancel', this.onBenchPointerCancel);
    this.elBenchSlots.addEventListener('contextmenu', (ev) => {
      const slotEl = (ev.target as HTMLElement | null)?.closest<HTMLElement>('.bench-slot.filled');
      const heroUid = slotEl?.dataset.heroUid;
      if (!heroUid) return;
      ev.preventDefault();
      this.state.sellHero(heroUid);
    });

    window.addEventListener('resize', () => {
      if (!this.isMobileViewport() && this.activeMobileSheet !== 'none') {
        this.setMobileSheet('none');
      }
    });

    window.addEventListener('keydown', (ev) => {
      if (ev.key === 'Escape') {
        if (this.mapSelectOpen) {
          this.closeMapSelect();
        } else if (this.activeMobileSheet !== 'none') {
          this.setMobileSheet('none');
        } else {
          this.state.clearSelection();
        }
        return;
      }
      if (this.mapSelectOpen) return;

      if (ev.key === 'd' || ev.key === 'D') {
        this.state.rollShop();
      } else if (ev.key === 'f' || ev.key === 'F') {
        this.state.toggleLockShop();
      } else if (ev.code === 'Space' && this.latestSnapshot?.phase === 'PREP') {
        ev.preventDefault();
        this.setMobileSheet('none');
        this.state.startWave();
      }
    });
  }

  private readonly onBenchPointerDown = (ev: PointerEvent): void => {
    if (ev.pointerType === 'mouse' && ev.button !== 0) return;
    if (this.latestSnapshot.phase === 'VICTORY' || this.latestSnapshot.phase === 'DEFEAT') return;

    const slotEl = (ev.target as HTMLElement | null)?.closest<HTMLElement>('.bench-slot.filled');
    const heroUid = slotEl?.dataset.heroUid;
    if (!heroUid) return;

    this.activeBenchDrag = {
      pointerId: ev.pointerId,
      pointerType: ev.pointerType,
      heroUid,
      startX: ev.clientX,
      startY: ev.clientY,
      isDragging: false,
    };

    try {
      this.elBenchSlots.setPointerCapture(ev.pointerId);
    } catch {
      // Ignore synthetic events without active pointer id
    }
  };

  private readonly onBenchPointerMove = (ev: PointerEvent): void => {
    const drag = this.activeBenchDrag;
    if (!drag || drag.pointerId !== ev.pointerId) return;

    const dx = ev.clientX - drag.startX;
    const dy = ev.clientY - drag.startY;
    if (!drag.isDragging && Math.hypot(dx, dy) >= DRAG_THRESHOLD_PX) {
      drag.isDragging = true;
      this.setMobileSheet('none');

      if (this.latestSnapshot.selected?.uid !== drag.heroUid) {
        this.state.selectHero(drag.heroUid);
      }

      this.updateDragGhostPill(drag.heroUid, ev.clientX, ev.clientY, drag.pointerType, true);
      this.state.events.emit('hero:drag-start', {
        heroUid: drag.heroUid,
        clientX: ev.clientX,
        clientY: ev.clientY,
        pointerType: drag.pointerType,
      });
    }

    if (drag.isDragging) {
      ev.preventDefault();
      this.updateDragGhostPill(drag.heroUid, ev.clientX, ev.clientY, drag.pointerType, true);
      this.state.events.emit('hero:drag-move', {
        heroUid: drag.heroUid,
        clientX: ev.clientX,
        clientY: ev.clientY,
        pointerType: drag.pointerType,
      });
    }
  };

  private readonly onBenchPointerUp = (ev: PointerEvent): void => {
    const drag = this.activeBenchDrag;
    if (!drag || drag.pointerId !== ev.pointerId) return;

    this.releaseBenchPointerCapture(ev.pointerId);
    this.activeBenchDrag = null;
    this.hideDragGhostPill();

    if (drag.isDragging) {
      this.state.events.emit('hero:drag-end', {
        heroUid: drag.heroUid,
        clientX: ev.clientX,
        clientY: ev.clientY,
        pointerType: drag.pointerType,
        cancelled: false,
      });
    } else {
      // Single-pointer tap-to-select fallback (WCAG 2.2 SC 2.5.7)
      this.state.selectHero(drag.heroUid);
    }
  };

  private readonly onBenchPointerCancel = (ev: PointerEvent): void => {
    const drag = this.activeBenchDrag;
    if (!drag || drag.pointerId !== ev.pointerId) return;

    this.releaseBenchPointerCapture(ev.pointerId);
    this.activeBenchDrag = null;
    this.hideDragGhostPill();

    if (drag.isDragging) {
      this.state.events.emit('hero:drag-end', {
        heroUid: drag.heroUid,
        clientX: ev.clientX,
        clientY: ev.clientY,
        pointerType: drag.pointerType,
        cancelled: true,
      });
    }
  };

  private releaseBenchPointerCapture(pointerId: number): void {
    try {
      if (this.elBenchSlots.hasPointerCapture(pointerId)) {
        this.elBenchSlots.releasePointerCapture(pointerId);
      }
    } catch {
      // Safe fallback when pointer already released
    }
  }

  private updateDragGhostPill(
    heroUid: string,
    clientX: number,
    clientY: number,
    pointerType: string,
    visible: boolean,
  ): void {
    const hero = this.state.findHeroByUid(heroUid);
    if (!hero || !visible) {
      this.hideDragGhostPill();
      return;
    }
    const cfg = HERO_MAP[hero.heroId];
    const offsetY = pointerType === 'touch' ? TOUCH_GHOST_OFFSET_Y : MOUSE_GHOST_OFFSET_Y;
    this.elDragGhostPill.textContent = `${SHAPE_SYMBOL[cfg.shape]} ${cfg.name} ${'★'.repeat(hero.star)}`;
    this.elDragGhostPill.style.borderColor = cfg.cssColor;
    this.elDragGhostPill.style.left = `${clientX}px`;
    this.elDragGhostPill.style.top = `${Math.max(24, clientY - offsetY)}px`;
    this.elDragGhostPill.classList.remove('hidden');
  }

  private hideDragGhostPill(): void {
    this.elDragGhostPill.classList.add('hidden');
  }

  public openMapSelect(): void {
    this.mapSelectOpen = true;
    this.elMapSelectOverlay.classList.remove('hidden');
    this.renderMapSelect(this.latestSnapshot);
  }

  public closeMapSelect(): void {
    this.mapSelectOpen = false;
    this.elMapSelectOverlay.classList.add('hidden');
  }

  private render(snap: GameSnapshot): void {
    this.renderTopBar(snap);
    this.renderSynergies(snap);
    this.renderInspector(snap);
    this.renderBench(snap);
    this.renderShop(snap);
    this.renderOverlay(snap);
    if (this.mapSelectOpen) {
      this.renderMapSelect(snap);
    }
  }

  private renderTopBar(snap: GameSnapshot): void {
    const placedCount = snap.board.filter((h) => h !== null).length;
    const totalStars = this.state.saveSystem.getTotalStars();
    const activeSynergyCount = snap.activeTraits.filter((t) => t.activeTier > 0).length;

    this.btnMapSelect.textContent = `🗺 Map ${snap.mapNumber} · ★ ${totalStars}/${TOTAL_MAPS * 3}`;
    this.elWave.textContent = `Wave ${snap.wave} / ${snap.maxWaves}`;
    this.elPhase.textContent = snap.phase === 'PREP' ? 'PREP PHASE' : snap.phase;
    this.elPhase.className = `stat-pill ${snap.phase === 'PREP' ? 'phase-prep' : 'phase-combat'}`;

    this.elHp.textContent = `❤ ${snap.baseHp} / ${snap.maxBaseHp}`;
    this.elGold.innerHTML = `🪙 ${snap.gold}g <span class="interest-hint">(+${snap.nextInterest}g lãi)</span>`;
    this.elBoard.textContent = `⚔ ${placedCount} / ${snap.board.length} Hero`;

    // Update mobile sheet trigger badges
    this.btnMobileSynergy.textContent = activeSynergyCount > 0 ? `✨ Hệ (${activeSynergyCount})` : '✨ Hệ';
    const selectedHero = snap.selected ? this.state.findHeroByUid(snap.selected.uid) : undefined;
    if (selectedHero) {
      const cfg = HERO_MAP[selectedHero.heroId];
      this.btnMobileInspector.textContent = `ℹ ${cfg.name} ${'★'.repeat(selectedHero.star)}`;
      this.btnMobileInspector.classList.add('has-selection');
    } else {
      this.btnMobileInspector.textContent = 'ℹ Chi tiết';
      this.btnMobileInspector.classList.remove('has-selection');
    }

    this.btnSpeed.textContent = `${snap.speedMultiplier}x`;
    this.btnStartWave.disabled = snap.phase !== 'PREP';
    this.btnStartWave.textContent = snap.phase === 'PREP' ? `▶ Start Wave ${snap.wave}` : 'Đang chiến đấu...';

    // Total Information Next-Wave Preview (separated per lane on 2-path maps!)
    const waveCfg = this.state.map.waves[snap.wave - 1];
    if (waveCfg) {
      const hasMultiPath = this.state.map.paths.length > 1;
      if (hasMultiPath) {
        const byPath = new Map<number, Map<string, number>>();
        for (const g of waveCfg.groups) {
          const pIdx = g.pathIndex ?? 0;
          let m = byPath.get(pIdx);
          if (!m) {
            m = new Map();
            byPath.set(pIdx, m);
          }
          m.set(g.enemyId, (m.get(g.enemyId) ?? 0) + g.count);
        }
        const laneTexts = Array.from(byPath.entries())
          .sort((a, b) => a[0] - b[0])
          .map(([pIdx, counts]) => {
            const label = this.state.map.pathLabels?.[pIdx] ?? `Cổng ${pIdx + 1}`;
            const items = Array.from(counts.entries())
              .map(([id, cnt]) => `${cnt}× ${ENEMIES[id as keyof typeof ENEMIES].name}`)
              .join(', ');
            return `<b>${label}:</b> ${items}`;
          });
        this.elWavePreview.innerHTML = `<span class="preview-label">W${snap.wave}:</span> ${laneTexts.join(' | ')}`;
      } else {
        const counts = new Map<string, number>();
        for (const g of waveCfg.groups) {
          counts.set(g.enemyId, (counts.get(g.enemyId) ?? 0) + g.count);
        }
        const parts = Array.from(counts.entries()).map(([id, cnt]) => {
          const enemy = ENEMIES[id as keyof typeof ENEMIES];
          return `${cnt}× ${enemy.name}`;
        });
        this.elWavePreview.innerHTML = `<span class="preview-label">Wave ${snap.wave} (${waveCfg.title}):</span> ${parts.join(' • ')}`;
      }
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
    const map = this.state.map;
    const boostSlots = map.buildSlots.filter((s) => Boolean(s.boost));
    const boostLine =
      boostSlots.length > 0
        ? `<div class="hint-boosts">Ô đặc biệt: ${boostSlots.map((s) => `<span style="color:${s.boost!.cssColor}">${s.label} (${s.boost!.label})</span>`).join(' · ')}</div>`
        : '';
    const resistLine = map.elementalResistance
      ? `<div class="hint-boosts">Kháng vùng: <span style="color:${map.elementalResistance.cssColor}">${map.elementalResistance.label}</span></div>`
      : '';

    this.elMapHint.innerHTML = `
      <div class="hint-map-title" style="color:${map.palette.accentCss}">Map ${map.mapNumber}: ${map.name}</div>
      <div class="hint-text">${map.tacticalHint}</div>
      ${resistLine}
      ${boostLine}
    `;

    if (!snap.selected) {
      this.elInspector.className = 'inspector-empty';
      this.elInspector.innerHTML = `
        <p>1. Mua Hero ở <b>Shop</b> bên dưới (phím tắt <code>D</code> để Roll).</p>
        <p>2. <b>Kéo-thả</b> hoặc <b>Chạm chọn</b> Hero ở <b>Bench</b> rồi chạm vào <b>bệ trống phát sáng</b> trên bản đồ để đặt.</p>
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
    const slotBoost = this.state.getSlotBoostForHero(hero);
    const stats = computeEffectiveHeroStats(hero, snap.synergyModifiers, slotBoost);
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
            <span class="tag tag-loc">${hero.location === 'board' ? `${map.buildSlots[hero.slotIndex]?.label ?? `Ô ${hero.slotIndex + 1}`} (Khóa)` : 'Hàng chờ'}</span>
            ${slotBoost ? `<span class="tag" style="border-color:${slotBoost.cssColor}; color:${slotBoost.cssColor}">${slotBoost.label}</span>` : ''}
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
        ${hero.location === 'bench' ? `<div class="place-prompt">👉 Chạm hoặc kéo thả vào 1 bệ trống màu xanh trên bản đồ!</div>` : ''}
        <button id="btn-sell-selected" class="btn btn-danger">
          💰 Bán Hero (+${sellValue}g — ${hero.location === 'bench' ? '100%' : '70%'})
        </button>
      </div>
    `;

    document.getElementById('btn-sell-selected')?.addEventListener('click', () => {
      this.state.sellHero(hero.uid);
      if (this.isMobileViewport()) {
        this.setMobileSheet('none');
      }
    });
  }

  private renderBench(snap: GameSnapshot): void {
    this.elBenchSlots.innerHTML = '';
    const hasSelectedBench = snap.selected?.kind === 'bench';
    this.elBenchHint.textContent = hasSelectedBench
      ? 'Đang chọn Hero → Chạm bệ trống trên map hoặc kéo thả!'
      : 'Chạm chọn hoặc kéo thả lên map • Chuột phải bán nhanh';

    snap.bench.forEach((hero, idx) => {
      const slot = document.createElement('div');
      const isSelected = hero && snap.selected?.uid === hero.uid;
      const isDragging = hero && this.activeBenchDrag?.isDragging && this.activeBenchDrag.heroUid === hero.uid;
      slot.className = `bench-slot ${hero ? 'filled' : 'empty'} ${isSelected ? 'selected' : ''} ${isDragging ? 'dragging' : ''}`;

      if (!hero) {
        slot.innerHTML = `<span class="slot-num">${idx + 1}</span>`;
      } else {
        const cfg = HERO_MAP[hero.heroId];
        slot.dataset.heroUid = hero.uid;
        slot.style.borderColor = isSelected ? '#fde047' : cfg.cssColor;
        slot.innerHTML = `
          <div class="bench-stars">${'★'.repeat(hero.star)}</div>
          <div class="bench-shape" style="color: ${cfg.cssColor}">${SHAPE_SYMBOL[cfg.shape]}</div>
          <div class="bench-name">${cfg.name}</div>
        `;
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
      this.setMobileSheet('none');
      this.elOverlay.classList.remove('hidden');
      const filled = '★'.repeat(snap.earnedStars);
      const empty = '☆'.repeat(3 - snap.earnedStars);
      this.elOverlayStars.innerHTML = `<span class="star-on">${filled}</span><span class="star-off">${empty}</span>`;
      this.elOverlayTitle.textContent = `🏆 CHIẾN THẮNG MAP ${snap.mapNumber}!`;
      const hasNext = snap.mapNumber < TOTAL_MAPS;
      this.elOverlaySubtitle.textContent = `Thủ thành công ${snap.maxWaves} Wave với ${snap.baseHp}/${snap.maxBaseHp} HP (${snap.earnedStars}★).${hasNext ? ` Map ${snap.mapNumber + 1} đã mở khóa!` : ' Bạn đã chinh phục toàn bộ 10 Bản đồ!'}`;
      this.btnOverlayNext.classList.toggle('hidden', !hasNext);
    } else if (snap.phase === 'DEFEAT') {
      this.setMobileSheet('none');
      this.elOverlay.classList.remove('hidden');
      this.elOverlayStars.innerHTML = '';
      this.elOverlayTitle.textContent = `💀 THẤT BẠI — MAP ${snap.mapNumber}`;
      this.elOverlaySubtitle.textContent = `Nhà chính thất thủ tại Wave ${snap.wave}/${snap.maxWaves}. Thử phối hợp lại Tộc/Hệ hoặc vị trí đặt Hero nhé!`;
      this.btnOverlayNext.classList.add('hidden');
    } else {
      this.elOverlay.classList.add('hidden');
    }
  }

  private renderMapSelect(snap: GameSnapshot): void {
    const totalStars = this.state.saveSystem.getTotalStars();
    this.elMapSelectSummary.textContent = `Tổng sao: ★ ${totalStars} / ${TOTAL_MAPS * 3} • Đã mở khóa: Map 1 – ${snap.save.unlockedMap}`;
    this.elMapSelectGrid.innerHTML = '';

    const biomeGroups = [
      { title: '1. Thung Lũng Cỏ', accent: '#4ade80', maps: ALL_MAPS.slice(0, 3) },
      { title: '2. Đỉnh Băng Giá', accent: '#38bdf8', maps: ALL_MAPS.slice(3, 6) },
      { title: '3. Hầm Mỏ Dung Nham', accent: '#f97316', maps: ALL_MAPS.slice(6, 9) },
      { title: '4. Thành Cổ Sấm Sét (Chung Kết)', accent: '#facc15', maps: ALL_MAPS.slice(9, 10) },
    ];

    for (const group of biomeGroups) {
      const section = document.createElement('div');
      section.className = 'biome-group';
      section.innerHTML = `<h4 style="color:${group.accent}">${group.title}</h4>`;

      const row = document.createElement('div');
      row.className = 'biome-maps-row';

      for (const m of group.maps) {
        const unlocked = this.state.saveSystem.isMapUnlocked(m.mapNumber);
        const bestStars = this.state.saveSystem.getStarsForMap(m.id);
        const isCurrent = m.id === snap.mapId;
        const boosts = m.buildSlots.filter((s) => s.boost).map((s) => s.boost!.label);
        const badges: string[] = [];
        if (m.elementalResistance) badges.push(m.elementalResistance.label);
        badges.push(...boosts);

        const btn = document.createElement('button');
        btn.type = 'button';
        btn.className = `map-card ${unlocked ? 'unlocked' : 'locked'} ${isCurrent ? 'current' : ''}`;
        btn.disabled = !unlocked;
        btn.style.borderTopColor = unlocked ? m.palette.accentCss : '#334155';

        const starsHtml = unlocked
          ? `<span class="star-on">${'★'.repeat(bestStars)}</span><span class="star-off">${'☆'.repeat(3 - bestStars)}</span>`
          : '🔒';

        btn.innerHTML = `
          <div class="map-card-head">
            <span class="map-num">Map ${m.mapNumber}</span>
            <span class="map-stars">${starsHtml}</span>
          </div>
          <div class="map-card-name">${m.name}</div>
          <div class="map-card-meta">${m.waves.length} wave • ${m.buildSlots.length} ô • ${m.startingGold}g${m.paths.length > 1 ? ' • 2 làn' : ''}</div>
          ${badges.length > 0 ? `<div class="map-card-boosts">${badges.join(' · ')}</div>` : ''}
        `;

        if (unlocked) {
          btn.addEventListener('click', () => {
            this.state.loadMap(m);
            this.closeMapSelect();
          });
        }

        row.appendChild(btn);
      }

      section.appendChild(row);
      this.elMapSelectGrid.appendChild(section);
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
