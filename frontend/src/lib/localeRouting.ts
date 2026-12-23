/**
 * Language URLs.
 *
 * Traditional Chinese (the default) keeps the existing unprefixed paths.
 * Simplified Chinese lives under /zh-hans and English under /en. Middleware
 * rewrites a prefixed request to the unprefixed route and passes the language
 * in a request header, so every route is written once.
 *
 * Only LOCALIZED_ROUTES get prefixed copies. A prefix on any other path
 * redirects once to the unprefixed path (no loop: the target has no prefix).
 */

export type UrlLang = "zh-Hant" | "zh-Hans" | "en";

export const LANG_HEADER = "x-opcg-lang";

export const LANG_PREFIX: Record<UrlLang, string> = {
  "zh-Hant": "",
  "zh-Hans": "/zh-hans",
  en: "/en",
};

const PREFIX_TO_LANG: Array<[string, UrlLang]> = [
  ["/zh-hans", "zh-Hans"],
  ["/en", "en"],
];

/** Exact paths and path prefixes (ending in "/") that have /en and /zh-hans copies. */
const LOCALIZED_EXACT = new Set([
  "/",
  "/search",
  "/builder",
  "/tournaments",
  "/prices",
  "/sets",
  "/banlist",
  "/releases",
  "/leaders",
  "/tier-list",
  "/beginner",
  "/play",
  "/legal/disclaimer",
  "/legal/terms",
  "/legal/privacy",
]);
const LOCALIZED_PREFIXES = ["/cards/", "/sets/", "/leaders/"];

/**
 * Localized routes that do NOT auto-redirect by cookie / Accept-Language.
 * Before PR #100 these paths had no language copies, and middleware sent
 * /en/... and /zh-hans/... to the bare path with a permanent 308 that browsers
 * cache. An automatic 307 from the bare path back to the prefixed one would loop
 * in those browsers (ERR_TOO_MANY_REDIRECTS), so visitors reach the prefixed
 * copies only through links. Keep until old 308s have aged out of caches.
 */
const NO_PREFERENCE_REDIRECT = new Set([
  "/play",
  "/legal/disclaimer",
  "/legal/terms",
  "/legal/privacy",
]);

