import { useEffect, useMemo, useState } from "react";
import type { BattleLogEntry, BattleState } from "@/lib/battleWs";
import { hasCjk } from "@/lib/cardLocale";
import { convertToHantSync, ensureHantConverter } from "@/lib/openccLazy";

/** The server names AI opponents "AI · <deck name>", and deck names are stored in Simplified Chinese. */
export const AI_NAME_PREFIX = "AI · ";

/** Show an AI opponent's name in the page's script; English pages get plain "AI". */
export function localizeBattleUsername(name: string, lang: string): string {
  if (!name || !name.startsWith(AI_NAME_PREFIX)) return name;
  if (lang === "en") return hasCjk(name) ? "AI" : name;
  if (lang === "zh-Hant") return convertToHantSync(name) ?? name;
  return name;
}

function localizeLogEntry(
  entry: string | BattleLogEntry,
  renames: Map<string, string>,
): string | BattleLogEntry {
  if (typeof entry === "string") {
    let out = entry;
    for (const [from, to] of renames) out = out.split(from).join(to);
    return out;
  }
  let copy: BattleLogEntry | null = null;
  for (const [k, v] of Object.entries(entry)) {
    if (typeof v === "string" && renames.has(v)) {
      copy = copy ?? { ...entry };
      copy[k] = renames.get(v);
    }
  }
  return copy ?? entry;
}

/** Copy of the state with AI usernames (players, winner and log) in the page's script. */
export function localizeBattleNames(state: BattleState, lang: string): BattleState {
  const renames = new Map<string, string>();
  for (const p of state.players) {
    const shown = localizeBattleUsername(p.username, lang);
    if (shown !== p.username) renames.set(p.username, shown);
  }
  if (!renames.size) return state;
  return {
    ...state,
    players: state.players.map((p) =>
      renames.has(p.username) ? { ...p, username: renames.get(p.username) as string } : p,
    ),
    log: (state.log || []).map((entry) => localizeLogEntry(entry, renames)),
  } as BattleState;
}

/** `localizeBattleNames`, re-run once the Traditional converter finishes loading. */
export function useLocalizedBattleNames(state: BattleState, lang: string): BattleState {
  const [hantReady, setHantReady] = useState(false);
  useEffect(() => {
    if (lang !== "zh-Hant") return;
    let live = true;
    void ensureHantConverter().then((convert) => {
      if (live && convert) setHantReady(true);
    });
    return () => {
      live = false;
    };
  }, [lang]);
  // hantReady is not read here, but convertToHantSync gives a different answer once it flips.
  // eslint-disable-next-line react-hooks/exhaustive-deps
  return useMemo(() => localizeBattleNames(state, lang), [state, lang, hantReady]);
}
