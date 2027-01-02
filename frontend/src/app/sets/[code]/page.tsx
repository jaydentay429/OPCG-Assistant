import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";
import cardLastmod from "@/generated/card-lastmod.json";
import { displayCardId } from "@/lib/cardId";
import { localizeCardName } from "@/lib/cardLocale";
import { fetchEnvironmentCardUsage, tierListName, topCardsOfSet, type EnvironmentUsage } from "@/lib/deckRanking";
import { localizeFilterToken } from "@/lib/filterLabels";
import { formatShare, leaderDisplayName } from "@/lib/leaders";
import {
  SITE_URL,
  breadcrumbJsonLd,
  buildPageMetadata,
  faqPageJsonLd,
  jsonLdScript,
} from "@/lib/seo";
import { serverCopy, type ServerCopy } from "@/lib/serverCopy";
import { ANNOUNCED_SETS } from "@/lib/announcedSets";
import { rarityCounts, setTableRows, unrevealedNumbers, type SetTableRow } from "@/lib/setFacts";
import { setProduct, setProductName, todayUtc8, usdPrice, yenPrice } from "@/lib/setProducts";
import { allSets, cardsByNumber, getSetPage, setLabel, setLabelEn, type SetCardRow, type SetIndexEntry } from "@/lib/sets";

const LASTMOD = cardLastmod as Record<string, string>;

function cardName(copy: ServerCopy, c: SetCardRow): string {
  if (copy.lang === "en") return c.en || c.name;
  if (copy.lang === "zh-Hans") return copy.hans(localizeCardName(c.name, c.en, "zh-Hans") || c.name);
  return c.name;
}

function kindOf(copy: ServerCopy, code: string): string {
  if (/^OP/.test(code)) return copy.L("補充包", "booster pack");
  if (/^EB/.test(code)) return copy.L("特殊補充包", "extra booster");
  if (/^PRB/.test(code)) return copy.L("高級補充包", "premium booster");
  if (/^PEB/.test(code)) return copy.L("高級特殊補充包", "premium extra booster");
  if (/^ST/.test(code)) return copy.L("起始牌組", "starter deck");
  return copy.L("系列", "set");
}

/** Everything the page, its metadata and its FAQ state about one set. */
function setView(copy: ServerCopy, set: SetIndexEntry) {
  const { L } = copy;
  const { code } = set;
  const label = copy.lang === "en" ? setLabelEn(code) : copy.hans(setLabel(code));
  const product = setProduct(code);
  const name = setProductName(copy, code);
  const rows = setTableRows(set.cards);
  const fullLabel = name ? L(`${label} ${name}`, `${label} ${name}`) : label;
  const unconfirmed = rows.filter((c) => c.unconfirmed).length;
  // The official list is not out: what the product page announced, and the numbers still missing.
  const announced = unconfirmed || !rows.length ? ANNOUNCED_SETS[code] || null : null;
  const reprints = cardsByNumber(announced?.reprints?.ids || []);
  const unrevealed = announced ? unrevealedNumbers(rows) : [];
  const rarities = rarityCounts(rows);
  const rarityText = rarities.map((r) => `${r.rarity} ${r.count}`).join(L("、", ", "));
  const leaders = rows.filter((c) => c.type === "Leader");
  const secrets = rows.filter((c) => c.rarity === "SEC");
  const updated = set.cards.map((c) => LASTMOD[c.id] || "").sort().at(-1)?.slice(0, 10) || "";
  return { code, label, name, fullLabel, product, rows, unconfirmed, announced, reprints, unrevealed, rarities, rarityText, leaders, secrets, updated };
}

type SetView = ReturnType<typeof setView>;

function listCards(copy: ServerCopy, cards: SetCardRow[]): string {
  return cards
    .map((c) => copy.L(`${displayCardId(c.id)} ${cardName(copy, c)}`, `${displayCardId(c.id)} ${cardName(copy, c)}`))
    .join(copy.L("、", ", "));
}

