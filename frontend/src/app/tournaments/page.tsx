import type { Metadata } from "next";
import Link from "next/link";
import { Suspense, cache } from "react";
import { JsonLd } from "@/components/JsonLd";
import { MetaAnswer } from "@/components/MetaAnswer";
import { TournamentDecksPageClient } from "@/components/TournamentDecksPageClient";
import { fetchTopdecksDecks } from "@/lib/api";
import { toBaseCardId } from "@/lib/cardId";
import { fetchDeckRanking, tierListName } from "@/lib/deckRanking";
import { rankingIsCurrent, rankingShareList } from "@/lib/rankingText";
import { BRAND_KEYWORDS, buildPageMetadata, breadcrumbJsonLd } from "@/lib/seo";
import { serverCopy } from "@/lib/serverCopy";
import {
  loadLatestTournamentMetaKeys,
  tournamentDocumentTitle,
  tournamentMetaKeywords,
  tournamentPageDescription,
  tournamentSeoIntro,
} from "@/lib/tournamentMeta";

/** The page works without the ranking, so a slow or failed answer only drops the block. */
const loadCurrentRanking = cache(async () => {
  const ranking = await fetchDeckRanking(4000).catch(() => null);
  if (!ranking?.data.items.length || !rankingIsCurrent(ranking.data.last_date)) return null;
  return ranking;
});

export async function generateMetadata(): Promise<Metadata> {
  const copy = await serverCopy();
  const { lang, L } = copy;
  const ranking = await loadCurrentRanking();
  const top = ranking
    ? rankingShareList(copy, ranking.data.items.slice(0, 3), (r) => r.decks, ranking.data.total_decks)
    : "";
  const keys = await loadLatestTournamentMetaKeys();
  return buildPageMetadata({
    title: tournamentDocumentTitle(lang, keys),
    description: ranking
      ? L(
          `目前最強的 OPCG 卡組（近 30 天上榜佔比）：${top}。附冠軍卡組和 ${ranking.env.key} 等環境的賽事 deck list，可直接拿來組卡，資料到 ${ranking.data.last_date}。`,
          `Best One Piece TCG decks right now, by share of top finishes in the last 30 days: ${top}. Winning lists and every ${ranking.env.key} tournament deck. Data to ${ranking.data.last_date}.`,
        )
      : tournamentPageDescription(lang, keys),
    path: "/tournaments",
    absoluteTitle: true,
    lang,
    keywords: [...BRAND_KEYWORDS, ...tournamentMetaKeywords(keys)],
  });
}

export default async function TournamentsPage() {
  const copy = await serverCopy();
  const { lang, L, href, hans } = copy;
  const ranking = await loadCurrentRanking();
  const keys = await loadLatestTournamentMetaKeys();
  // Same query as the client's first page, so the server HTML lists real decks and the total.
  let firstPage: Awaited<ReturnType<typeof fetchTopdecksDecks>>["items"] = [];
  let firstTotal = 0;
  try {
    const res = await fetchTopdecksDecks({ format: "all", limit: 40, offset: 0 });
    firstPage = res.items || [];
    firstTotal = res.total || 0;
  } catch {
    firstPage = [];
  }
  const decks = firstPage.slice(0, 8);
  const intro =
    lang === "en" ? tournamentPageDescription("en", keys) : L(tournamentSeoIntro(keys), "");

  return (
    <>
      <JsonLd
        data={breadcrumbJsonLd([
          { name: L("首頁", "Home"), path: href("/") },
          { name: L("賽事卡組", "Tournament deck lists"), path: href("/tournaments") },
        ])}
      />
      {/* Reserve the viewport while the client list loads so the footer does not jump (CLS). */}
      <div className="route-fill">
        <Suspense fallback={<div className="page-loading" role="status" aria-busy="true"><span className="page-spinner" /></div>}>
          <TournamentDecksPageClient
            initialItems={firstPage}
            initialTotal={firstTotal}
            answer={ranking ? <MetaAnswer copy={copy} ranking={ranking} /> : null}
          />
        </Suspense>
      </div>
      <details className="page-about page-seo-intro">
        <summary>{L("關於本頁", "About this page")}</summary>
        <p>{intro}</p>
        <p>
          <Link href={href("/tier-list")}>{tierListName(lang)}</Link>
        </p>
        <p>
          <Link href={href("/leaders")}>{L("各領袖上榜次數、冠軍卡組與常用卡", "Leader stats: appearances, champion decks and common cards")}</Link>
        </p>
        {decks.length ? (
          <ol className="seo-public-list">
            {decks.map((row) => {
              const leaderName =
                lang === "en"
                  ? row.leader_name_en || row.leader || "Leader"
                  : hans(row.leader_name || row.leader || "領袖");
              const meta = row.meta_title || row.format || L("賽事", "Tournament");
              const deckHref = `${href("/tournaments")}?deck=${encodeURIComponent(row.id)}`;
              return (
                <li key={row.id}>
                  <Link href={deckHref}>
                    {meta} · {leaderName}
                  </Link>
                  {row.leader ? (
                    <>
                      {" · "}
                      <Link href={href(`/leaders/${encodeURIComponent(toBaseCardId(row.leader))}`)}>
                        {L("領袖統計", "Leader stats")}
                      </Link>
                    </>
                  ) : null}
                </li>
              );
            })}
          </ol>
        ) : null}
      </details>
    </>
  );
}
