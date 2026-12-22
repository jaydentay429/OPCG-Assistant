import assert from "node:assert/strict";
import { describe, it } from "node:test";
import {
  currencyForTimeZone,
  formatLocalAmount,
  parseCurrencyApi,
  parseFrankfurter,
  parseFxTable,
  yenToLocal,
  type FxTable,
} from "./fx.ts";

const TABLE: FxTable = { base: "JPY", date: "2026-12-22", source: "Frankfurter", rates: { MYR: 0.025874, TWD: 0.20452 } };

describe("fx parsing", () => {
  it("reads Frankfurter rows and keeps the oldest date", () => {
    const table = parseFrankfurter([
      { date: "2026-12-22", base: "JPY", quote: "MYR", rate: 0.025874 },
      { date: "2026-12-21", base: "JPY", quote: "TWD", rate: 0.20452 },
      { date: "2026-12-22", base: "JPY", quote: "KRW", rate: 9.1 },
      { date: "2026-12-22", base: "USD", quote: "SGD", rate: 1.3 },
    ]);
    assert.deepEqual(table, {
      base: "JPY",
      date: "2026-12-21",
      source: "Frankfurter",
      rates: { MYR: 0.025874, TWD: 0.20452 },
    });
  });

  it("rejects empty or broken feeds", () => {
    assert.equal(parseFrankfurter({ message: "not found" }), null);
    assert.equal(parseFrankfurter([{ date: "2026-12-22", base: "JPY", quote: "MYR", rate: 25.8 }]), null);
    assert.equal(parseCurrencyApi({ date: "2026-12-21" }), null);
    assert.equal(parseFxTable({ base: "USD", date: "2026-12-22", rates: { MYR: 0.02 } }), null);
  });

  it("reads the fallback feed", () => {
    const table = parseCurrencyApi({ date: "2026-12-21", jpy: { myr: 0.025901769, usd: 0.0061828373, krw: 9.1 } });
    assert.deepEqual(table?.rates, { MYR: 0.025901769, USD: 0.0061828373 });
    assert.equal(table?.date, "2026-12-21");
  });

  it("round-trips what /fx.json serves", () => {
    assert.deepEqual(parseFxTable(JSON.parse(JSON.stringify(TABLE))), TABLE);
  });
});

describe("fx display", () => {
  it("guesses a currency only where one is offered", () => {
    assert.equal(currencyForTimeZone("Asia/Kuala_Lumpur"), "MYR");
    assert.equal(currencyForTimeZone("Asia/Taipei"), "TWD");
    assert.equal(currencyForTimeZone("America/New_York"), "USD");
    assert.equal(currencyForTimeZone("Asia/Tokyo"), null);
    assert.equal(currencyForTimeZone("Europe/London"), null);
    assert.equal(currencyForTimeZone(undefined), null);
  });

  it("formats amounts", () => {
    assert.equal(formatLocalAmount(8.2797, "MYR"), "RM 8.28");
    assert.equal(formatLocalAmount(2524.1, "TWD"), "NT$ 2,524");
    assert.equal(yenToLocal(320, "MYR", TABLE), "RM 8.28");
    assert.equal(yenToLocal(320, "USD", TABLE), "");
    assert.equal(yenToLocal(null, "MYR", TABLE), "");
    assert.equal(yenToLocal(320, null, TABLE), "");
  });
});