function countText(copy: ServerCopy, v: SetView): string {
  const n = v.rows.length;
  const s = n === 1 ? "" : "s";
  if (v.code === "DON") return copy.L(`本站收錄 ${n} 張`, `${n} cards on this site`);
  if (!n && v.reprints.length) {
    return copy.L(
      `目前已公開 ${v.reprints.length} 種再錄卡，${v.label} 編號的卡還沒有公開`,
      `${v.reprints.length} reprints revealed so far and no ${v.label}-numbered cards yet`,
    );
  }
  if (!n) return copy.L("還沒有公開卡牌", "no cards revealed yet");
  // PRB packs are mostly reprints under their original numbers, so this is not the pack's size.
  if (/^PRB/.test(v.code)) return copy.L(`PRB 編號卡 ${n} 張`, `${n} PRB-numbered card${s}`);
  return v.unconfirmed
    ? copy.L(`目前公開 ${n} 張`, `${n} card${s} revealed so far`)
    : copy.L(`共 ${n} 張（依卡號計）`, `${n} card number${s}`);
}

function releaseText(copy: ServerCopy, v: SetView): string {
  const { ja, en } = v.product || {};
  const parts = [
    ja?.date ? copy.L(`日版 ${ja.date}`, `${ja.date} in Japan`) : "",
    en?.date ? copy.L(`英文版 ${en.date}`, `${en.date} in English`) : "",
  ].filter(Boolean);
  return parts.join(copy.L("，", " and "));
}

/** "released" once the Japanese pack is out, "releasing" before that. */
function releaseVerb(v: SetView): string {
  return (v.product?.ja?.date || "") > todayUtc8() ? "releasing" : "released";
}

function titleFor(copy: ServerCopy, v: SetView): string {
  if (v.code === "P") return copy.L("P 宣傳卡卡表｜海賊王卡牌 OPCG Promo", "Promo (P) Card List | One Piece TCG");
  if (!v.rows.length) {
    return copy.L(`${v.fullLabel} 發售日、價格與卡表｜海賊王卡牌`, `${v.fullLabel} Release Date, Price and Card List | One Piece TCG`);
  }
  return copy.L(`${v.fullLabel} 卡表｜海賊王卡牌 OPCG ${v.code}`, `${v.fullLabel} Card List | One Piece TCG ${v.code}`);
}

function descriptionFor(copy: ServerCopy, v: SetView): string {
  if (v.code === "DON") {
    return copy.L(
      `ONE PIECE 卡牌對戰（OPCG，海賊王卡牌）的 DON!! 卡一覽，${countText(copy, v)}，點卡號看卡圖和價格。`,
      `Every ONE PIECE CARD GAME DON!! card we track: ${countText(copy, v)}, with art and prices.`,
    );
  }
  const release = releaseText(copy, v);
  if (!v.rows.length && v.reprints.length) {
    return copy.L(
      `${v.fullLabel}（海賊王卡牌${kindOf(copy, v.code)}）${release} 發售。整理官網公布的售價、每包張數和種類數，並列出已公開的 ${v.reprints.length} 種再錄卡；${v.label} 編號的卡公開後會列在這裡。`,
      `${v.fullLabel}, a One Piece TCG ${kindOf(copy, v.code)}, releases ${release}. Official price, cards per pack and the ${v.reprints.length} reprints revealed so far. ${v.label}-numbered cards will be added once revealed.`,
    );
  }
  if (!v.rows.length) {
    return copy.L(
      `${v.fullLabel}（海賊王卡牌${kindOf(copy, v.code)}）${release} 發售。整理官網公布的售價、每包張數和種類數，卡牌公開後會列在這裡。`,
      `${v.fullLabel}, a One Piece TCG ${kindOf(copy, v.code)}, releases ${release}. Official price, cards per pack and number of types, with the card list added as cards are revealed.`,
    );
  }
  return copy.L(
    `${v.fullLabel} 全卡表：${countText(copy, v)}${release ? `，${release} 發售` : ""}。附每張卡的稀有度、顏色、種類、費用與力量，點卡號看效果和價格。`,
    `${v.fullLabel} card list: ${countText(copy, v)}${release ? `, ${releaseVerb(v)} ${release}` : ""}. Rarity, color, type, cost and power for every card, with links to effects and prices.`,
  );
}

