import { FX_FALLBACK_URL, FX_PRIMARY_URL, parseCurrencyApi, parseFrankfurter, type FxTable } from "@/lib/fx";

/** Rates change once a day; six hours keeps a new day's rates from waiting long. */
const REVALIDATE_SECONDS = 6 * 60 * 60;

async function load(url: string, parse: (json: unknown) => FxTable | null): Promise<FxTable | null> {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), 6000);
  try {
    const res = await fetch(url, {
      signal: controller.signal,
      headers: { accept: "application/json" },
      next: { revalidate: REVALIDATE_SECONDS },
    });
    if (!res.ok) return null;
    return parse(await res.json());
  } catch {
    return null;
  } finally {
    clearTimeout(timer);
  }
}

/** Yen reference rates for the "≈ local currency" lines. No rates is a 503, never a guess. */
export async function GET(): Promise<Response> {
  const table = (await load(FX_PRIMARY_URL, parseFrankfurter)) || (await load(FX_FALLBACK_URL, parseCurrencyApi));
  if (!table) {
    return Response.json({ error: "rates unavailable" }, { status: 503, headers: { "Cache-Control": "no-store" } });
  }
  return Response.json(table, {
    headers: { "Cache-Control": "public, max-age=3600, stale-while-revalidate=21600" },
  });
}
