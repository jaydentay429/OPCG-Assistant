import assert from "node:assert/strict";
import test from "node:test";
import { parseBattleEnabled, withoutPlayWhenOff } from "./siteFlags.ts";
import { LEGAL_EMAIL } from "./contact.ts";
import en from "../locales/en.ts";
import zhHans from "../locales/zh-Hans.ts";
import zhHant from "../locales/zh-Hant.ts";

const DICTS = { en, "zh-Hans": zhHans, "zh-Hant": zhHant };

test("battle flag defaults on and only explicit off values turn it off", () => {
  for (const raw of [undefined, null, "", "1", "true", "on", "yes"]) assert.equal(parseBattleEnabled(raw), true, String(raw));
  for (const raw of ["0", "false", "OFF", " no "]) assert.equal(parseBattleEnabled(raw), false, raw);
});

test("nav drops /play entries only when off", () => {
  const items = [{ href: "/search" }, { href: "/play" }];
  assert.deepEqual(withoutPlayWhenOff(items, true), items);
  assert.deepEqual(withoutPlayWhenOff(items, false), [{ href: "/search" }]);
});

test("legal copy uses the shared email placeholder, never a hard-coded address", () => {
  assert.equal(LEGAL_EMAIL, "legal@optcgassistant.com");
  for (const [lang, dict] of Object.entries(DICTS)) {
    for (const [key, value] of Object.entries(dict as Record<string, string>)) {
      if (!key.startsWith("legal.")) continue;
      assert.ok(!/@gmail\.com|legal@optcgassistant/.test(value), `${lang} ${key}`);
    }
    assert.match((dict as Record<string, string>)["legal.disclaimer.p5"], /\{email\}/);
    assert.match((dict as Record<string, string>)["legal.terms.p6"], /\{email\}/);
  }
});
