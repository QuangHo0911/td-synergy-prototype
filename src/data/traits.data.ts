import type { TraitConfig, TraitId } from '../core/types';

export const TRAITS: TraitConfig[] = [
  // === 3 ORIGINS (Tộc) ===
  {
    id: 'pyro',
    kind: 'origin',
    name: 'Hỏa Tộc',
    shortTag: 'Hỏa',
    color: '#ef4444',
    thresholds: [
      { count: 2, summary: 'Đòn đánh Hỏa gây Thiêu đốt (6 dmg/s trong 3s).' },
      { count: 4, summary: 'Quái chết khi đang cháy sẽ phát nổ (45 dmg phép AoE).' },
    ],
  },
  {
    id: 'frost',
    kind: 'origin',
    name: 'Băng Tộc',
    shortTag: 'Băng',
    color: '#38bdf8',
    thresholds: [
      { count: 2, summary: 'Đòn đánh Băng làm chậm 20% tốc độ trong 2s.' },
      { count: 4, summary: 'Mỗi 4 đòn Băng đóng băng 1.2s (+20% sát thương nhận vào).' },
    ],
  },
  {
    id: 'volt',
    kind: 'origin',
    name: 'Lôi Tộc',
    shortTag: 'Lôi',
    color: '#facc15',
    thresholds: [
      { count: 2, summary: 'Hero Lôi nhận +20% tốc độ đánh.' },
      { count: 4, summary: 'Mỗi 3 đòn đánh phóng Sét lan sang 3 quái (65% dmg).' },
    ],
  },

  // === 4 CLASSES (Hệ) ===
  {
    id: 'marksman',
    kind: 'class',
    name: 'Xạ Thủ',
    shortTag: 'Xạ Thủ',
    color: '#fb923c',
    thresholds: [
      { count: 2, summary: '+15% tầm đánh & +20% tỉ lệ chí mạng (160% dmg).' },
      { count: 3, summary: 'Chí mạng gây 200% sát thương và xuyên 30% giáp.' },
    ],
  },
  {
    id: 'mage',
    kind: 'class',
    name: 'Pháp Sư',
    shortTag: 'Pháp Sư',
    color: '#c084fc',
    thresholds: [
      { count: 2, summary: 'Pháp Sư nhận +20% sát thương phép (bỏ qua giáp vật lý).' },
      { count: 3, summary: '+35% sát thương phép & +25% bán kính vùng nổ.' },
    ],
  },
  {
    id: 'artillery',
    kind: 'class',
    name: 'Pháo Thủ',
    shortTag: 'Pháo Thủ',
    color: '#f97316',
    thresholds: [
      { count: 2, summary: 'Tăng +15% sát thương lan (Splash AoE).' },
      { count: 3, summary: '+30% bán kính nổ & mỗi 3 phát gây choáng 0.4s.' },
    ],
  },
  {
    id: 'warden',
    kind: 'class',
    name: 'Hộ Vệ',
    shortTag: 'Hộ Vệ',
    color: '#34d399',
    thresholds: [
      { count: 2, summary: 'Hào quang giảm 25% giáp của quái trong tầm Hộ Vệ.' },
      { count: 3, summary: 'Mỗi 5s tạo xung kích trói chân (Root) quái trong tầm 1.5s.' },
    ],
  },
];

export const TRAIT_MAP: Record<TraitId, TraitConfig> = Object.fromEntries(
  TRAITS.map((t) => [t.id, t]),
) as Record<TraitId, TraitConfig>;
