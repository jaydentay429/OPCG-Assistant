import assert from "node:assert/strict";
import { describe, it } from "node:test";
import { baseNumber, rarityCounts, setTableRows } from "./setFacts.ts";

describe("set page facts", () => {
  it("counts one row per card number and folds other printings into it", () => {
    const rows = setTableRows([
      { id: "OP18-021", name: "A", rarity: "L" },
      { id: "OP18-021-P1", name: "A" },
      { id: "OP18-022", name: "B", rarity: "C" },
    ]);
    assert.deepEqual(rows.map((r) => [r.id, r.otherPrintings]), [["OP18-021", 1], ["OP18-022", 0]]);
  });

  it("keeps DON!! ids apart and reads promo numbers", () => {
    assert.equal(baseNumber("DON01-001"), "DON01-001");
    assert.equal(baseNumber("P-105-P2"), "P-105");
    assert.equal(baseNumber("PRB02-001-R1"), "PRB02-001");
  });

  it("lists rarities in printed order", () => {
    const rows = ["C", "SEC", "C", "L"].map((rarity, i) => ({ id: `OP01-00${i}`, name: "x", rarity }));
    assert.deepEqual(rarityCounts(rows).map((r) => `${r.rarity}${r.count}`), ["L1", "SEC1", "C2"]);
  });
});
