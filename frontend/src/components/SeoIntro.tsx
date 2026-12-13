"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { fetchTopdecksMeta } from "@/lib/api";
import { useI18n } from "@/lib/i18n";
import { useLocalizedHref } from "@/lib/langNav";
import { BATTLE_ENABLED } from "@/lib/siteFlags";
import { formatMetaLabel, latestTournamentMetaKeys, tournamentSetsFallback } from "@/lib/tournamentMeta";

/** Short "about this page" copy, collapsed at the bottom of the page. Kept visible (not
 * hidden text) so it stays within Google's spam policies. */
export function HomeSeoIntro() {
  const { t, lang } = useI18n();
  const href = useLocalizedHref();
  const [sets, setSets] = useState(tournamentSetsFallback(lang));
  useEffect(() => {
    let cancelled = false;
    fetchTopdecksMeta()
      .then((res) => {
        if (cancelled) return;
        setSets(formatMetaLabel(latestTournamentMetaKeys(res.formats)) || tournamentSetsFallback(lang));
      })
      .catch(() => {
        if (!cancelled) setSets(tournamentSetsFallback(lang));
      });
    return () => {
      cancelled = true;
    };
  }, [lang]);
  return (
    <details className="page-about home-seo-intro">
      <summary>{t("app.about_page")}</summary>
      <h2>{t("landing.brand_heading")}</h2>
      <p>{t("landing.intro", { sets })}</p>
      <p>
        <Link href={href("/search")}>{t("nav.search")}</Link>
        {" · "}
        <Link href={href("/builder")}>{t("nav.builder")}</Link>
        {" · "}
        <Link href={href("/tournaments")}>{t("nav.tournaments")}</Link>
        {" · "}
        {BATTLE_ENABLED ? (
          <>
            <Link href={href("/play")}>{t("nav.play")}</Link>
            {" · "}
          </>
        ) : null}
        <Link href={href("/sets")}>{t("nav.sets")}</Link>
        {" · "}
        <Link href={href("/prices")}>{t("nav.prices")}</Link>
      </p>
    </details>
  );
}

export function CommunitySeoIntro() {
  const { t } = useI18n();
  return (
    <details className="page-about">
      <summary>{t("app.about_page")}</summary>
      <p className="community-seo-intro">{t("community.seo_intro")}</p>
    </details>
  );
}

export function PhotoSeoIntro() {
  const { t } = useI18n();
  return (
    <details className="page-about">
      <summary>{t("app.about_page")}</summary>
      <p className="photo-seo-intro">{t("photo.seo_intro")}</p>
    </details>
  );
}