const SET_TOP_CARDS = 10;

/** The set's cards that current tournament decks play most; empty when the set sees no play. */
function playedCards(usage: EnvironmentUsage | null, v: SetView) {
  if (!usage) return [];
  const byId = new Map(v.rows.map((c) => [c.id, c]));
  return topCardsOfSet(usage.data, [...byId.keys()], SET_TOP_CARDS).map((u) => ({ ...u, card: byId.get(u.id)! }));
}

type PlayedCard = ReturnType<typeof playedCards>[number];

function faqFor(
  copy: ServerCopy,
  v: SetView,
  usage: EnvironmentUsage | null,
  played: PlayedCard[],
): Array<{ question: string; answer: string }> {
  const { L } = copy;
  const { label, product } = v;
  const items: Array<{ question: string; answer: string }> = [];
  if (v.code !== "DON" && !/^PRB/.test(v.code)) items.push({
    question: L(`${label} 有幾張卡？`, `How many cards are in ${label}?`),
    answer: v.announced
      ? L(
          `官網寫的是全 ${v.announced.types} 種（種類數通常包含異畫，不等於卡號數：EB-05 官網寫全 75+2 種，卡號是 61 個）。${v.rows.length ? `本站目前收錄已公開的 ${v.rows.length} 個卡號` : v.reprints.length ? `目前已公開 ${v.reprints.length} 種再錄卡，${label} 編號的卡還沒有公開` : "目前還沒有公開卡牌"}，總卡號數要等官方卡表公布。`,
          `The official product page lists ${v.announced.types} types. Types usually include alternate arts, so this is not the number of card numbers: EB-05 was listed as 75+2 types and has 61 numbers. ${v.rows.length ? `This site lists the ${v.rows.length} numbers revealed so far` : v.reprints.length ? `${v.reprints.length} reprints have been revealed, but no ${label}-numbered cards yet` : "No cards have been revealed yet"}; the full count will be known when the official card list is published.`,
        )
      : v.unconfirmed
      ? L(
          `官方目前公開 ${v.rows.length} 張，完整張數要等官方卡表公布。`,
          `${v.rows.length} cards have been revealed so far. The full count will be known when the official card list is published.`,
        )
      : L(
          `依卡號計共 ${v.rows.length} 張：${v.rarityText}。異畫和重印不另計。`,
          `${countText(copy, v)}: ${v.rarityText}. Alternate arts and reprints are not counted.`,
        ),
  });
  if (product?.ja?.date) {
    const yen = yenPrice(product);
    const usd = usdPrice(product);
    const per = /^ST/.test(v.code) ? L("每套", "per deck") : L("每包", "per pack");
    const via = (product.en_in || []).map((x) => ({ ...x, label: setLabelEn(x.with) })).sort((a, b) => a.date.localeCompare(b.date));
    items.push({
      question: L(`${label} 什麼時候發售？多少錢？`, `What is the release date and price of ${label}?`),
      answer: [
        L(
          `日版發售日是 ${product.ja.date}${yen ? `，建議售價${per} ${yen} 日圓（含稅）` : ""}。`,
          `The Japanese release date is ${product.ja.date}${yen ? `, at ¥${yen} ${per} (tax included)` : ""}.`,
        ),
        product.en?.date
          ? L(
              `英文版發售日是 ${product.en.date}${usd ? `，建議售價${per} ${usd} 美元` : ""}。`,
              `The English release date is ${product.en.date}${usd ? `, at US$${usd} ${per}` : ""}.`,
            )
          : "",
        via.length
          ? L(
              `英文版沒有單獨發售，卡牌分別收錄在 ${via.map((x) => `${x.label}（${x.date}）`).join("和 ")}。`,
              `There is no separate English pack; the cards came in the English ${via.map((x) => `${x.label} (${x.date})`).join(" and ")} boosters.`,
            )
          : "",
      ]
        .filter(Boolean)
        .join(L("", " ")),
    });
  }
  if (v.leaders.length && v.code !== "P") {
    items.push({
      question: L(`${label} 有哪些領袖卡？`, `Which leaders are in ${label}?`),
      answer: L(
        `${v.unconfirmed ? "目前公開" : "共"} ${v.leaders.length} 張領袖：${listCards(copy, v.leaders)}。`,
        `${v.leaders.length} leader${v.leaders.length > 1 ? "s" : ""}${v.unconfirmed ? " so far" : ""}: ${listCards(copy, v.leaders)}.`,
      ),
    });
  }
  if (v.secrets.length) {
    items.push({
      question: L(`${label} 的 SEC 是哪幾張？`, `What are the secret rares in ${label}?`),
      answer: L(`${listCards(copy, v.secrets)}。`, `${listCards(copy, v.secrets)}.`),
    });
  }
  if (usage && played.length >= 3) {
    const top = played
      .slice(0, 5)
      .map((p) => `${displayCardId(p.id)} ${cardName(copy, p.card)} ${formatShare(p.decks, usage.data.total_decks)}`)
      .join(L("、", ", "));
    items.push({
      question: L(`${label} 哪些卡在比賽最常用？`, `Which ${label} cards see the most tournament play?`),
      answer: L(
        `${usage.env.key} 環境最近 30 天的 ${usage.data.total_decks} 套公開上榜卡組裡，使用率最高的是：${top}。`,
        `Across ${usage.data.total_decks} published ${usage.env.key} top-placing decks from the last 30 days: ${top}.`,
      ),
    });
  }
  return items;
}

