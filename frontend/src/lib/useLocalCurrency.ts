"use client";

import { useCallback, useEffect, useState } from "react";
import {
  currencyForTimeZone,
  isFxCurrency,
  parseCustomRates,
  parseFxTable,
  rateInUse,
  yenToLocal,
  type FxCurrency,
  type FxCustomRates,
  type FxTable,
} from "./fx";
import { formatYen } from "./priceCalc";

const STORAGE_KEY = "opcg_currency";
const CUSTOM_KEY = "opcg_fx_custom";
const CHANGE_EVENT = "opcg-currency-change";
/** Stored when the visitor turns conversion off, so the time-zone guess does not come back. */
const OFF = "off";

let tablePromise: Promise<FxTable | null> | null = null;

function loadTable(): Promise<FxTable | null> {
  if (!tablePromise) {
    tablePromise = fetch("/fx.json")
      .then((res) => (res.ok ? res.json() : null))
      .then((json) => parseFxTable(json))
      .catch(() => null);
    // A failed load may be retried by the next page view, not by every price on this one.
    void tablePromise.then((table) => {
      if (!table) setTimeout(() => (tablePromise = null), 60_000);
    });
  }
  return tablePromise;
}

function readChoice(): FxCurrency | null {
  try {
    const stored = localStorage.getItem(STORAGE_KEY);
    if (stored === OFF) return null;
    if (isFxCurrency(stored)) return stored;
  } catch {
    /* private mode: fall through to the guess */
  }
  try {
    return currencyForTimeZone(Intl.DateTimeFormat().resolvedOptions().timeZone);
  } catch {
    return null;
  }
}

function readCustom(): FxCustomRates {
  try {
    return parseCustomRates(JSON.parse(localStorage.getItem(CUSTOM_KEY) || "{}"));
  } catch {
    return {};
  }
}

export type LocalCurrency = {
  /** Chosen currency; null = yen only. Always null on the server render. */
  code: FxCurrency | null;
  table: FxTable | null;
  setCode: (code: FxCurrency | null) => void;
  /** The visitor's own rates (currency units per yen), by currency. */
  custom: FxCustomRates;
  /** Sets or, with null, clears the visitor's own rate for one currency. */
  setCustomRate: (code: FxCurrency, rate: number | null) => void;
  /** Rate applied to the chosen currency right now, or null. */
  rate: number | null;
  /** "RM 8.28" for a yen amount, or "" when off or rates are missing. */
  local: (yen: number | null | undefined) => string;
  /** "¥320 ≈ RM 8.28", or just "¥320" when conversion is off: for totals written into a sentence. */
  yenText: (yen: number | null | undefined) => string;
};

/** Shared by every price on the page: one fetch, one stored choice. */
export function useLocalCurrency(): LocalCurrency {
  const [code, setCodeState] = useState<FxCurrency | null>(null);
  const [table, setTable] = useState<FxTable | null>(null);
  const [custom, setCustom] = useState<FxCustomRates>({});

  useEffect(() => {
    const sync = () => {
      setCodeState(readChoice());
      setCustom(readCustom());
    };
    sync();
    window.addEventListener(CHANGE_EVENT, sync);
    window.addEventListener("storage", sync);
    return () => {
      window.removeEventListener(CHANGE_EVENT, sync);
      window.removeEventListener("storage", sync);
    };
  }, []);

  useEffect(() => {
    if (!code || table) return;
    let cancelled = false;
    void loadTable().then((t) => {
      if (!cancelled && t) setTable(t);
    });
    return () => {
      cancelled = true;
    };
  }, [code, table]);

  const setCode = useCallback((next: FxCurrency | null) => {
    try {
      localStorage.setItem(STORAGE_KEY, next || OFF);
    } catch {
      /* ignore */
    }
    setCodeState(next);
    window.dispatchEvent(new Event(CHANGE_EVENT));
  }, []);

  const setCustomRate = useCallback((target: FxCurrency, rate: number | null) => {
    const next = { ...readCustom() };
    if (rate) next[target] = rate;
    else delete next[target];
    try {
      localStorage.setItem(CUSTOM_KEY, JSON.stringify(next));
    } catch {
      /* ignore */
    }
    setCustom(next);
    window.dispatchEvent(new Event(CHANGE_EVENT));
  }, []);

  const local = useCallback(
    (yen: number | null | undefined) => yenToLocal(yen, code, table, custom),
    [code, table, custom],
  );

  const yenText = useCallback(
    (yen: number | null | undefined) => {
      const base = formatYen(yen);
      const extra = local(yen);
      return extra ? `${base} ≈ ${extra}` : base;
    },
    [local],
  );

  return { code, table, setCode, custom, setCustomRate, rate: rateInUse(code, table, custom), local, yenText };
}
