/**
 * "Updated on" dates for data pages (prices, leader stats).
 * Shown as the calendar date in UTC+8, where most visitors are (MY, SG, TW, HK, CN).
 */
export function formatDataDate(iso: string | null | undefined, lang: string): string {
  const ms = Date.parse(String(iso || ""));
  if (!Number.isFinite(ms)) return "";
  const d = new Date(ms + 8 * 60 * 60 * 1000);
  const y = d.getUTCFullYear();
  const m = String(d.getUTCMonth() + 1).padStart(2, "0");
  const day = String(d.getUTCDate()).padStart(2, "0");
  return lang === "en" ? `${y}-${m}-${day}` : `${y}/${m}/${day}`;
}
