export type OriginId = 'pyro' | 'frost' | 'volt';
export type ClassId = 'marksman' | 'mage' | 'artillery' | 'warden';
export type TraitId = OriginId | ClassId;
export type DamageType = 'physical' | 'magic';
export type HeroCost = 1 | 2 | 3;
export type StarLevel = 1 | 2 | 3;
export type HeroShape = 'triangle' | 'circle' | 'square' | 'hexagon';
export type EnemyTypeId = 'grunt' | 'swarm' | 'armored' | 'boss';
export type GamePhase = 'PREP' | 'COMBAT' | 'VICTORY' | 'DEFEAT';
export type BiomeId = 'meadow' | 'frostpeak' | 'magma' | 'citadel';
export type SlotBoostType = 'attackSpeed' | 'range' | 'damage';

export interface Vec2 {
  x: number;
  y: number;
}

export interface SlotBoostConfig {
  type: SlotBoostType;
  value: number; // e.g. 0.20 = +20%
  label: string; // e.g. '+20% AS'
  color: number;
  cssColor: string;
}

export interface ElementalResistanceConfig {
  origin: OriginId;
  reduction: number; // e.g. 0.35 = -35% damage from heroes of this origin
  label: string; // e.g. '❄ Kháng Băng 35%'
  cssColor: string;
}

export interface HeroConfig {
  id: string;
  name: string;
  origin: OriginId;
  heroClass: ClassId;
  cost: HeroCost;
  damage: number;
  attackSpeed: number; // attacks per second
  range: number; // logical pixels
  damageType: DamageType;
  splashRadius?: number;
  pierceCount?: number;
  projectileSpeed: number;
  color: number;
  cssColor: string;
  shape: HeroShape;
  roleSummary: string;
}

export interface TraitThreshold {
  count: number;
  summary: string;
}

export interface TraitConfig {
  id: TraitId;
  kind: 'origin' | 'class';
  name: string;
  shortTag: string;
  color: string;
  thresholds: TraitThreshold[];
}

export interface HeroInstance {
  uid: string;
  heroId: string;
  star: StarLevel;
  location: 'bench' | 'board';
  slotIndex: number; // bench index (0..5) or board slot index (0..N-1)
}

export interface ShopOffer {
  index: number;
  heroId: string | null; // null if already purchased
}

export interface EnemyConfig {
  id: EnemyTypeId;
  name: string;
  maxHp: number;
  speed: number; // logical pixels per second
  armor: number; // 0..1 physical damage reduction
  baseDamage: number; // HP lost when leaking
  bountyGold: number;
  freezeImmune?: boolean;
  radius: number;
  color: number;
  strokeColor: number;
}

export interface WaveGroup {
  enemyId: EnemyTypeId;
  count: number;
  intervalMs: number;
  delayMs?: number;
  pathIndex?: number; // index into MapConfig.paths (default 0)
}

export interface WaveConfig {
  waveNumber: number;
  title: string;
  hpScale: number;
  groups: WaveGroup[];
}

export interface BuildSlotConfig {
  index: number;
  x: number;
  y: number;
  label: string;
  boost?: SlotBoostConfig;
}

export interface MapPalette {
  groundA: number;
  groundB: number;
  road: number;
  bg: number;
  accentCss: string;
}

export interface MapConfig {
  id: string;
  mapNumber: number; // 1..10
  name: string;
  biome: BiomeId;
  biomeName: string;
  startingGold: number;
  width: number;
  height: number;
  baseHp: number;
  waypoints: Vec2[]; // primary path (paths[0])
  paths: Vec2[][]; // 1 or 2 paths
  pathLabels?: string[]; // e.g. ['Cổng A', 'Cổng B']
  buildSlots: BuildSlotConfig[];
  waves: WaveConfig[];
  palette: MapPalette;
  tacticalHint: string;
  elementalResistance?: ElementalResistanceConfig;
}

export interface SaveData {
  version: 1;
  unlockedMap: number; // 1..10
  starsByMap: Record<string, number>; // mapId -> 1 | 2 | 3
  audioMuted: boolean;
}

export interface ActiveTraitState {
  traitId: TraitId;
  count: number;
  activeTier: number; // 0 = inactive, 1 = first breakpoint, 2 = second breakpoint
}

export interface SynergyModifiers {
  pyroTier: 0 | 1 | 2;
  frostTier: 0 | 1 | 2;
  voltTier: 0 | 1 | 2;
  marksmanTier: 0 | 1 | 2;
  mageTier: 0 | 1 | 2;
  artilleryTier: 0 | 1 | 2;
  wardenTier: 0 | 1 | 2;
}

export interface SelectedEntity {
  kind: 'bench' | 'board';
  uid: string;
}

export interface GameSnapshot {
  mapId: string;
  mapNumber: number;
  mapName: string;
  biomeName: string;
  phase: GamePhase;
  wave: number;
  maxWaves: number;
  baseHp: number;
  maxBaseHp: number;
  earnedStars: 0 | 1 | 2 | 3;
  gold: number;
  nextInterest: number;
  shopLocked: boolean;
  shop: ShopOffer[];
  bench: (HeroInstance | null)[];
  board: (HeroInstance | null)[];
  activeTraits: ActiveTraitState[];
  synergyModifiers: SynergyModifiers;
  selected: SelectedEntity | null;
  speedMultiplier: 1 | 2;
  shopOdds: Record<HeroCost, number>;
  save: SaveData;
}
