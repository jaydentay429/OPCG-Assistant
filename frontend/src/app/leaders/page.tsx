import type { Metadata } from "next";
import Link from "next/link";
import { JsonLd } from "@/components/JsonLd";
import { displayCardId } from "@/lib/cardId";
import { formatDataDate } from "@/lib/dataFreshness";
import {
  LEADER_INDEX_MIN_DECKS,
  fetchLeaders,
  fetchLeadersOfEnvironment,
  fetchTournamentEnvironments,
  formatShare,
  leaderDisplayName,
  type LeaderList,
} from "@/lib/leaders";
import type { TournamentEnvironment } from "@/lib/tournamentMeta";

/** Environment tabs shown above the table; older ones are rarely looked up. */
const ENV_TABS = 5;
import { SITE_URL, breadcrumbJsonLd, buildPageMetadata } from "@/lib/seo";
import { serverCopy } from "@/lib/serverCopy";

export async function generateMetadata(): Promise<Metadata> {
  const { lang, L } = await serverCopy();
  return buildPageMetadata({
    title: L(
      "OPCG 領袖賽事統計｜每個領袖的上榜次數、冠軍卡組與常用卡",
      "One Piece TCG Leader Stats | Tournament Decks and Wins by Leader",
    ),
    description: L(
      "依公開賽事卡組統計每個 ONE PIECE CARD GAME 領袖：上榜次數、冠軍次數、最近出賽日期，點進領袖可看冠軍卡組與常用卡。",
      "Every ONE PIECE CARD GAME leader ranked by public tournament results: appearances, wins and latest date. Open a leader for champion decks and the most played cards.",
    ),
    path: "/leaders",
    absoluteTitle: true,
    lang,
    keywords: [
      L("OPCG 領袖", "OPCG leaders"),
      L("領袖賽事統計", "OPTCG leader stats"),
      L("賽事卡組", "tournament decks"),
      "ONE PIECE CARD GAME meta",
    ],
  });
}

