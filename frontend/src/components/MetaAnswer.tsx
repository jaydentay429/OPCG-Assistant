import Link from "next/link";
import { CardImg } from "@/components/CardImg";
import { displayCardId } from "@/lib/cardId";
import { topBy, type fetchDeckRanking } from "@/lib/deckRanking";
import { formatShare, leaderDisplayName } from "@/lib/leaders";
import { rankingRowName, rankingShareList } from "@/lib/rankingText";
import type { ServerCopy } from "@/lib/serverCopy";

export type CurrentRanking = NonNullable<Awaited<ReturnType<typeof fetchDeckRanking>>>;

const LIST_LEADERS = 5;

/** Answers "what are the best decks right now" in text at the top of /tournaments. */
export function MetaAnswer({ copy, ranking }: { copy: ServerCopy; ranking: CurrentRanking }) {
  const { L, href, lang } = copy;
  const { data, env } = ranking;
  const rows = data.items.slice(0, LIST_LEADERS);
  const first = rows[0];
  const next = rows.slice(1, 3);
  const recentTop = topBy(data.items, (r) => r.recent, 1)[0];
  const total = data.total_decks;
  return (
    <section className="meta-answer" aria-labelledby="meta-answer-title">
      <h2 id="meta-answer-title">{L("目前最強的卡組", "Best One Piece TCG decks right now")}</h2>
      <p>
        {L(
          `最近 30 天上榜最多的是${rankingRowName(copy, first)}，佔公開上榜卡組的 ${formatShare(first.decks, total)}。`,
          `${rankingRowName(copy, first)} has the most top finishes of the last 30 days, with ${formatShare(first.decks, total)} of published top-placing decks.`,
        )}
        {next.length
          ? L(
              `其次是${rankingShareList(copy, next, (r) => r.decks, total)}。`,
              ` Next: ${rankingShareList(copy, next, (r) => r.decks, total)}.`,
            )
          : ""}
        {recentTop && recentTop.leader !== first.leader
          ? L(
              `只看最近 14 天，換成${rankingRowName(copy, recentTop)}領先，佔 ${formatShare(recentTop.recent, data.recent_decks)}。`,
              ` In the last 14 days ${rankingRowName(copy, recentTop)} leads with ${formatShare(recentTop.recent, data.recent_decks)}.`,
            )
          : ""}
      </p>
      <ol className="meta-answer-list">
        {rows.map((r) => (
          <li key={r.leader}>
            <Link href={href(`/leaders/${encodeURIComponent(r.leader)}`)} className="meta-answer-leader">
              <CardImg cardId={r.leader} alt="" listThumb imageSizes="48px" loading="eager" />
              <span>
                {leaderDisplayName(r, lang)} <small>{displayCardId(r.leader)}</small>
              </span>
              <strong>{formatShare(r.decks, total)}</strong>
            </Link>
            {r.champion?.id ? (
              <Link
                href={`${href("/tournaments")}?deck=${encodeURIComponent(String(r.champion.id))}`}
                className="meta-answer-deck"
                aria-label={L(
                  `${rankingRowName(copy, r)}最近的冠軍卡組`,
                  `Latest winning list for ${rankingRowName(copy, r)}`,
                )}
              >
                {L("冠軍卡組", "Winning list")}
              </Link>
            ) : null}
          </li>
        ))}
      </ol>
      <p className="muted">
        {L(
          `${env.key} 環境，統計 ${total} 套公開上榜卡組，比賽日期 ${data.first_date} 到 ${data.last_date}。這是上榜次數的佔比，不是勝率。`,
          `${env.key} format, ${total} published top-placing decks from ${data.first_date} to ${data.last_date}. This is a share of top finishes, not a win rate.`,
        )}{" "}
        <Link href={href("/tier-list")}>{L("看完整排行", "See the full tier list")}</Link>
      </p>
    </section>
  );
}
