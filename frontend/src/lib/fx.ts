/**
 * Yen → local currency for "≈" reference amounts beside Yuyu-tei prices.
 * Pure helpers only: the route handler fetches, the client hook stores the choice.
 */

export const FX_CURRENCIES = ["MYR", "SGD", "TWD", "HKD", "CNY", "USD", "EUR"] as const;
export type FxCurrency = (typeof FX_CURRENCIES)[number];

export type FxTable = {
  base: "JPY";
  /** Day the rates are for, YYYY-MM-DD. */
  date: string;
  /** Short source name shown to visitors. */
  source: string;
  rates: Partial<Record<FxCurrency, number>>;
};

export const FX_PRIMARY_URL = `https://api.frankfurter.dev/v2/rates?base=JPY&quotes=${FX_CURRENCIES.join(",")}`;
export const FX_FALLBACK_URL =
  "https://cdn.jsdelivr.net/npm/@fawazahmed0/currency-api@latest/v1/currencies/jpy.min.json";

const SYMBOL: Record<FxCurrency, string> = {
  MYR: "RM",
  SGD: "S$",
  TWD: "NT$",
  HKD: "HK$",
  CNY: "CN¥",
  USD: "US$",
  EUR: "€",
};

export function isFxCurrency(code: unknown): code is FxCurrency {
  return typeof code === "string" && (FX_CURRENCIES as readonly string[]).includes(code);
}

/** One yen is worth between 0.001 and 1 of every currency offered; anything else is a broken feed. */
function saneRate(n: unknown): number | null {
  const v = Number(n);
  return Number.isFinite(v) && v > 0.001 && v < 1 ? v : null;
}

function isoDay(raw: unknown): string {
  const s = String(raw || "").slice(0, 10);
  return /^\d{4}-\d{2}-\d{2}$/.test(s) ? s : "";
}

/** Frankfurter v2: [{ date, base, quote, rate }, …]. */
export function parseFrankfurter(json: unknown): FxTable | null {
  if (!Array.isArray(json)) return null;
  const rates: FxTable["rates"] = {};
  let date = "";
  for (const row of json) {
    if (!row || typeof row !== "object") continue;
    const r = row as { date?: unknown; base?: unknown; quote?: unknown; rate?: unknown };
    if (r.base !== "JPY" || !isFxCurrency(r.quote)) continue;
    const rate = saneRate(r.rate);
    if (rate === null) continue;
    rates[r.quote] = rate;
    const day = isoDay(r.date);
    // The oldest day among the rows, so the date shown never overstates freshness.
    if (day && (!date || day < date)) date = day;
  }
  if (!date || !Object.keys(rates).length) return null;
  return { base: "JPY", date, source: "Frankfurter", rates };
}

/** fawazahmed0 currency-api: { date, jpy: { myr: 0.0259, … } }. */
export function parseCurrencyApi(json: unknown): FxTable | null {
  if (!json || typeof json !== "object") return null;
  const j = json as { date?: unknown; jpy?: Record<string, unknown> };
  const date = isoDay(j.date);
  if (!date || !j.jpy || typeof j.jpy !== "object") return null;
  const rates: FxTable["rates"] = {};
  for (const code of FX_CURRENCIES) {
    const rate = saneRate(j.jpy[code.toLowerCase()]);
    if (rate !== null) rates[code] = rate;
  }
  if (!Object.keys(rates).length) return null;
  return { base: "JPY", date, source: "currency-api", rates };
}

/** What the browser gets from /fx.json, checked again because it crosses the network. */
export function parseFxTable(json: unknown): FxTable | null {
  if (!json || typeof json !== "object") return null;
  const j = json as { base?: unknown; date?: unknown; source?: unknown; rates?: Record<string, unknown> };
  const date = isoDay(j.date);
  if (j.base !== "JPY" || !date || !j.rates || typeof j.rates !== "object") return null;
  const rates: FxTable["rates"] = {};
  for (const code of FX_CURRENCIES) {
    const rate = saneRate(j.rates[code]);
    if (rate !== null) rates[code] = rate;
  }
  if (!Object.keys(rates).length) return null;
  return { base: "JPY", date, source: String(j.source || "").slice(0, 40), rates };
}

/**
 * First guess from the device time zone. `null` = show yen only (Japan, or a
 * place whose currency is not offered); the visitor can still pick one.
 */
export function currencyForTimeZone(tz: string | null | undefined): FxCurrency | null {
  const z = String(tz || "");
  if (z === "Asia/Kuala_Lumpur" || z === "Asia/Kuching") return "MYR";
  if (z === "Asia/Singapore") return "SGD";
  if (z === "Asia/Taipei") return "TWD";
  if (z === "Asia/Hong_Kong" || z === "Asia/Macau") return "HKD";
  if (z === "Asia/Shanghai" || z === "Asia/Chongqing" || z === "Asia/Urumqi" || z === "Asia/Harbin") return "CNY";
  if (/^America\/(New_York|Chicago|Denver|Los_Angeles|Phoenix|Anchorage|Detroit|Boise|Indiana\/)/.test(z) || z === "Pacific/Honolulu") {
    return "USD";
  }
  if (/^Europe\/(Berlin|Paris|Madrid|Rome|Amsterdam|Brussels|Vienna|Lisbon|Dublin|Helsinki|Athens|Luxembourg)$/.test(z)) {
    return "EUR";
  }
  return null;
}

/** "RM 8.29", "NT$ 65": two decimals under 100, none from 100 up. */
export function formatLocalAmount(amount: number, code: FxCurrency): string {
  if (!Number.isFinite(amount) || amount < 0) return "";
  const digits = amount >= 100 ? 0 : 2;
  const n = amount.toLocaleString("en-US", { minimumFractionDigits: digits, maximumFractionDigits: digits });
  return `${SYMBOL[code]} ${n}`;
}

/** Yen amount in the chosen currency, or "" when there is no rate for it. */
export function yenToLocal(yen: number | null | undefined, code: FxCurrency | null, table: FxTable | null): string {
  if (yen === null || yen === undefined || !Number.isFinite(Number(yen)) || !code || !table) return "";
  const rate = table.rates[code];
  if (!rate) return "";
  return formatLocalAmount(Number(yen) * rate, code);
}
