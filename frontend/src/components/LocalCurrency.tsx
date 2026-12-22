"use client";

import { FX_CURRENCIES, isFxCurrency } from "@/lib/fx";
import { useI18n } from "@/lib/i18n";
import { useLocalCurrency } from "@/lib/useLocalCurrency";

/** "≈ RM 8.28" beside a yen price; renders nothing when conversion is off or rates are missing. */
export function LocalPrice({ yen, className }: { yen: number | null | undefined; className?: string }) {
  const { local } = useLocalCurrency();
  const text = local(yen);
  if (!text) return null;
  return <span className={className ? `local-price ${className}` : "local-price"}>≈ {text}</span>;
}

/** Currency choice plus the rate date and source, so the "≈" amounts can be checked. */
export function CurrencyPicker() {
  const { t } = useI18n();
  const { code, table, setCode } = useLocalCurrency();
  return (
    <p className="fx-picker muted">
      <label>
        <span>{t("fx.label")}</span>
        <select
          value={code || ""}
          onChange={(e) => setCode(isFxCurrency(e.target.value) ? e.target.value : null)}
        >
          <option value="">{t("fx.off")}</option>
          {FX_CURRENCIES.map((c) => (
            <option key={c} value={c}>
              {c}
            </option>
          ))}
        </select>
      </label>
      {code && table?.rates[code] ? (
        <span className="fx-note">
          {t("fx.note", { rate: (100 * (table.rates[code] || 0)).toFixed(code === "TWD" ? 2 : 3), code, date: table.date, source: table.source })}
        </span>
      ) : code ? (
        <span className="fx-note">{t("fx.unavailable")}</span>
      ) : null}
    </p>
  );
}
