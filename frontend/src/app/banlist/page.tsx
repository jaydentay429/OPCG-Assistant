import type { Metadata } from "next";
import Link from "next/link";
import { displayCardId, toBaseCardId } from "@/lib/cardId";
import { localizeCardName } from "@/lib/cardLocale";
import { RESTRICTION_ENTRIES, RESTRICTION_LIST_URLS, type RestrictionEntry } from "@/lib/restriction";
import {
  SITE_URL,
  breadcrumbJsonLd,
  buildPageMetadata,
  faqPageJsonLd,
  jsonLdScript,
} from "@/lib/seo";
import { serverCopy, type ServerCopy } from "@/lib/serverCopy";
import { allSets, type SetCardRow } from "@/lib/sets";

/** Official ban list page. All rows come from index/official_restriction_list.json. */

function findCard(id: string): SetCardRow | null {
  const base = toBaseCardId(id);
  for (const set of allSets()) {
    const hit = set.cards.find((c) => c.id === base);
    if (hit) return hit;
  }
  return null;
}

function cardName(copy: ServerCopy, id: string): string {
  const c = findCard(id);
  if (!c) return "";
  if (copy.lang === "en") return c.en || c.name;
  if (copy.lang === "zh-Hans") return copy.hans(localizeCardName(c.name, c.en, "zh-Hans") || c.name);
  return c.name;
}

const byDateDesc = (a: RestrictionEntry, b: RestrictionEntry) => b.effective_date.localeCompare(a.effective_date);

function lists() {
  const banned = RESTRICTION_ENTRIES.filter((e) => e.type === "banned" && e.card_id).sort(byDateDesc);
  const restricted = RESTRICTION_ENTRIES.filter((e) => e.type === "restricted" && e.card_id).sort(byDateDesc);
  const pairs = RESTRICTION_ENTRIES.filter((e) => e.type === "pair" && (e.card_ids?.length ?? 0) >= 2).sort(
    byDateDesc,
  );
  const latest = RESTRICTION_ENTRIES.map((e) => e.effective_date).sort().at(-1) ?? "";
  return { banned, restricted, pairs, latest };
}

function summary(copy: ServerCopy): string {
  const { banned, restricted, pairs, latest } = lists();
  return copy.L(
    `截至 ${latest} 生效的官方名單，OPCG（ONE PIECE 卡牌對戰）共有禁用卡 ${banned.length} 張、限制卡 ${restricted.length} 張、禁用組合 ${pairs.length} 組。`,
    `As of the official list effective ${latest}, the ONE PIECE CARD GAME (OPTCG) has ${banned.length} banned cards, ${restricted.length} restricted cards and ${pairs.length} banned pairs.`,
  );
}

export async function generateMetadata(): Promise<Metadata> {
  const copy = await serverCopy();
  const { latest } = lists();
  return buildPageMetadata({
    title: copy.L(
      `OPCG 禁卡表（${latest} 更新）｜禁用卡、限制卡與禁用組合`,
      `OPTCG Ban List (updated ${latest}) | Banned, Restricted Cards and Banned Pairs`,
    ),
    description: `${summary(copy)} ${copy.L(
      "每張卡附生效日期與官方公告連結。",
      "Each entry lists its effective date and links to the official notice.",
    )}`,
    path: "/banlist",
    absoluteTitle: true,
    lang: copy.lang,
    keywords: [
      copy.L("OPCG 禁卡表", "OPTCG ban list"),
      copy.L("航海王卡牌 禁卡", "One Piece TCG banned cards"),
      copy.L("海賊王卡牌 禁用卡", "One Piece card game restricted list"),
      copy.L("禁用組合", "banned pairs"),
      "ONE PIECE CARD GAME",
    ],
  });
}

function CardLink({ copy, id }: { copy: ServerCopy; id: string }) {
  const name = cardName(copy, id);
  return (
    <Link href={copy.href(`/cards/${encodeURIComponent(toBaseCardId(id))}`)}>
      {displayCardId(id)}
      {name ? ` ${name}` : ""}
    </Link>
  );
}

