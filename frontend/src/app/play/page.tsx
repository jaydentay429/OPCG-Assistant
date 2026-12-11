import type { Metadata } from "next";
import { Suspense } from "react";
import { PlayPageClient } from "@/components/play/PlayPageClient";
import { SITE_URL, jsonLdScript } from "@/lib/seo";
import { playPageMetadata } from "@/lib/playSeo";
import { serverCopy } from "@/lib/serverCopy";

export async function generateMetadata(): Promise<Metadata> {
  const { lang, L } = await serverCopy();
  return playPageMetadata({
    title: L("規則練習（房間 / AI）| OPCG 卡牌助手", "Rules Practice (rooms / AI) | OPCG Card Assistant"),
    description: L(
      "非官方的 OPCG 規則練習工具：開房間和朋友練習，或與 AI 練習。載入自製卡組，熟悉回合、阻擋、反擊與卡牌效果流程。不是 ONE PIECE CARD GAME 的數位版本。",
      "An unofficial OPCG rules practice tool: practice with a friend in a room or against the AI. Load your own deck to learn the turn flow, blocking, counters and card effects. Not a digital version of the ONE PIECE CARD GAME.",
    ),
    path: "/play",
    lang,
  });
}

const playJsonLd = {
  "@context": "https://schema.org",
  "@type": "WebApplication",
  name: "OPCG 規則練習",
  url: `${SITE_URL}/play`,
  applicationCategory: "EducationalApplication",
  operatingSystem: "Web",
  description: "學習 OPCG 回合流程的非官方規則練習工具：可開房間或與 AI 練習，支援載入自製卡組。不是 ONE PIECE CARD GAME 的數位版本。",
  isPartOf: {
    "@type": "WebSite",
    name: "OPCG 卡牌助手",
    url: SITE_URL,
  },
};

export default function PlayPage() {
  return (
    <>
      <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: jsonLdScript(playJsonLd) }} />
      <Suspense fallback={<div className="page-loading" role="status" aria-busy="true"><span className="page-spinner" /></div>}>
        <PlayPageClient />
      </Suspense>
    </>
  );
}
