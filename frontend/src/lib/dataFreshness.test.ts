import assert from "node:assert/strict";
import { describe, it } from "node:test";
import { formatDataDate } from "./dataFreshness";

describe("formatDataDate", () => {
  it("uses the UTC+8 calendar date", () => {
    assert.equal(formatDataDate("2026-12-12T08:10:41+00:00", "zh-Hant"), "2026/12/12");
    assert.equal(formatDataDate("2026-12-12T18:00:00+00:00", "zh-Hans"), "2026/12/13");
    assert.equal(formatDataDate("2026-12-12T06:00:22.851706+00:00", "en"), "2026-12-12");
  });

  it("returns empty text for missing or bad input", () => {
    assert.equal(formatDataDate(null, "en"), "");
    assert.equal(formatDataDate("", "zh-Hant"), "");
    assert.equal(formatDataDate("not a date", "zh-Hant"), "");
  });
});
