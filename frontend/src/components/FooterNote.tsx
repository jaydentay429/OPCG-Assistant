"use client";

import Link from "next/link";
import { useI18n } from "@/lib/i18n";
import { useLocalizedHref } from "@/lib/langNav";
import { BATTLE_ENABLED } from "@/lib/siteFlags";

export function FooterNote() {
  const { t } = useI18n();
  const href = useLocalizedHref();
  return (
    <footer className="site-footer">
      <nav className="footer-sitemap" aria-label={t("nav.main")}>
        <Link href={href("/search")}>{t("nav.search")}</Link>
        <Link href={href("/builder")}>{t("nav.builder")}</Link>
        <Link href={href("/tournaments")}>{t("nav.tournaments")}</Link>
        <Link href={href("/tier-list")}>{t("nav.tier_list")}</Link>
        <Link href={href("/leaders")}>{t("nav.leaders")}</Link>
        <Link href={href("/beginner")}>{t("nav.beginner")}</Link>
        <Link href={href("/prices")}>{t("nav.prices")}</Link>
        {BATTLE_ENABLED ? <Link href={href("/play")}>{t("nav.play")}</Link> : null}
        <Link href={href("/sets")}>{t("nav.sets")}</Link>
        <Link href={href("/releases")}>{t("nav.releases")}</Link>
        <Link href={href("/banlist")}>{t("nav.banlist")}</Link>
        <Link href={href("/collector")}>{t("nav.collector")}</Link>
        <Link href={href("/binder")}>{t("nav.binder")}</Link>
        <Link href={href("/photo")}>{t("search.photo_btn")}</Link>
      </nav>
      <p className="footer-note">
        <span>optcgassistant.com</span>
        <span aria-hidden="true"> · </span>
        <Link href={href("/legal/disclaimer")} className="footer-unofficial">
          {t("footer.unofficial")}
        </Link>
        <span aria-hidden="true"> · </span>
        <a href="mailto:contact@optcgassistant.com" title={t("sponsor.desc")}>
          {t("sponsor.title")}
        </a>
        <span aria-hidden="true"> · </span>
        <span>{t("footer.disclaimer")}</span>
        <span aria-hidden="true"> · </span>
        <Link href={href("/legal/terms")}>{t("legal.terms.title")}</Link>
        <span aria-hidden="true"> · </span>
        <Link href={href("/legal/privacy")}>{t("legal.privacy.title")}</Link>
      </p>
    </footer>
  );
}
