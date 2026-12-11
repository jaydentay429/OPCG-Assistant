import type { UrlLang } from "./localeRouting";

/** Sitemap files under /sitemap/<id>.xml, listed by the /sitemap.xml index. */
export const SITEMAP_SECTIONS = ["pages", "cards-zh-hant", "cards-zh-hans", "cards-en"] as const;

export type SitemapSection = (typeof SITEMAP_SECTIONS)[number];

const CARD_LANG: Partial<Record<SitemapSection, UrlLang>> = {
  "cards-zh-hant": "zh-Hant",
  "cards-zh-hans": "zh-Hans",
  "cards-en": "en",
};

/** Language of a card section, or null for the pages section. */
export function sitemapCardLang(section: string): UrlLang | null {
  return CARD_LANG[section as SitemapSection] ?? null;
}

/** XML for the sitemap index that points at every section file. */
export function sitemapIndexXml(siteUrl: string, lastModified: Date): string {
  const base = siteUrl.replace(/\/$/, "");
  const stamp = lastModified.toISOString();
  const items = SITEMAP_SECTIONS.map(
    (id) => `<sitemap><loc>${base}/sitemap/${id}.xml</loc><lastmod>${stamp}</lastmod></sitemap>`,
  ).join("\n");
  return `<?xml version="1.0" encoding="UTF-8"?>\n<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n${items}\n</sitemapindex>\n`;
}
