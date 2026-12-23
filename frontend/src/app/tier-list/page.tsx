import type { Metadata } from "next";
import Link from "next/link";
import { cache } from "react";
import { CardImg } from "@/components/CardImg";
import { JsonLd } from "@/components/JsonLd";
import { displayCardId } from "@/lib/cardId";
import { formatDataDate } from "@/lib/dataFreshness";
import { TIER_SHARES, fetchDeckRanking, tierOf, topBy, type RankingRow, type Tier } from "@/lib/deckRanking";
import { localizeFilterToken } from "@/lib/filterLabels";
import { fetchLeadersOfEnvironment, formatShare, leaderDisplayName, topdeckDateIso } from "@/lib/leaders";
import { SITE_URL, breadcrumbJsonLd, buildPageMetadata, faqPageJsonLd } from "@/lib/seo";
import { serverCopy, type ServerCopy } from "@/lib/serverCopy";

const PATH = "/tier-list";
/** Leaders drawn in the chart at the top. */
const CHART_LEADERS = 10;

/** Same wording rule as tierListName for the rest of the page. */
async function pageCopy(): Promise<ServerCopy> {
  const copy = await serverCopy();
  if (copy.lang !== "zh-Hans") return copy;
  return { ...copy, L: (hant, en) => copy.L(hant, en).replaceAll("牌组", "卡组") };
}

const loadRanking = cache(async () => {
  const ranking = await fetchDeckRanking().catch(() => null);
  if (!ranking || !ranking.data.items.length) return null;
  const before = ranking.previous ? await fetchLeadersOfEnvironment(ranking.previous).catch(() => null) : null;
  return { ...ranking, before };
});

type Ranking = NonNullable<Awaited<ReturnType<typeof loadRanking>>>;

function monthText(copy: ServerCopy, iso: string): string {
  const [year, month] = iso.split("-");
  if (!year || !month) return "";
  const en = new Date(`${iso}T00:00:00Z`).toLocaleString("en-US", { month: "long", year: "numeric", timeZone: "UTC" });
  return copy.L(`${year} 年 ${Number(month)} 月`, en);
}

function rowName(copy: ServerCopy, r: { leader: string; name: string; name_hans: string; name_en: string }): string {
  return copy.L(
    `${leaderDisplayName(r, copy.lang)}（${displayCardId(r.leader)}）`,
    `${leaderDisplayName(r, copy.lang)} (${displayCardId(r.leader)})`,
  );
}

/** "Buggy (OP09-042) 12.0%, Luffy (OP13-001) 10.6%" */
function shareList(copy: ServerCopy, rows: RankingRow[], count: (r: RankingRow) => number, total: number): string {
  return rows.map((r) => copy.L(`${rowName(copy, r)}${formatShare(count(r), total)}`, `${rowName(copy, r)} ${formatShare(count(r), total)}`)).join(copy.L("、", ", "));
}

function pageTitle(copy: ServerCopy, r: Ranking | null): string {
  if (!r) return copy.L("OPCG 環境牌組排行｜海賊王卡牌強勢卡組", "One Piece TCG Tier List | Meta Decks Ranked");
  const month = monthText(copy, r.data.last_date);
  return copy.L(
    `OPCG 環境牌組排行 ${r.env.key}（${month}）｜海賊王卡牌強勢卡組`,
    `One Piece TCG Tier List: ${r.env.key} Meta Decks (${month})`,
  );
}

function pageDescription(copy: ServerCopy, r: Ranking | null): string {
  if (!r) {
    return copy.L(
      "依公開賽事上榜卡組統計的 OPCG 牌組排行，附核心卡和冠軍卡組。",
      "One Piece TCG decks ranked by published tournament results, with key cards and winning lists.",
    );
  }
  const { data, env } = r;
  const top = shareList(copy, data.items.slice(0, 3), (x) => x.decks, data.total_decks);
  return copy.L(
    `${env.key} 環境近 30 天最多上榜的牌組：${top}。統計 ${data.total_decks} 套公開賽事卡組，附核心卡、近兩週走勢和冠軍卡組，資料到 ${data.last_date}。`,
    `Top ${env.key} decks of the last 30 days: ${top}. Based on ${data.total_decks} published tournament decks, with key cards, two-week trends and winning lists. Data to ${data.last_date}.`,
  );
}

