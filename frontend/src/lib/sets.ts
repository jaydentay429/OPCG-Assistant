import setIndex from "@/generated/set-index.json";
import { ANNOUNCED_SETS } from "./announcedSets";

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

/** Like getSet, but an announced pack with no revealed card yet gets an empty entry, so its page exists. */
export function getSetPage(code: string): SetIndexEntry | null {
  const needle = String(code || "").trim().toUpperCase();
  return getSet(needle) || (Object.hasOwn(ANNOUNCED_SETS, needle) ? { code: needle, count: 0, cards: [] } : null);
}

/** Every set with a page: the card index plus announced packs that have no card yet. */
export function allSetPages(): SetIndexEntry[] {
  const empty = Object.keys(ANNOUNCED_SETS).filter((code) => !getSet(code));
  return [...SETS, ...empty.map((code) => ({ code, count: 0, cards: [] }))];
}

/** Index rows for card numbers from any set, in the order given. Unknown numbers are left out. */
export function cardsByNumber(ids: string[]): SetCardRow[] {
  const byId = new Map(SETS.flatMap((s) => s.cards).map((c) => [c.id, c]));
  return ids.map((id) => byId.get(id)).filter((c): c is SetCardRow => Boolean(c));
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
