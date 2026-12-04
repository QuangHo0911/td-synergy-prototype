import type { HeroInstance, StarLevel } from '../core/types';

export interface MergeResult {
  merged: boolean;
  events: { hero: HeroInstance; newStar: StarLevel }[];
}

/**
 * Checks whether buying 1 more 1-star copy of `heroId` will immediately trigger a merge
 * (meaning the player can buy it even if the bench is full, just like TFT).
 */
export function wouldBuyTriggerMerge(
  heroId: string,
  board: (HeroInstance | null)[],
  bench: (HeroInstance | null)[],
): boolean {
  let count1Star = 0;
  for (const h of board) {
    if (h && h.heroId === heroId && h.star === 1) count1Star++;
  }
  for (const h of bench) {
    if (h && h.heroId === heroId && h.star === 1) count1Star++;
  }
  return count1Star >= 2;
}

/**
 * Automatically merges any 3 matching copies of the same heroId & star level (1->2, 2->3).
 * Priority for surviving hero location:
 *   1. Already on the board (lowest slot index) -> upgrades IN PLACE without moving!
 *   2. On the bench (lowest bench index).
 */
export function resolveAutoMerges(
  board: (HeroInstance | null)[],
  bench: (HeroInstance | null)[],
): MergeResult {
  const events: { hero: HeroInstance; newStar: StarLevel }[] = [];
  let anyMerged = true;

  while (anyMerged) {
    anyMerged = false;

    const groups = new Map<string, HeroInstance[]>();
    const collect = (list: (HeroInstance | null)[]) => {
      for (const h of list) {
        if (!h || h.star >= 3) continue;
        const key = `${h.heroId}:${h.star}`;
        const arr = groups.get(key) ?? [];
        arr.push(h);
        groups.set(key, arr);
      }
    };

    // Collect board first so board heroes naturally take priority as the anchor
    collect(board);
    collect(bench);

    for (const copies of groups.values()) {
      if (copies.length < 3) continue;

      const anchor = copies[0];
      const consumed = copies.slice(1, 3);

      // Remove the 2 consumed copies from their slots
      for (const c of consumed) {
        if (c.location === 'board') {
          board[c.slotIndex] = null;
        } else {
          bench[c.slotIndex] = null;
        }
      }

      anchor.star = (anchor.star + 1) as StarLevel;
      events.push({ hero: anchor, newStar: anchor.star });
      anyMerged = true;
      break; // restart loop to handle cascading 1★ -> 2★ -> 3★ merges
    }
  }

  return { merged: events.length > 0, events };
}
