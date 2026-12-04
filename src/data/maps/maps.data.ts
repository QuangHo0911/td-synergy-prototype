import type {
  ElementalResistanceConfig,
  MapConfig,
  MapPalette,
  SlotBoostConfig,
} from '../../core/types';
import { MAP_1, MEADOW_PALETTE } from './map1.data';

const FROST_PALETTE: MapPalette = {
  groundA: 0x1e2d42,
  groundB: 0x263b57,
  road: 0x475569,
  bg: 0x0b1526,
  accentCss: '#38bdf8',
};

const MAGMA_PALETTE: MapPalette = {
  groundA: 0x351b1b,
  groundB: 0x472320,
  road: 0x57443d,
  bg: 0x1a0d0d,
  accentCss: '#f97316',
};

const CITADEL_PALETTE: MapPalette = {
  groundA: 0x241c3b,
  groundB: 0x30244d,
  road: 0x4c4469,
  bg: 0x100b1f,
  accentCss: '#facc15',
};

export const BOOST_ATTACK_SPEED: SlotBoostConfig = {
  type: 'attackSpeed',
  value: 0.2,
  label: '⚡ +20% AS',
  color: 0xf97316,
  cssColor: '#fb923c',
};

export const BOOST_RANGE: SlotBoostConfig = {
  type: 'range',
  value: 0.15,
  label: '🎯 +15% RNG',
  color: 0x38bdf8,
  cssColor: '#38bdf8',
};

export const BOOST_DAMAGE: SlotBoostConfig = {
  type: 'damage',
  value: 0.15,
  label: '⚔ +15% DMG',
  color: 0xfacc15,
  cssColor: '#fde047',
};

// Biome Elemental Resistances (break Mono-Origin spam & force cross-origin counterplay)
export const RESIST_FROST: ElementalResistanceConfig = {
  origin: 'frost',
  reduction: 0.35,
  label: '❄ Kháng Băng -35% DMG',
  cssColor: '#38bdf8',
};

export const RESIST_PYRO: ElementalResistanceConfig = {
  origin: 'pyro',
  reduction: 0.35,
  label: '🔥 Kháng Hỏa -35% DMG',
  cssColor: '#fb923c',
};

export const RESIST_VOLT: ElementalResistanceConfig = {
  origin: 'volt',
  reduction: 0.35,
  label: '⚡ Kháng Lôi -35% DMG',
  cssColor: '#facc15',
};

// === MAP 2: Khúc Cua Đá Cuội (Biome 1 — Tight Hairpin U-Loops) ===
const MAP2_PATH = [
  { x: 0, y: 120 },
  { x: 260, y: 120 },
  { x: 260, y: 420 },
  { x: 460, y: 420 },
  { x: 460, y: 120 },
  { x: 670, y: 120 },
  { x: 670, y: 410 },
  { x: 860, y: 410 },
];

export const MAP_2: MapConfig = {
  id: 'map_02',
  mapNumber: 2,
  name: 'Khúc Cua Đá Cuội',
  biome: 'meadow',
  biomeName: '1. Thung Lũng Cỏ',
  startingGold: 10,
  width: 860,
  height: 540,
  baseHp: 20,
  waypoints: MAP2_PATH,
  paths: [MAP2_PATH],
  pathLabels: ['Đường chữ U'],
  palette: MEADOW_PALETTE,
  tacticalHint: 'Khúc cua chữ U gấp: đặt Hộ Vệ / Pháo Thủ / Băng ở Ô 2 & Ô 4 để phủ 3 đoạn đường.',
  buildSlots: [
    { index: 0, x: 165, y: 225, label: 'Ô 1' },
    { index: 1, x: 360, y: 280, label: 'Ô 2' }, // Prime inner bend 1
    { index: 2, x: 360, y: 155, label: 'Ô 3' },
    { index: 3, x: 565, y: 260, label: 'Ô 4' }, // Prime inner bend 2
    { index: 4, x: 565, y: 395, label: 'Ô 5' },
    { index: 5, x: 755, y: 315, label: 'Ô 6' },
  ],
  waves: [
    { waveNumber: 1, title: 'Tuần tra', hpScale: 1.45, groups: [{ enemyId: 'grunt', count: 10, intervalMs: 880 }] },
    { waveNumber: 2, title: 'Cơn lốc Bầy Đàn', hpScale: 1.78, groups: [{ enemyId: 'swarm', count: 20, intervalMs: 380 }] },
    {
      waveNumber: 3,
      title: 'Nhịp thở & Thu hoạch',
      hpScale: 2.15,
      groups: [
        { enemyId: 'grunt', count: 8, intervalMs: 860 },
        { enemyId: 'armored', count: 7, intervalMs: 1300, delayMs: 800 },
      ],
    },
    {
      waveNumber: 4,
      title: 'Đột kích kép',
      hpScale: 2.65,
      groups: [
        { enemyId: 'swarm', count: 16, intervalMs: 350 },
        { enemyId: 'swarm', count: 18, intervalMs: 330, delayMs: 1000 },
        { enemyId: 'armored', count: 6, intervalMs: 1200, delayMs: 700 },
      ],
    },
    {
      waveNumber: 5,
      title: 'Hộ tống Tinh Anh',
      hpScale: 3.25,
      groups: [
        { enemyId: 'boss', count: 1, intervalMs: 1000 },
        { enemyId: 'swarm', count: 20, intervalMs: 340, delayMs: 700 },
      ],
    },
    {
      waveNumber: 6,
      title: 'Bức tường Giáp',
      hpScale: 3.95,
      groups: [
        { enemyId: 'armored', count: 12, intervalMs: 1050 },
        { enemyId: 'grunt', count: 12, intervalMs: 680, delayMs: 850 },
      ],
    },
    {
      waveNumber: 7,
      title: 'Song Trùm',
      hpScale: 4.85,
      groups: [
        { enemyId: 'boss', count: 2, intervalMs: 3000 },
        { enemyId: 'swarm', count: 24, intervalMs: 300, delayMs: 900 },
      ],
    },
  ],
};