export async function generateMetadata({
  params,
}: {
  params: Promise<{ code: string }>;
}): Promise<Metadata> {
  const { code: raw } = await params;
  const code = decodeURIComponent(raw).toUpperCase();
  const copy = await serverCopy();
  const set = getSetPage(code);
  if (!set) {
    return buildPageMetadata({
      title: copy.L(`${code} 卡表｜OPCG 卡牌助手`, `${code} Card List | OPCG Card Assistant`),
      description: copy.L(`查詢 OPCG 系列 ${code} 的卡牌列表。`, `ONE PIECE CARD GAME ${code} card list.`),
      path: `/sets/${encodeURIComponent(code)}`,
      absoluteTitle: true,
      lang: copy.lang,
    });
  }
  const v = setView(copy, set);
  return buildPageMetadata({
    title: titleFor(copy, v),
    description: descriptionFor(copy, v),
    path: `/sets/${encodeURIComponent(code)}`,
    absoluteTitle: true,
    lang: copy.lang,
    keywords: [
      code,
      v.label,
      v.name,
      copy.L(`${code} 卡表`, `${code} card list`),
      "OPCG",
      "OPTCG",
      copy.L("海賊王卡牌", "One Piece TCG"),
      "ONE PIECE CARD GAME",
    ].filter(Boolean),
  });
}

function ColorCell({ copy, row }: { copy: ServerCopy; row: SetTableRow }) {
  return (
    <>
      {(row.colors || []).map((c) => (
        <span key={c} className="set-color" data-color={c.toLowerCase()}>
          {localizeFilterToken("color", c, copy.lang) || c}
        </span>
      ))}
    </>
  );
}

