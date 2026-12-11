import type { Metadata } from "next";
import { Suspense } from "react";
import { PlayPageClient } from "@/components/play/PlayPageClient";
import { SITE_URL, jsonLdScript } from "@/lib/seo";
import { playPageMetadata } from "@/lib/playSeo";

export const metadata: Metadata = playPageMetadata({
  title: "規則練習（房間 / AI）| OPCG 卡牌助手",
  description:
    "非官方的 OPCG 規則練習工具：開房間和朋友練習，或與 AI 練習。載入自製卡組，熟悉回合、阻擋、反擊與卡牌效果流程。不是 ONE PIECE CARD GAME 的數位版本。",
  path: "/play",
});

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
