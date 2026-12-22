import assert from "node:assert/strict";
import { describe, it } from "node:test";
import {
  currencyForTimeZone,
  customRateFromPer100,
  parseCustomRates,
  per100Text,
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
      { date: "2026-12-22", base: "JPY", quote: "XAU", rate: 0.000002 },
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
    assert.equal(parseFrankfurter([{ date: "2026-12-22", base: "JPY", quote: "MYR", rate: 25800 }]), null);
    assert.equal(parseCurrencyApi({ date: "2026-12-21" }), null);
    assert.equal(parseFxTable({ base: "USD", date: "2026-12-22", rates: { MYR: 0.02 } }), null);
  });

  it("reads the fallback feed", () => {
    const table = parseCurrencyApi({ date: "2026-12-21", jpy: { myr: 0.025901769, usd: 0.0061828373, xau: 0.000002 } });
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
    assert.equal(currencyForTimeZone("Europe/London"), "GBP");
    assert.equal(currencyForTimeZone("Asia/Jakarta"), "IDR");
    assert.equal(currencyForTimeZone("Asia/Dubai"), null);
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

  it("uses the visitor's own rate when one is set", () => {
    assert.equal(yenToLocal(320, "MYR", TABLE, { MYR: 0.02 }), "RM 6.40");
    assert.equal(yenToLocal(320, "TWD", TABLE, { MYR: 0.02 }), "NT$ 65.45");
    assert.equal(yenToLocal(320, "USD", null, { USD: 0.007 }), "US$ 2.24");
    assert.equal(formatLocalAmount(36.4, "IDR"), "Rp 36");
  });

  it("reads a typed \"¥100 = n\" rate", () => {
    assert.equal(customRateFromPer100("2"), 0.02);
    assert.equal(customRateFromPer100("2,5"), 0.025);
    assert.equal(customRateFromPer100(" 11400 "), 114);
    assert.equal(customRateFromPer100(""), null);
    assert.equal(customRateFromPer100("abc"), null);
    assert.equal(customRateFromPer100("0"), null);
    assert.equal(customRateFromPer100("-2"), null);
    assert.equal(customRateFromPer100("999999"), null);
    assert.equal(per100Text(0.02), "2");
    assert.equal(per100Text(0.025874), "2.587");
    assert.equal(per100Text(113.83), "11383");
    assert.deepEqual(parseCustomRates({ MYR: 0.02, USD: "x", ZZZ: 1, TWD: -1 }), { MYR: 0.02 });
    assert.deepEqual(parseCustomRates("nope"), {});
  });
});