// === MAP 3: Cầu Đá Pháo Đài (Biome 1 Exam — Central Bridge Figure-8 Loop) ===
const MAP3_PATH = [
  { x: 0, y: 150 },
  { x: 430, y: 150 },
  { x: 430, y: 400 },
  { x: 180, y: 400 },
  { x: 180, y: 270 },
  { x: 690, y: 270 },
  { x: 690, y: 140 },
  { x: 690, y: 420 },
  { x: 860, y: 420 },
];

export const MAP_3: MapConfig = {
  id: 'map_03',
  mapNumber: 3,
  name: 'Cầu Đá Pháo Đài',
  biome: 'meadow',
  biomeName: '1. Thung Lũng Cỏ',
  startingGold: 11,
  width: 860,
  height: 540,
  baseHp: 20,
  waypoints: MAP3_PATH,
  paths: [MAP3_PATH],
  pathLabels: ['Cầu trung tâm'],
  palette: MEADOW_PALETTE,
  tacticalHint: 'Thi tốt nghiệp Biome 1: Quái Giáp Nặng dày đặc — ưu tiên Pháp Sư, Hỏa hoặc Hộ Vệ sát cầu.',
  buildSlots: [
    { index: 0, x: 260, y: 205, label: 'Ô 1' },
    { index: 1, x: 355, y: 335, label: 'Ô 2' },
    { index: 2, x: 515, y: 205, label: 'Ô 3' }, // Bridge kill-zone
    { index: 3, x: 515, y: 340, label: 'Ô 4' }, // Bridge kill-zone
    { index: 4, x: 615, y: 195, label: 'Ô 5' },
    { index: 5, x: 765, y: 345, label: 'Ô 6' },
  ],
  waves: [
    {
      waveNumber: 1,
      title: 'Tiên phong Thiết giáp',
      hpScale: 1.55,
      groups: [
        { enemyId: 'grunt', count: 8, intervalMs: 860 },
        { enemyId: 'armored', count: 4, intervalMs: 1250, delayMs: 700 },
      ],
    },
    {
      waveNumber: 2,
      title: 'Đội hình hỗn hợp',
      hpScale: 1.9,
      groups: [
        { enemyId: 'swarm', count: 16, intervalMs: 370 },
        { enemyId: 'armored', count: 6, intervalMs: 1200, delayMs: 800 },
      ],
    },
    { waveNumber: 3, title: 'Tường Thép', hpScale: 2.35, groups: [{ enemyId: 'armored', count: 10, intervalMs: 1100 }] },
    {
      waveNumber: 4,
      title: 'Nhịp thở & Xoay bài',
      hpScale: 2.85,
      groups: [
        { enemyId: 'grunt', count: 16, intervalMs: 680 },
        { enemyId: 'swarm', count: 18, intervalMs: 350, delayMs: 750 },
      ],
    },
    {
      waveNumber: 5,
      title: 'Hộ vệ Trùm',
      hpScale: 3.5,
      groups: [
        { enemyId: 'boss', count: 1, intervalMs: 1000 },
        { enemyId: 'armored', count: 9, intervalMs: 1080, delayMs: 700 },
      ],
    },
    {
      waveNumber: 6,
      title: 'Gọng kìm Pháo đài',
      hpScale: 4.3,
      groups: [
        { enemyId: 'swarm', count: 22, intervalMs: 310 },
        { enemyId: 'armored', count: 11, intervalMs: 1000, delayMs: 850 },
      ],
    },
    {
      waveNumber: 7,
      title: 'Đại chiến Cầu Đá',
      hpScale: 5.25,
      groups: [
        { enemyId: 'boss', count: 2, intervalMs: 3000 },
        { enemyId: 'armored', count: 11, intervalMs: 960, delayMs: 800 },
        { enemyId: 'swarm', count: 20, intervalMs: 320, delayMs: 850 },
      ],
    },
  ],
};

// === MAP 4: Hẻm Núi Chia Đôi (Biome 2 — Split Branches: Short North + Winding South) ===
const MAP4_NORTH = [
  { x: 0, y: 260 },
  { x: 180, y: 260 },
  { x: 180, y: 125 },
  { x: 660, y: 125 },
  { x: 660, y: 270 },
  { x: 860, y: 270 },
];
const MAP4_SOUTH = [
  { x: 0, y: 260 },
  { x: 180, y: 260 },
  { x: 180, y: 420 },
  { x: 430, y: 420 },
  { x: 430, y: 310 },
  { x: 660, y: 310 },
  { x: 660, y: 270 },
  { x: 860, y: 270 },
];

