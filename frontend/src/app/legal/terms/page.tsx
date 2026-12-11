import type { Metadata } from "next";
import { LegalDoc } from "@/components/LegalDoc";
import { buildPageMetadata } from "@/lib/seo";
import { serverCopy } from "@/lib/serverCopy";

export async function generateMetadata(): Promise<Metadata> {
  const { lang, L } = await serverCopy();
  return buildPageMetadata({
    title: L("使用條款 | OPCG 卡牌助手", "Terms of Use | OPCG Card Assistant"),
    description: L("OPCG 卡牌助手（optcgassistant.com）的使用條款。", "Terms of use for OPCG Card Assistant (optcgassistant.com)."),
    path: "/legal/terms",
    absoluteTitle: true,
    lang,
  });
}

export default function TermsPage() {
  return <LegalDoc doc="terms" />;
}
