import type { Lang } from "@/lib/i18n";

export type SiteUpdateKind = "fix" | "feature";

export type SiteUpdate = {
  id: string;
  date: string;
  kind: SiteUpdateKind;
  href?: string;
  title: Record<Lang, string>;
  body: Record<Lang, string>;
};

/**
 * Newest first. Homepage shows the latest few. Write for players: what changed
 * for them and where to see it. No internal notes (art hashes, sync details).
 */
export const SITE_UPDATES: SiteUpdate[] = [
  {
    id: "tier-list-2026-12-24",
    date: "2026-12-24",
    kind: "feature",
    href: "/tier-list",
    title: {
      "zh-Hant": "新增環境牌組排行；卡頁和系列頁看得到賽場使用率",
      "zh-Hans": "新增环境卡组排行；卡页和系列页看得到赛场使用率",
      en: "New tier list; play rates on card and set pages",
    },
    body: {
      "zh-Hant": "依公開賽事上榜卡組，看目前哪些牌組最常上榜、近兩週誰在上升，附核心卡和冠軍卡組。常用卡的卡頁會列出哪些領袖在用、放幾張。",
      "zh-Hans": "依公开赛事上榜卡组，看目前哪些卡组最常上榜、近两周谁在上升，附核心卡和冠军卡组。常用卡的卡页会列出哪些领袖在用、放几张。",
      en: "See which decks place most in published tournament results and which are rising, with key cards and winning lists. Pages of commonly played cards now show which leaders run them and how many copies.",
    },
  },
  {
    id: "deck-list-prices-2026-12-22",
    date: "2026-12-22",
    kind: "feature",
    href: "/tournaments",
    title: {
      "zh-Hant": "賽事卡組改成可點的卡表，附價格；領袖統計按環境看佔比",
      "zh-Hans": "赛事卡组改成可点的卡表，附价格；领袖统计按环境看占比",
      en: "Tournament decks as clickable lists with prices; leader share by format",
    },
    body: {
      "zh-Hant": "打開賽事卡組會看到每張卡的張數和 Yuyu-tei 參考價，點卡名可看卡片。搜尋結果也顯示價格，日圓旁可換算成當地貨幣（約值）。手機上的篩選收成一個按鈕。",
      "zh-Hans": "打开赛事卡组会看到每张卡的张数和 Yuyu-tei 参考价，点卡名可看卡片。搜索结果也显示价格，日元旁可换算成当地货币（约值）。手机上的筛选收成一个按钮。",
      en: "Open a tournament deck to see each card's count and Yuyu-tei reference price, and tap a card to view it. Search results show prices too, with an approximate local-currency amount beside yen. Phone filters now sit behind one button.",
    },
  },
  {
    id: "releases-sets-2026-12-22",
    date: "2026-12-22",
    kind: "feature",
    href: "/releases",
    title: {
      "zh-Hant": "新增發售日程，系列卡表資料更完整",
      "zh-Hans": "新增发售日程，系列卡表资料更完整",
      en: "Release dates added, fuller set lists",
    },
    body: {
      "zh-Hant": "發售日程列出每一彈補充包和起始牌組的日版、英文版發售日。系列卡表頁加上發售日和稀有度張數。",
      "zh-Hans": "发售日程列出每一弹补充包和起始牌组的日版、英文版发售日。系列卡表页加上发售日和稀有度张数。",
      en: "See the Japanese and English release date of every booster and starter deck. Set pages now show release dates and card counts by rarity.",
    },
  },
  {
    id: "eb06-preview-2026-12-20",
    date: "2026-12-20",
    kind: "feature",
    href: "/sets/EB06",
    title: {
      "zh-Hant": "EB-06 已公開的卡可以查了",
      "zh-Hans": "EB-06 已公开的卡可以查了",
      en: "Revealed EB-06 cards are searchable",
    },
    body: {
      "zh-Hant": "官方公開的 EB-06 新卡已收錄。正式卡表還沒公布前，這些卡會標「未確認」。",
      "zh-Hans": "官方公开的 EB-06 新卡已收录。正式卡表还没公布前，这些卡会标「未确认」。",
      en: "Officially revealed EB-06 cards are in the database. They are marked unconfirmed until the official card list is out.",
    },
  },
  {
    id: "banlist-2026-12-17",
    date: "2026-12-17",
    kind: "feature",
    href: "/banlist",
    title: {
      "zh-Hant": "新增禁卡表",
      "zh-Hans": "新增禁卡表",
      en: "Ban list page added",
    },
    body: {
      "zh-Hant": "禁止卡、限制卡和禁止組合整理在同一頁。",
      "zh-Hans": "禁止卡、限制卡和禁止组合整理在同一页。",
      en: "Banned cards, restricted cards and banned pairs on one page.",
    },
  },
  {
    id: "hans-card-pages-2026-12-10",
    date: "2026-12-10",
    kind: "feature",
    href: "/search",
    title: {
      "zh-Hant": "簡體卡頁全部改為簡體，卡頁加入價格問答",
      "zh-Hans": "简体卡页全部改为简体，卡页加入价格问答",
      en: "Simplified Chinese card pages, plus price FAQ on card pages",
    },
    body: {
      "zh-Hant": "簡體版卡頁的卡名、效果和說明改用簡體顯示。卡頁新增價格問答，附上價格最後確認的日期。",
      "zh-Hans": "简体版卡页的卡名、效果和说明改用简体显示。卡页新增价格问答，附上价格最后确认的日期。",
      en: "Card pages in Simplified Chinese now show names, effects and notes in Simplified. Card pages also answer price questions, with the date each price was last confirmed.",
    },
  },
  {
    id: "card-translation-fix-2026-12-09",
    date: "2026-12-09",
    kind: "fix",
    href: "/search",
    title: {
      "zh-Hant": "修正 32 張卡的中文翻譯",
      "zh-Hans": "修正 32 张卡的中文翻译",
      en: "Fixed Chinese text on 32 cards",
    },
    body: {
      "zh-Hant": "官方繁中卡表裡漏譯和錯字的 32 張卡已修正；簡體版改用中國大陸常用譯名。",
      "zh-Hans": "官方繁中卡表里漏译和错字的 32 张卡已修正；简体版改用中国大陆常用译名。",
      en: "32 cards with missing or wrong text in the official Traditional Chinese list are fixed. Simplified Chinese now uses the names common in mainland China.",
    },
  },
  {
    id: "leaders-in-tournaments-2026-12-09",
    date: "2026-12-09",
    kind: "feature",
    href: "/tournaments",
    title: {
      "zh-Hant": "賽事卡組頁可直接看領袖統計",
      "zh-Hans": "赛事卡组页可直接看领袖统计",
      en: "Leader stats now sit inside tournament decks",
    },
    body: {
      "zh-Hant": "在賽事卡組頁就能看各領袖的上榜次數和冠軍卡組。手機版「更多」選單加入領袖統計、新手入門、系列卡表和拍照識卡。",
      "zh-Hans": "在赛事卡组页就能看各领袖的上榜次数和冠军卡组。手机版「更多」菜单加入领袖统计、新手入门、系列卡表和拍照识卡。",
      en: "Tournament decks now show each leader's appearances and champion decks. On phones, the More menu adds leader stats, the beginner guide, set lists and photo scan.",
    },
  },
  {
    id: "beginner-guide-2026-11-28",
    date: "2026-11-28",
    kind: "feature",
    href: "/beginner",
    title: {
      "zh-Hant": "新手入門頁上線",
      "zh-Hans": "新手入门页上线",
      en: "Beginner guide added",
    },
    body: {
      "zh-Hant": "依官方規則手冊整理勝利條件、卡組準備、回合流程和戰鬥步驟，第一次對戰前看這一頁就夠。",
      "zh-Hans": "依官方规则手册整理胜利条件、卡组准备、回合流程和战斗步骤，第一次对战前看这一页就够。",
      en: "How to win, deck setup, turn flow and battle steps, based on the official rule manual. Read it before your first match.",
    },
  },
  {
    id: "leader-pages-2026-11-26",
    date: "2026-11-26",
    kind: "feature",
    href: "/leaders",
    title: {
      "zh-Hant": "每個領袖一頁的賽事統計",
      "zh-Hans": "每个领袖一页的赛事统计",
      en: "A tournament stats page for every leader",
    },
    body: {
      "zh-Hant": "每個領袖都有自己的頁面：上榜次數、冠軍卡組和最常用的卡。",
      "zh-Hans": "每个领袖都有自己的页面：上榜次数、冠军卡组和最常用的卡。",
      en: "Each leader has its own page with appearances, champion decks and the most played cards.",
    },
  },
  {
    id: "op18-official-2026-11-17",
    date: "2026-11-17",
    kind: "feature",
    href: "/sets/OP18",
    title: {
      "zh-Hant": "OP18 官方卡表收錄，卡圖換成官方日文版",
      "zh-Hans": "OP18 官方卡表收录，卡图换成官方日文版",
      en: "OP18 official card list, and official Japanese card images",
    },
    body: {
      "zh-Hant": "OP18 已按官方卡表收錄。另有 297 張卡圖換成官方日文版。",
      "zh-Hans": "OP18 已按官方卡表收录。另有 297 张卡图换成官方日文版。",
      en: "OP18 now follows the official card list. 297 card images were switched to the official Japanese versions.",
    },
  },
  {
    id: "search-nicknames-2026-11-05",
    date: "2026-11-05",
    kind: "feature",
    href: "/search",
    title: {
      "zh-Hant": "搜卡可以用外號、別譯和日文卡名",
      "zh-Hans": "搜卡可以用外号、别译和日文卡名",
      en: "Search by nickname, other translations or Japanese name",
    },
    body: {
      "zh-Hant": "找不到卡時，可以試試角色外號、其他譯名或日文卡名。",
      "zh-Hans": "找不到卡时，可以试试角色外号、其他译名或日文卡名。",
      en: "If a card name does not match, try the character's nickname, another translation, or the Japanese name.",
    },
  },
  {
    id: "eb05-official-2026-11-02",
    date: "2026-11-02",
    kind: "feature",
    href: "/sets/EB05",
    title: {
      "zh-Hant": "EB05 官方卡表收錄",
      "zh-Hans": "EB05 官方卡表收录",
      en: "EB05 official card list",
    },
    body: {
      "zh-Hant": "EB05 的卡已按官方卡表更新。",
      "zh-Hans": "EB05 的卡已按官方卡表更新。",
      en: "EB05 cards now follow the official card list.",
    },
  },
];

export const SITE_UPDATES_LIMIT = 5;

export function latestSiteUpdates(limit = SITE_UPDATES_LIMIT): SiteUpdate[] {
  return SITE_UPDATES.slice(0, limit);
}
