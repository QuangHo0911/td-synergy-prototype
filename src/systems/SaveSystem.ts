import type { SaveData } from '../core/types';

export const SAVE_STORAGE_KEY = 'synergy_td_save_v1';
export const TOTAL_MAPS = 10;

export interface StorageLike {
  getItem(key: string): string | null;
  setItem(key: string, value: string): void;
  removeItem(key: string): void;
}

export function createDefaultSave(): SaveData {
  return {
    version: 1,
    unlockedMap: 1,
    starsByMap: {},
    audioMuted: false,
  };
}

/**
 * Kingdom Rush-style 1-3 star rating based on remaining Base HP:
 * - >= 18/20 HP (90%+) -> 3★
 * - 10-17/20 HP (50%+) -> 2★
 * - 1-9/20 HP          -> 1★
 */
export function calculateStarsForHp(baseHp: number, maxBaseHp: number): 1 | 2 | 3 {
  if (maxBaseHp <= 0 || baseHp <= 0) return 1;
  const ratio = baseHp / maxBaseHp;
  if (ratio >= 0.9) return 3;
  if (ratio >= 0.5) return 2;
  return 1;
}

function getBrowserStorage(): StorageLike | null {
  try {
    if (typeof window !== 'undefined' && window.localStorage) {
      return window.localStorage;
    }
  } catch {
    // Private browsing or blocked storage
  }
  return null;
}

export class SaveSystem {
  private readonly storage: StorageLike | null;
  private data: SaveData;

  constructor(storage?: StorageLike | null) {
    this.storage = storage === undefined ? getBrowserStorage() : storage;
    this.data = this.load();
  }

  private load(): SaveData {
    if (!this.storage) return createDefaultSave();
    try {
      const raw = this.storage.getItem(SAVE_STORAGE_KEY);
      if (!raw) return createDefaultSave();
      const parsed = JSON.parse(raw) as Partial<SaveData>;
      if (parsed.version !== 1) return createDefaultSave();

      const unlockedMap =
        typeof parsed.unlockedMap === 'number' && Number.isFinite(parsed.unlockedMap)
          ? Math.max(1, Math.min(TOTAL_MAPS, Math.floor(parsed.unlockedMap)))
          : 1;

      const starsByMap: Record<string, number> = {};
      if (parsed.starsByMap && typeof parsed.starsByMap === 'object') {
        for (const [mapId, val] of Object.entries(parsed.starsByMap)) {
          if (typeof val === 'number' && val >= 1 && val <= 3) {
            starsByMap[mapId] = Math.floor(val);
          }
        }
      }

      return {
        version: 1,
        unlockedMap,
        starsByMap,
        audioMuted: Boolean(parsed.audioMuted),
      };
    } catch {
      return createDefaultSave();
    }
  }

  private persist(): void {
    if (!this.storage) return;
    try {
      this.storage.setItem(SAVE_STORAGE_KEY, JSON.stringify(this.data));
    } catch {
      // Ignore quota / security errors gracefully
    }
  }

  public getSnapshot(): SaveData {
    return {
      version: 1,
      unlockedMap: this.data.unlockedMap,
      starsByMap: { ...this.data.starsByMap },
      audioMuted: this.data.audioMuted,
    };
  }

  public isMapUnlocked(mapNumber: number): boolean {
    return mapNumber >= 1 && mapNumber <= this.data.unlockedMap;
  }

  public getStarsForMap(mapId: string): number {
    return this.data.starsByMap[mapId] ?? 0;
  }

  public getTotalStars(): number {
    return Object.values(this.data.starsByMap).reduce((sum, s) => sum + s, 0);
  }

  public recordVictory(mapNumber: number, mapId: string, stars: 1 | 2 | 3): { unlockedNewMap: number | null } {
    const prevStars = this.data.starsByMap[mapId] ?? 0;
    if (stars > prevStars) {
      this.data.starsByMap[mapId] = stars;
    }

    let unlockedNewMap: number | null = null;
    if (mapNumber >= this.data.unlockedMap && mapNumber < TOTAL_MAPS) {
      this.data.unlockedMap = mapNumber + 1;
      unlockedNewMap = this.data.unlockedMap;
    }

    this.persist();
    return { unlockedNewMap };
  }

  public setAudioMuted(muted: boolean): void {
    this.data.audioMuted = muted;
    this.persist();
  }

  public resetAll(): void {
    this.data = createDefaultSave();
    if (this.storage) {
      try {
        this.storage.removeItem(SAVE_STORAGE_KEY);
      } catch {
        // ignore
      }
    }
    this.persist();
  }
}
