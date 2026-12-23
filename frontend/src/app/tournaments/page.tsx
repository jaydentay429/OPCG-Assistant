import type { Metadata } from "next";
import Link from "next/link";
import { Suspense } from "react";
import { JsonLd } from "@/components/JsonLd";
import { TournamentDecksPageClient } from "@/components/TournamentDecksPageClient";
import { fetchTopdecksDecks } from "@/lib/api";
import { toBaseCardId } from "@/lib/cardId";
import { tierListName } from "@/lib/deckRanking";
import { BRAND_KEYWORDS, buildPageMetadata, breadcrumbJsonLd } from "@/lib/seo";
import { serverCopy } from "@/lib/serverCopy";
import {
  loadLatestTournamentMetaKeys,
  tournamentDocumentTitle,
  tournamentMetaKeywords,
  tournamentPageDescription,
  tournamentSeoIntro,
} from "@/lib/tournamentMeta";

export async function generateMetadata(): Promise<Metadata> {
  const { lang } = await serverCopy();
  const keys = await loadLatestTournamentMetaKeys();
  return buildPageMetadata({
    title: tournamentDocumentTitle(lang, keys),
    description: tournamentPageDescription(lang, keys),
    path: "/tournaments",
    absoluteTitle: true,
    lang,
    keywords: [...BRAND_KEYWORDS, ...tournamentMetaKeywords(keys)],
  });
}

export default async function TournamentsPage() {
  const { lang, L, href, hans } = await serverCopy();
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
          <TournamentDecksPageClient initialItems={firstPage} initialTotal={firstTotal} />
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
