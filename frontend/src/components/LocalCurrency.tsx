"use client";

import { useEffect, useState } from "react";
import { FX_CURRENCIES, customRateFromPer100, isFxCurrency, per100Text } from "@/lib/fx";
import { useI18n } from "@/lib/i18n";
import { useLocalCurrency } from "@/lib/useLocalCurrency";

/** "≈ RM 8.28" beside a yen price; renders nothing when conversion is off or rates are missing. */
export function LocalPrice({ yen, className }: { yen: number | null | undefined; className?: string }) {
  const { local } = useLocalCurrency();
  const text = local(yen);
  if (!text) return null;
  return <span className={className ? `local-price ${className}` : "local-price"}>≈ {text}</span>;
}

/**
 * Currency choice, the rate in use, and a field for the visitor's own rate
 * (players often trade at a round rate, not the bank one).
 */
export function CurrencyPicker() {
  const { t } = useI18n();
  const { code, table, setCode, custom, setCustomRate, rate } = useLocalCurrency();
  const own = code ? custom[code] : undefined;
  const reference = code ? table?.rates[code] : undefined;
  const [draft, setDraft] = useState("");
  const [bad, setBad] = useState(false);

  // Show the rate in use whenever the currency or the stored rate changes.
  useEffect(() => {
    setDraft(rate ? per100Text(rate) : "");
    setBad(false);
  }, [code, rate]);

  function apply() {
    if (!code) return;
    const next = customRateFromPer100(draft);
    if (next === null) {
      setBad(true);
      return;
    }
    setBad(false);
    // Typing the reference number back is not a custom rate.
    if (reference && per100Text(reference) === per100Text(next)) setCustomRate(code, null);
    else setCustomRate(code, next);
  }

  return (
    <div className="fx-picker muted">
      <label>
        <span>{t("fx.label")}</span>
        <select
          value={code || ""}
          onChange={(e) => setCode(isFxCurrency(e.target.value) ? e.target.value : null)}
        >
          <option value="">{t("fx.off")}</option>
          {FX_CURRENCIES.map((c) => (
            <option key={c} value={c}>
              {c} {t(`fx.name.${c}`)}
            </option>
          ))}
        </select>
      </label>
      {code ? (
        <form
          className="fx-rate"
          onSubmit={(e) => {
            e.preventDefault();
            apply();
          }}
        >
          <label>
            <span>{t("fx.rate_label")}</span>
            <input
              type="text"
              inputMode="decimal"
              autoComplete="off"
              value={draft}
              aria-invalid={bad || undefined}
              onChange={(e) => setDraft(e.target.value)}
            />
            <span>{code}</span>
          </label>
          <button type="submit" className="ghost">
            {t("fx.rate_apply")}
          </button>
          {own ? (
            <button type="button" className="ghost" onClick={() => setCustomRate(code, null)}>
              {t("fx.rate_reset")}
            </button>
          ) : null}
        </form>
      ) : null}
      {code ? (
        <p className="fx-note" role={bad ? "alert" : undefined}>
          {bad
            ? t("fx.rate_bad")
            : own
              ? reference
                ? t("fx.note_own_ref", { ref: per100Text(reference), code, date: table?.date || "" })
                : t("fx.note_own")
              : reference
                ? t("fx.note", { date: table?.date || "", source: table?.source || "" })
                : t("fx.unavailable")}
        </p>
      ) : null}
    </div>
  );
}

/**
 * The same settings folded behind one line, for pages where prices are not the
 * main thing on screen (search, builder, collection) or sit in a long list.
 */
export function CurrencySettings() {
  const { t } = useI18n();
  const { code } = useLocalCurrency();
  return (
    <details className="fx-settings">
      <summary>{code ? t("fx.settings_on", { code }) : t("fx.settings_off")}</summary>
      <CurrencyPicker />
    </details>
  );
}
