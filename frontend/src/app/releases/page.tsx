import type { Metadata } from "next";
import Link from "next/link";
import { SITE_URL, breadcrumbJsonLd, buildPageMetadata, faqPageJsonLd, jsonLdScript } from "@/lib/seo";
import { serverCopy, type ServerCopy } from "@/lib/serverCopy";
import {
  PRODUCTS_CHECKED_ON,
  allSetProducts,
  setProductName,
  todayUtc8,
  usdPrice,
  yenPrice,
  type SetProduct,
} from "@/lib/setProducts";
import { getSetPage, setLabelEn } from "@/lib/sets";

/** Release dates of every numbered product. All rows come from index/set_products.json. */

type Row = { code: string; label: string; name: string; product: SetProduct; ja: string; en: string };

function rowsFor(copy: ServerCopy): Row[] {
  return allSetProducts()
    .filter(({ product }) => product.ja?.date)
    .map(({ code, product }) => ({
      code,
      label: setLabelEn(code),
      name: setProductName(copy, code),
      product,
      ja: product.ja?.date || "",
      en: product.en?.date || "",
    }))
    .sort((a, b) => b.ja.localeCompare(a.ja) || b.code.localeCompare(a.code));
}

function split(copy: ServerCopy) {
  const today = todayUtc8();
  const rows = rowsFor(copy);
  // Upcoming: at least one language is not out yet. Soonest first.
  const upcoming = rows.filter((r) => r.ja > today || r.en > today).reverse();
  const out = rows.filter((r) => !upcoming.includes(r));
  return {
    upcoming,
    next: upcoming.find((r) => r.ja > today) || null,
    latest: out.find((r) => !r.code.startsWith("ST")) || null,
    packs: out.filter((r) => !r.code.startsWith("ST")),
    decks: out.filter((r) => r.code.startsWith("ST")),
  };
}

export async function generateMetadata(): Promise<Metadata> {
  const copy = await serverCopy();
  const { L } = copy;
  const { next } = split(copy);
  return buildPageMetadata({
    title: L(
      "OPCG 發售日程表｜海賊王卡牌補充包、起始牌組日版與英文版發售日",
      `One Piece TCG Release Schedule ${todayUtc8().slice(0, 4)}: All Sets and Dates`,
    ),
    description: L(
      `${next ? `下一彈 ${next.label}「${next.name}」日版 ${next.ja} 發售。` : ""}ONE PIECE 卡牌對戰所有補充包和起始牌組的日版、英文版發售日與建議售價，資料取自官網。`,
      `${next ? `Next set: ${next.label} ${next.name}, ${next.ja} in Japan${next.en ? ` and ${next.en} in English` : ""}. ` : ""}Japanese and English release dates and prices for every ONE PIECE CARD GAME booster pack and starter deck.`,
    ),
    path: "/releases",
    absoluteTitle: true,
    lang: copy.lang,
    keywords: [
      L("OPCG 發售日", "One Piece TCG release dates"),
      L("海賊王卡牌 發售日", "One Piece card game release schedule"),
      ...(next ? [L(`${next.code} 發售日`, `${next.code} release date`)] : []),
    ],
  });
}

function ReleaseTable({ copy, rows, price }: { copy: ServerCopy; rows: Row[]; price?: boolean }) {
  const { L, href } = copy;
  return (
    <table className="set-table release-table">
      <thead>
        <tr>
          <th scope="col">{L("編號", "Set")}</th>
          <th scope="col">{L("名稱", "Name")}</th>
          <th scope="col">{L("日版", "Japan")}</th>
          <th scope="col">{L("英文版", "English")}</th>
        </tr>
      </thead>
      <tbody>
        {rows.map((r) => {
          const yen = price ? yenPrice(r.product) : "";
          const usd = price ? usdPrice(r.product) : "";
          const via = [...(r.product.en_in || [])].sort((a, b) => a.date.localeCompare(b.date));
          return (
            <tr key={r.code}>
              <td className="set-table-id">{r.label}</td>
              <td>{getSetPage(r.code) ? <Link href={href(`/sets/${r.code}`)}>{r.name}</Link> : r.name}</td>
              <td>
                <time dateTime={r.ja}>{r.ja}</time>
                {yen ? <span className="set-printings">{L(`${yen} 日圓`, `¥${yen}`)}</span> : null}
              </td>
              <td>
                {r.en ? <time dateTime={r.en}>{r.en}</time> : null}
                {usd ? <span className="set-printings">{L(`${usd} 美元`, `US$${usd}`)}</span> : null}
                {!r.en && via.length
                  ? L(`收錄於 ${via.map((x) => setLabelEn(x.with)).join("、")}`, `In ${via.map((x) => setLabelEn(x.with)).join(", ")}`)
                  : null}
                {!r.en && !via.length ? "-" : null}
              </td>
            </tr>
          );
        })}
      </tbody>
    </table>
  );
}

