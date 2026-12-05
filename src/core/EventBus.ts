import type { GameSnapshot, HeroInstance, MapConfig, StarLevel } from './types';

export interface HeroDragPayload {
  heroUid: string;
  clientX: number;
  clientY: number;
  pointerType: string;
  cancelled?: boolean;
}

export interface GameEventMap {
  'state:changed': GameSnapshot;
  'map:changed': { map: MapConfig };
  'wave:start': { waveNumber: number };
  'wave:ended': { waveNumber: number; waveReward: number; interest: number };
  'hero:merged': { hero: HeroInstance; newStar: StarLevel };
  'hero:drag-start': HeroDragPayload;
  'hero:drag-move': HeroDragPayload;
  'hero:drag-end': HeroDragPayload;
  'toast': { message: string; tone?: 'info' | 'success' | 'warn' | 'error' };
  'game:reset': undefined;
}

type Handler<T> = (payload: T) => void;

export class EventBus {
  private listeners = new Map<keyof GameEventMap, Set<Handler<unknown>>>();

  on<K extends keyof GameEventMap>(event: K, handler: Handler<GameEventMap[K]>): () => void {
    let set = this.listeners.get(event);
    if (!set) {
      set = new Set();
      this.listeners.set(event, set);
    }
    set.add(handler as Handler<unknown>);
    return () => {
      set?.delete(handler as Handler<unknown>);
    };
  }

  emit<K extends keyof GameEventMap>(event: K, payload: GameEventMap[K]): void {
    const set = this.listeners.get(event);
    if (!set) return;
    for (const handler of set) {
      handler(payload);
    }
  }
}