export const MAP_4: MapConfig = {
  id: 'map_04',
  mapNumber: 4,
  name: 'Hẻm Núi Chia Đôi',
  biome: 'frostpeak',
  biomeName: '2. Đỉnh Băng Giá',
  startingGold: 12,
  width: 860,
  height: 540,
  baseHp: 20,
  waypoints: MAP4_NORTH,
  paths: [MAP4_NORTH, MAP4_SOUTH],
  pathLabels: ['Nhánh Bắc', 'Nhánh Nam'],
  palette: FROST_PALETTE,
  elementalResistance: RESIST_FROST,
  tacticalHint: '1 cổng tách 2 nhánh (Bắc ngắn / Nam dài): đọc kỹ Wave Preview để thủ đúng nhánh.',
  buildSlots: [
    { index: 0, x: 310, y: 195, label: 'Ô 1 (Bắc)' },
    { index: 1, x: 525, y: 195, label: 'Ô 2 (Bắc)' },
    { index: 2, x: 295, y: 345, label: 'Ô 3 (Nam)' },
    { index: 3, x: 535, y: 380, label: 'Ô 4 (Nam)' },
    { index: 4, x: 660, y: 195, label: 'Ô 5 (Giao)' },
    { index: 5, x: 750, y: 345, label: 'Ô 6 (Giao)' },
  ],
  waves: [
    {
      waveNumber: 1,
      title: 'Chia đôi trận địa',
      hpScale: 1.15,
      groups: [
        { enemyId: 'grunt', count: 5, intervalMs: 1100, pathIndex: 0 },
        { enemyId: 'grunt', count: 5, intervalMs: 1100, pathIndex: 1 },
      ],
    },
    {
      waveNumber: 2,
      title: 'Lệch pha 2 nhánh',
      hpScale: 1.3,
      groups: [
        { enemyId: 'swarm', count: 10, intervalMs: 460, pathIndex: 0 },
        { enemyId: 'armored', count: 4, intervalMs: 1500, pathIndex: 1 },
      ],
    },
    {
      waveNumber: 3,
      title: 'Đảo cánh bất ngờ',
      hpScale: 1.45,
      groups: [
        { enemyId: 'armored', count: 4, intervalMs: 1450, pathIndex: 0 },
        { enemyId: 'swarm', count: 12, intervalMs: 420, pathIndex: 1 },
      ],
    },
    {
      waveNumber: 4,
      title: 'Thu hoạch Băng giá',
      hpScale: 1.65,
      groups: [
        { enemyId: 'grunt', count: 4, intervalMs: 950, pathIndex: 0 },
        { enemyId: 'armored', count: 3, intervalMs: 1500, delayMs: 800, pathIndex: 0 },
        { enemyId: 'grunt', count: 4, intervalMs: 950, pathIndex: 1 },
        { enemyId: 'armored', count: 3, intervalMs: 1500, delayMs: 800, pathIndex: 1 },
      ],
    },
    {
      waveNumber: 5,
      title: 'Trùm Nhánh Nam',
      hpScale: 1.85,
      groups: [
        { enemyId: 'swarm', count: 14, intervalMs: 400, pathIndex: 0 },
        { enemyId: 'boss', count: 1, intervalMs: 1000, pathIndex: 1 },
        { enemyId: 'armored', count: 4, intervalMs: 1350, delayMs: 900, pathIndex: 1 },
      ],
    },
    {
      waveNumber: 6,
      title: 'Áp lực song hành',
      hpScale: 2.1,
      groups: [
        { enemyId: 'armored', count: 6, intervalMs: 1250, pathIndex: 0 },
        { enemyId: 'swarm', count: 8, intervalMs: 400, delayMs: 900, pathIndex: 0 },
        { enemyId: 'armored', count: 6, intervalMs: 1250, pathIndex: 1 },
        { enemyId: 'swarm', count: 8, intervalMs: 400, delayMs: 900, pathIndex: 1 },
      ],
    },
    {
      waveNumber: 7,
      title: 'Nhịp thở tiền Boss',
      hpScale: 2.35,
      groups: [
        { enemyId: 'grunt', count: 5, intervalMs: 850, pathIndex: 0 },
        { enemyId: 'armored', count: 3, intervalMs: 1350, delayMs: 800, pathIndex: 0 },
        { enemyId: 'grunt', count: 5, intervalMs: 850, pathIndex: 1 },
        { enemyId: 'armored', count: 3, intervalMs: 1350, delayMs: 800, pathIndex: 1 },
      ],
    },
    {
      waveNumber: 8,
      title: 'Song Trùm Hẻm Núi',
      hpScale: 2.7,
      groups: [
        { enemyId: 'boss', count: 1, intervalMs: 1000, pathIndex: 0 },
        { enemyId: 'swarm', count: 14, intervalMs: 380, delayMs: 800, pathIndex: 0 },
        { enemyId: 'boss', count: 1, intervalMs: 1000, pathIndex: 1 },
        { enemyId: 'armored', count: 6, intervalMs: 1250, delayMs: 900, pathIndex: 1 },
      ],
    },
  ],
};

// === MAP 5: Hai Cổng Tuyết Phủ (Biome 2 — 2 Spawns X-Crossing, 7 Slots) ===
const MAP5_WEST = [
  { x: 0, y: 120 },
  { x: 240, y: 120 },
  { x: 430, y: 270 },
  { x: 640, y: 410 },
  { x: 860, y: 410 },
];
const MAP5_SOUTH = [
  { x: 0, y: 410 },
  { x: 240, y: 410 },
  { x: 430, y: 270 },
  { x: 640, y: 130 },
  { x: 860, y: 130 },
];

