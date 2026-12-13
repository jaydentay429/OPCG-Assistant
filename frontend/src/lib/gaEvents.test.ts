import assert from "node:assert/strict";
import { describe, it } from "node:test";
import { searchTermForAnalytics, trackEvent } from "./gaEvents";

describe("analytics", () => {
  it("does nothing without a browser", () => {
    assert.doesNotThrow(() => trackEvent("search", { search_term: "OP01-001" }));
  });

  it("calls gtag with the event name and params", () => {
    const calls: unknown[][] = [];
    const g = globalThis as unknown as { window?: unknown };
    g.window = { gtag: (...args: unknown[]) => calls.push(args) };
    try {
      trackEvent("save_deck", { mode: "create" });
    } finally {
      delete g.window;
    }
    assert.deepEqual(calls, [["event", "save_deck", { mode: "create" }]]);
  });

  it("survives a throwing gtag", () => {
    const g = globalThis as unknown as { window?: unknown };
    g.window = {
      gtag: () => {
        throw new Error("blocked");
      },
    };
    try {
      assert.doesNotThrow(() => trackEvent("login"));
    } finally {
      delete g.window;
    }
  });

  it("trims and caps search terms", () => {
    assert.equal(searchTermForAnalytics("  路飛 "), "路飛");
    assert.equal(searchTermForAnalytics(null), "");
    assert.equal(searchTermForAnalytics("x".repeat(200)).length, 80);
  });
});
