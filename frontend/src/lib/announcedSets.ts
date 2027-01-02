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
  /** Reprints revealed so far. They keep their original numbers, so they never count as this set's cards. */
  reprints?: {
    /** Reprinted cards the official source says the pack holds. */
    total: number;
    /** Card numbers already on this site. */
    ids: string[];
    announcedOn: string;
    source: string;
  };
};

export const ANNOUNCED_SETS: Record<string, AnnouncedSet> = {
  EB06: { types: "67+1", cardsPerPack: { ja: 6 } },
  PEB01: {
    types: "88+30",
    cardsPerPack: { ja: 8, en: 16 },
    allFoil: true,
    reprints: {
      total: 13,
      ids: ["EB04-007", "OP16-032", "OP16-056", "OP14-120", "OP16-119", "OP15-078"],
      announcedOn: "2027-01-01",
      source: "https://www.youtube.com/watch?v=XSx8Tgumtmk",
    },
  },
};