export const MAP_5: MapConfig = {
  id: 'map_05',
  mapNumber: 5,
  name: 'Hai Cổng Tuyết Phủ',
  biome: 'frostpeak',
  biomeName: '2. Đỉnh Băng Giá',
  startingGold: 12,
  width: 860,
  height: 540,
  baseHp: 20,
  waypoints: MAP5_WEST,
  paths: [MAP5_WEST, MAP5_SOUTH],
  pathLabels: ['Cổng Bắc', 'Cổng Nam'],
  palette: FROST_PALETTE,
  elementalResistance: RESIST_FROST,
  tacticalHint: '2 cổng giao nhau tạo Ngã tư chữ X ở giữa — 7 ô cho phép kích combo lớn (4 Tộc + 3 Hệ).',
  buildSlots: [
    { index: 0, x: 180, y: 210, label: 'Ô 1' },
    { index: 1, x: 180, y: 330, label: 'Ô 2' },
    { index: 2, x: 430, y: 165, label: 'Ô 3 (Tâm)' },
    { index: 3, x: 430, y: 375, label: 'Ô 4 (Tâm)' },
    { index: 4, x: 540, y: 270, label: 'Ô 5 (Tâm)' },
    { index: 5, x: 705, y: 225, label: 'Ô 6' },
    { index: 6, x: 705, y: 320, label: 'Ô 7' },
  ],
  waves: [
    {
      waveNumber: 1,
      title: 'Hai ngả tiền tiêu',
      hpScale: 1.2,
      groups: [
        { enemyId: 'grunt', count: 6, intervalMs: 1000, pathIndex: 0 },
        { enemyId: 'grunt', count: 6, intervalMs: 1000, pathIndex: 1 },
      ],
    },
    {
      waveNumber: 2,
      title: 'Giao cắt Bầy Đàn',
      hpScale: 1.35,
      groups: [
        { enemyId: 'swarm', count: 10, intervalMs: 440, pathIndex: 0 },
        { enemyId: 'swarm', count: 10, intervalMs: 440, pathIndex: 1 },
      ],
    },
    {
      waveNumber: 3,
      title: 'Thiết giáp hội tụ',
      hpScale: 1.55,
      groups: [
        { enemyId: 'armored', count: 5, intervalMs: 1450, pathIndex: 0 },
        { enemyId: 'armored', count: 5, intervalMs: 1450, pathIndex: 1 },
      ],
    },
    {
      waveNumber: 4,
      title: 'Đan xen hai cánh',
      hpScale: 1.75,
      groups: [
        { enemyId: 'swarm', count: 14, intervalMs: 390, pathIndex: 0 },
        { enemyId: 'armored', count: 6, intervalMs: 1300, pathIndex: 1 },
        { enemyId: 'grunt', count: 6, intervalMs: 850, delayMs: 900, pathIndex: 1 },
      ],
    },
    {
      waveNumber: 5,
      title: 'Đột phá Ngã Tư',
      hpScale: 1.95,
      groups: [
        { enemyId: 'boss', count: 1, intervalMs: 1000, pathIndex: 0 },
        { enemyId: 'grunt', count: 6, intervalMs: 850, delayMs: 800, pathIndex: 0 },
        { enemyId: 'swarm', count: 12, intervalMs: 410, pathIndex: 1 },
        { enemyId: 'armored', count: 4, intervalMs: 1350, delayMs: 900, pathIndex: 1 },
      ],
    },
    {
      waveNumber: 6,
      title: 'Mỏ Vàng Thiết Giáp',
      hpScale: 2.2,
      groups: [
        { enemyId: 'armored', count: 5, intervalMs: 1400, pathIndex: 0 },
        { enemyId: 'armored', count: 5, intervalMs: 1400, pathIndex: 1 },
      ],
    },
    {
      waveNumber: 7,
      title: 'Bão tuyết công thành',
      hpScale: 2.55,
      groups: [
        { enemyId: 'swarm', count: 16, intervalMs: 350, pathIndex: 0 },
        { enemyId: 'armored', count: 6, intervalMs: 1200, delayMs: 900, pathIndex: 0 },
        { enemyId: 'swarm', count: 16, intervalMs: 350, pathIndex: 1 },
        { enemyId: 'armored', count: 6, intervalMs: 1200, delayMs: 900, pathIndex: 1 },
      ],
    },
    {
      waveNumber: 8,
      title: 'Song Trùm Chữ X',
      hpScale: 2.95,
      groups: [
        { enemyId: 'boss', count: 1, intervalMs: 1000, pathIndex: 0 },
        { enemyId: 'armored', count: 6, intervalMs: 1200, delayMs: 900, pathIndex: 0 },
        { enemyId: 'boss', count: 1, intervalMs: 1000, delayMs: 2000, pathIndex: 1 },
        { enemyId: 'swarm', count: 16, intervalMs: 360, delayMs: 600, pathIndex: 1 },
      ],
    },
  ],
};

// === MAP 6: Đỉnh Phong Bão Tuyết (Biome 2 Exam — Parallel Dual Lanes merging late, 7 Slots, 9 Waves) ===
const MAP6_LANE_A = [
  { x: 0, y: 125 },
  { x: 640, y: 125 },
  { x: 640, y: 270 },
  { x: 860, y: 270 },
];
const MAP6_LANE_B = [
  { x: 0, y: 415 },
  { x: 640, y: 415 },
  { x: 640, y: 270 },
  { x: 860, y: 270 },
];

export const MAP_6: MapConfig = {
  id: 'map_06',
  mapNumber: 6,
  name: 'Đỉnh Phong Bão Tuyết',
  biome: 'frostpeak',
  biomeName: '2. Đỉnh Băng Giá',
  startingGold: 12,
  width: 860,
  height: 540,
  baseHp: 20,
  waypoints: MAP6_LANE_A,
  paths: [MAP6_LANE_A, MAP6_LANE_B],
  pathLabels: ['Lane A (Bắc)', 'Lane B (Nam)'],
  palette: FROST_PALETTE,
  elementalResistance: RESIST_FROST,
  tacticalHint: 'Thi tốt nghiệp Biome 2: 2 làn chạy song song rất dài trước khi gộp — phải chia lực thủ độc lập 2 cánh.',
  buildSlots: [
    { index: 0, x: 200, y: 200, label: 'Ô 1 (A)' },
    { index: 1, x: 400, y: 200, label: 'Ô 2 (A)' },
    { index: 2, x: 560, y: 200, label: 'Ô 3 (A)' },
    { index: 3, x: 200, y: 340, label: 'Ô 4 (B)' },
    { index: 4, x: 400, y: 340, label: 'Ô 5 (B)' },
    { index: 5, x: 560, y: 340, label: 'Ô 6 (B)' },
    { index: 6, x: 740, y: 200, label: 'Ô 7 (Chốt)' },
  ],
  waves: [
    {
      waveNumber: 1,
      title: 'Dàn trận song song',
      hpScale: 1.25,
      groups: [
        { enemyId: 'grunt', count: 6, intervalMs: 980, pathIndex: 0 },
        { enemyId: 'grunt', count: 6, intervalMs: 980, pathIndex: 1 },
      ],
    },
    {
      waveNumber: 2,
      title: 'Thăm dò hai cánh',
      hpScale: 1.45,
      groups: [
        { enemyId: 'swarm', count: 10, intervalMs: 440, pathIndex: 0 },
        { enemyId: 'armored', count: 4, intervalMs: 1450, pathIndex: 1 },
      ],
    },
    {
      waveNumber: 3,
      title: 'Ép cánh A',
      hpScale: 1.65,
      groups: [
        { enemyId: 'swarm', count: 16, intervalMs: 360, pathIndex: 0 },
        { enemyId: 'armored', count: 4, intervalMs: 1350, delayMs: 900, pathIndex: 0 },
        { enemyId: 'grunt', count: 6, intervalMs: 950, pathIndex: 1 },
      ],
    },
    {
      waveNumber: 4,
      title: 'Ép cánh B',
      hpScale: 1.85,
      groups: [
        { enemyId: 'grunt', count: 6, intervalMs: 950, pathIndex: 0 },
        { enemyId: 'armored', count: 8, intervalMs: 1200, pathIndex: 1 },
        { enemyId: 'swarm', count: 10, intervalMs: 400, delayMs: 900, pathIndex: 1 },
      ],
    },
    {
      waveNumber: 5,
      title: 'Trùm lệch cánh',
      hpScale: 2.1,
      groups: [
        { enemyId: 'boss', count: 1, intervalMs: 1000, pathIndex: 0 },
        { enemyId: 'swarm', count: 18, intervalMs: 350, pathIndex: 1 },
      ],
    },
    {
      waveNumber: 6,
      title: 'Nhịp thở & Xoay bậc 3g',
      hpScale: 2.3,
      groups: [
        { enemyId: 'armored', count: 5, intervalMs: 1400, pathIndex: 0 },
        { enemyId: 'armored', count: 5, intervalMs: 1400, pathIndex: 1 },
      ],
    },
    {
      waveNumber: 7,
      title: 'Tổng lực hai tuyến',
      hpScale: 2.6,
      groups: [
        { enemyId: 'armored', count: 7, intervalMs: 1200, pathIndex: 0 },
        { enemyId: 'swarm', count: 12, intervalMs: 370, delayMs: 900, pathIndex: 0 },
        { enemyId: 'armored', count: 7, intervalMs: 1200, pathIndex: 1 },
        { enemyId: 'swarm', count: 12, intervalMs: 370, delayMs: 900, pathIndex: 1 },
      ],
    },
    {
      waveNumber: 8,
      title: 'Bão cận đỉnh',
      hpScale: 2.9,
      groups: [
        { enemyId: 'boss', count: 1, intervalMs: 1000, pathIndex: 0 },
        { enemyId: 'grunt', count: 8, intervalMs: 750, delayMs: 800, pathIndex: 0 },
        { enemyId: 'armored', count: 10, intervalMs: 1100, pathIndex: 1 },
      ],
    },
    {
      waveNumber: 9,
      title: 'Song Trùm Bão Tuyết',
      hpScale: 3.25,
      groups: [
        { enemyId: 'boss', count: 1, intervalMs: 1000, pathIndex: 0 },
        { enemyId: 'armored', count: 6, intervalMs: 1150, delayMs: 800, pathIndex: 0 },
        { enemyId: 'boss', count: 1, intervalMs: 1000, pathIndex: 1 },
        { enemyId: 'swarm', count: 16, intervalMs: 340, delayMs: 800, pathIndex: 1 },
      ],
    },
  ],
};

