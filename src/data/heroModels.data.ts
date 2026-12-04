import type { OriginId, StarLevel } from '../core/types';
import { HEROES } from './heroes.data';

export interface HeroModelBundle {
  heroId: string;
  origin: OriginId;
  star: StarLevel;
  characterAssetId: string;
  projectileAssetId: string;
  fxAssetId: string;
  characterUrl: string;
  projectileUrl: string;
  fxUrl: string;
  /** Uniform runtime world scale for the 3D Voxel character (1.0x constant across 1★/2★/3★). */
  characterScale: number;
  /** Base runtime world scale for the 3D Voxel projectile mesh. */
  projectileScale: number;
  /** Base runtime world scale for single-target impact FX (AoE FX dynamically scales by splashRadius). */
  fxBaseScale: number;
}

const STAR_LEVELS: readonly StarLevel[] = [1, 2, 3];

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

function buildBundle(heroId: string, origin: OriginId, star: StarLevel, heroClass: string): HeroModelBundle {
  const starTag = `${star}star`;
  const characterAssetId = `hero_${origin}_${heroId}_${starTag}`;
  const projectileAssetId = `prop_${origin}_${heroId}_proj_${starTag}`;
  const fxAssetId = `vfx_${origin}_${heroId}_fx_${starTag}`;

  // Slightly larger flight visibility for Artillery shells & Warden ground-waves; crisp darts for Marksman/Mage
  const baseProjScale =
    heroClass === 'artillery' ? 0.72 : heroClass === 'warden' ? 0.68 : heroClass === 'mage' ? 0.64 : 0.6;
  const starProjBump = star === 3 ? 1.08 : star === 2 ? 1.03 : 1.0;

  return {
    heroId,
    origin,
    star,
    characterAssetId,
    projectileAssetId,
    fxAssetId,
    characterUrl: modelFileUrl(characterAssetId),
    projectileUrl: modelFileUrl(projectileAssetId),
    fxUrl: modelFileUrl(fxAssetId),
    // Strictly 1.0x constant unit scale across 1★/2★/3★ (star tier identity comes from the distinct 3D models)
    characterScale: 1.0,
    projectileScale: Number((baseProjScale * starProjBump).toFixed(3)),
    fxBaseScale: star === 3 ? 0.76 : star === 2 ? 0.68 : 0.6,
  };
}

/**
 * Complete 108-model catalog mapping all 12 Heroes × 3 Star Tiers (1★, 2★, 3★)
 * to their validated Blender glTF 2.0 (.glb) Character, Projectile, and Impact FX assets.
 */
export const HERO_MODEL_CATALOG: Record<string, Record<StarLevel, HeroModelBundle>> = Object.fromEntries(
  HEROES.map((hero) => [
    hero.id,
    Object.fromEntries(
      STAR_LEVELS.map((star) => [star, buildBundle(hero.id, hero.origin, star, hero.heroClass)]),
    ) as Record<StarLevel, HeroModelBundle>,
  ]),
);

export const ALL_HERO_MODEL_BUNDLES: HeroModelBundle[] = HEROES.flatMap((hero) =>
  STAR_LEVELS.map((star) => HERO_MODEL_CATALOG[hero.id][star]),
);

export const ALL_HERO_MODEL_ASSET_IDS: string[] = ALL_HERO_MODEL_BUNDLES.flatMap((b) => [
  b.characterAssetId,
  b.projectileAssetId,
  b.fxAssetId,
]);

export function getHeroModelBundle(heroId: string, star: StarLevel): HeroModelBundle | undefined {
  return HERO_MODEL_CATALOG[heroId]?.[star];
}
