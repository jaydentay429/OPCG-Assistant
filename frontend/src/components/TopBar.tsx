"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useEffect, useRef, useState } from "react";
import { submitBattleBugReport } from "@/lib/api";
import { useI18n, type Lang } from "@/lib/i18n";
import { useAuth } from "@/lib/auth";
import { useLocalizedHref, useSwitchLang } from "@/lib/langNav";
import { stripLangPrefix } from "@/lib/localeRouting";
import { withoutPlayWhenOff } from "@/lib/siteFlags";

// Language names are shown in their own language, so they are not translated.
const LANG_SHORT: Record<Lang, string> = { "zh-Hant": "繁體", "zh-Hans": "简体", en: "EN" };

/** Globe: the language control reads as "language" whatever the current UI language is. */
function GlobeIcon() {
  return (
    <svg className="lang-globe" viewBox="0 0 24 24" width="16" height="16" aria-hidden="true">
      <circle cx="12" cy="12" r="9" fill="none" stroke="currentColor" strokeWidth="1.8" />
      <path d="M3 12h18M12 3c2.6 2.5 4 5.6 4 9s-1.4 6.5-4 9c-2.6-2.5-4-5.6-4-9s1.4-6.5 4-9z" fill="none" stroke="currentColor" strokeWidth="1.8" />
    </svg>
  );
}
const LANG_NAME: Record<Lang, string> = { "zh-Hant": "繁體中文", "zh-Hans": "简体中文", en: "English" };

const DESKTOP_NAV_ALL = [
  { href: "/search", key: "nav.search", match: ["/search", "/cards", "/photo"] },
  { href: "/sets", key: "nav.sets", match: ["/sets", "/releases"] },
  { href: "/builder", key: "nav.builder", match: ["/builder"] },
  { href: "/tournaments", key: "nav.tournaments", match: ["/tournaments", "/leaders", "/tier-list"] },
  { href: "/prices", key: "nav.prices", match: ["/prices"] },
  { href: "/collector", key: "nav.collector", match: ["/collector"] },
  { href: "/binder", key: "nav.binder", match: ["/binder"] },
  { href: "/play", key: "nav.play", match: ["/play"] },
] as const;
const DESKTOP_NAV = withoutPlayWhenOff(DESKTOP_NAV_ALL);

