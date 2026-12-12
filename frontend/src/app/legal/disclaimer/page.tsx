import type { Metadata } from "next";
import { LegalDoc } from "@/components/LegalDoc";
import { buildPageMetadata } from "@/lib/seo";
import { serverCopy } from "@/lib/serverCopy";

export async function generateMetadata(): Promise<Metadata> {
  const { lang, L } = await serverCopy();
  return buildPageMetadata({
    title: L("免責聲明 | OPCG 卡牌助手", "Disclaimer | OPCG Card Assistant"),
    description: L("OPCG 卡牌助手的非官方粉絲工具聲明、版權與權利人聯絡方式。", "Unofficial fan-tool disclaimer, copyright notice and rights-holder contact for OPCG Card Assistant."),
    path: "/legal/disclaimer",
    absoluteTitle: true,
    lang,
  });
}

export default function DisclaimerPage() {
  return <LegalDoc doc="disclaimer" />;
}
