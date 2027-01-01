/**
 * What the official product pages say about packs whose card list is not out yet.
 * Read by hand on 2027-01-01 from the product URLs in index/set_products.json.
 * Entries may stay after release; the set page only shows them while cards are unconfirmed or missing.
 */
export type AnnouncedSet = {
  /** Printed versions as the official page writes them. Not the number of card numbers: alternate arts count too. */
  types: string;
  cardsPerPack: { ja: number; en?: number };
  /** Every card is a foil. */
  allFoil?: boolean;
};

export const ANNOUNCED_SETS: Record<string, AnnouncedSet> = {
  EB06: { types: "67+1", cardsPerPack: { ja: 6 } },
  PEB01: { types: "88+30", cardsPerPack: { ja: 8, en: 16 }, allFoil: true },
};