function DateCell({ copy, entry }: { copy: ServerCopy; entry: RestrictionEntry }) {
  return (
    <>
      {entry.effective_date}
      {entry.asia_effective_date && entry.asia_effective_date !== entry.effective_date ? (
        <span className="muted">
          {copy.L(`（亞洲版 ${entry.asia_effective_date}）`, ` (Asia: ${entry.asia_effective_date})`)}
        </span>
      ) : null}
    </>
  );
}

function SourceCell({ copy, entry }: { copy: ServerCopy; entry: RestrictionEntry }) {
  return (
    <a href={entry.source_url} target="_blank" rel="noopener noreferrer nofollow">
      {copy.L("官方公告", "Official notice")}
    </a>
  );
}

export default async function BanListPage() {
  const copy = await serverCopy();
  const { L, href } = copy;
  const { banned, restricted, pairs, latest } = lists();
  const pageUrl = `${SITE_URL}${href("/banlist")}`;

  const faq = [
    {
      question: L("OPCG 現在有哪些禁用卡？", "Which OPTCG cards are banned right now?"),
      answer: L(
        `目前禁用卡共 ${banned.length} 張：${banned.map((e) => `${displayCardId(e.card_id!)} ${cardName(copy, e.card_id!)}`.trim()).join("、")}。禁用卡不能放進任何卡組。`,
        `There are ${banned.length} banned cards: ${banned.map((e) => `${displayCardId(e.card_id!)} ${cardName(copy, e.card_id!)}`.trim()).join(", ")}. A banned card cannot be in any deck.`,
      ),
    },
    {
      question: L("什麼是禁用組合？", "What is a banned pair?"),
      answer: L(
        `禁用組合是兩張卡不能放在同一套卡組，各自單獨使用仍然可以。目前共有 ${pairs.length} 組。`,
        `A banned pair is two cards that cannot be in the same deck; each one alone is still legal. There are ${pairs.length} banned pairs now.`,
      ),
    },
    {
      question: L("限制卡是什麼？現在有限制卡嗎？", "What is a restricted card, and are there any now?"),
      answer: restricted.length
        ? L(
            `限制卡在一套卡組中最多只能放 1 張。目前有 ${restricted.length} 張限制卡。`,
            `A restricted card can only be played as 1 copy per deck. There are ${restricted.length} restricted cards now.`,
          )
        : L(
            "限制卡在一套卡組中最多只能放 1 張。官方名單目前沒有限制卡。",
            "A restricted card can only be played as 1 copy per deck. The official list has no restricted cards right now.",
          ),
    },
    {
      question: L("禁卡表多久更新一次？以哪裡為準？", "How often does the ban list change, and what is the source?"),
      answer: L(
        `沒有固定週期，官方會另行公告，最近一次在 ${latest} 生效。日本與亞洲版的生效日可能差幾天，請以 BANDAI 官方公告為準。`,
        `There is no fixed schedule; BANDAI announces each change. The latest change took effect on ${latest}. Japanese, English and Asia dates can differ by a few days, so the official notice is the final word.`,
      ),
    },
  ];
  const faqLd = faqPageJsonLd(faq);

  const itemListLd = {
    "@context": "https://schema.org",
    "@type": "ItemList",
    name: L("OPCG 禁用卡", "OPTCG banned cards"),
    url: pageUrl,
    numberOfItems: banned.length,
    itemListElement: banned.map((e, i) => ({
      "@type": "ListItem",
      position: i + 1,
      name: `${displayCardId(e.card_id!)} ${cardName(copy, e.card_id!)}`.trim(),
      url: `${SITE_URL}${href(`/cards/${encodeURIComponent(toBaseCardId(e.card_id!))}`)}`,
    })),
  };

  return (
    <div className="stack banlist-page">
      <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: jsonLdScript(itemListLd) }} />
      {faqLd ? <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: jsonLdScript(faqLd, { allowFaq: true }) }} /> : null}
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{
          __html: jsonLdScript(
            breadcrumbJsonLd([
              { name: L("首頁", "Home"), path: href("/") },
              { name: L("禁卡表", "Ban list"), path: href("/banlist") },
            ]),
          ),
        }}
      />
      <h1 className="page-title">{L("OPCG 禁卡表", "OPTCG ban list")}</h1>
      <p>
        <strong>{summary(copy)}</strong>
      </p>
      <p className="muted">
        {L(
          "名單整理自 BANDAI 官方公告，組卡器會自動檢查。官方隨時可能更新，正式比賽請以官方最新公告為準：",
          "Compiled from BANDAI's official notices; the deck builder checks it automatically. The official notice always wins for events:",
        )}{" "}
        {RESTRICTION_LIST_URLS.map((url, i) => (
          <span key={url}>
            {i ? " · " : ""}
            <a href={url} target="_blank" rel="noopener noreferrer nofollow">
              {url.includes("asia") ? L("亞洲官網", "Asia site") : L("英文官網", "English site")}
            </a>
          </span>
        ))}
      </p>

      <section>
        <h2>{L(`禁用卡（${banned.length} 張）`, `Banned cards (${banned.length})`)}</h2>
        <p className="muted">{L("不能放進任何卡組。", "Cannot be included in any deck.")}</p>
        <table className="banlist-table">
          <thead>
            <tr>
              <th>{L("卡牌", "Card")}</th>
              <th>{L("生效日", "Effective")}</th>
              <th>{L("來源", "Source")}</th>
            </tr>
          </thead>
          <tbody>
            {banned.map((e) => (
              <tr key={e.card_id}>
                <td>
                  <CardLink copy={copy} id={e.card_id!} />
                </td>
                <td>
                  <DateCell copy={copy} entry={e} />
                </td>
                <td>
                  <SourceCell copy={copy} entry={e} />
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>

      <section>
        <h2>{L(`限制卡（${restricted.length} 張）`, `Restricted cards (${restricted.length})`)}</h2>
        {restricted.length ? (
          <table className="banlist-table">
            <tbody>
              {restricted.map((e) => (
                <tr key={e.card_id}>
                  <td>
                    <CardLink copy={copy} id={e.card_id!} />
                  </td>
                  <td>
                    <DateCell copy={copy} entry={e} />
                  </td>
                  <td>
                    <SourceCell copy={copy} entry={e} />
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        ) : (
          <p className="muted">
            {L("官方名單目前沒有限制卡（限制卡每套卡組最多 1 張）。", "No restricted cards right now (a restricted card is limited to 1 copy per deck).")}
          </p>
        )}
      </section>

      <section>
        <h2>{L(`禁用組合（${pairs.length} 組）`, `Banned pairs (${pairs.length})`)}</h2>
        <p className="muted">
          {L("兩張卡不能放在同一套卡組，單獨使用仍可。", "The two cards cannot be in the same deck; each alone is legal.")}
        </p>
        <table className="banlist-table">
          <thead>
            <tr>
              <th>{L("卡牌 A", "Card A")}</th>
              <th>{L("卡牌 B", "Card B")}</th>
              <th>{L("生效日 / 來源", "Effective / source")}</th>
            </tr>
          </thead>
          <tbody>
            {pairs.map((e) => (
              <tr key={e.card_ids!.join("+")}>
                <td>
                  <CardLink copy={copy} id={e.card_ids![0]} />
                </td>
                <td>
                  <CardLink copy={copy} id={e.card_ids![1]} />
                </td>
                <td className="banlist-date-source">
                  <DateCell copy={copy} entry={e} />
                  <br />
                  <SourceCell copy={copy} entry={e} />
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>

      <p>
        <Link href={href("/builder")}>{L("用組卡器檢查你的卡組 →", "Check your deck in the deck builder →")}</Link>
      </p>

      <section>
        <h2>{L("常見問題", "FAQ")}</h2>
        {faq.map((f) => (
          <div key={f.question}>
            <h3>{f.question}</h3>
            <p>{f.answer}</p>
          </div>
        ))}
      </section>
    </div>
  );
}
