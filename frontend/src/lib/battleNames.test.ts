import assert from "node:assert/strict";
import { describe, it } from "node:test";
import type { BattleState } from "./battleWs.ts";
import { localizeBattleNames, localizeBattleUsername } from "./battleNames.ts";
import { ensureHantConverter } from "./openccLazy.ts";

// The converter loads only in a browser; give it a window like openccLazy.test does.
if (typeof window === "undefined") Object.assign(globalThis, { window: {} });

describe("AI opponent names", () => {
  it("shows the AI deck name in the page's script", async () => {
    await ensureHantConverter();
    assert.equal(localizeBattleUsername("AI · 红香克斯", "zh-Hant"), "AI · 紅香克斯");
    assert.equal(localizeBattleUsername("AI · 红香克斯", "zh-Hans"), "AI · 红香克斯");
    assert.equal(localizeBattleUsername("AI · 红香克斯", "en"), "AI");
    assert.equal(localizeBattleUsername("小明", "zh-Hant"), "小明");
    assert.equal(localizeBattleUsername("AI", "en"), "AI");
  });

  it("renames the AI in players and log, and leaves other states untouched", async () => {
    await ensureHantConverter();
    const state = {
      players: [
        { seat: 0, username: "Jay" },
        { seat: 1, username: "AI · 红香克斯" },
      ],
      log: [
        { key: "play.log.plays", name: "AI · 红香克斯", id: "OP09-004" },
        "AI · 红香克斯 plays OP09-004",
        { key: "play.log.plays", name: "Jay", id: "OP09-002" },
      ],
    } as unknown as BattleState;
    const out = localizeBattleNames(state, "zh-Hant");
    assert.equal(out.players[1].username, "AI · 紅香克斯");
    assert.equal(out.players[0], state.players[0]);
    assert.deepEqual(out.log[0], { key: "play.log.plays", name: "AI · 紅香克斯", id: "OP09-004" });
    assert.equal(out.log[1], "AI · 紅香克斯 plays OP09-004");
    assert.equal(out.log[2], state.log[2]);
    assert.equal(localizeBattleNames(state, "zh-Hans"), state);
  });
});