export async function generateMetadata(): Promise<Metadata> {
  const copy = await pageCopy();
  const ranking = await loadRanking();
  return buildPageMetadata({
    title: pageTitle(copy, ranking),
    description: pageDescription(copy, ranking),
    path: PATH,
    absoluteTitle: true,
    lang: copy.lang,
    keywords: [
      copy.L("OPCG 牌組排行", "One Piece TCG tier list"),
      copy.L("海賊王卡牌 環境", "OPTCG meta"),
      copy.L("航海王卡牌 強勢卡組", "best One Piece TCG decks"),
      ranking?.env.key || "",
    ].filter(Boolean),
  });
}

function faqFor(copy: ServerCopy, r: Ranking): Array<{ question: string; answer: string }> {
  const { L } = copy;
  const { data, env } = r;
  const recent = topBy(data.items, (x) => x.recent, 3);
  const wins = topBy(data.items, (x) => x.wins, 1)[0];
  const jpTotal = data.formats.jp || 0;
  const enTotal = data.formats.en || 0;
  const jp = topBy(data.items, (x) => x.formats.jp || 0, 3);
  const en = topBy(data.items, (x) => x.formats.en || 0, 3);
  const pct = (n: number) => `${Math.round(n * 100)}%`;
  const items = [
    {
      question: L(`${env.key} 環境最強的牌組是什麼？`, `What is the best deck in ${env.key}?`),
      answer: [
        L(
          `以最近 30 天的公開上榜次數看，前三名是 ${shareList(copy, data.items.slice(0, 3), (x) => x.decks, data.total_decks)}。`,
          `By published top finishes in the last 30 days, the top three are ${shareList(copy, data.items.slice(0, 3), (x) => x.decks, data.total_decks)}.`,
        ),
        recent.length
          ? L(
              `只看最近 14 天，前三名是 ${shareList(copy, recent, (x) => x.recent, data.recent_decks)}。`,
              `In the last 14 days: ${shareList(copy, recent, (x) => x.recent, data.recent_decks)}.`,
            )
          : "",
        wins ? L(`30 天內冠軍最多的是${rowName(copy, wins)}，${wins.wins} 次。`, `${rowName(copy, wins)} has the most tournament wins in those 30 days, ${wins.wins}.`) : "",
      ]
        .filter(Boolean)
        .join(L("", " ")),
    },
    {
      question: L("T1、T2、T3 怎麼分？", "How are the tiers decided?"),
      answer: L(
        `只看最近 30 天的上榜佔比：T1 是 ${pct(TIER_SHARES[1])} 以上，T2 是 ${pct(TIER_SHARES[2])} 以上，T3 是 ${pct(TIER_SHARES[3])} 以上。上榜佔比＝該領袖的公開上榜卡組 ÷ 同期全部公開上榜卡組。這不是勝率，使用人數多的牌組自然比較容易上榜。`,
        `By share of published top-placing decks in the last 30 days only: Tier 1 is ${pct(TIER_SHARES[1])} or more, Tier 2 is ${pct(TIER_SHARES[2])} or more, Tier 3 is ${pct(TIER_SHARES[3])} or more. This is not a win rate; a deck that more people play also places more often.`,
      ),
    },
  ];
  items.push({
    question: L("為什麼只算最近 30 天？", "Why only the last 30 days?"),
    answer: L(
      `同一個環境裡新系列會中途上市，早期的上榜卡組還沒有新卡。${env.key} 環境至今共 ${data.environment_decks} 套公開上榜卡組，只算最近 30 天的 ${data.total_decks} 套，才接近你現在會遇到的對手。表格裡也列出整個環境的佔比，可以對照。`,
      `New sets come out partway through a format, and early lists do not have the new cards. ${env.key} has ${data.environment_decks} published decks in total; the ${data.total_decks} from the last 30 days are closer to what you will face now. The table also shows the share for the whole format.`,
    ),
  });
  if (jpTotal && enTotal) {
    items.push({
      question: L("日本／亞洲和英文版賽場有什麼不同？", "How do the Japan/Asia and English formats differ?"),
      answer: L(
        `日本／亞洲（${jpTotal} 套）前三名是 ${shareList(copy, jp, (x) => x.formats.jp || 0, jpTotal)}。英文版（${enTotal} 套）前三名是 ${shareList(copy, en, (x) => x.formats.en || 0, enTotal)}。`,
        `Japan/Asia (${jpTotal} decks): ${shareList(copy, jp, (x) => x.formats.jp || 0, jpTotal)}. English (${enTotal} decks): ${shareList(copy, en, (x) => x.formats.en || 0, enTotal)}.`,
      ),
    });
  }
  return items;
}

