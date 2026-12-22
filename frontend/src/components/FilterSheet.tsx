"use client";

import { useEffect, type ReactNode } from "react";
import { useI18n } from "@/lib/i18n";

/** Phone-only button that opens the filters; hidden on wider screens, where the filter row is always visible. */
export function FilterSheetButton({ count, onOpen }: { count: number; onOpen: () => void }) {
  const { t } = useI18n();
  return (
    <button type="button" className="filter-open-btn" onClick={onOpen}>
      <svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round">
        <path d="M4 6h16M7 12h10M10 18h4" />
      </svg>
      {count > 0 ? t("filter.open_n", { count }) : t("filter.open")}
    </button>
  );
}

/**
 * Wraps a filter row. On wide screens it adds nothing. On phones the row is
 * hidden until `open`, then shown as a bottom sheet with one group per line.
 */
export function FilterSheet({
  open,
  onClose,
  resultLabel,
  children,
}: {
  open: boolean;
  onClose: () => void;
  /** Text of the close button, e.g. "Show 120 cards". */
  resultLabel?: string;
  children: ReactNode;
}) {
  const { t } = useI18n();

  useEffect(() => {
    if (!open) return;
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") onClose();
    };
    // A sheet left open while the window grows past phone width must not keep the page locked.
    const wide = window.matchMedia("(min-width: 641px)");
    const onWide = () => {
      if (wide.matches) onClose();
    };
    document.addEventListener("keydown", onKey);
    wide.addEventListener("change", onWide);
    document.body.classList.add("filter-sheet-lock");
    return () => {
      document.removeEventListener("keydown", onKey);
      wide.removeEventListener("change", onWide);
      document.body.classList.remove("filter-sheet-lock");
    };
  }, [open, onClose]);

  return (
    <div className={open ? "filter-sheet is-open" : "filter-sheet"}>
      <div className="filter-sheet-backdrop" onClick={onClose} aria-hidden="true" />
      <div className="filter-sheet-body" role={open ? "dialog" : undefined} aria-label={open ? t("filter.open") : undefined}>
        <div className="filter-sheet-head">
          <strong>{t("filter.open")}</strong>
          <button type="button" className="ghost" onClick={onClose} aria-label={t("filter.done")}>
            ×
          </button>
        </div>
        <div className="filter-sheet-scroll">{children}</div>
        <button type="button" className="filter-sheet-done" onClick={onClose}>
          {resultLabel || t("filter.done")}
        </button>
      </div>
    </div>
  );
}
