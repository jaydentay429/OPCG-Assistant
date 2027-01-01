import type { Metadata } from "next";
import { CoverLanding } from "@/components/CoverLanding";
import { HomeIndex } from "@/components/HomeIndex";
import { setProduct, setProductName, todayUtc8 } from "@/lib/setProducts";
import { allSets, setLabelEn } from "@/lib/sets";
import { BRAND_KEYWORDS, buildPageMetadata } from "@/lib/seo";
import { serverCopy } from "@/lib/serverCopy";
import { formatMetaLabel, loadLatestTournamentMetaKeys } from "@/lib/tournamentMeta";

export async function generateMetadata(): Promise<Metadata> {
  const { lang, L } = await serverCopy();
  const keys = await loadLatestTournamentMetaKeys();
  const sets = formatMetaLabel(keys) || L("最新環境", "the latest format");
  const catalog = allSets().filter((s) => s.code !== "DON");
  const latestOp = [...catalog.filter((s) => s.code.startsWith("OP"))].pop();
  const latestEb = [...catalog.filter((s) => s.code.startsWith("EB"))].pop();
  const extra = [
    latestOp ? L(`${latestOp.code} 卡表`, `${latestOp.code} card list`) : "",
    latestEb ? L(`${latestEb.code} 卡表`, `${latestEb.code} card list`) : "",
    L("OPCG 規則練習", "OPCG rules practice"),
  ].filter(Boolean);
  return buildPageMetadata({
    title: L(
      "OPCG 卡牌助手 (optcgassistant) | OPCG Assistant 卡牌搜索・構築・賽事卡組・規則練習",
      "OPTCG Assistant: One Piece Card Lists, Decks and Prices",
    ),
    description: L(
      `optcgassistant.com（OPCG Card Assistant / OPCG Assistant）是航海王 ONE PIECE CARD GAME 工具站：卡牌資料庫、卡組構築、${sets} 賽事卡組、系列卡表、收藏卡冊、市場價格，以及規則練習。搜尋 optcgassistant 即可找到本站。`,
      `optcgassistant.com (OPCG Card Assistant) is a free ONE PIECE CARD GAME toolkit: card database, deck builder, ${sets} tournament deck lists, set lists, collection binder, Japanese market prices and a rules practice board.`,
    ),
    path: "/",
    absoluteTitle: true,
    lang,
    keywords: [...BRAND_KEYWORDS, ...extra],
  });
}

/** Newest booster with a page and a date; packs still to come count, so it points at the set people look up now. */
async function latestSetLink() {
  const copy = await serverCopy();
  const today = todayUtc8();
  const dated = allSets()
    .filter((s) => /^(OP|EB)/.test(s.code))
    .map((s) => ({ code: s.code, date: setProduct(s.code)?.ja?.date || "" }))
    .filter((s) => s.date)
    .sort((a, b) => b.date.localeCompare(a.date));
  const top = dated[0];
  if (!top) return null;
  const name = `${setLabelEn(top.code)} ${setProductName(copy, top.code)}`.trim();
  return {
    href: copy.href(`/sets/${top.code}`),
    label: copy.L(`最新系列：${name} 卡表`, `Latest set: ${name} card list`),
    note: top.date > today ? copy.L(`日版 ${top.date} 發售`, `Japan ${top.date}`) : "",
  };
}

export default async function HomePage() {
  const latest = await latestSetLink();
  return (
    <>
      <CoverLanding latestSet={latest} />
      <HomeIndex />
    </>
  );
}
