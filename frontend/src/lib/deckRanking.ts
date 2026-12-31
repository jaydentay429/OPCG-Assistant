import type { TopdeckBrief } from "./api";
import { normalizeCardId, toBaseCardId } from "./cardId";
import { fetchTournamentEnvironments, getJson, type LeaderCommonCard, type LeaderSummary } from "./leaders";
import type { TournamentEnvironment } from "./tournamentMeta";

/** Below this many published decks in the last 30 days an environment is too young to rank; the one before it is used. */
export const MIN_ENV_DECKS = 100;
/** Cards seen in fewer decks than this say little about how a card is played. */
export const MIN_CARD_DECKS = 5;

/** Lowest share of the ranked decks for each tier. */
export const TIER_SHARES = { 1: 0.08, 2: 0.03, 3: 0.01 } as const;
export type Tier = 1 | 2 | 3;

export type RankingRow = LeaderSummary & {
  /** `decks` covers the last 30 days; this counts the environment from its start. */
  environment_decks: number;
  /** Decks in the 14 days that end on the newest deck. */
  recent: number;
  formats: Record<string, number>;
  key_cards: LeaderCommonCard[];
  champion: TopdeckBrief | null;
};

export type DeckRanking = {
  synced_at?: string | null;
  /** Decks in the 30 days that end on the newest deck; `items` count the same decks. */
  total_decks: number;
  environment_decks: number;
  recent_decks: number;
  recent_from: string;
  formats: Record<string, number>;
  first_date: string;
  last_date: string;
  items: RankingRow[];
};

type LeaderNames = Pick<LeaderSummary, "name" | "name_hans" | "name_en">;

export type CardUsage = {
  decks: number;
  avg_qty: number;
  leader_count: number;
  leaders: Array<{ leader: string; decks: number; of: number; avg_qty: number }>;
};

export type EnvironmentCardUsage = {
  total_decks: number;
  first_date: string;
  last_date: string;
  leaders: Record<string, LeaderNames>;
  cards: Record<string, CardUsage>;
};

/** Simplified-Chinese players say 卡组, not the 牌组 a character conversion gives. */
export function tierListName(lang: string): string {
  return lang === "en" ? "Tier list" : lang === "zh-Hans" ? "环境卡组排行" : "環境牌組排行";
}

/** Newest environment with enough decks, else the newest that answered. */
async function newestUsable<T extends { total_decks: number }>(
  path: string,
  envs: TournamentEnvironment[],
  timeoutMs?: number,
): Promise<{ env: TournamentEnvironment; data: T; skipped: { key: string; decks: number } | null } | null> {
  let first: { env: TournamentEnvironment; data: T } | null = null;
  for (const env of envs.slice(0, 2)) {
    const data = await getJson<T>(`${path}?metas=${encodeURIComponent(env.slugs.join(","))}`, timeoutMs);
    if (!data) continue;
    if (data.total_decks >= MIN_ENV_DECKS) {
      return { env, data, skipped: first ? { key: first.env.key, decks: first.data.total_decks } : null };
    }
    first = first || { env, data };
  }
  return first ? { ...first, skipped: null } : null;
}

export async function fetchDeckRanking(timeoutMs?: number) {
  const envs = await fetchTournamentEnvironments(timeoutMs);
  const found = await newestUsable<DeckRanking>("/topdecks/ranking", envs, timeoutMs);
  if (!found) return null;
  const previous = envs[envs.findIndex((e) => e.key === found.env.key) + 1] || null;
  return { ...found, previous };
}

/** Extra facts on card and set pages: give up quickly so a slow API does not hold the page. */
const USAGE_TIMEOUT_MS = 2500;

export async function fetchEnvironmentCardUsage() {
  const envs = await fetchTournamentEnvironments(USAGE_TIMEOUT_MS);
  return newestUsable<EnvironmentCardUsage>("/topdecks/card-usage", envs, USAGE_TIMEOUT_MS);
}

export type EnvironmentUsage = NonNullable<Awaited<ReturnType<typeof fetchEnvironmentCardUsage>>>;

/** Usage of one card (alternate arts count as the same card), or null when too few decks play it. */
export function usageOfCard(data: EnvironmentCardUsage, cardId: string): CardUsage | null {
  const row = data.cards[toBaseCardId(normalizeCardId(cardId))];
  if (!row || row.decks < MIN_CARD_DECKS) return null;
  // One or two decks of a leader are not a pattern, unless no leader has more.
  const regular = row.leaders.filter((x) => x.decks >= 3);
  return regular.length ? { ...row, leaders: regular } : row;
}

/** The set's most played cards, most decks first. */
export function topCardsOfSet(
  data: EnvironmentCardUsage,
  cardIds: string[],
  limit: number,
): Array<CardUsage & { id: string }> {
  return [...new Set(cardIds)]
    .flatMap((id) => {
      const row = usageOfCard(data, id);
      return row ? [{ ...row, id }] : [];
    })
    .sort((a, b) => b.decks - a.decks || a.id.localeCompare(b.id))
    .slice(0, limit);
}

export function tierOf(decks: number, total: number): Tier | null {
  if (!total || decks < 3) return null;
  const share = decks / total;
  if (share >= TIER_SHARES[1]) return 1;
  if (share >= TIER_SHARES[2]) return 2;
  return share >= TIER_SHARES[3] ? 3 : null;
}

/** Rows by one count, highest first, zero rows dropped. */
export function topBy(rows: RankingRow[], count: (r: RankingRow) => number, limit: number): RankingRow[] {
  return rows
    .filter((r) => count(r) > 0)
    .sort((a, b) => count(b) - count(a) || b.decks - a.decks)
    .slice(0, limit);
}