function RecentTrend({ copy, row, ranking }: { copy: ServerCopy; row: RankingRow; ranking: Ranking }) {
  const { data } = ranking;
  const all = row.decks / (data.total_decks || 1);
  const recent = row.recent / (data.recent_decks || 1);
  // Under 30 recent decks one tournament moves the share too much to call a direction.
  const moved = data.recent_decks >= 30 && Math.abs(recent - all) >= 0.02;
  return (
    <span className="tier-trend" data-trend={moved ? (recent > all ? "up" : "down") : undefined}>
      {copy.L("近 14 天", "Last 14 days")} {formatShare(row.recent, data.recent_decks)}
      {moved ? <span>{recent > all ? copy.L("上升", "rising") : copy.L("下降", "falling")}</span> : null}
    </span>
  );
}

function TierEntry({ copy, row, ranking }: { copy: ServerCopy; row: RankingRow; ranking: Ranking }) {
  const { L, href, lang } = copy;
  const leaderHref = href(`/leaders/${encodeURIComponent(row.leader)}`);
  const champion = row.champion;
  const championDate = topdeckDateIso(champion?.date);
  return (
    <li className="tier-entry">
      <Link href={leaderHref} className="tier-entry-img" tabIndex={-1} aria-hidden="true">
        <CardImg cardId={row.leader} alt="" listThumb imageSizes="84px" loading="lazy" />
      </Link>
      <div className="tier-entry-body">
        <h3>
          <Link href={leaderHref}>{leaderDisplayName(row, lang)}</Link>
          <span className="tier-entry-id">{displayCardId(row.leader)}</span>
        </h3>
        <p className="tier-entry-colors">
          {(row.colors_en || []).map((c) => (
            <span key={c} className="set-color" data-color={c.toLowerCase()}>
              {localizeFilterToken("color", c, lang) || c}
            </span>
          ))}
        </p>
        <p className="tier-entry-nums">
          <strong>{formatShare(row.decks, ranking.data.total_decks)}</strong>
          <span>{L(`${row.decks} 套上榜，${row.wins} 次冠軍`, `${row.decks} decks, ${row.wins} wins`)}</span>
          <RecentTrend copy={copy} row={row} ranking={ranking} />
        </p>
        {row.key_cards.length ? (
          <p className="tier-entry-cards">
            <span>{L("核心卡", "Key cards")}</span>
            {row.key_cards.slice(0, 5).map((c) => (
              <Link key={c.id} href={href(`/cards/${encodeURIComponent(c.id)}`)}>
                {leaderDisplayName(c, lang)}
              </Link>
            ))}
          </p>
        ) : null}
        {champion ? (
          <p className="tier-entry-more">
            <Link href={`${href("/tournaments")}?deck=${encodeURIComponent(String(champion.id || ""))}`}>
              {L(`看最近的冠軍卡組${championDate ? `（${championDate}）` : ""}`, `Latest winning list${championDate ? ` (${championDate})` : ""}`)}
            </Link>
          </p>
        ) : null}
      </div>
    </li>
  );
}

