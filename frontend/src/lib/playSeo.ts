import type { Metadata } from "next";
import { buildPageMetadata } from "@/lib/seo";
import type { UrlLang } from "@/lib/localeRouting";

/** Every /play URL stays out of the index and still passes equity to linked pages. */
export function playPageMetadata(input: { title: string; description: string; path: string; lang?: UrlLang }): Metadata {
  const meta = buildPageMetadata({
    title: input.title,
    description: input.description,
    path: input.path,
    absoluteTitle: true,
    noIndex: true,
    lang: input.lang,
  });
  return {
    ...meta,
    robots: {
      index: false,
      follow: true,
      googleBot: { index: false, follow: true },
    },
  };
}
