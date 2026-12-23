import assert from "node:assert/strict";
import { readFileSync, readdirSync } from "node:fs";
import { resolve } from "node:path";
import { describe, it } from "node:test";
import { optionTextZh } from "./battleOptionText.ts";

const DIR = resolve(import.meta.dirname, "../../../battle/card_scripts");

function labels(node: unknown, out: Set<string>): Set<string> {
  if (Array.isArray(node)) node.forEach((x) => labels(x, out));
  else if (node && typeof node === "object") {
    const row = node as Record<string, unknown>;
    if (Array.isArray(row.options)) {
      for (const o of row.options) if (o && typeof o === "object" && "label" in o) out.add(String(o.label));
    }
    Object.values(row).forEach((x) => labels(x, out));
  }
  return out;
}

describe("optionTextZh", () => {
  it("has Chinese for every option in the card scripts", () => {
    const all = new Set<string>();
    for (const f of readdirSync(DIR)) if (f.endsWith(".json")) labels(JSON.parse(readFileSync(resolve(DIR, f), "utf8")), all);
    assert.ok(all.size > 80);
    assert.deepEqual([...all].filter((l) => !optionTextZh(l)), []);
  });

  it("keeps the numbers of the sentence", () => {
    assert.equal(optionTextZh("K.O. up to 1 of your opponent's Characters with a cost of 6 or less"), "KO最多1張對手費用6以下的角色卡");
    assert.equal(optionTextZh("Up to 1 Character −4000 this turn"), "最多1張角色卡，在這個回合，力量值-4000");
    assert.equal(optionTextZh("Something new"), "");
  });
});