export default async function TierListPage() {
  const copy = await pageCopy();
  const { L, href, lang } = copy;
  const ranking = await loadRanking();
  const crumbs = breadcrumbJsonLd([
    { name: L("首頁", "Home"), path: href("/") },
    { name: L("賽事卡組", "Tournament decks"), path: href("/tournaments") },
    { name: L("環境牌組排行", "Tier list"), path: href(PATH) },
  ]);
  if (!ranking) {
    return (
      <div className="stack tier-page" role="status">
        <JsonLd data={crumbs} />
        <h1 className="page-title">{L("OPCG 環境牌組排行", "One Piece TCG tier list")}</h1>
        <p className="muted">
          {L("賽事資料暫時無法載入，請稍後再試。", "Tournament data is unavailable right now. Please try again later.")}
        </p>
        <p>
          <Link href={href("/leaders")}>{L("看領袖賽事統計", "See leader stats")}</Link>
        </p>
      </div>
    );
  }
  const { data, env, before, previous, skipped } = ranking;
  const total = data.total_decks;
  const rows = data.items;
  const tierRows = (tier: Tier) => rows.filter((r) => tierOf(r.decks, total) === tier);
  const ranked = rows.filter((r) => tierOf(r.decks, total));
  const chart = rows.slice(0, CHART_LEADERS);
  const chartTop = chart[0].decks;
  const beforeDecks = new Map((before?.items || []).map((r) => [r.leader, r.decks]));
  const jpTotal = data.formats.jp || 0;
  const enTotal = data.formats.en || 0;
  const faq = faqFor(copy, ranking);
  const recentTop = topBy(rows, (r) => r.recent, 1)[0];
  const updated = formatDataDate(data.synced_at);
  const title = L(`OPCG 環境牌組排行：${env.key}`, `One Piece TCG tier list: ${env.key}`);
  const faqLd = faqPageJsonLd(faq);
  const pageLd = {
    "@context": "https://schema.org",
    "@type": "CollectionPage",
    name: pageTitle(copy, ranking),
    url: `${SITE_URL}${href(PATH)}`,
    description: pageDescription(copy, ranking),
    inLanguage: lang,
    dateModified: data.last_date,
    isBasedOn: "https://onepiecetopdecks.com/deck-list/",
    mainEntity: {
      "@type": "ItemList",
      itemListOrder: "https://schema.org/ItemListOrderDescending",
      numberOfItems: ranked.length,
      itemListElement: ranked.map((r, i) => ({
        "@type": "ListItem",
        position: i + 1,
        name: rowName(copy, r),
        url: `${SITE_URL}${href(`/leaders/${encodeURIComponent(r.leader)}`)}`,
      })),
    },
  };
  const tierNote: Record<Tier, string> = {
    1: L("上榜佔比 8% 以上", "8% of top finishes or more"),
    2: L("上榜佔比 3% 到 8%", "3% to 8% of top finishes"),
    3: L("上榜佔比 1% 到 3%", "1% to 3% of top finishes"),
  };

  return (
    <div className="stack tier-page">
      <JsonLd data={[crumbs, pageLd, ...(faqLd ? [faqLd] : [])]} allowFaq />
      <nav className="set-page-nav muted">
        <Link href={href("/tournaments")}>{L("賽事卡組", "Tournament decks")}</Link>
        {" / "}
        <span>{L("環境牌組排行", "Tier list")}</span>
      </nav>
      <h1 className="page-title">{title}</h1>
      <p className="set-summary">
        {L(
          `${env.key} 環境最近 30 天最多上榜的是${rowName(copy, rows[0])}，佔 ${formatShare(rows[0].decks, total)}，其次是${rowName(copy, rows[1] || rows[0])}，佔 ${formatShare((rows[1] || rows[0]).decks, total)}。`,
          `${rowName(copy, rows[0])} has the most top finishes in ${env.key} over the last 30 days with ${formatShare(rows[0].decks, total)}, ahead of ${rowName(copy, rows[1] || rows[0])} with ${formatShare((rows[1] || rows[0]).decks, total)}.`,
        )}
        {recentTop && recentTop.leader !== rows[0].leader
          ? L(
              `只看最近 14 天，換成${rowName(copy, recentTop)}領先，佔 ${formatShare(recentTop.recent, data.recent_decks)}。`,
              ` In the last 14 days ${rowName(copy, recentTop)} leads with ${formatShare(recentTop.recent, data.recent_decks)}.`,
            )
          : ""}
        {L(
          `統計 ${total} 套公開上榜卡組，比賽日期 ${data.first_date} 到 ${data.last_date}。`,
          ` Based on ${total} published top-placing decks from ${data.first_date} to ${data.last_date}.`,
        )}
      </p>
      {skipped ? (
        <p className="muted">
          {L(
            `新環境 ${skipped.key} 目前只有 ${skipped.decks} 套公開卡組，太少，先列出 ${env.key} 的排行。`,
            `The new ${skipped.key} format has only ${skipped.decks} published decks so far, so this page still ranks ${env.key}.`,
          )}
        </p>
      ) : null}

      <ol className="tier-chart" aria-label={L("最近 30 天上榜佔比前十名", "Top ten by share of top finishes, last 30 days")}>
        {chart.map((r, i) => (
          <li key={r.leader}>
            <Link href={href(`/leaders/${encodeURIComponent(r.leader)}`)}>
              <span className="tier-chart-bar" style={{ height: `${Math.max(12, (r.decks / chartTop) * 100)}%` }}>
                <CardImg cardId={r.leader} alt="" listThumb imageSizes="110px" loading={i < 5 ? "eager" : "lazy"} />
              </span>
              <span className="tier-chart-label">
                <strong>{formatShare(r.decks, total)}</strong>{" "}
                <span>
                  {leaderDisplayName(r, lang)} <small>{displayCardId(r.leader)}</small>
                </span>
              </span>
            </Link>
          </li>
        ))}
      </ol>

      {([1, 2] as Tier[]).map((tier) =>
        tierRows(tier).length ? (
          <section key={tier} className="tier-group" data-tier={tier}>
            <h2>
              {L(`T${tier}`, `Tier ${tier}`)} <span className="tier-note">{tierNote[tier]}</span>
            </h2>
            <ol className="tier-entries">
              {tierRows(tier).map((r) => (
                <TierEntry key={r.leader} copy={copy} row={r} ranking={ranking} />
              ))}
            </ol>
          </section>
        ) : null,
      )}

      <section className="leaders-page">
        <h2>{L("完整排行", "Full ranking")}</h2>
        <p className="muted">
          {L(
            `列出最近 30 天上榜佔比 1% 以上的 ${ranked.length} 個領袖。「整個環境」從 ${env.key} 開始算起，共 ${data.environment_decks} 套。${previous && before ? `「上個環境」是 ${previous.key}。` : ""}`,
            `The ${ranked.length} leaders with at least 1% of top finishes in the last 30 days. "Whole format" counts all ${data.environment_decks} ${env.key} decks.${previous && before ? ` "Previous" is ${previous.key}.` : ""}`,
          )}
        </p>
        <div className="leader-table-wrap" tabIndex={0} role="region" aria-label={L("完整排行", "Full ranking")}>
          <table className="leader-table leader-share-table tier-table">
            <thead>
              <tr>
                <th scope="col">{L("級別", "Tier")}</th>
                <th scope="col">{L("領袖", "Leader")}</th>
                <th scope="col">{L("近 30 天", "30 days")}</th>
                <th scope="col">{L("近 14 天", "14 days")}</th>
                <th scope="col">{L("整個環境", "Whole format")}</th>
                {before ? <th scope="col">{L("上個環境", "Previous")}</th> : null}
                <th scope="col">{L("日本／亞洲", "Japan/Asia")}</th>
                <th scope="col">{L("英文版", "English")}</th>
                <th scope="col">{L("冠軍", "Wins")}</th>
              </tr>
            </thead>
            <tbody>
              {ranked.map((r) => (
                <tr key={r.leader}>
                  <td>T{tierOf(r.decks, total)}</td>
                  <td>
                    <Link href={href(`/leaders/${encodeURIComponent(r.leader)}`)}>
                      {leaderDisplayName(r, lang)} <span className="tier-entry-id">{displayCardId(r.leader)}</span>
                    </Link>
                  </td>
                  <td>
                    <strong>{formatShare(r.decks, total)}</strong>
                  </td>
                  <td>{formatShare(r.recent, data.recent_decks)}</td>
                  <td>{formatShare(r.environment_decks, data.environment_decks)}</td>
                  {before ? <td>{formatShare(beforeDecks.get(r.leader) || 0, before.total_decks)}</td> : null}
                  <td>{formatShare(r.formats.jp || 0, jpTotal)}</td>
                  <td>{formatShare(r.formats.en || 0, enTotal)}</td>
                  <td>{r.wins}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      <section className="set-faq">
        <h2>{L("常見問題", "FAQ")}</h2>
        {faq.map((f) => (
          <div key={f.question}>
            <h3>{f.question}</h3>
            <p>{f.answer}</p>
          </div>
        ))}
      </section>

      <nav className="set-more" aria-label={L("相關頁面", "Related pages")}>
        <Link href={href("/leaders")}>{L("領袖賽事統計和以前的環境", "Leader stats and past formats")}</Link>
        <Link href={href("/tournaments")}>{L("全部賽事卡組", "All tournament decks")}</Link>
        <Link href={href("/builder")}>{L("自己組一副", "Build a deck")}</Link>
        <Link href={href("/banlist")}>{L("禁卡表", "Ban list")}</Link>
      </nav>
      <p className="muted">
        {L(
          `資料來源：ONE PIECE TOP DECKS 公開賽事卡組${updated ? `，更新於 ${updated}` : ""}。歡迎引用本頁數字，請附上本頁連結和資料日期。`,
          `Source: public tournament deck lists from ONE PIECE TOP DECKS${updated ? `, updated ${updated}` : ""}. You are welcome to quote these numbers; please link this page and give the data date.`,
        )}
      </p>
    </div>
  );
}
