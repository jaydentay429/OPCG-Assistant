import type { Metadata } from "next";
import { LegalDoc } from "@/components/LegalDoc";
import { buildPageMetadata } from "@/lib/seo";
import { serverCopy } from "@/lib/serverCopy";

export async function generateMetadata(): Promise<Metadata> {
  const { lang, L } = await serverCopy();
  return buildPageMetadata({
    title: L("隱私說明 | OPCG 卡牌助手", "Privacy Policy | OPCG Card Assistant"),
    description: L("OPCG 卡牌助手（optcgassistant.com）的隱私說明。", "Privacy notice for OPCG Card Assistant (optcgassistant.com)."),
    path: "/legal/privacy",
    absoluteTitle: true,
    lang,
  });
}

export default function PrivacyPage() {
  return <LegalDoc doc="privacy" />;
}
