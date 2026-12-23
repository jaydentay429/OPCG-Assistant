import assert from "node:assert/strict";
import { describe, it } from "node:test";
import { tierOf, topBy, topCardsOfSet, usageOfCard, type EnvironmentCardUsage, type RankingRow } from "./deckRanking.ts";

const usage: EnvironmentCardUsage = {
  total_decks: 200,
  first_date: "2026-11-21",
  last_date: "2026-12-20",
  leaders: {},
  cards: {
    "OP18-034": { decks: 74, avg_qty: 4, leader_count: 2, leaders: [{ leader: "OP18-021", decks: 58, of: 58, avg_qty: 4 }, { leader: "OP18-022", decks: 1, of: 4, avg_qty: 2 }] },
    "OP18-031": { decks: 80, avg_qty: 3, leader_count: 1, leaders: [] },
    "OP18-099": { decks: 4, avg_qty: 1, leader_count: 1, leaders: [] },
  },
};

describe("deck ranking", () => {
  it("tiers follow the share of published decks", () => {
    assert.equal(tierOf(80, 1000), 1);
    assert.equal(tierOf(79, 1000), 2);
    assert.equal(tierOf(30, 1000), 2);
    assert.equal(tierOf(10, 1000), 3);
    assert.equal(tierOf(9, 1000), null);
    // One or two decks are never a tier, whatever the share.
    assert.equal(tierOf(2, 10), null);
    assert.equal(tierOf(5, 0), null);
  });

  it("alternate arts share the base card's usage and rare cards are left out", () => {
    assert.equal(usageOfCard(usage, "OP18-034-P1")?.decks, 74);
    assert.deepEqual(usageOfCard(usage, "OP18-034")?.leaders.map((x) => x.leader), ["OP18-021"]);
    assert.equal(usageOfCard(usage, "OP18-099"), null);
    assert.deepEqual(
      topCardsOfSet(usage, ["OP18-034", "OP18-099", "OP18-031", "OP18-031", "OP18-001"], 10).map((c) => c.id),
      ["OP18-031", "OP18-034"],
    );
  });

  it("topBy drops zero rows and breaks ties by decks", () => {
    const row = (leader: string, decks: number, recent: number) => ({ leader, decks, recent }) as RankingRow;
    const rows = [row("A", 9, 2), row("B", 5, 0), row("C", 12, 2)];
    assert.deepEqual(topBy(rows, (r) => r.recent, 3).map((r) => r.leader), ["C", "A"]);
  });
});