/** Dates, price and contents from the official product pages, shown until the card list is out. */
function AnnouncedFacts({ copy, v }: { copy: ServerCopy; v: SetView }) {
  const { L } = copy;
  const { announced, product } = v;
  if (!announced) return null;
  const yen = yenPrice(product);
  const usd = usdPrice(product);
  const { ja, en } = announced.cardsPerPack;
  return (
    <dl className="set-facts">
      {product?.ja?.date ? (
        <div>
          <dt>{L("日版發售", "Japanese release")}</dt>
          <dd>
            <time dateTime={product.ja.date}>{product.ja.date}</time>
            <span>{L(`每包 ${ja} 張${yen ? `，${yen} 日圓（含稅）` : ""}`, `${ja} cards per pack${yen ? `, ¥${yen} (tax included)` : ""}`)}</span>
          </dd>
        </div>
      ) : null}
      {product?.en?.date ? (
        <div>
          <dt>{L("英文版發售", "English release")}</dt>
          <dd>
            <time dateTime={product.en.date}>{product.en.date}</time>
            <span>
              {[en ? L(`每包 ${en} 張`, `${en} cards per pack`) : "", usd ? L(`每包 ${usd} 美元`, `US$${usd} per pack`) : ""]
                .filter(Boolean)
                .join(L("，", ", "))}
            </span>
          </dd>
        </div>
      ) : null}
      <div>
        <dt>{L("官網公布種類", "Official type count")}</dt>
        <dd>
          <strong>{L(`全 ${announced.types} 種`, `${announced.types} types`)}</strong>
          <span>{announced.allFoil ? L("全部都是閃卡，通常含異畫", "Every card is foil; usually includes alternate arts") : L("通常含異畫，不等於卡號數", "Usually includes alternate arts")}</span>
        </dd>
      </div>
    </dl>
  );
}

