/**
 * Yen → local currency for "≈" reference amounts beside Yuyu-tei prices.
 * Pure helpers only: the route handler fetches, the client hook stores the choice.
 */

export const FX_CURRENCIES = [
  "MYR",
  "SGD",
  "TWD",
  "HKD",
  "CNY",
  "USD",
  "EUR",
  "THB",
  "IDR",
  "PHP",
  "VND",
  "KRW",
  "AUD",
  "GBP",
  "CAD",
] as const;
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
  THB: "฿",
  IDR: "Rp",
  PHP: "₱",
  VND: "₫",
  KRW: "₩",
  AUD: "A$",
  GBP: "£",
  CAD: "C$",
};

/** Currencies whose everyday amounts have no decimals. */
const WHOLE_UNITS: ReadonlySet<FxCurrency> = new Set(["IDR", "VND", "KRW"]);

export function isFxCurrency(code: unknown): code is FxCurrency {
  return typeof code === "string" && (FX_CURRENCIES as readonly string[]).includes(code);
}

/** One yen is worth between 0.0005 (about a third of a British penny) and 2000 (dong, rupiah) of every currency offered; anything else is a broken feed or a typing slip. */
function saneRate(n: unknown): number | null {
  const v = Number(n);
  return Number.isFinite(v) && v > 0.0005 && v < 2000 ? v : null;
}

/** A visitor's own rate per currency (units of that currency for one yen). */
export type FxCustomRates = Partial<Record<FxCurrency, number>>;

/** Reads what the visitor typed as "¥100 = n"; null when it is not a usable number. */
export function customRateFromPer100(input: string | number): number | null {
  const text = String(input ?? "").trim().replace(",", ".");
  if (!text || !/^\d*\.?\d+$/.test(text)) return null;
  return saneRate(Number(text) / 100);
}

/** The "¥100 = n" number for a rate, trimmed to what a person would type. */
export function per100Text(rate: number): string {
  const n = rate * 100;
  const digits = n >= 100 ? 0 : n >= 10 ? 2 : 3;
  return String(Number(n.toFixed(digits)));
}

/** Stored custom rates, checked again because localStorage can hold anything. */
export function parseCustomRates(json: unknown): FxCustomRates {
  const out: FxCustomRates = {};
  if (!json || typeof json !== "object") return out;
  for (const code of FX_CURRENCIES) {
    const rate = saneRate((json as Record<string, unknown>)[code]);
    if (rate !== null) out[code] = rate;
  }
  return out;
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
  if (z === "Asia/Bangkok") return "THB";
  if (z === "Asia/Jakarta" || z === "Asia/Pontianak" || z === "Asia/Makassar" || z === "Asia/Jayapura") return "IDR";
  if (z === "Asia/Manila") return "PHP";
  if (z === "Asia/Ho_Chi_Minh" || z === "Asia/Saigon") return "VND";
  if (z === "Asia/Seoul") return "KRW";
  if (/^Australia\//.test(z)) return "AUD";
  if (z === "Europe/London") return "GBP";
  if (/^America\/(Toronto|Vancouver|Edmonton|Winnipeg|Halifax|Regina|St_Johns)$/.test(z)) return "CAD";
  if (/^Europe\/(Berlin|Paris|Madrid|Rome|Amsterdam|Brussels|Vienna|Lisbon|Dublin|Helsinki|Athens|Luxembourg)$/.test(z)) {
    return "EUR";
  }
  return null;
}

/** "RM 8.29", "NT$ 65", "Rp 36,426": two decimals under 100, none from 100 up or for whole-unit currencies. */
export function formatLocalAmount(amount: number, code: FxCurrency): string {
  if (!Number.isFinite(amount) || amount < 0) return "";
  const digits = amount >= 100 || WHOLE_UNITS.has(code) ? 0 : 2;
  const n = amount.toLocaleString("en-US", { minimumFractionDigits: digits, maximumFractionDigits: digits });
  return `${SYMBOL[code]} ${n}`;
}

/** The rate in use: the visitor's own when set, else the reference rate. */
export function rateInUse(code: FxCurrency | null, table: FxTable | null, custom?: FxCustomRates | null): number | null {
  if (!code) return null;
  return custom?.[code] || table?.rates[code] || null;
}

/** Yen amount in the chosen currency, or "" when there is no rate for it. */
export function yenToLocal(
  yen: number | null | undefined,
  code: FxCurrency | null,
  table: FxTable | null,
  custom?: FxCustomRates | null,
): string {
  if (yen === null || yen === undefined || !Number.isFinite(Number(yen)) || !code) return "";
  const rate = rateInUse(code, table, custom);
  if (!rate) return "";
  return formatLocalAmount(Number(yen) * rate, code);
}
