import setIndex from "@/generated/set-index.json";

export type SetCardRow = {
  id: string;
  name: string;
  /** English name (omitted when the same as `name`). */
  en?: string;
  /** Pre-release leak not yet on the official cardlist. */
  unconfirmed?: boolean;
  /** Only on the base printing of a number. */
  rarity?: string;
  type?: string;
  colors?: string[];
  /** Life for leaders, cost for everything else. */
  cost?: number;
  power?: number;
};

export type SetIndexEntry = {
  code: string;
  /** Card numbers. Alternate arts share their base number and are not counted. */
  count: number;
  cards: SetCardRow[];
};

const SETS = (Array.isArray(setIndex) ? setIndex : []) as SetIndexEntry[];

export function allSets(): SetIndexEntry[] {
  return SETS;
}

export function getSet(code: string): SetIndexEntry | null {
  const needle = String(code || "").trim().toUpperCase();
  if (!needle) return null;
  return SETS.find((s) => s.code === needle) || null;
}

export function setLabel(code: string): string {
  const c = String(code || "").toUpperCase();
  if (c === "P") return "P 宣傳卡";
  if (c === "DON") return "DON!!";
  const n = c.match(/^(OP|EB|ST|PRB|PEB)(\d+)$/);
  if (n) return `${n[1]}-${n[2]}`;
  return c;
}

/** English set label (Traditional label is `setLabel`). */
export function setLabelEn(code: string): string {
  const c = String(code || "").toUpperCase();
  if (c === "P") return "Promo (P)";
  return setLabel(c);
}
