import type { Metadata } from "next";
import { cardImageUrl } from "./api";
import { hreflangAlternates, isLocalizedRoute, localizedPath, ogLocale, type UrlLang } from "./localeRouting";
import {
  resolveCardImage,
  type CardImageInput,
  type ResolveCardImageOptions,
  type ResolvedCardImage,
} from "./resolveCardImage";

export const SITE_URL = (process.env.NEXT_PUBLIC_SITE_URL || "https://optcgassistant.com").replace(
  /\/$/,
  "",
);
export const SITE_NAME = "OPCG 卡牌助手";
export const SITE_NAME_EN = "OPCG Card Assistant";

/** Brand aliases people actually type into Google / AI search. */
export const SITE_BRAND_ALIASES = [
  SITE_NAME_EN,
  "OPCG Assistant",
  "optcg assistant",
  "opcg assistant",
  "optcgassistant",
  "opcgassistant",
  "optcgassistant.com",
  "OPCG卡牌助手",
  "航海王卡牌助手",
] as const;

export const BRAND_KEYWORDS = [
  "OPCG",
  "OPTCG",
  "ONE PIECE CARD GAME",
  "ONE PIECE 卡牌",
  "航海王卡牌",
  "OPCG 卡牌助手",
  "OPCG Card Assistant",
  "OPCG Assistant",
  "optcgassistant",
  "opcg assistant",
  "optcg assistant",
  "optcgassistant.com",
  "OPCG deck builder",
  "OPCG deck list",
  "ONE PIECE TCG deck list",
  "卡組構築",
  "卡牌搜索",
  "賽事卡組",
  "即時對戰",
] as const;

