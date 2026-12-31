import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { describe, it } from "node:test";
import { rankingIsCurrent } from "./rankingText.ts";

describe("rankingIsCurrent", () => {
  const now = Date.parse("2026-12-30T12:00:00Z");
  it("allows a 'right now' answer only for recent results", () => {
    assert.equal(rankingIsCurrent("2026-12-28", now), true);
    assert.equal(rankingIsCurrent("2026-11-20", now), false);
    assert.equal(rankingIsCurrent("", now), false);
  });
});

describe("sitemap", () => {
  it("leaves out the community page", () => {
    const source = readFileSync(new URL("../app/sitemap.ts", import.meta.url), "utf8");
    assert.ok(!source.includes('path: "/community"'));
  });
});