// === MAP 7: Lò Rèn Chật Hẹp (Biome 3 — 5 Slots ONLY, Compact Z-path, 9 Waves) ===
const MAP7_PATH = [
  { x: 0, y: 145 },
  { x: 560, y: 145 },
  { x: 300, y: 390 },
  { x: 860, y: 390 },
];

export const MAP_7: MapConfig = {
  id: 'map_07',
  mapNumber: 7,
  name: 'Lò Rèn Chật Hẹp',
  biome: 'magma',
  biomeName: '3. Hầm Mỏ Dung Nham',
  startingGold: 14,
  width: 860,
  height: 540,
  baseHp: 20,
  waypoints: MAP7_PATH,
  paths: [MAP7_PATH],
  pathLabels: ['Hầm Lò Rèn'],
  palette: MAGMA_PALETTE,
  elementalResistance: RESIST_PYRO,
  tacticalHint: 'Chỉ có 5 ô Hero! Hãy tích mốc 10g–30g ăn lãi và roll mạnh để ghép chủ lực 2★–3★ sớm.',
  buildSlots: [
    { index: 0, x: 245, y: 220, label: 'Ô 1' },
    { index: 1, x: 430, y: 220, label: 'Ô 2' },
    { index: 2, x: 385, y: 315, label: 'Ô 3' },
    { index: 3, x: 545, y: 315, label: 'Ô 4' },
    { index: 4, x: 700, y: 315, label: 'Ô 5' },
  ],
  waves: [
    { waveNumber: 1, title: 'Nung lò', hpScale: 1.3, groups: [{ enemyId: 'grunt', count: 8, intervalMs: 950 }] },
    {
      waveNumber: 2,
      title: 'Tia lửa nhanh',
      hpScale: 1.5,
      groups: [
        { enemyId: 'swarm', count: 12, intervalMs: 420 },
        { enemyId: 'grunt', count: 4, intervalMs: 900, delayMs: 900 },
      ],
    },
    {
      waveNumber: 3,
      title: 'Lớp vỏ Magma',
      hpScale: 1.75,
      groups: [
        { enemyId: 'armored', count: 6, intervalMs: 1300 },
        { enemyId: 'grunt', count: 6, intervalMs: 850, delayMs: 900 },
      ],
    },
    { waveNumber: 4, title: 'Đàn Quái Dung Nham', hpScale: 2.0, groups: [{ enemyId: 'swarm', count: 20, intervalMs: 340 }] },
    {
      waveNumber: 5,
      title: 'Trùm Hầm Lò',
      hpScale: 2.25,
      groups: [
        { enemyId: 'boss', count: 1, intervalMs: 1000 },
        { enemyId: 'swarm', count: 8, intervalMs: 400, delayMs: 800 },
        { enemyId: 'armored', count: 4, intervalMs: 1300, delayMs: 800 },
      ],
    },
    { waveNumber: 6, title: 'Thu hoạch & Ghép 3★', hpScale: 2.45, groups: [{ enemyId: 'armored', count: 7, intervalMs: 1350 }] },
    {
      waveNumber: 7,
      title: 'Cơn bão tro tàn',
      hpScale: 2.8,
      groups: [
        { enemyId: 'swarm', count: 18, intervalMs: 340 },
        { enemyId: 'armored', count: 8, intervalMs: 1150, delayMs: 900 },
      ],
    },
    {
      waveNumber: 8,
      title: 'Áp lực thiết giáp',
      hpScale: 3.15,
      groups: [
        { enemyId: 'boss', count: 1, intervalMs: 1000 },
        { enemyId: 'armored', count: 10, intervalMs: 1100, delayMs: 800 },
      ],
    },
    {
      waveNumber: 9,
      title: 'Song Trùm Lò Rèn',
      hpScale: 3.55,
      groups: [
        { enemyId: 'boss', count: 2, intervalMs: 3000 },
        { enemyId: 'swarm', count: 18, intervalMs: 330, delayMs: 1000 },
        { enemyId: 'armored', count: 6, intervalMs: 1100, delayMs: 900 },
      ],
    },
  ],
};

