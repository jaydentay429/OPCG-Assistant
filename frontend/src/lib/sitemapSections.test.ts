import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { describe, it } from "node:test";
import { SITEMAP_SECTIONS, sitemapCardLang, sitemapIndexXml } from "./sitemapSections.ts";

describe("sitemap sections", () => {
  it("maps each card section to one language and pages to none", () => {
    assert.equal(sitemapCardLang("pages"), null);
    assert.equal(sitemapCardLang("cards-zh-hant"), "zh-Hant");
    assert.equal(sitemapCardLang("cards-zh-hans"), "zh-Hans");
    assert.equal(sitemapCardLang("cards-en"), "en");
    assert.equal(sitemapCardLang("unknown"), null);
  });

  it("lists every section in the index", () => {
    const xml = sitemapIndexXml("https://optcgassistant.com/", new Date("2026-12-11T00:00:00Z"));
    assert.match(xml, /^<\?xml version="1.0" encoding="UTF-8"\?>/);
    assert.match(xml, /<sitemapindex xmlns="http:\/\/www.sitemaps.org\/schemas\/sitemap\/0.9">/);
    for (const id of SITEMAP_SECTIONS) {
      assert.ok(xml.includes(`<loc>https://optcgassistant.com/sitemap/${id}.xml</loc>`), id);
    }
    assert.equal((xml.match(/<sitemap>/g) || []).length, SITEMAP_SECTIONS.length);
  });

  it("keeps DON!! cards and card art out of the sitemap, and adds hreflang", () => {
    const src = readFileSync(new URL("../app/sitemap.ts", import.meta.url), "utf8");
    assert.ok(src.includes("isDonCardId"));
    assert.ok(src.includes("languageAlternates"));
    assert.equal(src.includes("images:"), false);
  });
});
