import type { SetCardRow } from "./sets";

/** Printed order on the official card list; anything else follows. */
const RARITY_ORDER = ["L", "SEC", "SR", "R", "UC", "C", "P", "SP"];

/** "OP18-021-P1" → "OP18-021". DON!! ids share no number and stay as they are. */
export function baseNumber(id: string): string {
  if (/^DON/i.test(id)) return id;
  return id.match(/^[A-Z]{1,4}\d{0,2}-\d{3}/i)?.[0] || id;
}

export type SetTableRow = SetCardRow & {
  /** Other printings of the same card number (alternate art, reprints). */
  otherPrintings: number;
};

/** One row per card number; other printings are counted on the row. */
export function setTableRows(cards: SetCardRow[]): SetTableRow[] {
  const rows = new Map<string, SetTableRow>();
  for (const card of cards) {
    const key = baseNumber(card.id);
    const row = rows.get(key);
    if (row) row.otherPrintings += 1;
    else rows.set(key, { ...card, otherPrintings: 0 });
  }
  return [...rows.values()];
}

/**
 * Numbers below the highest revealed one that have no card yet ("EB06-002").
 * It says nothing about numbers above it: the full count is only known from the official list.
 */
export function unrevealedNumbers(rows: SetCardRow[]): string[] {
  const nums = rows.map((r) => r.id.match(/^([A-Z]+\d+)-(\d{3})$/)).filter((m): m is RegExpMatchArray => Boolean(m));
  if (!nums.length) return [];
  const have = new Set(nums.map((m) => Number(m[2])));
  return Array.from({ length: Math.max(...have) }, (_, i) => i + 1)
    .filter((n) => !have.has(n))
    .map((n) => `${nums[0][1]}-${String(n).padStart(3, "0")}`);
}

export function rarityCounts(rows: SetCardRow[]): Array<{ rarity: string; count: number }> {
  const counts = new Map<string, number>();
  for (const r of rows) if (r.rarity) counts.set(r.rarity, (counts.get(r.rarity) || 0) + 1);
  const rank = (x: string) => (RARITY_ORDER.includes(x) ? RARITY_ORDER.indexOf(x) : RARITY_ORDER.length);
  return [...counts.entries()]
    .map(([rarity, count]) => ({ rarity, count }))
    .sort((a, b) => rank(a.rarity) - rank(b.rarity));
}