/** True when middleware may 307 a bare URL to the visitor's preferred language copy. */
export function redirectsByPreference(pathname: string): boolean {
  const path = stripLangPrefix(String(pathname || "").split(/[?#]/)[0] || "/").replace(/\/+$/, "") || "/";
  return isLocalizedRoute(path) && !NO_PREFERENCE_REDIRECT.has(path);
}

export function isUrlLang(value: unknown): value is UrlLang {
  return value === "zh-Hant" || value === "zh-Hans" || value === "en";
}

/** Language named by a path prefix, or null for an unprefixed path. */
export function langFromPathname(pathname: string): UrlLang | null {
  const path = String(pathname || "");
  for (const [prefix, lang] of PREFIX_TO_LANG) {
    if (path === prefix || path.startsWith(`${prefix}/`)) return lang;
  }
  return null;
}

/** Path without its language prefix ("/en/cards/X" → "/cards/X", "/en" → "/"). */
export function stripLangPrefix(pathname: string): string {
  const path = String(pathname || "") || "/";
  for (const [prefix] of PREFIX_TO_LANG) {
    if (path === prefix) return "/";
    if (path.startsWith(`${prefix}/`)) return path.slice(prefix.length) || "/";
  }
  return path;
}

export function isLocalizedRoute(pathname: string): boolean {
  const path = stripLangPrefix(String(pathname || "").split(/[?#]/)[0] || "/");
  if (LOCALIZED_EXACT.has(path)) return true;
  return LOCALIZED_PREFIXES.some((p) => path.startsWith(p) && path.length > p.length);
}

/**
 * Href for `path` in `lang`. Query and hash are kept. Paths without language
 * copies, absolute URLs, and anchors are returned unchanged.
 */
export function localizedPath(path: string, lang: UrlLang): string {
  const raw = String(path || "");
  if (!raw.startsWith("/") || raw.startsWith("//")) return raw;
  const cut = raw.search(/[?#]/);
  const pathname = cut === -1 ? raw : raw.slice(0, cut);
  const rest = cut === -1 ? "" : raw.slice(cut);
  const bare = stripLangPrefix(pathname);
  if (!isLocalizedRoute(bare)) return `${bare}${rest}`;
  const prefix = LANG_PREFIX[lang] || "";
  if (!prefix) return `${bare}${rest}`;
  return `${prefix}${bare === "/" ? "" : bare}${rest}`;
}

/** hreflang → absolute URL for a localized page. `x-default` is the Traditional URL. */
export function hreflangAlternates(path: string, origin: string): Record<string, string> {
  const base = origin.replace(/\/$/, "");
  const hant = `${base}${localizedPath(path, "zh-Hant")}`;
  const hans = `${base}${localizedPath(path, "zh-Hans")}`;
  const en = `${base}${localizedPath(path, "en")}`;
  return {
    "zh-Hant": hant,
    "zh-HK": hant,
    "zh-TW": hant,
    "zh-Hans": hans,
    "zh-CN": hans,
    "zh-SG": hans,
    "zh-MY": hans,
    en,
    "x-default": hant,
  };
}

/** `<html lang>` value per UI language. */
export function htmlLangAttr(lang: UrlLang): string {
  return lang === "en" ? "en" : lang === "zh-Hans" ? "zh-Hans" : "zh-Hant";
}

/** Open Graph locale per UI language. */
export function ogLocale(lang: UrlLang): string {
  return lang === "en" ? "en_US" : lang === "zh-Hans" ? "zh_CN" : "zh_HK";
}

/**
 * Absolute URL for an internal middleware rewrite to `pathname`.
 *
 * Next's NextURL reports a loopback listen address (HOSTNAME=127.0.0.1 in
 * opcg-web.service) as "localhost", but the router compares the rewrite with
 * the real listen origin. A mismatch makes Next proxy the rewrite as an
 * external request, which loses the x-opcg-lang request header. Put the listen
 * address back so the rewrite stays internal.
 */
export function internalRewriteUrl(requestUrl: string, pathname: string, listenHost?: string): URL {
  const url = new URL(requestUrl);
  url.pathname = pathname;
  const host = String(listenHost || "").trim();
  if (url.hostname === "localhost" && host && host !== "localhost") {
    if (/^127(?:\.\d{1,3}){3}$/.test(host)) url.hostname = host;
    else if (host === "::1" || host === "[::1]") url.hostname = "[::1]";
  }
  return url;
}

/** Cookie holding the visitor's chosen UI language (same value as localStorage `opcg_lang`). */
export const LANG_COOKIE = "opcg_lang";

/**
 * Language for a visitor on an unprefixed (Traditional) URL, or null to stay.
 * Order: saved choice in the cookie, then the browser's first language.
 * No cookie and no Accept-Language (crawlers) → null, so search engines keep
 * seeing the unprefixed Traditional page.
 * Default for Chinese readers is Simplified; Taiwan / Hong Kong / Macau and
 * zh-Hant browsers keep Traditional; English browsers get /en.
 */
export function preferredLangForVisitor(
  cookieValue: string | null | undefined,
  acceptLanguage: string | null | undefined,
): UrlLang | null {
  if (isUrlLang(cookieValue)) return cookieValue === "zh-Hant" ? null : cookieValue;
  const header = String(acceptLanguage || "").trim();
  if (!header) return null;
  const first = header
    .split(",")
    .map((part) => {
      const [tag, ...params] = part.trim().split(";");
      const q = params.find((p) => p.trim().startsWith("q="));
      return { tag: tag.trim().toLowerCase(), q: q ? Number(q.trim().slice(2)) || 0 : 1 };
    })
    .filter((x) => x.tag && x.tag !== "*" && x.q > 0)
    .sort((a, b) => b.q - a.q)[0]?.tag;
  if (!first) return null;
  if (first.startsWith("zh")) {
    if (/^zh-(hant|tw|hk|mo)\b/.test(first)) return null;
    return "zh-Hans";
  }
  if (first.startsWith("en")) return "en";
  return "zh-Hans";
}
