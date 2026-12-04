import type { MapConfig, MapPalette } from '../../core/types';

export const MEADOW_PALETTE: MapPalette = {
  groundA: 0x1e3a2f,
  groundB: 0x244739,
  road: 0x57534e,
  bg: 0x0f172a,
  accentCss: '#4ade80',
};

const MAP1_PATH = [
  { x: 0, y: 110 },
  { x: 690, y: 110 },
  { x: 690, y: 270 },
  { x: 170, y: 270 },
  { x: 170, y: 430 },
  { x: 860, y: 430 },
];

export const MAP_1: MapConfig = {
  id: 'map_01',
  mapNumber: 1,
  name: 'Thung Lũng Khởi Đầu',
  biome: 'meadow',
  biomeName: '1. Thung Lũng Cỏ',
  startingGold: 10,
  width: 860,
  height: 540,
  baseHp: 20,
  waypoints: MAP1_PATH,
  paths: [MAP1_PATH],
  pathLabels: ['Đường chính'],
  palette: MEADOW_PALETTE,
  tacticalHint: 'Làm quen Core Loop, Shop Roll, ghép 2★ và cách khắc chế 4 loại quái.',
  // 6 strategic build slots -> natural hero cap = 6
  buildSlots: [
    { index: 0, x: 240, y: 190, label: 'Ô 1' },
    { index: 1, x: 450, y: 190, label: 'Ô 2' },
    { index: 2, x: 615, y: 190, label: 'Ô 3' },
    { index: 3, x: 250, y: 350, label: 'Ô 4' },
    { index: 4, x: 450, y: 350, label: 'Ô 5' },
    { index: 5, x: 660, y: 350, label: 'Ô 6' },
  ],
  waves: [
    {
      waveNumber: 1,
      title: 'Khởi động',
      hpScale: 1.35,
      groups: [{ enemyId: 'grunt', count: 9, intervalMs: 920 }],
    },
    {
      waveNumber: 2,
      title: 'Tốc độ',
      hpScale: 1.65,
      groups: [
        { enemyId: 'grunt', count: 7, intervalMs: 850 },
        { enemyId: 'swarm', count: 14, intervalMs: 400, delayMs: 900 },
      ],
    },
    {
      waveNumber: 3,
      title: 'Thiết giáp',
      hpScale: 2.05,
      groups: [
        { enemyId: 'armored', count: 7, intervalMs: 1250 },
        { enemyId: 'grunt', count: 9, intervalMs: 780, delayMs: 800 },
      ],
    },
    {
      waveNumber: 4,
      title: 'Gọng kìm',
      hpScale: 2.55,
      groups: [
        { enemyId: 'swarm', count: 18, intervalMs: 350 },
        { enemyId: 'armored', count: 8, intervalMs: 1150, delayMs: 900 },
      ],
    },
    {
      waveNumber: 5,
      title: 'Tinh Anh xuất hiện',
      hpScale: 3.15,
      groups: [
        { enemyId: 'grunt', count: 10, intervalMs: 720 },
        { enemyId: 'boss', count: 1, intervalMs: 1000, delayMs: 1100 },
        { enemyId: 'swarm', count: 18, intervalMs: 360, delayMs: 800 },
      ],
    },
    {
      waveNumber: 6,
      title: 'Tổng tiến công',
      hpScale: 3.8,
      groups: [
        { enemyId: 'armored', count: 10, intervalMs: 1050 },
        { enemyId: 'swarm', count: 22, intervalMs: 310, delayMs: 800 },
        { enemyId: 'grunt', count: 14, intervalMs: 600, delayMs: 700 },
      ],
    },
    {
      waveNumber: 7,
      title: 'Trùm cuối',
      hpScale: 4.65,
      groups: [
        { enemyId: 'armored', count: 8, intervalMs: 980 },
        { enemyId: 'boss', count: 2, intervalMs: 3200, delayMs: 1000 },
        { enemyId: 'swarm', count: 22, intervalMs: 320, delayMs: 900 },
      ],
    },
  ],
};
