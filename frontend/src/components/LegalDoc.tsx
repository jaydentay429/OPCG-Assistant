"use client";

import Link from "next/link";
import { useI18n } from "@/lib/i18n";
import { useLocalizedHref } from "@/lib/langNav";
import { LEGAL_EMAIL } from "@/lib/contact";
import { COMMUNITY_RULES_THREAD_ID } from "@/components/community/communityRulesI18n";

type DocId = "disclaimer" | "terms" | "privacy";

const PARA_COUNTS: Record<DocId, number> = {
  disclaimer: 8,
  terms: 9,
  privacy: 5,
};

export function LegalDoc({ doc }: { doc: DocId }) {
  const { t } = useI18n();
  const href = useLocalizedHref();
  const n = PARA_COUNTS[doc];
  const paragraphs = Array.from({ length: n }, (_, i) => t(`legal.${doc}.p${i + 1}`, { email: LEGAL_EMAIL }));

  return (
    <article className="legal-doc stack">
      <p className="legal-crumb">
        <Link href={href("/")}>{t("app.page_title")}</Link>
        <span aria-hidden="true"> / </span>
        <span>{t(`legal.${doc}.title`)}</span>
      </p>
      <h1 className="page-title">{t(`legal.${doc}.title`)}</h1>
      <p className="muted legal-updated">{t("legal.updated")}</p>
      {paragraphs.map((text, i) => (
        <p key={i} className="legal-para">
          {text}
        </p>
      ))}
      {doc === "terms" ? (
        <p className="legal-para">
          <Link href={`/community/${COMMUNITY_RULES_THREAD_ID}`}>{t("legal.terms.rules_link")}</Link>
        </p>
      ) : null}
      <p className="legal-para">
        <a href={`mailto:${LEGAL_EMAIL}`}>{LEGAL_EMAIL}</a>
      </p>
      <p className="legal-links">
        <Link href={href("/legal/disclaimer")}>{t("legal.disclaimer.title")}</Link>
        <span aria-hidden="true"> · </span>
        <Link href={href("/legal/terms")}>{t("legal.terms.title")}</Link>
        <span aria-hidden="true"> · </span>
        <Link href={href("/legal/privacy")}>{t("legal.privacy.title")}</Link>
      </p>
    </article>
  );
}
