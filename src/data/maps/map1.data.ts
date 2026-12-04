import type { MapConfig } from '../../core/types';

export const MAP_1: MapConfig = {
  id: 'map_01',
  name: 'Thung Lũng Khởi Đầu (Greybox)',
  width: 860,
  height: 540,
  baseHp: 20,
  // S-curve winding path (Kingdom Rush style)
  waypoints: [
    { x: 0, y: 110 },
    { x: 690, y: 110 },
    { x: 690, y: 270 },
    { x: 170, y: 270 },
    { x: 170, y: 430 },
    { x: 860, y: 430 },
  ],
  // 6 strategic build slots -> natural hero cap = 6
  buildSlots: [
    { index: 0, x: 240, y: 190, label: 'Ô 1' }, // Covers top + middle straight
    { index: 1, x: 450, y: 190, label: 'Ô 2' }, // Center-top dual lane
    { index: 2, x: 615, y: 190, label: 'Ô 3' }, // First U-bend choke point
    { index: 3, x: 250, y: 350, label: 'Ô 4' }, // Second U-bend choke point
    { index: 4, x: 450, y: 350, label: 'Ô 5' }, // Center-bottom dual lane
    { index: 5, x: 660, y: 350, label: 'Ô 6' }, // Final defense before base
  ],
  waves: [
    {
      waveNumber: 1,
      title: 'Khởi động',
      hpScale: 1.0,
      groups: [{ enemyId: 'grunt', count: 7, intervalMs: 1100 }],
    },
    {
      waveNumber: 2,
      title: 'Tốc độ',
      hpScale: 1.15,
      groups: [
        { enemyId: 'grunt', count: 5, intervalMs: 1000 },
        { enemyId: 'swarm', count: 8, intervalMs: 520, delayMs: 1400 },
      ],
    },
    {
      waveNumber: 3,
      title: 'Thiết giáp',
      hpScale: 1.25,
      groups: [
        { enemyId: 'armored', count: 4, intervalMs: 1650 },
        { enemyId: 'grunt', count: 7, intervalMs: 900, delayMs: 1200 },
      ],
    },
    {
      waveNumber: 4,
      title: 'Gọng kìm',
      hpScale: 1.45,
      groups: [
        { enemyId: 'swarm', count: 12, intervalMs: 420 },
        { enemyId: 'armored', count: 5, intervalMs: 1400, delayMs: 1600 },
      ],
    },
    {
      waveNumber: 5,
      title: 'Tinh Anh xuất hiện',
      hpScale: 1.55,
      groups: [
        { enemyId: 'grunt', count: 6, intervalMs: 850 },
        { enemyId: 'boss', count: 1, intervalMs: 1000, delayMs: 1800 },
        { enemyId: 'swarm', count: 10, intervalMs: 450, delayMs: 1200 },
      ],
    },
    {
      waveNumber: 6,
      title: 'Tổng tiến công',
      hpScale: 1.85,
      groups: [
        { enemyId: 'armored', count: 7, intervalMs: 1250 },
        { enemyId: 'swarm', count: 16, intervalMs: 360, delayMs: 1200 },
        { enemyId: 'grunt', count: 10, intervalMs: 700, delayMs: 1000 },
      ],
    },
    {
      waveNumber: 7,
      title: 'Trùm cuối',
      hpScale: 2.2,
      groups: [
        { enemyId: 'armored', count: 5, intervalMs: 1100 },
        { enemyId: 'boss', count: 2, intervalMs: 4200, delayMs: 1600 },
        { enemyId: 'swarm', count: 14, intervalMs: 380, delayMs: 1500 },
      ],
    },
  ],
};
