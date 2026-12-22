"use client";

import Link from "next/link";
import { useI18n } from "@/lib/i18n";
import { useLocalizedHref } from "@/lib/langNav";

/** Body of every 404: says what happened and offers a way on, in the visitor's language. */
export function NotFoundBody({ kind = "page" }: { kind?: "page" | "card" }) {
  const { t } = useI18n();
  const href = useLocalizedHref();
  return (
    <div className="stack route-error">
      <h1 className="page-title">{t(kind === "card" ? "notfound.card_title" : "notfound.title")}</h1>
      <p className="muted">{t(kind === "card" ? "notfound.card_body" : "notfound.body")}</p>
      <form className="search-row" action={href("/search")} role="search">
        <div className="search-input-wrap">
          <input
            type="search"
            name="q"
            enterKeyHint="search"
            autoComplete="off"
            placeholder={t("search.placeholder")}
            aria-label={t("search.placeholder")}
          />
        </div>
        <button type="submit" className="search-submit-btn">
          {t("search.submit")}
        </button>
      </form>
      <nav className="route-error-links" aria-label={t("notfound.links")}>
        <Link href={href("/")}>{t("detail.crumb_home")}</Link>
        <Link href={href("/sets")}>{t("nav.sets")}</Link>
        <Link href={href("/tournaments")}>{t("nav.tournaments")}</Link>
        <Link href={href("/prices")}>{t("nav.prices")}</Link>
      </nav>
    </div>
  );
}