// === MAP 8: Cầu Dung Nham Cổ (Biome 3 — 5 Slots incl. 1 Forge Slot +20% AS) ===
const MAP8_PATH = [
  { x: 0, y: 270 },
  { x: 220, y: 270 },
  { x: 220, y: 120 },
  { x: 640, y: 120 },
  { x: 640, y: 410 },
  { x: 380, y: 410 },
  { x: 380, y: 290 },
  { x: 860, y: 290 },
];

export const MAP_8: MapConfig = {
  id: 'map_08',
  mapNumber: 8,
  name: 'Cầu Dung Nham Cổ',
  biome: 'magma',
  biomeName: '3. Hầm Mỏ Dung Nham',
  startingGold: 14,
  width: 860,
  height: 540,
  baseHp: 20,
  waypoints: MAP8_PATH,
  paths: [MAP8_PATH],
  pathLabels: ['Cầu Dung Nham'],
  palette: MAGMA_PALETTE,
  elementalResistance: RESIST_PYRO,
  tacticalHint: 'Ô 3 ở trung tâm là Ô Lò Rèn (+20% Tốc đánh) — cân nhắc đặt sớm hay giữ chỗ cho carry 2★/3★!',
  buildSlots: [
    { index: 0, x: 145, y: 195, label: 'Ô 1' },
    { index: 1, x: 315, y: 200, label: 'Ô 2' },
    { index: 2, x: 515, y: 205, label: 'Ô 3 (Lò Rèn)', boost: BOOST_ATTACK_SPEED },
    { index: 3, x: 515, y: 350, label: 'Ô 4' },
    { index: 4, x: 745, y: 215, label: 'Ô 5' },
  ],
  waves: [
    { waveNumber: 1, title: 'Mở màn Dung Nham', hpScale: 1.35, groups: [{ enemyId: 'grunt', count: 9, intervalMs: 920 }] },
    {
      waveNumber: 2,
      title: 'Tràn cầu',
      hpScale: 1.55,
      groups: [
        { enemyId: 'grunt', count: 6, intervalMs: 850 },
        { enemyId: 'swarm', count: 14, intervalMs: 400, delayMs: 900 },
      ],
    },
    { waveNumber: 3, title: 'Đoàn Giáp Nóng', hpScale: 1.8, groups: [{ enemyId: 'armored', count: 8, intervalMs: 1200 }] },
    { waveNumber: 4, title: 'Bầy Tia Lửa', hpScale: 2.1, groups: [{ enemyId: 'swarm', count: 22, intervalMs: 320 }] },
    {
      waveNumber: 5,
      title: 'Chúa Tể Cầu Đá',
      hpScale: 2.4,
      groups: [
        { enemyId: 'boss', count: 1, intervalMs: 1000 },
        { enemyId: 'swarm', count: 12, intervalMs: 360, delayMs: 800 },
      ],
    },
    { waveNumber: 6, title: 'Kho Báu Hầm Mỏ', hpScale: 2.65, groups: [{ enemyId: 'armored', count: 9, intervalMs: 1250 }] },
    {
      waveNumber: 7,
      title: 'Sóng nhiệt dồn dập',
      hpScale: 3.05,
      groups: [
        { enemyId: 'swarm', count: 16, intervalMs: 340 },
        { enemyId: 'armored', count: 9, intervalMs: 1100, delayMs: 900 },
      ],
    },
    { waveNumber: 8, title: 'Song Vệ Thần', hpScale: 3.45, groups: [{ enemyId: 'boss', count: 2, intervalMs: 5000 }] },
    {
      waveNumber: 9,
      title: 'Cầu Lửa Chung Cuộc',
      hpScale: 3.85,
      groups: [
        { enemyId: 'boss', count: 2, intervalMs: 3400 },
        { enemyId: 'armored', count: 8, intervalMs: 1050, delayMs: 900 },
        { enemyId: 'swarm', count: 20, intervalMs: 320, delayMs: 1000 },
      ],
    },
  ],
};

// === MAP 9: Ngã Ba Địa Ngục (Biome 3 Exam — 2 Fast Spawns into Funnel, 6 Slots + 2 Boosts, 10 Waves) ===
const MAP9_TOP = [
  { x: 0, y: 115 },
  { x: 350, y: 115 },
  { x: 430, y: 270 },
  { x: 860, y: 270 },
];
const MAP9_BOT = [
  { x: 0, y: 425 },
  { x: 350, y: 425 },
  { x: 430, y: 270 },
  { x: 860, y: 270 },
];

