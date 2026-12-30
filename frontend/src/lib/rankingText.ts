import { displayCardId } from "./cardId";
import type { RankingRow } from "./deckRanking";
import { formatShare, leaderDisplayName } from "./leaders";
import type { ServerCopy } from "./serverCopy";

type Copy = Pick<ServerCopy, "L" | "lang">;

/** "Buggy (OP09-042)" */
export function rankingRowName(
  copy: Copy,
  r: { leader: string; name: string; name_hans: string; name_en: string },
): string {
  const name = leaderDisplayName(r, copy.lang);
  const id = displayCardId(r.leader);
  return copy.L(`${name}（${id}）`, `${name} (${id})`);
}

/** "Buggy (OP09-042) 12.0%, Luffy (OP13-001) 10.6%" */
export function rankingShareList(
  copy: Copy,
  rows: RankingRow[],
  count: (r: RankingRow) => number,
  total: number,
): string {
  return rows
    .map((r) => {
      const name = rankingRowName(copy, r);
      const share = formatShare(count(r), total);
      return copy.L(`${name}${share}`, `${name} ${share}`);
    })
    .join(copy.L("、", ", "));
}

/** Older results than this do not support a sentence that says "right now". */
export const ANSWER_MAX_AGE_DAYS = 30;

export function rankingIsCurrent(lastDate: string, now = Date.now()): boolean {
  const last = Date.parse(`${lastDate}T00:00:00Z`);
  return Number.isFinite(last) && now - last <= ANSWER_MAX_AGE_DAYS * 86_400_000;
}