export function TopBar() {
  const { t, lang } = useI18n();
  const setLang = useSwitchLang();
  const href = useLocalizedHref();
  const path = stripLangPrefix(usePathname() || "/");
  const { isLoggedIn, username, token, logout, requestLogin } = useAuth();
  const [zhMenuOpen, setZhMenuOpen] = useState(false);
  const [userMenuOpen, setUserMenuOpen] = useState(false);
  const [bugOpen, setBugOpen] = useState(false);
  const [bugText, setBugText] = useState("");
  const [bugBusy, setBugBusy] = useState(false);
  const [bugStatus, setBugStatus] = useState("");
  const zhMenuRef = useRef<HTMLDivElement | null>(null);
  const userMenuRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    if (!zhMenuOpen && !userMenuOpen) return;
    const onPointerDown = (e: PointerEvent) => {
      const target = e.target;
      if (!(target instanceof Node)) return;
      if (zhMenuOpen && zhMenuRef.current && !zhMenuRef.current.contains(target)) {
        setZhMenuOpen(false);
      }
      if (userMenuOpen && userMenuRef.current && !userMenuRef.current.contains(target)) {
        setUserMenuOpen(false);
      }
    };
    document.addEventListener("pointerdown", onPointerDown);
    return () => document.removeEventListener("pointerdown", onPointerDown);
  }, [zhMenuOpen, userMenuOpen]);

  function pickChinese(next: Lang) {
    setLang(next);
    setZhMenuOpen(false);
  }

  function openBug() {
    if (!isLoggedIn || !token) {
      requestLogin();
      return;
    }
    setBugStatus("");
    setBugOpen(true);
  }

  async function submitBug() {
    if (!token) {
      requestLogin();
      return;
    }
    const msg = bugText.trim();
    if (msg.length < 4) {
      setBugStatus(t("app.bug_too_short"));
      return;
    }
    setBugBusy(true);
    setBugStatus("");
    try {
      await submitBattleBugReport(token, {
        message: msg,
        page_url: typeof window !== "undefined" ? window.location.href : null,
      });
      setBugStatus(t("app.bug_sent"));
      setBugText("");
      window.setTimeout(() => {
        setBugOpen(false);
        setBugStatus("");
      }, 900);
    } catch (e) {
      setBugStatus(e instanceof Error ? e.message : String(e));
    } finally {
      setBugBusy(false);
    }
  }

  return (
    <>
      <header className="top-bar">
        <Link href={href("/")} className="brand">
          {t("app.page_title")}
        </Link>
        {/* Desktop only (CSS); phones use the bottom nav. */}
        <nav className="top-nav" aria-label={t("nav.main")}>
          {DESKTOP_NAV.map((item) => {
            const active = item.match.some((p) => path === p || path.startsWith(`${p}/`));
            return (
              <Link
                key={item.href}
                href={href(item.href)}
                className={active ? "active" : undefined}
                aria-current={active ? "page" : undefined}
              >
                {t(item.key)}
              </Link>
            );
          })}
        </nav>
        <div className="actions">
          <button type="button" className="ghost topbar-bug-btn" onClick={openBug}>
            {t("app.bug_report")}
          </button>
          <div className="lang-menu" ref={zhMenuRef}>
            <button
              type="button"
              className="secondary"
              aria-label={t("lang.menu")}
              aria-expanded={zhMenuOpen}
              aria-haspopup="menu"
              onClick={() => {
                setUserMenuOpen(false);
                setZhMenuOpen((v) => !v);
              }}
            >
              <GlobeIcon />
              <span className="lang-current">{LANG_SHORT[lang]}</span> ▾
            </button>
            {zhMenuOpen ? (
              <div className="lang-menu-panel" role="menu">
                {(["zh-Hant", "zh-Hans", "en"] as const).map((code) => (
                  <button
                    key={code}
                    type="button"
                    role="menuitemradio"
                    aria-checked={lang === code}
                    className={lang === code ? "is-current" : undefined}
                    onClick={() => pickChinese(code)}
                  >
                    {LANG_NAME[code]}
                  </button>
                ))}
              </div>
            ) : null}
          </div>
          {isLoggedIn ? (
            <div className="lang-menu user-menu" ref={userMenuRef}>
              <button
                type="button"
                className="ghost"
                title={username || ""}
                aria-expanded={userMenuOpen}
                aria-haspopup="menu"
                onClick={() => {
                  setZhMenuOpen(false);
                  setUserMenuOpen((v) => !v);
                }}
              >
                {username || t("auth.guest")}
              </button>
              {userMenuOpen ? (
                <div className="lang-menu-panel" role="menu">
                  <button
                    type="button"
                    role="menuitem"
                    className="user-menu-logout"
                    onClick={() => {
                      setUserMenuOpen(false);
                      logout();
                    }}
                  >
                    {t("auth.logout")}
                  </button>
                </div>
              ) : null}
            </div>
          ) : (
            <button type="button" data-login-trigger="" onClick={() => requestLogin()}>
              {t("auth.login")}
            </button>
          )}
        </div>
      </header>

      {bugOpen ? (
        <div
          className="deck-details-backdrop topbar-bug-backdrop"
          role="presentation"
          onMouseDown={(event) => {
            if (event.target === event.currentTarget && !bugBusy) setBugOpen(false);
          }}
        >
          <section className="deck-import-modal topbar-bug-modal" role="dialog" aria-modal="true" aria-labelledby="topbar-bug-title">
            <div className="deck-details-head">
              <h2 id="topbar-bug-title">{t("app.bug_title")}</h2>
              <button
                type="button"
                className="ghost"
                disabled={bugBusy}
                onClick={() => setBugOpen(false)}
                aria-label={t("app.bug_close")}
              >
                ×
              </button>
            </div>
            <p className="muted deck-import-hint">{t("app.bug_hint")}</p>
            <textarea
              className="deck-import-textarea topbar-bug-textarea"
              rows={5}
              value={bugText}
              onChange={(e) => setBugText(e.target.value)}
              placeholder={t("app.bug_placeholder")}
              disabled={bugBusy}
            />
            {bugStatus ? (
              <p className={bugStatus === t("app.bug_sent") ? "muted" : "error-text"}>{bugStatus}</p>
            ) : null}
            <div className="deck-details-actions">
              <button type="button" className="secondary" disabled={bugBusy} onClick={() => setBugOpen(false)}>
                {t("app.bug_close")}
              </button>
              <button type="button" disabled={bugBusy} onClick={() => void submitBug()}>
                {bugBusy ? t("app.bug_sending") : t("app.bug_submit")}
              </button>
            </div>
          </section>
        </div>
      ) : null}
    </>
  );
}