export const MAP_9: MapConfig = {
  id: 'map_09',
  mapNumber: 9,
  name: 'Ngã Ba Địa Ngục',
  biome: 'magma',
  biomeName: '3. Hầm Mỏ Dung Nham',
  startingGold: 15,
  width: 860,
  height: 540,
  baseHp: 20,
  waypoints: MAP9_TOP,
  paths: [MAP9_TOP, MAP9_BOT],
  pathLabels: ['Cổng Trên', 'Cổng Dưới'],
  palette: MAGMA_PALETTE,
  elementalResistance: RESIST_PYRO,
  tacticalHint: 'Thi tốt nghiệp Biome 3: Phễu ngắn 2 cổng — tận dụng Ô Lò Rèn (+20% AS) ở phễu và Ô Tầm xa (+15% RNG)!',
  buildSlots: [
    { index: 0, x: 225, y: 195, label: 'Ô 1' },
    { index: 1, x: 225, y: 345, label: 'Ô 2' },
    { index: 2, x: 485, y: 190, label: 'Ô 3 (Lò Rèn)', boost: BOOST_ATTACK_SPEED },
    { index: 3, x: 485, y: 350, label: 'Ô 4' },
    { index: 4, x: 655, y: 190, label: 'Ô 5 (Đài Cao)', boost: BOOST_RANGE },
    { index: 5, x: 655, y: 350, label: 'Ô 6' },
  ],
  waves: [
    {
      waveNumber: 1,
      title: 'Khơi mào Ngã Ba',
      hpScale: 1.4,
      groups: [
        { enemyId: 'grunt', count: 6, intervalMs: 920, pathIndex: 0 },
        { enemyId: 'grunt', count: 6, intervalMs: 920, pathIndex: 1 },
      ],
    },
    {
      waveNumber: 2,
      title: 'Xung kích phễu ngắn',
      hpScale: 1.65,
      groups: [
        { enemyId: 'swarm', count: 12, intervalMs: 400, pathIndex: 0 },
        { enemyId: 'swarm', count: 12, intervalMs: 400, pathIndex: 1 },
      ],
    },
    {
      waveNumber: 3,
      title: 'Thiết giáp vs Tốc độ',
      hpScale: 1.95,
      groups: [
        { enemyId: 'armored', count: 8, intervalMs: 1180, pathIndex: 0 },
        { enemyId: 'swarm', count: 16, intervalMs: 360, pathIndex: 1 },
      ],
    },
    {
      waveNumber: 4,
      title: 'Đổi cánh',
      hpScale: 2.25,
      groups: [
        { enemyId: 'swarm', count: 16, intervalMs: 350, pathIndex: 0 },
        { enemyId: 'armored', count: 8, intervalMs: 1150, pathIndex: 1 },
      ],
    },
    {
      waveNumber: 5,
      title: 'Nhịp thở & Thu hoạch',
      hpScale: 2.5,
      groups: [
        { enemyId: 'armored', count: 5, intervalMs: 1300, pathIndex: 0 },
        { enemyId: 'armored', count: 5, intervalMs: 1300, pathIndex: 1 },
      ],
    },
    {
      waveNumber: 6,
      title: 'Trùm Ngã Ba',
      hpScale: 2.85,
      groups: [
        { enemyId: 'boss', count: 1, intervalMs: 1000, pathIndex: 0 },
        { enemyId: 'armored', count: 6, intervalMs: 1150, delayMs: 800, pathIndex: 0 },
        { enemyId: 'swarm', count: 16, intervalMs: 350, pathIndex: 1 },
      ],
    },
    {
      waveNumber: 7,
      title: 'Cơ hội bậc 3g',
      hpScale: 3.1,
      groups: [
        { enemyId: 'grunt', count: 7, intervalMs: 800, pathIndex: 0 },
        { enemyId: 'armored', count: 3, intervalMs: 1200, delayMs: 800, pathIndex: 0 },
        { enemyId: 'grunt', count: 7, intervalMs: 800, pathIndex: 1 },
        { enemyId: 'armored', count: 3, intervalMs: 1200, delayMs: 800, pathIndex: 1 },
      ],
    },
    {
      waveNumber: 8,
      title: 'Vây hãm Dung Nham',
      hpScale: 3.45,
      groups: [
        { enemyId: 'swarm', count: 18, intervalMs: 330, pathIndex: 0 },
        { enemyId: 'armored', count: 7, intervalMs: 1100, delayMs: 800, pathIndex: 0 },
        { enemyId: 'armored', count: 7, intervalMs: 1100, pathIndex: 1 },
        { enemyId: 'swarm', count: 18, intervalMs: 330, delayMs: 800, pathIndex: 1 },
      ],
    },
    {
      waveNumber: 9,
      title: 'Song Trùm phễu tử',
      hpScale: 3.8,
      groups: [
        { enemyId: 'boss', count: 1, intervalMs: 1000, pathIndex: 0 },
        { enemyId: 'boss', count: 1, intervalMs: 1000, pathIndex: 1 },
        { enemyId: 'grunt', count: 10, intervalMs: 700, delayMs: 900, pathIndex: 0 },
      ],
    },
    {
      waveNumber: 10,
      title: 'Tam Trùm Địa Ngục',
      hpScale: 4.2,
      groups: [
        { enemyId: 'boss', count: 1, intervalMs: 1000, pathIndex: 0 },
        { enemyId: 'armored', count: 8, intervalMs: 1050, delayMs: 800, pathIndex: 0 },
        { enemyId: 'boss', count: 1, intervalMs: 1000, pathIndex: 1 },
        { enemyId: 'swarm', count: 20, intervalMs: 320, delayMs: 700, pathIndex: 1 },
        { enemyId: 'boss', count: 1, intervalMs: 1000, delayMs: 4000, pathIndex: 0 },
      ],
    },
  ],
};

// === MAP 10: Thành Cổ Sấm Sét (Biome 4 Grand Finale — 2 Mirrored Arcs, 8 Slots + +15% DMG, 12 Waves) ===
const MAP10_LEFT = [
  { x: 0, y: 100 },
  { x: 310, y: 100 },
  { x: 310, y: 205 },
  { x: 560, y: 205 },
  { x: 640, y: 270 },
  { x: 860, y: 270 },
];
const MAP10_RIGHT = [
  { x: 0, y: 440 },
  { x: 310, y: 440 },
  { x: 310, y: 335 },
  { x: 560, y: 335 },
  { x: 640, y: 270 },
  { x: 860, y: 270 },
];

