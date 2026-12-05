import type { EnemyTypeId, MapConfig } from '../core/types';
import { ALL_MAPS } from './maps/maps.data';

export interface EnemyModelConfig {
  enemyId: EnemyTypeId;
  assetId: string;
  url: string;
  /** Runtime uniform world scale calibrated against 1.50m heroes. */
  scale: number;
  /** Overhead HP bar vertical offset above road surface (meters). */
  hpBarY: number;
  /** Walk animation timeScale multiplier at base speed. */
  walkAnimScale: number;
}

export interface MapModelConfig {
  mapId: string;
  assetId: string;
  url: string;
  /**
   * Vertical world offset aligning the GLB's z=5 playable deck top (+1.20m)
   * flush with Three.js Y = 0.0m so roads, enemies, VFX, and camera match VoxelStage.
   */
  deckOffsetY: number;
  /** Default standing Y for heroes on standard stone pedestals (+0.20m above deck). */
  standardSlotY: number;
  /** Per-slot standing Y overrides for elevated Special Boost pedestals. */
  slotYOverrides?: Record<number, number>;
}

function resolveAssetBaseUrl(): string {
  const rawBase =
    typeof import.meta !== 'undefined' &&
    typeof import.meta.env !== 'undefined' &&
    typeof import.meta.env.BASE_URL === 'string'
      ? import.meta.env.BASE_URL
      : './';
  return rawBase.endsWith('/') ? rawBase : `${rawBase}/`;
}

function modelFileUrl(assetId: string): string {
  return `${resolveAssetBaseUrl()}assets/models/${assetId}.glb`;
}

export const ENEMY_MODEL_CATALOG: Record<EnemyTypeId, EnemyModelConfig> = {
  grunt: {
    enemyId: 'grunt',
    assetId: 'enemy_grunt',
    url: modelFileUrl('enemy_grunt'),
    scale: 0.62,
    hpBarY: 1.18,
    walkAnimScale: 1.05,
  },
  swarm: {
    enemyId: 'swarm',
    assetId: 'enemy_swarm',
    url: modelFileUrl('enemy_swarm'),
    scale: 0.58,
    hpBarY: 0.85,
    walkAnimScale: 1.45,
  },
  armored: {
    enemyId: 'armored',
    assetId: 'enemy_armored',
    url: modelFileUrl('enemy_armored'),
    scale: 0.68,
    hpBarY: 1.42,
    walkAnimScale: 0.85,
  },
  boss: {
    enemyId: 'boss',
    assetId: 'enemy_boss',
    url: modelFileUrl('enemy_boss'),
    scale: 0.78,
    hpBarY: 2.18,
    walkAnimScale: 0.8,
  },
};

export const ALL_ENEMY_MODEL_CONFIGS: EnemyModelConfig[] = Object.values(ENEMY_MODEL_CATALOG);

const BOOST_SLOT_Y_OVERRIDES: Record<string, Record<number, number>> = {
  // Map 8 Ô 3 (index 2): raised fiery Forge Boost dais (z=5..8 -> 1.80 - 1.20 = 0.60m)
  map_08: { 2: 0.6 },
  // Map 9 Ô 3 (index 2): Forge Boost dais (+0.60m); Ô 5 (index 4): elevated Watchtower dais (+0.80m)
  map_09: { 2: 0.6, 4: 0.8 },
  // Map 10 Ô 7 (index 6): raised Golden Sanctum Boost dais (+0.60m)
  map_10: { 6: 0.6 },
};

export const MAP_MODEL_CATALOG: Record<string, MapModelConfig> = Object.fromEntries(
  ALL_MAPS.map((map) => [
    map.id,
    {
      mapId: map.id,
      assetId: map.id,
      url: modelFileUrl(map.id),
      deckOffsetY: -1.2,
      standardSlotY: 0.2,
      slotYOverrides: BOOST_SLOT_Y_OVERRIDES[map.id],
    } satisfies MapModelConfig,
  ]),
);

export const ALL_MAP_MODEL_CONFIGS: MapModelConfig[] = ALL_MAPS.map((m) => MAP_MODEL_CATALOG[m.id]);

export const ALL_WORLD_MODEL_ASSET_IDS: string[] = [
  ...ALL_ENEMY_MODEL_CONFIGS.map((e) => e.assetId),
  ...ALL_MAP_MODEL_CONFIGS.map((m) => m.assetId),
];

export function getEnemyModelConfig(enemyId: EnemyTypeId): EnemyModelConfig {
  return ENEMY_MODEL_CATALOG[enemyId];
}

export function getMapModelConfig(mapId: string): MapModelConfig | undefined {
  return MAP_MODEL_CATALOG[mapId];
}

export function getMapSlotSurfaceY(map: MapConfig, slotIndex: number, has3dMapLoaded: boolean): number {
  if (!has3dMapLoaded) return 0.16;
  const cfg = MAP_MODEL_CATALOG[map.id];
  if (!cfg) return 0.16;
  return cfg.slotYOverrides?.[slotIndex] ?? cfg.standardSlotY;
}