/** Absolute URL helper. */
export function absoluteUrl(path = "/"): string {
  if (/^https?:\/\//i.test(path)) return path;
  return new URL(path.startsWith("/") ? path : `/${path}`, `${SITE_URL}/`).toString();
}

/** Default social share image (App Router opengraph-image). */
export function defaultOgImage(): { url: string; width: number; height: number; alt: string } {
  return {
    url: absoluteUrl("/opengraph-image"),
    width: 1200,
    height: 630,
    alt: SITE_NAME,
  };
}

/**
 * Card art for Open Graph / Twitter / JSON-LD / sitemap.
 * Same URL as the page image. Width and height are omitted: card files are
 * not one size (600×838, 460×642, and larger scans all exist).
 */
export function cardOgImage(cardId: string): { url: string; alt: string } | null {
  const id = String(cardId || "").trim();
  if (!id) return null;
  const url = cardImageUrl(id);
  if (!url) return null;
  return { url, alt: id };
}

type PageMetaInput = {
  title: string;
  description: string;
  path: string;
  keywords?: string[];
  type?: "website" | "article";
  /** `null` omits og:image and twitter:image. Omit the field to use the site image. */
  images?: Array<{ url: string; width?: number; height?: number; alt?: string }> | null;
  /** Card pages pass `summary` only when the image is the site default. */
  twitterCard?: "summary" | "summary_large_image";
  noIndex?: boolean;
  absoluteTitle?: boolean;
  /** UI language of this URL. Defaults to Traditional (the unprefixed URL). */
  lang?: UrlLang;
};

export type CardSharePresentation = {
  images: Array<{ url: string; width?: number; height?: number; alt?: string }>;
  twitterCard: "summary" | "summary_large_image";
  /** Product.image. Null when the picture is the site default, which is not this card. */
  jsonLdImage: string | null;
  resolved: ResolvedCardImage | null;
};

/**
 * Open Graph / Twitter / JSON-LD images for a card page.
 * A resolved card or alternate uses `summary_large_image`.
 * No file yet uses the site image and `summary`.
 */
export function cardSharePresentation(
  card: CardImageInput | null | undefined,
  options?: ResolveCardImageOptions,
): CardSharePresentation {
  const resolved = resolveCardImage(card, options);
  if (!resolved) {
    const site = defaultOgImage();
    return {
      images: [site],
      twitterCard: "summary",
      jsonLdImage: null,
      resolved: null,
    };
  }
  return {
    images: [{ url: resolved.url, alt: resolved.alt }],
    twitterCard: "summary_large_image",
    jsonLdImage: resolved.url,
    resolved,
  };
}

/** Shared page metadata with OG + Twitter + canonical. */
export function buildPageMetadata(input: PageMetaInput): Metadata {
  const images =
    input.images === null ? [] : input.images?.length ? input.images : [defaultOgImage()];
  const lang: UrlLang = input.lang ?? "zh-Hant";
  // Card pages pass an absolute URL; reduce it to the path for localization.
  let pathOnly = input.path;
  if (/^https?:\/\//i.test(pathOnly)) {
    try {
      const u = new URL(pathOnly);
      pathOnly = `${u.pathname}${u.search}`;
    } catch {
      /* keep */
    }
  }
  const localized = isLocalizedRoute(pathOnly);
  // Every language URL is its own canonical; hreflang links the three copies.
  const canonical = localized ? absoluteUrl(localizedPath(pathOnly, lang)) : input.path;
  return {
    title: input.absoluteTitle ? { absolute: input.title } : input.title,
    description: input.description,
    keywords: input.keywords,
    alternates: localized
      ? { canonical, languages: hreflangAlternates(pathOnly, SITE_URL) }
      : { canonical },
    openGraph: {
      title: input.title,
      description: input.description,
      url: canonical,
      siteName: lang === "en" ? SITE_NAME_EN : SITE_NAME,
      locale: ogLocale(lang),
      type: input.type || "website",
      // Always set `images`, including []. An omitted key lets the root
      // opengraph-image file fill in, which would put a site image on a card
      // that has no file.
      images,
    },
    twitter: {
      card: input.twitterCard || "summary_large_image",
      title: input.title,
      description: input.description,
      images: images.map((img) => img.url),
    },
    robots: input.noIndex
      ? { index: false, follow: false, googleBot: { index: false, follow: false } }
      : { index: true, follow: true },
  };
}

function isRecord(value: unknown): value is Record<string, unknown> {
  return !!value && typeof value === "object" && !Array.isArray(value);
}

function isFaqPage(value: unknown): boolean {
  if (!isRecord(value)) return false;
  const type = value["@type"];
  return type === "FAQPage" || (Array.isArray(type) && type.includes("FAQPage"));
}

/**
 * FAQPage is valid only when the same questions and answers are visible on that page.
 * Drop every FAQPage unless the caller opts in, and then keep only the first one.
 */
function omitFaqPageJsonLd(value: unknown, state: { allowFaq: boolean; kept: boolean }): unknown {
  if (isFaqPage(value)) {
    if (!state.allowFaq || state.kept) return undefined;
    state.kept = true;
    return value;
  }
  if (Array.isArray(value)) {
    return value
      .map((item) => omitFaqPageJsonLd(item, state))
      .filter((item) => item !== undefined);
  }
  if (!isRecord(value)) return value;
  const next: Record<string, unknown> = {};
  for (const [key, child] of Object.entries(value)) {
    const cleaned = omitFaqPageJsonLd(child, state);
    if (cleaned !== undefined) next[key] = cleaned;
  }
  return next;
}

export function jsonLdScript(
  data: Record<string, unknown> | Array<Record<string, unknown>>,
  options?: { allowFaq?: boolean },
): string {
  const payload = omitFaqPageJsonLd(data, { allowFaq: Boolean(options?.allowFaq), kept: false });
  return JSON.stringify(payload ?? null).replace(/</g, "\\u003c");
}

/** Effect text worth showing. Dashes and the empty-effect placeholder are not. */
export function visibleCardEffect(text: string): string {
  const compact = String(text || "").replace(/\s+/g, " ").trim();
  if (!compact || compact === "-" || compact === "—" || compact === "－" || compact === "（暫無效果文本）") {
    return "";
  }
  return String(text || "").trim();
}

/** Root structured data: WebSite + SearchAction + Organization + WebApplication. */
export function rootJsonLd(
  lang: UrlLang = "zh-Hant",
  hans: (text: string) => string = (text) => text,
): Record<string, unknown> {
  const aliases = [...SITE_BRAND_ALIASES];
  /** Traditional source text; Simplified is converted from it on /zh-hans. */
  const L = (hant: string, en: string) => (lang === "en" ? en : lang === "zh-Hans" ? hans(hant) : hant);
  return {
    "@context": "https://schema.org",
    "@graph": [
      {
        "@type": "Organization",
        "@id": `${SITE_URL}/#organization`,
        name: SITE_NAME,
        legalName: SITE_NAME_EN,
        alternateName: aliases,
        url: SITE_URL,
        logo: absoluteUrl("/opengraph-image"),
        description:
          "Unofficial ONE PIECE CARD GAME (OPCG / OPTCG) fan toolkit: card database, deck builder, tournament deck lists, collection tools, and browser practice battles. Also known as OPCG Assistant / optcgassistant.",
      },
      {
        "@type": "WebSite",
        "@id": `${SITE_URL}/#website`,
        url: SITE_URL,
        name: `${SITE_NAME} (optcgassistant.com)`,
        alternateName: aliases,
        inLanguage: ["zh-HK", "zh-CN", "en"],
        publisher: { "@id": `${SITE_URL}/#organization` },
        potentialAction: {
          "@type": "SearchAction",
          target: {
            "@type": "EntryPoint",
            urlTemplate: `${SITE_URL}/search?q={search_term_string}`,
          },
          "query-input": "required name=search_term_string",
        },
      },
      {
        "@type": "WebApplication",
        "@id": `${SITE_URL}/#app`,
        name: SITE_NAME,
        alternateName: aliases,
        url: SITE_URL,
        applicationCategory: "GameApplication",
        operatingSystem: "Web",
        inLanguage: ["zh-HK", "zh-CN", "en"],
        isPartOf: { "@id": `${SITE_URL}/#website` },
        description: L(
          "ONE PIECE CARD GAME（OPCG）工具網站 optcgassistant.com：卡牌資料庫、卡組構築、賽事卡組（最新環境 deck list）、收藏與卡冊、市場價格，以及瀏覽器即時對戰（房間對戰與 AI 對戰）。",
          "ONE PIECE CARD GAME (OPCG) tools at optcgassistant.com: card database, deck builder, tournament deck lists (latest format), collection and binder, market prices, and browser battles (rooms and AI).",
        ),
        featureList: [
          L("卡牌搜索與篩選", "Card search and filters"),
          L("卡組構築 / deck builder", "Deck builder"),
          L("賽事卡組 / tournament deck lists", "Tournament deck lists"),
          L("收藏管理", "Collection tracker"),
          L("卡冊排版", "Binder layout"),
          L("市場價格", "Market prices"),
          L("即時對戰（房間 PvP）", "Live battles (PvP rooms)"),
          L("AI 對戰", "Battles against AI"),
        ],
        offers: {
          "@type": "Offer",
          price: "0",
          priceCurrency: "HKD",
        },
      },
      {
        "@type": "FAQPage",
        "@id": `${SITE_URL}/#faq`,
        mainEntity: [
          {
            "@type": "Question",
            name: L("OPCG 卡牌助手是官方網站嗎？", "Is OPCG Card Assistant an official site?"),
            acceptedAnswer: {
              "@type": "Answer",
              text: L(
                "不是。optcgassistant.com 是非官方粉絲工具，與 BANDAI / 東映動畫無關聯。卡名、效果與卡圖屬權利人所有。",
                "No. optcgassistant.com is an unofficial fan tool, not affiliated with BANDAI or Toei Animation. Card names, effects and artwork belong to their rights holders.",
              ),
            },
          },
          {
            "@type": "Question",
            name: L("怎麼查航海王卡牌效果與卡號？", "How do I look up a ONE PIECE card's effect and number?"),
            acceptedAnswer: {
              "@type": "Answer",
              text: L(
                "打開卡牌搜索，輸入卡號（如 OP01-001）或中文／英文卡名即可篩選顏色、費用、系列與效果關鍵字。",
                "Open Card search and type a card number (such as OP01-001) or a Chinese or English card name, then filter by color, cost, set and effect keywords.",
              ),
            },
          },
          {
            "@type": "Question",
            name: L("哪裡看 OP18、EB05 等系列全卡表？", "Where can I see full card lists for sets like OP18 and EB05?"),
            acceptedAnswer: {
              "@type": "Answer",
              text: L(
                "系列卡表在 /sets，例如 /sets/OP18、/sets/EB05，可點進每張卡查看效果與價格。",
                "Set lists are under /en/sets, for example /en/sets/OP18 and /en/sets/EB05. Open any card for its effect and price.",
              ),
            },
          },
        ],
      },
    ],
  };
}

/** Product-like JSON-LD for a card detail page. */
export function cardJsonLd(input: {
  id: string;
  name: string;
  nameEn?: string;
  description: string;
  imageUrl?: string | null;
  rarity?: string;
  series?: string;
  /** Absolute page URL. When set, this is the Product `url` (must match canonical). */
  url?: string;
}): Record<string, unknown> {
  const url = input.url || absoluteUrl(`/cards/${encodeURIComponent(input.id)}`);
  return {
    "@context": "https://schema.org",
    "@type": "Product",
    name: input.nameEn && input.nameEn !== input.name ? `${input.name} / ${input.nameEn}` : input.name,
    sku: input.id,
    productID: input.id,
    description: input.description,
    url,
    image: input.imageUrl ? [input.imageUrl] : undefined,
    brand: {
      "@type": "Brand",
      name: "ONE PIECE CARD GAME",
    },
    category: "Trading Card Game",
    additionalProperty: [
      input.rarity
        ? { "@type": "PropertyValue", name: "Rarity", value: input.rarity }
        : null,
      input.series
        ? { "@type": "PropertyValue", name: "Set", value: input.series }
        : null,
    ].filter(Boolean),
    isPartOf: {
      "@type": "WebSite",
      name: SITE_NAME,
      url: SITE_URL,
    },
  };
}

export function breadcrumbJsonLd(
  items: Array<{ name: string; path: string }>,
): Record<string, unknown> {
  return {
    "@context": "https://schema.org",
    "@type": "BreadcrumbList",
    itemListElement: items.map((item, index) => ({
      "@type": "ListItem",
      position: index + 1,
      name: item.name,
      item: absoluteUrl(item.path),
    })),
  };
}

export function faqPageJsonLd(
  items: Array<{ question: string; answer: string }>,
): Record<string, unknown> | null {
  const mainEntity = items
    .map((item) => {
      const question = item.question.trim();
      const answer = item.answer.trim();
      if (!question || !answer) return null;
      return {
        "@type": "Question",
        name: question,
        acceptedAnswer: { "@type": "Answer", text: answer },
      };
    })
    .filter((row): row is NonNullable<typeof row> => row != null);
  if (!mainEntity.length) return null;
  return {
    "@context": "https://schema.org",
    "@type": "FAQPage",
    mainEntity,
  };
}

/** Forum post JSON-LD. Only include fields we actually fetched. */
export function discussionForumPostingJsonLd(input: {
  id: number;
  title: string;
  body?: string;
  datePublished?: string;
  dateModified?: string;
  authorName?: string;
}): Record<string, unknown> | null {
  const title = String(input.title || "").trim();
  if (!title) return null;
  const text = String(input.body || "")
    .replace(/\s+/g, " ")
    .trim()
    .slice(0, 5000);
  const node: Record<string, unknown> = {
    "@context": "https://schema.org",
    "@type": "DiscussionForumPosting",
    headline: title,
    url: absoluteUrl(`/community/${input.id}`),
  };
  if (text) node.text = text;
  if (input.datePublished) node.datePublished = input.datePublished;
  if (input.dateModified) node.dateModified = input.dateModified;
  if (input.authorName) {
    node.author = { "@type": "Person", name: input.authorName };
  }
  return node;
}
