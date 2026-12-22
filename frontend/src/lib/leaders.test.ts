import assert from "node:assert/strict";
import { describe, it } from "node:test";
import {
  formatShare,
  leaderDisplayName,
  leaderEnvironmentRows,
  leaderIsIndexable,
  topdeckDateIso,
} from "./leaders";

describe("leaders helpers", () => {
  it("picks the name for each language", () => {
    const row = { leader: "OP01-001", name: "羅羅亞·索隆", name_hans: "罗罗诺亚·索隆", name_en: "Roronoa Zoro" };
    assert.equal(leaderDisplayName(row, "zh-Hant"), "羅羅亞·索隆");
    assert.equal(leaderDisplayName(row, "zh-Hans"), "罗罗诺亚·索隆");
    assert.equal(leaderDisplayName(row, "en"), "Roronoa Zoro");
    assert.equal(leaderDisplayName({ leader: "OP99-001" }, "en"), "OP99-001");
  });

  it("indexes only leaders with enough decks", () => {
    assert.equal(leaderIsIndexable({ decks: 5 }), true);
    assert.equal(leaderIsIndexable({ decks: 4 }), false);
    assert.equal(leaderIsIndexable(null), false);
  });

  it("formats dates", () => {
    assert.equal(topdeckDateIso("11/2/2026"), "2026-11-02");
    assert.equal(topdeckDateIso("bad"), "");
  });
});

describe("environment share", () => {
  it("formats a share without rounding small leaders to zero", () => {
    assert.equal(formatShare(81, 648), "12.5%");
    assert.equal(formatShare(1, 5000), "<0.1%");
    assert.equal(formatShare(0, 648), "0%");
    assert.equal(formatShare(3, 0), "0%");
  });

  it("merges a leader's JP and EN pages into one environment, newest set first", () => {
    const rows = leaderEnvironmentRows([
      { slug: "japan-op17-deck-list-x", decks: 4, wins: 1, top_finishes: 2, total_decks: 387 },
      { slug: "english-eb05op18-deck-list-x", decks: 10, wins: 2, top_finishes: 6, total_decks: 334 },
      { slug: "japan-eb05op18-deck-list-x", decks: 5, wins: 1, top_finishes: 3, total_decks: 314 },
    ]);
    assert.deepEqual(rows, [
      { key: "EB05+OP18", decks: 15, wins: 3, top_finishes: 9, total_decks: 648 },
      { key: "OP17", decks: 4, wins: 1, top_finishes: 2, total_decks: 387 },
    ]);
  });
});