export default async function LeadersPage({
  searchParams,
}: {
  searchParams?: Promise<{ env?: string | string[] }>;
}) {
  const { lang, L, href } = await serverCopy();
  const sp = (await searchParams) || {};
  const wantedEnv = String(Array.isArray(sp.env) ? sp.env[0] : sp.env || "").trim().toUpperCase();
  let data: LeaderList | null = null;
  let envs: TournamentEnvironment[] = [];
  [data, envs] = await Promise.all([
    fetchLeaders(1).catch(() => null),
    fetchTournamentEnvironments().catch(() => []),
  ]);
  const tabs = envs.slice(0, ENV_TABS);
  const env = tabs.find((e) => e.key.toUpperCase() === wantedEnv) || tabs[0] || null;
  let envData: LeaderList | null = null;
  if (env) envData = await fetchLeadersOfEnvironment(env).catch(() => null);
  const envRows = envData?.items || [];
  const envTotal = envData?.total_decks || 0;
  const envTopDecks = envRows[0]?.decks || 0;
  const envHref = (key: string) =>
    key === tabs[0]?.key ? href("/leaders") : `${href("/leaders")}?env=${encodeURIComponent(key)}`;
  const rows = (data?.items || []).filter((r) => r.decks >= LEADER_INDEX_MIN_DECKS);
  const small = (data?.items || []).length - rows.length;
  const syncedOn = formatDataDate(data?.synced_at);
  const listLd = {
    "@context": "https://schema.org",
    "@type": "ItemList",
    name: L("OPCG 領袖賽事統計", "OPCG leader stats"),
    numberOfItems: rows.length,
    itemListElement: rows.slice(0, 100).map((r, i) => ({
      "@type": "ListItem",
      position: i + 1,
      name: `${leaderDisplayName(r, lang)} (${displayCardId(r.leader)})`,
      url: `${SITE_URL}${href(`/leaders/${encodeURIComponent(r.leader)}`)}`,
    })),
  };

  const allTimeIntro = (
    <p className="muted">
          {data
            ? L(
                `統計 ${data.total_decks} 套公開賽事卡組（資料來源 ONE PIECE TOP DECKS）。列出至少 ${LEADER_INDEX_MIN_DECKS} 套上榜的 ${rows.length} 個領袖，依上榜次數排序。`,
                `Based on ${data.total_decks} public tournament deck lists (source: ONE PIECE TOP DECKS). ${rows.length} leaders with at least ${LEADER_INDEX_MIN_DECKS} decks, most appearances first.`,
              )
            : L("賽事資料暫時無法載入，請稍後再試。", "Tournament data is unavailable right now. Please try again later.")}
          {small > 0
            ? L(` 另有 ${small} 個領袖上榜少於 ${LEADER_INDEX_MIN_DECKS} 套。`, ` ${small} more leaders have fewer than ${LEADER_INDEX_MIN_DECKS} decks.`)
            : ""}
          {syncedOn ? L(` 資料更新於 ${syncedOn}。`, ` Data updated ${syncedOn}.`) : ""}
        </p>
  );
  return (
    <div className="stack leaders-page">
      <JsonLd
        data={[
          breadcrumbJsonLd([
            { name: L("首頁", "Home"), path: href("/") },
            { name: L("賽事卡組", "Tournament decks"), path: href("/tournaments") },
            { name: L("領袖賽事統計", "Leader stats"), path: href("/leaders") },
          ]),
          listLd,
        ]}
      />
      <nav className="set-page-nav muted">
        <Link href={href("/tournaments")}>{L("賽事卡組", "Tournament decks")}</Link>
        {" / "}
        <span>{L("領袖賽事統計", "Leader stats")}</span>
      </nav>
      <h1 className="page-title">{L("領袖賽事統計", "Leader tournament stats")}</h1>
      <p>
        <Link href={href("/tier-list")}>
          {L("看現在哪些卡組最常上榜、誰在上升", "See which decks place most right now and which are rising")}
        </Link>
      </p>
      {env && envData && envRows.length ? (
        <section className="leader-env">
          <nav className="env-tabs" aria-label={L("選擇環境", "Choose an environment")}>
            {tabs.map((e, i) => (
              <Link
                key={e.key}
                href={envHref(e.key)}
                className={e.key === env.key ? "env-tab is-current" : "env-tab"}
                aria-current={e.key === env.key ? "page" : undefined}
              >
                {e.key}
                {i === 0 ? <span className="env-tab-note">{L("目前", "current")}</span> : null}
              </Link>
            ))}
            <a href="#all-time" className="env-tab">
              {L("全部時期", "All time")}
            </a>
          </nav>
          <h2>{L(`${env.key} 環境的領袖佔比`, `Leader share in ${env.key}`)}</h2>
          <p className="muted">
            {L(
              `${env.key} 環境共 ${envTotal} 套公開上榜卡組，${envRows.length} 個領袖。佔比＝這個領袖的上榜卡組 ÷ 本環境全部上榜卡組；只算公開的上榜卡組，不等於實際出賽人數。`,
              `${envTotal} public top-placing decks and ${envRows.length} leaders in ${env.key}. Share = this leader's decks ÷ all decks in the environment. It counts published top finishes only, not everyone who entered.`,
            )}
          </p>
          <div className="leader-table-wrap">
            <table className="leader-table leader-share-table">
              <thead>
                <tr>
                  <th scope="col">#</th>
                  <th scope="col">{L("領袖", "Leader")}</th>
                  <th scope="col">{L("佔比", "Share")}</th>
                  <th scope="col">{L("上榜", "Decks")}</th>
                  <th scope="col">{L("冠軍", "Wins")}</th>
                </tr>
              </thead>
              <tbody>
                {envRows.map((r, i) => (
                  <tr key={r.leader}>
                    <td>{i + 1}</td>
                    <td>
                      <Link href={href(`/leaders/${encodeURIComponent(r.leader)}`)}>
                        <span className="set-card-id">{displayCardId(r.leader)}</span> {leaderDisplayName(r, lang)}
                      </Link>
                    </td>
                    <td>
                      <span className="share-cell">
                        <span className="share-num">{formatShare(r.decks, envTotal)}</span>
                        <span className="share-bar" aria-hidden="true">
                          <span style={{ width: `${envTopDecks ? Math.max(2, (r.decks / envTopDecks) * 100) : 0}%` }} />
                        </span>
                      </span>
                    </td>
                    <td>{r.decks}</td>
                    <td>{r.wins}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      ) : null}
      {env && envData && envRows.length && rows.length ? (
        <h2 id="all-time">{L("全部時期", "All time")}</h2>
      ) : null}
      {allTimeIntro}
      {rows.length ? (
        <div className="leader-table-wrap">
          <table className="leader-table">
            <thead>
              <tr>
                <th scope="col">#</th>
                <th scope="col">{L("領袖", "Leader")}</th>
                <th scope="col">{L("上榜", "Decks")}</th>
                <th scope="col">{L("冠軍", "Wins")}</th>
                <th scope="col">{L("最近", "Latest")}</th>
              </tr>
            </thead>
            <tbody>
              {rows.map((r, i) => (
                <tr key={r.leader}>
                  <td>{i + 1}</td>
                  <td>
                    <Link href={href(`/leaders/${encodeURIComponent(r.leader)}`)}>
                      <span className="set-card-id">{displayCardId(r.leader)}</span> {leaderDisplayName(r, lang)}
                    </Link>
                  </td>
                  <td>{r.decks}</td>
                  <td>{r.wins}</td>
                  <td>{r.last_date}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      ) : null}
    </div>
  );
}