export default async function SetPage({ params }: { params: Promise<{ code: string }> }) {
  const { code: raw } = await params;
  const code = decodeURIComponent(raw).toUpperCase();
  const set = getSetPage(code);
  if (!set) notFound();
  const copy = await serverCopy();
  const { L, href } = copy;
  const v = setView(copy, set);
  const { label, product, rows } = v;
  const path = `/sets/${encodeURIComponent(code)}`;
  const usage = await fetchEnvironmentCardUsage().catch(() => null);
  const played = playedCards(usage, v);
  const faq = faqFor(copy, v, usage, played);
  const faqLd = faqPageJsonLd(faq);
  const release = releaseText(copy, v);
  const otherNames = [
    copy.lang !== "en" && product?.en?.name ? product.en.name : "",
    product?.ja?.name && product.ja.name !== v.name ? product.ja.name : "",
  ].filter((x, i, all) => x && x.toLowerCase() !== v.name.toLowerCase() && all.indexOf(x) === i);
  const family = allSets().filter((s) => s.code.replace(/\d+$/, "") === code.replace(/\d+$/, ""));
  const at = family.findIndex((s) => s.code === code);
  const neighbors = [family[at - 1], family[at + 1]].filter(Boolean);
  const hasTable = rows.some((r) => r.type);
  const tableRows: Array<SetTableRow | string> = [...rows, ...v.unrevealed].sort((a, b) =>
    v.unrevealed.length ? (typeof a === "string" ? a : a.id).localeCompare(typeof b === "string" ? b : b.id) : 0,
  );
  const collectionLd = {
    "@context": "https://schema.org",
    "@type": "CollectionPage",
    name: titleFor(copy, v),
    url: `${SITE_URL}${href(path)}`,
    description: descriptionFor(copy, v),
    inLanguage: copy.lang,
    ...(v.updated ? { dateModified: v.updated } : {}),
    isPartOf: { "@type": "WebSite", name: L("OPCG 卡牌助手", "OPCG Card Assistant"), url: SITE_URL },
    mainEntity: {
      "@type": "ItemList",
      numberOfItems: rows.length,
      itemListElement: rows.map((c, i) => ({
        "@type": "ListItem",
        position: i + 1,
        name: L(`${displayCardId(c.id)} ${cardName(copy, c)}`, `${displayCardId(c.id)} ${cardName(copy, c)}`),
        url: `${SITE_URL}${href(`/cards/${encodeURIComponent(c.id)}`)}`,
      })),
    },
  };

  return (
    <div className="stack set-page">
      <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: jsonLdScript(collectionLd) }} />
      {faqLd ? (
        <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: jsonLdScript(faqLd, { allowFaq: true }) }} />
      ) : null}
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{
          __html: jsonLdScript(
            breadcrumbJsonLd([
              { name: L("首頁", "Home"), path: href("/") },
              { name: L("系列卡表", "Set lists"), path: href("/sets") },
              { name: label, path: href(path) },
            ]),
          ),
        }}
      />
      <nav className="set-page-nav muted">
        <Link href={href("/sets")}>{L("系列卡表", "Set lists")}</Link>
        {" / "}
        <span>{label}</span>
      </nav>
      <h1 className="page-title">{L(`${v.fullLabel} 卡表`, `${v.fullLabel} card list`)}</h1>
      <p className="set-summary">
        {L(
          `${label}${v.name ? `「${v.name}」` : ""}${otherNames.length ? `（${otherNames.join("，")}）` : ""}是 ONE PIECE 卡牌對戰（OPCG，海賊王卡牌）的${kindOf(copy, code)}，${countText(copy, v)}${release ? `，${release} 發售` : ""}。`,
          `${label}${v.name ? ` ${v.name}` : ""}${otherNames.length ? ` (${otherNames.join(", ")})` : ""} is a ONE PIECE CARD GAME (One Piece TCG, OPTCG) ${kindOf(copy, code)} with ${countText(copy, v)}${release ? `, ${releaseVerb(v)} ${release}` : ""}.`,
        )}
        {/^PRB/.test(code)
          ? L(
              " 這個產品以舊卡重印為主，重印卡沿用原本卡號，這裡只列 PRB 編號的卡。",
              " Most of its cards are reprints that keep their original numbers; only PRB-numbered cards are listed here.",
            )
          : ""}
      </p>
      {v.announced ? <AnnouncedFacts copy={copy} v={v} /> : null}
      {v.unconfirmed ? (
        <p className="set-unconfirmed-note" role="note">
          <span className="set-card-unconfirmed">{L("未確認 Unconfirmed", "Unconfirmed")}</span>{" "}
          {L(
            `官方卡表尚未公開本系列。標示「未確認」的 ${v.unconfirmed} 張取自官方公開的卡圖（官方 X 或直播），中文為本站暫譯，效果以發售後的官方卡表為準；卡圖為發售前的暫用圖，官方卡表公開後會更新。`,
            `This set is not on the official card list yet. The ${v.unconfirmed} cards marked "Unconfirmed" come from official reveals (the official X account or stream); text and images are provisional, and the official card list after release is the final word.`,
          )}
        </p>
      ) : null}

      {v.rarities.length > 1 ? (
        <section>
          <h2>{L("稀有度分布", "Rarity breakdown")}</h2>
          <ol className="set-rarity">
            {v.rarities.map((r) => (
              <li key={r.rarity} data-rarity={r.rarity} style={{ flexGrow: r.count }}>
                <span>{r.rarity}</span> <strong>{r.count}</strong>
              </li>
            ))}
          </ol>
        </section>
      ) : null}

      {usage && played.length ? (
        <section>
          <h2>{L(`${label} 比賽最常用的卡`, `Most played ${label} cards`)}</h2>
          <p className="muted">
            {L(
              `使用率＝放這張卡的卡組 ÷ ${usage.env.key} 環境最近 30 天的 ${usage.data.total_decks} 套公開上榜卡組。不含領袖卡。`,
              `Play rate = decks playing the card ÷ ${usage.data.total_decks} published top-placing decks in ${usage.env.key} over the last 30 days. Leaders are not included.`,
            )}
          </p>
          <div className="leader-table-wrap">
            <table className="leader-table card-usage-table">
              <thead>
                <tr>
                  <th scope="col">{L("使用率", "Play rate")}</th>
                  <th scope="col">{L("卡牌", "Card")}</th>
                  <th scope="col">{L("最常用的領袖", "Top leader")}</th>
                </tr>
              </thead>
              <tbody>
                {played.map((p) => {
                  const top = p.leaders[0];
                  return (
                    <tr key={p.id}>
                      <td>{formatShare(p.decks, usage.data.total_decks)}</td>
                      <td>
                        <Link href={href(`/cards/${encodeURIComponent(p.id)}`)}>
                          {cardName(copy, p.card)} <span className="tier-entry-id">{displayCardId(p.id)}</span>
                        </Link>
                      </td>
                      <td className="card-usage-leader">
                        <Link href={href(`/leaders/${encodeURIComponent(top.leader)}`)}>
                          {leaderDisplayName({ ...usage.data.leaders[top.leader], leader: top.leader }, copy.lang)}{" "}
                          <span className="tier-entry-id">{displayCardId(top.leader)}</span>
                        </Link>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        </section>
      ) : null}

      {v.announced?.reprints && v.reprints.length ? (
        <section>
          <h2>{L("已公開的再錄卡", "Reprints revealed so far")}</h2>
          <p className="muted">
            {L(
              `官方在 ${v.announced.reprints.announcedOn} 的 `,
              `The official `,
            )}
            <a href={v.announced.reprints.source} target="_blank" rel="noopener noreferrer nofollow">
              {L("YouTube 節目", "YouTube show")}
            </a>
            {L(
              `公布，${label} 收錄 ${v.announced.reprints.total} 種再錄卡，目前公開了這 ${v.reprints.length} 種。再錄卡沿用原本的卡號，換上新的卡圖；下面連到原卡號的卡頁。`,
              ` on ${v.announced.reprints.announcedOn} said ${label} includes ${v.announced.reprints.total} reprinted cards and showed these ${v.reprints.length}. Reprints keep their original numbers and get new art; the links open the original card pages.`,
            )}
          </p>
          <ul className="set-card-list">
            {v.reprints.map((c) => (
              <li key={c.id}>
                <Link href={href(`/cards/${encodeURIComponent(c.id)}`)}>
                  <span className="set-card-id">{displayCardId(c.id)}</span>
                  <span>{cardName(copy, c)}</span>
                </Link>
              </li>
            ))}
          </ul>
        </section>
      ) : null}

      <section>
        <h2>{L(`${label} 全部卡牌`, `All ${label} cards`)}</h2>
        {rows.length ? (
          <p className="muted">{L("點卡名看效果、異畫和市價。", "Open a card for its effect, alternate arts and market price.")}</p>
        ) : (
          <p className="muted">
            {L(
              `官方還沒有公開 ${label} ${v.reprints.length ? "編號" : ""}的卡牌。公開後會依卡號列在這裡。`,
              `No ${label}${v.reprints.length ? "-numbered" : ""} cards have been revealed yet. They will be listed here by number once they are.`,
            )}
          </p>
        )}
        {v.unrevealed.length ? (
          <p className="muted">
            {L(
              `目前最大的已公開卡號是 ${displayCardId(rows[rows.length - 1].id)}，中間還有 ${v.unrevealed.length} 個卡號未公開。後面是否還有卡號，要等官方卡表。`,
              `The highest number revealed so far is ${displayCardId(rows[rows.length - 1].id)}, with ${v.unrevealed.length} numbers before it still unrevealed. Whether the set goes further will be known from the official list.`,
            )}
          </p>
        ) : null}
        {hasTable ? (
          <table className="set-table">
            <thead>
              <tr>
                <th scope="col">{L("卡號", "No.")}</th>
                <th scope="col">{L("卡名", "Name")}</th>
                <th scope="col">{L("稀有度", "Rarity")}</th>
                <th scope="col">{L("顏色", "Color")}</th>
                <th scope="col">{L("種類", "Type")}</th>
                <th scope="col" className="set-num">{L("費用", "Cost")}</th>
                <th scope="col" className="set-num">{L("力量", "Power")}</th>
              </tr>
            </thead>
            <tbody>
              {tableRows.map((c) => typeof c === "string" ? (
                <tr key={c} className="set-row-unrevealed">
                  <td className="set-table-id">{displayCardId(c)}</td>
                  <td colSpan={6}>{L("未公開", "Not revealed yet")}</td>
                </tr>
              ) : (
                <tr key={c.id}>
                  <td className="set-table-id">{displayCardId(c.id)}</td>
                  <td>
                    <Link href={href(`/cards/${encodeURIComponent(c.id)}`)}>{cardName(copy, c)}</Link>
                    {c.unconfirmed ? <span className="set-card-unconfirmed">{L("未確認", "Unconfirmed")}</span> : null}
                    {c.otherPrintings ? (
                      <span className="set-printings">
                        {L(`另有 ${c.otherPrintings} 個版本`, `${c.otherPrintings} other printing${c.otherPrintings > 1 ? "s" : ""}`)}
                      </span>
                    ) : null}
                  </td>
                  <td>{c.rarity || "-"}</td>
                  <td>
                    <ColorCell copy={copy} row={c} />
                  </td>
                  <td>{localizeFilterToken("type", c.type || "", copy.lang) || c.type || "-"}</td>
                  <td className="set-num">
                    {c.cost == null ? "-" : c.type === "Leader" ? L(`生命 ${c.cost}`, `Life ${c.cost}`) : c.cost}
                  </td>
                  <td className="set-num">{c.power ?? "-"}</td>
                </tr>
              ))}
            </tbody>
          </table>
        ) : rows.length ? (
          <ul className="set-card-list">
            {rows.map((c) => (
              <li key={c.id}>
                <Link href={href(`/cards/${encodeURIComponent(c.id)}`)}>
                  <span className="set-card-id">{displayCardId(c.id)}</span>
                  <span>{cardName(copy, c)}</span>
                </Link>
              </li>
            ))}
          </ul>
        ) : null}
      </section>

      {faq.length ? (
        <section className="set-faq">
          <h2>{L("常見問題", "FAQ")}</h2>
          {faq.map((f) => (
            <div key={f.question}>
              <h3>{f.question}</h3>
              <p>{f.answer}</p>
            </div>
          ))}
        </section>
      ) : null}

      <nav className="set-more" aria-label={L("相關頁面", "Related pages")}>
        {neighbors.map((s) => (
          <Link key={s.code} href={href(`/sets/${encodeURIComponent(s.code)}`)}>
            {L(`${setLabel(s.code)} 卡表`, `${setLabelEn(s.code)} card list`)}
          </Link>
        ))}
        <Link href={href("/releases")}>{L("發售日程", "Release dates")}</Link>
        <Link href={href("/tier-list")}>{tierListName(copy.lang)}</Link>
        <Link href={href("/leaders")}>{L("領袖賽事統計", "Leader stats")}</Link>
        <Link href={href("/banlist")}>{L("禁卡表", "Ban list")}</Link>
      </nav>
      <p className="muted set-source">
        {v.updated ? L(`卡牌資料更新於 ${v.updated}。`, `Card data updated ${v.updated}.`) : ""}
        {product?.ja?.url ? (
          <>
            {" "}
            {L("產品名稱、發售日和售價取自", "Product name, dates and prices come from the ")}
            <a href={product.ja.url} target="_blank" rel="noopener noreferrer nofollow">
              {L("日文官網", "Japanese")}
            </a>
            {product.en?.url ? (
              <>
                {L("和", " and ")}
                <a href={product.en.url} target="_blank" rel="noopener noreferrer nofollow">
                  {L("英文官網", "English")}
                </a>
              </>
            ) : null}
            {L("。", " official sites.")}
          </>
        ) : null}
      </p>
    </div>
  );
}
