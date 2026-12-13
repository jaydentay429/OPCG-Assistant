/**
 * GA4 custom events (the gtag loaded by GoogleAnalytics in the root layout).
 * Never throws and does nothing on the server or when GA is blocked.
 * Do not send personal data: no emails, usernames or free text other than card search terms.
 */
export type TrackedEvent = "search" | "save_deck" | "battle_start" | "login" | "sign_up" | "price_card_click";

type Gtag = (command: "event", name: string, params?: Record<string, unknown>) => void;

export function trackEvent(name: TrackedEvent, params: Record<string, string | number | boolean> = {}): void {
  if (typeof window === "undefined") return;
  const gtag = (window as unknown as { gtag?: Gtag }).gtag;
  if (typeof gtag !== "function") return;
  try {
    gtag("event", name, params);
  } catch {
    /* analytics must never break the page */
  }
}

/** Search term as sent to GA: trimmed, at most 80 characters, empty when blank. */
export function searchTermForAnalytics(q: string | null | undefined): string {
  return String(q || "").trim().slice(0, 80);
}
