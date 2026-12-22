"use client";

import { useI18n } from "@/lib/i18n";

/** Shown when a card search matches nothing: what to try next, and one tap to start over. */
export function SearchEmpty({ onClear }: { onClear?: () => void }) {
  const { t } = useI18n();
  return (
    <div className="search-empty" role="status">
      <p>
        <strong>{t("search.empty_title")}</strong>
      </p>
      <p className="muted">{t("search.empty_body")}</p>
      {onClear ? (
        <button type="button" className="secondary" onClick={onClear}>
          {t("search.empty_clear")}
        </button>
      ) : null}
    </div>
  );
}
