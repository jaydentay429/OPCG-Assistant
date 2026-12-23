import { API_BASE, type TopdeckBrief } from "./api";
import { normalizeCardId, toBaseCardId } from "./cardId";
import {
  compareMetaCategoryKeys,
  metaCategoryKey,
  tournamentEnvironments,
  type TournamentEnvironment,
  type TournamentMetaLike,
} from "./tournamentMeta";

/** Leaders with fewer decks than this render but are noindex and stay out of the sitemap. */
export const LEADER_INDEX_MIN_DECKS = 5;

export type LeaderSummary = {
  leader: string;
  name: string;
  name_hans: string;
  name_en: string;
  colors_en?: string[];
  decks: number;
  wins: number;
  top_finishes: number;
  /** Missing on rows counted for one environment only. */
  formats?: Record<string, number>;
  first_date?: string;
  last_date?: string;
};

/** One meta page (an environment has a JP page and an EN page) for one leader. */
export type LeaderMetaRow = {
  slug: string;
  decks: number;
  wins: number;
  top_finishes: number;
  /** Decks of every leader on that page. */
  total_decks: number;
};

export type LeaderCommonCard = {
  id: string;
  name: string;
  name_hans: string;
  name_en: string;
  card_type_en?: string;
  decks: number;
  rate: number;
  avg_qty: number;
};

export type LeaderDetail = LeaderSummary & {
  sample_decks: number;
  common_cards: LeaderCommonCard[];
  champion_decks: TopdeckBrief[];
  recent_decks: TopdeckBrief[];
  synced_at?: string | null;
  metas?: LeaderMetaRow[];
};

export type LeaderList = {
  synced_at?: string | null;
  total_decks: number;
  /** Meta pages the counts are limited to; empty or missing means every deck. */
  metas?: string[];
  items: LeaderSummary[];
};

const LEADER_REVALIDATE_SECONDS = 1800;

export async function getJson<T>(path: string, timeoutMs = 8000): Promise<T | null> {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), timeoutMs);
  try {
    const res = await fetch(`${API_BASE}${path}`, {
      signal: controller.signal,
      next: { revalidate: LEADER_REVALIDATE_SECONDS },
    });
    if (res.status === 404) return null;
    if (!res.ok) throw new Error(`HTTP ${res.status} ${path}`);
    return (await res.json()) as T;
  } finally {
    clearTimeout(timer);
  }
}

export async function fetchLeaders(minDecks = 1): Promise<LeaderList | null> {
  return getJson<LeaderList>(`/topdecks/leaders?min_decks=${Math.max(1, Math.floor(minDecks))}`);
}

/** Leaders of one environment. `null` when the API cannot filter by environment. */
export async function fetchLeadersOfEnvironment(env: TournamentEnvironment): Promise<LeaderList | null> {
  if (!env.slugs.length) return null;
  const data = await getJson<LeaderList>(
    `/topdecks/leaders?min_decks=1&metas=${encodeURIComponent(env.slugs.join(","))}`,
  );
  // An API without the filter answers with every deck and no `metas` echo.
  if (!data || !data.metas?.length) return null;
  return data;
}

export async function fetchTournamentEnvironments(timeoutMs?: number): Promise<TournamentEnvironment[]> {
  const meta = await getJson<{
    formats?: { jp?: { metas?: TournamentMetaLike[] }; en?: { metas?: TournamentMetaLike[] } };
  }>("/topdecks/meta", timeoutMs);
  return tournamentEnvironments(meta?.formats);
}

/** "12.3%" for a share of decks; "<0.1%" instead of a misleading 0.0%. */
export function formatShare(decks: number, total: number): string {
  if (!total || decks <= 0) return "0%";
  const pct = (decks / total) * 100;
  if (pct < 0.1) return "<0.1%";
  return `${pct.toFixed(1)}%`;
}

export type LeaderEnvironmentRow = {
  key: string;
  decks: number;
  wins: number;
  top_finishes: number;
  total_decks: number;
};

/** A leader's meta pages merged into environments (JP + EN pages together), newest set first. */
export function leaderEnvironmentRows(metas: LeaderMetaRow[] | undefined): LeaderEnvironmentRow[] {
  const byKey = new Map<string, LeaderEnvironmentRow>();
  for (const m of metas || []) {
    const key = metaCategoryKey(m.slug);
    if (!key) continue;
    const row = byKey.get(key) || { key, decks: 0, wins: 0, top_finishes: 0, total_decks: 0 };
    row.decks += Number(m.decks) || 0;
    row.wins += Number(m.wins) || 0;
    row.top_finishes += Number(m.top_finishes) || 0;
    row.total_decks += Number(m.total_decks) || 0;
    byKey.set(key, row);
  }
  return [...byKey.values()].sort((a, b) => compareMetaCategoryKeys(a.key, b.key));
}

/** `null` means the API has no decks for this leader (404). Network errors throw. */
export async function fetchLeader(leaderId: string): Promise<LeaderDetail | null> {
  const id = toBaseCardId(normalizeCardId(leaderId));
  if (!id) return null;
  return getJson<LeaderDetail>(`/topdecks/leaders/${encodeURIComponent(id)}`);
}

export function leaderDisplayName(
  row: { name?: string; name_hans?: string; name_en?: string; leader?: string; id?: string },
  lang: string,
): string {
  const id = row.leader || row.id || "";
  if (lang === "en") return row.name_en || row.name || id;
  if (lang === "zh-Hans") return row.name_hans || row.name || row.name_en || id;
  return row.name || row.name_en || id;
}

export function leaderIsIndexable(row: { decks: number } | null | undefined): boolean {
  return !!row && row.decks >= LEADER_INDEX_MIN_DECKS;
}

/** Deck date "11/20/2026" (source M/D/YYYY) → ISO, or "" when unparsable. */
export function topdeckDateIso(raw: string | null | undefined): string {
  const m = /^(\d{1,2})\/(\d{1,2})\/(\d{4})$/.exec(String(raw || "").trim());
  if (!m) return "";
  return `${m[3]}-${m[1].padStart(2, "0")}-${m[2].padStart(2, "0")}`;
}
