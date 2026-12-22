import raw from "../../../index/set_products.json" with { type: "json" };
import { localizeCardName } from "./cardLocale";
import type { ServerCopy } from "./serverCopy";
import { getSet } from "./sets";

/** One product on an official site. Dates are calendar days (YYYY-MM-DD). */
type Product = { name?: string; date?: string; price?: string; url?: string };

export type SetProduct = {
  zh?: Product;
  ja?: Product;
  en?: Product;
  /** English products that carry this set's cards when it has no English pack of its own (EB-04). */
  en_in?: Array<{ with: string; date: string; url: string }>;
};

const DATA = raw as { checked_on: string; sets: Record<string, SetProduct> };

export const PRODUCTS_CHECKED_ON = DATA.checked_on;

export function setProduct(code: string): SetProduct | null {
  return DATA.sets[String(code || "").toUpperCase()] || null;
}

export function allSetProducts(): Array<{ code: string; product: SetProduct }> {
  return Object.entries(DATA.sets).map(([code, product]) => ({ code, product }));
}

/** Product name in the page language. Character names follow the site's Simplified names. */
export function setProductName(copy: ServerCopy, code: string): string {
  const p = setProduct(code);
  if (!p) return "";
  if (copy.lang === "en") return p.en?.name || p.ja?.name || "";
  // No Chinese name announced yet: the English one reads better than Japanese.
  let name = p.zh?.name || p.en?.name || p.ja?.name || "";
  if (copy.lang === "zh-Hans") {
    const cards = [...(getSet(code)?.cards || [])].sort((a, b) => b.name.length - a.name.length);
    for (const c of cards) {
      if (c.name && name.includes(c.name)) name = name.replace(c.name, localizeCardName(c.name, c.en, "zh-Hans"));
    }
  }
  return copy.hans(name);
}

/** Yen amount from the Japanese listing ("2,970円(税込)" → "2,970"). */
export function yenPrice(product: SetProduct | null): string {
  return product?.ja?.price?.match(/^([\d,]+)円/)?.[1] || "";
}

/** Dollar amount from the English listing ("USD $4.99 per pack" → "4.99"). */
export function usdPrice(product: SetProduct | null): string {
  return product?.en?.price?.match(/\$([\d.,]+)/)?.[1] || "";
}

/** Today in UTC+8 as YYYY-MM-DD, where most visitors are. */
export function todayUtc8(now: number = Date.now()): string {
  return new Date(now + 8 * 3_600_000).toISOString().slice(0, 10);
}
