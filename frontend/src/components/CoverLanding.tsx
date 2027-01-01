"use client";

import Link from "next/link";
import { useEffect } from "react";
import { CardImg } from "@/components/CardImg";
import { CoverUpdates } from "@/components/CoverUpdates";
import { useI18n } from "@/lib/i18n";
import { BATTLE_ENABLED } from "@/lib/siteFlags";
import { homeDocumentTitle, usePinnedDocumentTitle } from "@/lib/pinnedDocumentTitle";
import { markTabNavScrollReset } from "@/lib/scrollRestore";
import { useLocalizedHref } from "@/lib/langNav";

/** Real cards shown beside the cover copy; each links to its card page. */
const COVER_CARDS = ["OP01-120", "OP05-119", "OP01-001"] as const;

export function CoverLanding({ latestSet }: { latestSet?: { href: string; label: string; note: string } | null }) {
  const { lang, t } = useI18n();
  const href = useLocalizedHref();
  usePinnedDocumentTitle(homeDocumentTitle(lang));

  useEffect(() => {
    document.body.classList.add("cover-active");
    return () => {
      document.body.classList.remove("cover-active");
    };
  }, []);

  return (
    <section className="cover" aria-label={t("cover.aria")}>
      <div className="cover-stage">
        <div className="cover-content">
          <p className="cover-kicker">{t("cover.kicker")}</p>
          <h1 className="cover-brand">{t("app.page_title")}</h1>
          <p className="cover-host">optcgassistant.com · OPCG Assistant</p>
          <p className="cover-tagline">{t("cover.tagline")}</p>
          <div className="cover-ctas">
            <Link
              href={href("/search")}
              className="cover-cta cover-cta-primary"
              onClick={() => markTabNavScrollReset()}
            >
              {t("cover.cta_search")}
            </Link>
            <Link
              href={href("/builder")}
              className="cover-cta cover-cta-secondary"
              onClick={() => markTabNavScrollReset()}
            >
              {t("cover.cta_builder")}
            </Link>
            {BATTLE_ENABLED ? (
              <Link
                href={href("/play")}
                className="cover-cta cover-cta-secondary"
                onClick={() => markTabNavScrollReset()}
              >
                {t("cover.cta_play")}
              </Link>
            ) : null}
          </div>
          {latestSet ? (
            <p className="cover-latest-set">
              <Link href={latestSet.href} onClick={() => markTabNavScrollReset()}>
                <strong>{latestSet.label}</strong>
                {latestSet.note ? <span>{latestSet.note}</span> : null}
              </Link>
            </p>
          ) : null}
          <p className="cover-beginner">
            {t("cover.beginner_lead")}{" "}
            <Link href={href("/beginner")} onClick={() => markTabNavScrollReset()}>
              {t("cover.beginner_link")}
            </Link>
          </p>
          <p className="cover-unofficial">
            <Link href={href("/legal/disclaimer")}>{t("cover.unofficial")}</Link>
          </p>
          <CoverUpdates />
        </div>
        <div className="cover-fan">
          {COVER_CARDS.map((id) => (
            <Link key={id} href={href(`/cards/${id}`)} className="cover-fan-card">
              <CardImg cardId={id} alt={id} loading="eager" />
            </Link>
          ))}
        </div>
      </div>
    </section>
  );
}
