"use client";

import { useEffect, useState } from "react";
import { CardImg } from "@/components/CardImg";
import { fetchCardBrief, type DeckStatFields } from "@/lib/api";
import { displayCardId } from "@/lib/cardId";
import { localizeCardName, localizeCardText } from "@/lib/cardLocale";
import { formatEffectLines } from "@/lib/formatEffect";
import { useI18n } from "@/lib/i18n";

type Lang = "zh-Hant" | "zh-Hans" | "en";

type Brief = { name?: string | null; name_en?: string | null; effect?: string | null; effect_en?: string | null };

/**
 * Desktop side panel: large preview of the card under the pointer, with its effect text.
 * Same idea as the big card panel in desktop simulators, so players can read cards
 * without opening a dialog for every hover.
 */
export function BattleInspector({
  cardId,
  names,
  lang,
}: {
  cardId: string | null;
  names: Record<string, DeckStatFields>;
  lang: Lang;
}) {
  const { t } = useI18n();
  const [brief, setBrief] = useState<{ id: string; card: Brief | null } | null>(null);

  useEffect(() => {
    if (!cardId) return;
    let alive = true;
    fetchCardBrief(cardId)
      .then((card) => {
        if (alive) setBrief({ id: cardId, card });
      })
      .catch(() => {
        if (alive) setBrief({ id: cardId, card: null });
      });
    return () => {
      alive = false;
    };
  }, [cardId]);

  if (!cardId) {
    return (
      <div className="ux-inspector is-empty">
        <div className="ux-inspector-placeholder">{t("play.inspector_hint")}</div>
      </div>
    );
  }

  const stat = names[cardId];
  const card = brief?.id === cardId ? brief.card : null;
  const name =
    localizeCardName(card?.name ?? stat?.name, card?.name_en ?? stat?.name_en, lang) || displayCardId(cardId);
  const effect = card ? localizeCardText(card.effect, lang, card.effect_en) : "";
  const facts: string[] = [];
  if (stat?.cost != null) facts.push(`${t("play.inspector_cost")} ${stat.cost}`);
  if (stat?.power != null && stat.power !== "") facts.push(`${t("play.inspector_power")} ${stat.power}`);
  if (stat?.counter != null && Number(stat.counter) > 0) facts.push(`${t("play.inspector_counter")} +${stat.counter}`);

  return (
    <div className="ux-inspector">
      <CardImg cardId={cardId} className="ux-inspector-img" loading="eager" alt={name} />
      <div className="ux-inspector-body">
        <strong className="ux-inspector-name">{name}</strong>
        <span className="ux-inspector-meta">
          {displayCardId(cardId)}
          {facts.length ? ` · ${facts.join(" · ")}` : ""}
        </span>
        {brief?.id === cardId ? (
          <p className="ux-inspector-effect">{effect ? formatEffectLines(effect) : t("play.no_effect")}</p>
        ) : (
          <p className="ux-inspector-effect muted">…</p>
        )}
      </div>
    </div>
  );
}
