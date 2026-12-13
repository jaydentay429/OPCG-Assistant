import assert from "node:assert/strict";
import { describe, it } from "node:test";
import { restoreHansYao } from "./hansYao";

describe("restoreHansYao", () => {
  it("puts 么 back in common words", () => {
    assert.equal(restoreHansYao("什幺事…都没发生过！"), "什么事…都没发生过！");
    assert.equal(restoreHansYao("你什幺都不懂"), "你什么都不懂");
    assert.equal(restoreHansYao("怎幺这幺多幺"), "怎么这么多么");
  });

  it("leaves other text alone", () => {
    assert.equal(restoreHansYao("幺儿"), "幺儿");
    assert.equal(restoreHansYao("路飞"), "路飞");
    assert.equal(restoreHansYao(""), "");
  });
});