export default async function ReleasesPage() {
  const copy = await serverCopy();
  const { L, href } = copy;
  const { upcoming, next, latest, packs, decks } = split(copy);
  const faq = [
    ...(next
      ? [
          {
            question: L("OPCG 下一彈是什麼？什麼時候發售？", "What is the next One Piece TCG set, and when does it release?"),
            answer: L(
              `下一彈是 ${next.label}「${next.name}」，日版 ${next.ja} 發售${next.en ? `，英文版 ${next.en} 發售` : ""}。`,
              `The next set is ${next.label} ${next.name}. It releases on ${next.ja} in Japan${next.en ? ` and ${next.en} in English` : ""}.`,
            ),
          },
        ]
      : []),
    ...(latest
      ? [
          {
            question: L("目前最新的補充包是哪一彈？", "What is the latest One Piece TCG booster set?"),
            answer: L(
              `最新的補充包是 ${latest.label}「${latest.name}」，日版 ${latest.ja} 發售${latest.en ? `，英文版 ${latest.en} 發售` : ""}。`,
              `The latest booster is ${latest.label} ${latest.name}, released ${latest.ja} in Japan${latest.en ? ` and ${latest.en} in English` : ""}.`,
            ),
          },
        ]
      : []),
    {
      question: L("OP、EB、PRB、PEB、ST 是什麼意思？", "What do OP, EB, PRB, PEB and ST mean?"),
      answer: L(
        "OP 是一般補充包，EB 是特殊補充包，PRB 是高級補充包，PEB 是高級特殊補充包，ST 是買來就能玩的起始牌組。後面的數字是第幾彈。",
        "OP is a regular booster pack, EB an extra booster, PRB a premium booster, PEB a premium extra booster and ST a ready-to-play starter deck. The number is the order of release.",
      ),
    },
  ];
  const faqLd = faqPageJsonLd(faq);
  const listLd = {
    "@context": "https://schema.org",
    "@type": "ItemList",
    name: L("OPCG 即將發售", "Upcoming One Piece TCG releases"),
    url: `${SITE_URL}${href("/releases")}`,
    numberOfItems: upcoming.length,
    itemListElement: upcoming.map((r, i) => ({
      "@type": "ListItem",
      position: i + 1,
      name: `${r.label} ${r.name} (${r.ja})`,
    })),
  };

  return (
    <div className="stack releases-page">
      {upcoming.length ? (
        <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: jsonLdScript(listLd) }} />
      ) : null}
      {faqLd ? (
        <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: jsonLdScript(faqLd, { allowFaq: true }) }} />
      ) : null}
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{
          __html: jsonLdScript(
            breadcrumbJsonLd([
              { name: L("首頁", "Home"), path: href("/") },
              { name: L("發售日程", "Release dates"), path: href("/releases") },
            ]),
          ),
        }}
      />
      <h1 className="page-title">{L("OPCG 發售日程表", "One Piece TCG release dates")}</h1>
      {next ? <p className="set-summary">{faq[0].answer}</p> : null}
      {upcoming.length ? (
        <section>
          <h2>{L("即將發售", "Coming up")}</h2>
          <ReleaseTable copy={copy} rows={upcoming} price />
        </section>
      ) : null}
      <section>
        <h2>{L("已發售的補充包", "Released booster packs")}</h2>
        <ReleaseTable copy={copy} rows={packs} />
      </section>
      <section>
        <h2>{L("已發售的起始牌組", "Released starter decks")}</h2>
        <ReleaseTable copy={copy} rows={decks} />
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
      <p className="muted set-source">
        {L(
          `資料取自日文、英文和繁體中文官網的產品頁，${PRODUCTS_CHECKED_ON} 核對。官方可能改期，購買前請再看`,
          `Taken from the product pages of the Japanese, English and Traditional Chinese official sites, checked ${PRODUCTS_CHECKED_ON}. Dates can move, so check the `,
        )}
        <a href="https://www.onepiece-cardgame.com/products/" target="_blank" rel="noopener noreferrer nofollow">
          {L("官網產品頁", "official product page")}
        </a>
        {L("。", " before you buy.")}
      </p>
    </div>
  );
}
