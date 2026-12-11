const OFF_VALUES = new Set(["0", "false", "no", "off"]);

/** Unset or anything other than 0/false/no/off counts as on. */
export function parseBattleEnabled(raw: string | undefined | null): boolean {
  return !OFF_VALUES.has(String(raw ?? "").trim().toLowerCase());
}

/**
 * Build-time switch for the rules-practice board (/play). Off hides every nav
 * entry to /play and shows the paused notice on all /play pages. The API has its
 * own runtime switch (BATTLE_ENABLED in the server .env, see deploy/optcgassistant/README.txt).
 */
export const BATTLE_ENABLED = parseBattleEnabled(process.env.NEXT_PUBLIC_BATTLE_ENABLED);

/** Drop /play entries from a nav list while the practice board is switched off. */
export function withoutPlayWhenOff<T extends { href: string }>(items: readonly T[], enabled = BATTLE_ENABLED): T[] {
  return enabled ? [...items] : items.filter((item) => !item.href.startsWith("/play"));
}
