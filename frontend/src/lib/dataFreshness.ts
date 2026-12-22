/**
 * The one date format shown to visitors, in every language: YYYY-MM-DD.
 * DD/MM and MM/DD read differently in different countries; this one does not.
 * Calendar date in UTC+8, where most visitors are (MY, SG, TW, HK, CN), so the
 * server and the browser always print the same day.
 */
export function formatDataDate(iso: string | null | undefined): string {
  const ms = Date.parse(String(iso || ""));
  if (!Number.isFinite(ms)) return "";
  const d = new Date(ms + 8 * 60 * 60 * 1000);
  const y = d.getUTCFullYear();
  const m = String(d.getUTCMonth() + 1).padStart(2, "0");
  const day = String(d.getUTCDate()).padStart(2, "0");
  return `${y}-${m}-${day}`;
}
