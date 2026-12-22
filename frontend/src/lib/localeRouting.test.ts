import assert from "node:assert/strict";
import { describe, it } from "node:test";
import {
  internalRewriteUrl,
  hreflangAlternates,
  isLocalizedRoute,
  langFromPathname,
  localizedPath,
  preferredLangForVisitor,
  redirectsByPreference,
  stripLangPrefix,
} from "./localeRouting";

describe("language URLs", () => {
  it("reads and strips the prefix", () => {
    assert.equal(langFromPathname("/en"), "en");
    assert.equal(langFromPathname("/en/cards/OP01-001"), "en");
    assert.equal(langFromPathname("/zh-hans/sets/OP18"), "zh-Hans");
    assert.equal(langFromPathname("/cards/OP01-001"), null);
    // "/english" or "/enx" are not the English prefix.
    assert.equal(langFromPathname("/english"), null);
    assert.equal(stripLangPrefix("/en"), "/");
    assert.equal(stripLangPrefix("/zh-hans/leaders/OP01-001"), "/leaders/OP01-001");
    assert.equal(stripLangPrefix("/prices"), "/prices");
  });

  it("only localizes pages with language copies", () => {
    for (const p of ["/", "/search", "/cards/OP01-001", "/sets", "/sets/OP18", "/releases", "/leaders", "/leaders/OP01-001", "/tournaments", "/prices", "/builder"]) {
      assert.equal(isLocalizedRoute(p), true, p);
    }
    for (const p of ["/play", "/legal/disclaimer", "/legal/terms", "/legal/privacy"]) {
      assert.equal(isLocalizedRoute(p), true, p);
    }
    for (const p of ["/play/rank", "/community", "/collector", "/legal", "/cards/", "/binder"]) {
      assert.equal(isLocalizedRoute(p), false, p);
    }
  });

  it("builds hrefs per language, keeping query and hash", () => {
    assert.equal(localizedPath("/cards/OP01-001?pickedVariant=OP01-001-P1", "en"), "/en/cards/OP01-001?pickedVariant=OP01-001-P1");
    assert.equal(localizedPath("/", "zh-Hans"), "/zh-hans");
    assert.equal(localizedPath("/en/search", "zh-Hant"), "/search");
    assert.equal(localizedPath("/zh-hans/search", "en"), "/en/search");
    assert.equal(localizedPath("/play", "en"), "/en/play");
    assert.equal(localizedPath("/play/rank", "en"), "/play/rank");
    assert.equal(localizedPath("https://example.com/x", "en"), "https://example.com/x");
  });

  it("links the three copies with hreflang and an x-default", () => {
    const alt = hreflangAlternates("/cards/OP01-001", "https://optcgassistant.com");
    assert.equal(alt["zh-Hant"], "https://optcgassistant.com/cards/OP01-001");
    assert.equal(alt["zh-Hans"], "https://optcgassistant.com/zh-hans/cards/OP01-001");
    assert.equal(alt.en, "https://optcgassistant.com/en/cards/OP01-001");
    assert.equal(alt["x-default"], "https://optcgassistant.com/cards/OP01-001");
    assert.equal(alt["zh-MY"], "https://optcgassistant.com/zh-hans/cards/OP01-001");
    assert.equal(alt["zh-SG"], "https://optcgassistant.com/zh-hans/cards/OP01-001");
    assert.equal(hreflangAlternates("/", "https://optcgassistant.com/").en, "https://optcgassistant.com/en");
  });
});

describe("internalRewriteUrl", () => {
  it("restores a loopback listen address that NextURL turned into localhost", () => {
    assert.equal(internalRewriteUrl("https://localhost:3000/en?q=1", "/", "127.0.0.1").href, "https://127.0.0.1:3000/?q=1");
    assert.equal(internalRewriteUrl("http://localhost:3000/en/cards/X", "/cards/X", "::1").href, "http://[::1]:3000/cards/X");
  });
  it("leaves other hosts alone", () => {
    assert.equal(internalRewriteUrl("http://localhost:3000/en", "/", undefined).href, "http://localhost:3000/");
    assert.equal(internalRewriteUrl("http://localhost:3000/en", "/", "my-runner-host").href, "http://localhost:3000/");
    assert.equal(internalRewriteUrl("http://0.0.0.0:3000/en", "/", "0.0.0.0").href, "http://0.0.0.0:3000/");
  });
});

describe("visitor language on unprefixed URLs", () => {
  it("saved cookie wins", () => {
    assert.equal(preferredLangForVisitor("zh-Hans", "zh-TW"), "zh-Hans");
    assert.equal(preferredLangForVisitor("en", "zh-CN"), "en");
    assert.equal(preferredLangForVisitor("zh-Hant", "zh-CN"), null);
  });
  it("crawlers without Accept-Language stay on Traditional", () => {
    assert.equal(preferredLangForVisitor(undefined, null), null);
    assert.equal(preferredLangForVisitor("junk", ""), null);
  });
  it("Chinese defaults to Simplified except Taiwan / Hong Kong / Macau / Hant", () => {
    assert.equal(preferredLangForVisitor(null, "zh-CN,zh;q=0.9"), "zh-Hans");
    assert.equal(preferredLangForVisitor(null, "zh"), "zh-Hans");
    assert.equal(preferredLangForVisitor(null, "zh-SG"), "zh-Hans");
    assert.equal(preferredLangForVisitor(null, "zh-TW,zh;q=0.9"), null);
    assert.equal(preferredLangForVisitor(null, "zh-HK"), null);
    assert.equal(preferredLangForVisitor(null, "zh-Hant-TW"), null);
  });
  it("English browsers get /en, others Simplified", () => {
    assert.equal(preferredLangForVisitor(null, "en-US,en;q=0.9"), "en");
    assert.equal(preferredLangForVisitor(null, "ms-MY,en;q=0.8"), "zh-Hans");
    assert.equal(preferredLangForVisitor(null, "en;q=0.5,zh-CN;q=0.9"), "zh-Hans");
  });
});

describe("preference redirect skips routes that used to 308", () => {
  it("never auto-redirects /play or legal pages (old cached 308 would loop)", () => {
    for (const p of ["/play", "/play/", "/legal/disclaimer", "/legal/terms", "/legal/privacy", "/en/play"]) {
      assert.equal(redirectsByPreference(p), false, p);
    }
  });
  it("still auto-redirects long-localized routes", () => {
    for (const p of ["/", "/search", "/cards/OP01-001", "/sets/OP18", "/leaders"]) {
      assert.equal(redirectsByPreference(p), true, p);
    }
  });
  it("prefixed copies of /play and legal pages still exist", () => {
    assert.equal(isLocalizedRoute("/play"), true);
    assert.equal(localizedPath("/play", "en"), "/en/play");
  });
  it("routes without language copies never redirect", () => {
    assert.equal(redirectsByPreference("/binder"), false);
    assert.equal(redirectsByPreference("/play/rank"), false);
  });
});