export const MAP_10: MapConfig = {
  id: 'map_10',
  mapNumber: 10,
  name: 'Thành Cổ Sấm Sét',
  biome: 'citadel',
  biomeName: '4. Thành Cổ Sấm Sét',
  startingGold: 16,
  width: 860,
  height: 540,
  baseHp: 20,
  waypoints: MAP10_LEFT,
  paths: [MAP10_LEFT, MAP10_RIGHT],
  pathLabels: ['Cánh Trái', 'Cánh Phải'],
  palette: CITADEL_PALETTE,
  elementalResistance: RESIST_VOLT,
  tacticalHint: 'Trận chung kết: 8 ô cho phép kích mốc đỉnh (4 Tộc + 3 Hệ) cùng Ô Thánh Điện (+15% DMG) ở trung tâm!',
  buildSlots: [
    { index: 0, x: 185, y: 175, label: 'Ô 1 (Trái)' },
    { index: 1, x: 425, y: 130, label: 'Ô 2 (Trái)' },
    { index: 2, x: 430, y: 270, label: 'Ô 3 (Giữa)' },
    { index: 3, x: 185, y: 365, label: 'Ô 4 (Phải)' },
    { index: 4, x: 425, y: 410, label: 'Ô 5 (Phải)' },
    { index: 5, x: 645, y: 185, label: 'Ô 6 (Cổng)' },
    { index: 6, x: 565, y: 270, label: 'Ô 7 (Thánh Điện)', boost: BOOST_DAMAGE },
    { index: 7, x: 645, y: 355, label: 'Ô 8 (Cổng)' },
  ],
  waves: [
    {
      waveNumber: 1,
      title: 'Khởi tranh Thành Cổ',
      hpScale: 1.45,
      groups: [
        { enemyId: 'grunt', count: 7, intervalMs: 900, pathIndex: 0 },
        { enemyId: 'grunt', count: 7, intervalMs: 900, pathIndex: 1 },
      ],
    },
    {
      waveNumber: 2,
      title: 'Hai cánh xung kích',
      hpScale: 1.7,
      groups: [
        { enemyId: 'swarm', count: 12, intervalMs: 400, pathIndex: 0 },
        { enemyId: 'grunt', count: 6, intervalMs: 850, delayMs: 800, pathIndex: 0 },
        { enemyId: 'swarm', count: 12, intervalMs: 400, pathIndex: 1 },
        { enemyId: 'grunt', count: 6, intervalMs: 850, delayMs: 800, pathIndex: 1 },
      ],
    },
    {
      waveNumber: 3,
      title: 'Kiểm tra hai cánh I',
      hpScale: 2.0,
      groups: [
        { enemyId: 'armored', count: 7, intervalMs: 1200, pathIndex: 0 },
        { enemyId: 'swarm', count: 16, intervalMs: 360, pathIndex: 1 },
      ],
    },
    {
      waveNumber: 4,
      title: 'Kiểm tra hai cánh II',
      hpScale: 2.35,
      groups: [
        { enemyId: 'swarm', count: 16, intervalMs: 350, pathIndex: 0 },
        { enemyId: 'armored', count: 8, intervalMs: 1150, pathIndex: 1 },
      ],
    },
    {
      waveNumber: 5,
      title: 'Nhịp thở I — Thu hoạch',
      hpScale: 2.55,
      groups: [
        { enemyId: 'armored', count: 6, intervalMs: 1250, pathIndex: 0 },
        { enemyId: 'armored', count: 6, intervalMs: 1250, pathIndex: 1 },
      ],
    },
    {
      waveNumber: 6,
      title: 'Cao trào I — Trùm Cánh Trái',
      hpScale: 2.95,
      groups: [
        { enemyId: 'boss', count: 1, intervalMs: 1000, pathIndex: 0 },
        { enemyId: 'swarm', count: 14, intervalMs: 360, delayMs: 700, pathIndex: 0 },
        { enemyId: 'armored', count: 8, intervalMs: 1150, pathIndex: 1 },
      ],
    },
    {
      waveNumber: 7,
      title: 'Nhịp thở II — Săn bậc 3g',
      hpScale: 3.15,
      groups: [
        { enemyId: 'grunt', count: 8, intervalMs: 800, pathIndex: 0 },
        { enemyId: 'armored', count: 4, intervalMs: 1200, delayMs: 700, pathIndex: 0 },
        { enemyId: 'grunt', count: 8, intervalMs: 800, pathIndex: 1 },
        { enemyId: 'armored', count: 4, intervalMs: 1200, delayMs: 700, pathIndex: 1 },
      ],
    },
    {
      waveNumber: 8,
      title: 'Công thành đợt I',
      hpScale: 3.55,
      groups: [
        { enemyId: 'swarm', count: 20, intervalMs: 330, pathIndex: 0 },
        { enemyId: 'armored', count: 10, intervalMs: 1050, pathIndex: 1 },
      ],
    },
    {
      waveNumber: 9,
      title: 'Công thành đợt II',
      hpScale: 3.95,
      groups: [
        { enemyId: 'armored', count: 10, intervalMs: 1050, pathIndex: 0 },
        { enemyId: 'swarm', count: 20, intervalMs: 320, pathIndex: 1 },
      ],
    },
    {
      waveNumber: 10,
      title: 'Cao trào II — Song Trùm',
      hpScale: 4.35,
      groups: [
        { enemyId: 'boss', count: 1, intervalMs: 1000, pathIndex: 0 },
        { enemyId: 'armored', count: 8, intervalMs: 1100, delayMs: 800, pathIndex: 0 },
        { enemyId: 'boss', count: 1, intervalMs: 1000, pathIndex: 1 },
        { enemyId: 'swarm', count: 18, intervalMs: 330, delayMs: 700, pathIndex: 1 },
      ],
    },
    {
      waveNumber: 11,
      title: 'Nhịp thở cuối — Chốt 3★',
      hpScale: 4.5,
      groups: [
        { enemyId: 'armored', count: 6, intervalMs: 1200, pathIndex: 0 },
        { enemyId: 'armored', count: 6, intervalMs: 1200, pathIndex: 1 },
      ],
    },
    {
      waveNumber: 12,
      title: 'ĐẠI CHUNG KẾT — TAM TRÙM',
      hpScale: 5.0,
      groups: [
        { enemyId: 'boss', count: 1, intervalMs: 1000, pathIndex: 0 },
        { enemyId: 'armored', count: 5, intervalMs: 1050, delayMs: 600, pathIndex: 0 },
        { enemyId: 'swarm', count: 12, intervalMs: 320, delayMs: 900, pathIndex: 0 },
        { enemyId: 'boss', count: 1, intervalMs: 1000, delayMs: 3000, pathIndex: 1 },
        { enemyId: 'armored', count: 5, intervalMs: 1050, delayMs: 600, pathIndex: 1 },
        { enemyId: 'swarm', count: 12, intervalMs: 320, delayMs: 900, pathIndex: 1 },
        { enemyId: 'boss', count: 1, intervalMs: 1000, delayMs: 7000, pathIndex: 0 },
      ],
    },
  ],
};

export const ALL_MAPS: MapConfig[] = [
  MAP_1,
  MAP_2,
  MAP_3,
  MAP_4,
  MAP_5,
  MAP_6,
  MAP_7,
  MAP_8,
  MAP_9,
  MAP_10,
];

export const MAP_BY_ID: Record<string, MapConfig> = Object.fromEntries(
  ALL_MAPS.map((m) => [m.id, m]),
);

export function getMapByNumber(mapNumber: number): MapConfig | undefined {
  return ALL_MAPS.find((m) => m.mapNumber === mapNumber);
}
