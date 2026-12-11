import { SITE_URL } from "@/lib/seo";
import { sitemapIndexXml } from "@/lib/sitemapSections";

export const revalidate = 3600;

/** Sitemap index; the sections come from app/sitemap.ts (generateSitemaps). */
export function GET(): Response {
  return new Response(sitemapIndexXml(SITE_URL, new Date()), {
    headers: { "Content-Type": "application/xml; charset=utf-8" },
  });
}
