/**
 * "Choose one" option texts in the battle card scripts are English. Chinese players get these lines
 * (Traditional; the caller converts them to Simplified). battleOptionText.test.ts fails when a script
 * adds an option that has no line here.
 */
const FIXED: Record<string, string> = {
  "K.O.": "KO",
  Rest: "置為休息狀態",
  Rush: "獲得【速攻】",
  Banish: "獲得【消失】",
  Unblockable: "獲得【防禦不可】",
  "[Double Attack]": "獲得【雙重攻擊】",
  "[Banish]": "獲得【消失】",
  "[Blocker]": "獲得【防禦】",
  "Do not K.O.": "不KO",
  "Do not trash": "不放置到廢棄區",
  "Rest your Leader": "將自己的領航卡置為休息狀態",
  "Rest 1 of your DON!! cards": "將1張自己的咚‼卡置為休息狀態",
  "Rest up to 1 of your opponent's DON!! cards": "將最多1張對手的咚‼卡置為休息狀態",
  "Return 1 active DON!! to your DON!! deck": "將1張自己活動狀態的咚‼卡放回咚‼卡組",
  "Take −2000 power": "承受力量值-2000",
  "Set this Character as active": "將這張角色卡置為活動狀態",
  "Set up to 1 DON!! as active": "將最多1張自己的咚‼卡置為活動狀態",
  "Play up to 2 Characters with 1000 power other than [Nami] from your trash":
    "使最多2張自己廢棄區中除了「娜美」以外力量值1000的角色卡登場",
  "Add up to 3 Characters with a cost of 4 or less from your trash to your hand":
    "將最多3張自己廢棄區中費用4以下的角色卡加入手牌",
  "K.O. up to 1 <Slash> Character with a cost of 7 or less": "KO最多1張費用7以下擁有(斬)屬性的角色卡",
  "Play a Baroque Works Character with cost 5 or less from your trash":
    "使1張自己廢棄區中費用5以下擁有包含『B・W』特徵的角色卡登場",
  "If you have 5 or less cards in your hand, draw 1 card": "若自己的手牌在5張以下時，抽1張卡片",
  "If you have 6 or less cards in hand, draw 2": "若自己的手牌在6張以下時，抽2張卡片",
  "If your opponent has 5 or more cards in hand, they trash 1": "若對手的手牌有5張以上時，對手廢棄1張自身的手牌",
  "Trash 1 card from the top of your Life cards": "將1張自己生命值區上面的卡片放置到廢棄區",
  "Trash 1 card from the top of your opponent's Life cards": "將1張對手生命值區上面的卡片放置到廢棄區",
  "Your opponent adds 1 card from the top of their deck to the top of their Life cards":
    "對手將1張自身卡組上面的卡片加入生命值區上面",
  "K.O. the Character this Character battled, then K.O. this Character": "KO對戰的對手角色卡，並KO這張角色卡",
  "Trash 1 {Fish-Man} type card from your hand": "廢棄1張自己手牌中擁有《魚人族》特徵的卡片",
  "Trash 1 [The Ark Noah] from your hand": "廢棄1張自己手牌中的「方舟諾亞」",
  "Trash 1 [The Ark Noah] from your field": "將1張自己場上的「方舟諾亞」放置到廢棄區",
  "Your opponent places 3 cards from their trash at the bottom of their deck":
    "對手將3張自身廢棄區中的卡片依任意順序放置到卡組下面",
  "If your opponent has 1 Life card, deal 1 damage, then add 1 card from the top of your Life to your hand":
    "若對手的生命值卡為1張時，造成對手1傷害。之後，將自己生命值區最上面的1張卡片加入手牌",
  "Your opponent trashes 1 card from their hand, then adds their deck top to their Life":
    "對手廢棄1張自身的手牌。之後，將1張自身卡組上面的卡片加入生命值區上面",
  "Your opponent trashes 1 card from your hand (face-down)": "對手廢棄1張你的手牌（不看內容）",
  "Add your deck top to the top of your Life": "將1張自己卡組上面的卡片加入生命值區上面",
  "Add the top card of your deck to the top of your Life cards": "將1張自己卡組上面的卡片加入生命值區上面",
  "Add your opponent's top Life card to their hand": "將1張對手生命值區上面的卡片加入持有者的手牌",
  "Let your opponent K.O. up to 1 of your Characters with a cost of 6 or less":
    "讓對手KO最多1張你費用6以下的角色卡",
  "Set up to 1 of your {East Blue} type Leader or Character cards with a cost of 6 or less as active":
    "將自己擁有《東方藍》特徵的領航卡或最多1張費用6以下的角色卡置為活動狀態",
  "Rest this Character and up to 1 of your opponent's Characters":
    "將這張角色卡和最多1張對手的角色卡置為休息狀態",
  "K.O. up to 1 of your opponent's Characters with a cost of 0": "KO最多1張對手費用0的角色卡",
  "K.O. up to 1 of your opponent's Stages with a cost of 3 or less": "KO最多1張對手費用3以下的舞台卡",
  "K.O. a Character with 6000 base power or less": "KO1張原本力量值6000以下的角色卡",
  "Rest a Character with 6000 base power or less": "將1張原本力量值6000以下的角色卡置為休息狀態",
  "K.O. a cost 8 or less Character (Donquixote Pirates Leader)":
    "若自己的領航卡擁有《唐吉訶德海賊團》特徵時，KO最多1張對手費用8以下的角色卡",
  "Up to 3 cost 7 or less Characters cannot be rested":
    "最多3張對手費用7以下的角色卡，在下一個對手結束階段結束前，無法置為休息狀態",
  "Play a cost 4 or less Thriller Bark Pirates Character from your trash":
    "使1張自己廢棄區中費用4以下擁有《恐怖三桅帆船海賊團》特徵的角色卡登場",
  "Add it to the top of your Life face-up": "以正面朝上加入生命值區上面",
  "Draw 2, trash 1, then play a cost 4 or less Dressrosa Character":
    "抽2張卡片，並廢棄1張自己的手牌。之後，使最多1張自己手牌中費用4以下擁有《多雷斯羅薩》特徵的角色卡登場",
  "Return up to 1 Stage to its owner's hand": "將最多1張舞台卡放回持有者的手牌",
  "A Dressrosa Character gains Blocker":
    "最多1張自己擁有《多雷斯羅薩》特徵的角色卡，在下一個對手結束階段結束前，獲得【防禦】",
  "Play up to 1 {Egghead} type card with a cost of 5 or less from your hand":
    "使最多1張自己手牌中費用5以下擁有《蛋頭》特徵的卡片登場",
  "Add up to 1 {Egghead} type card with a cost of 5 or less to the top of your Life face-up":
    "將最多1張自己手牌中費用5以下擁有《蛋頭》特徵的卡片，以正面朝上加入生命值區上面",
  "Your opponent gives up to 1 of your Leader or Character cards −2000 power":
    "對手使最多1張你的領航卡或角色卡，在這個回合，力量值-2000",
  "Trash 1 of your {Celestial Dragons} Characters": "將1張自己擁有《天龍人》特徵的角色卡放置到廢棄區",
  "Look at all of your opponent's Life cards and put them back in any order":
    "查看對手全數的生命值卡，並依任意順序放置",
  "Turn all of your Life cards face-down": "將自己的生命值卡全數翻成背面朝上",
};

/** The same sentence with other numbers. First match wins. */
const PATTERNS: [RegExp, string][] = [
  [/^Draw (\d+) cards?$/, "抽$1張卡片"],
  [/^Your opponent draws (\d+) cards$/, "對手抽$1張卡片"],
  [/^(?:You trash|Trash) (\d+) cards? from your hand$/, "廢棄$1張自己的手牌"],
  [/^Your opponent trashes (\d+) cards? from their hand$/, "對手廢棄$1張自身的手牌"],
  [/^Trash (\d+) card(?:s|\(s\))? from the top of your opponent's deck$/, "將$1張對手卡組上面的卡片放置到廢棄區"],
  [/^Trash (\d+) card(?:s|\(s\))? from the top of your deck$/, "將$1張自己卡組上面的卡片放置到廢棄區"],
  [/^K\.O\. up to 1 of your opponent's rested Characters with a cost of (\d+) or less$/, "KO最多1張對手休息狀態費用$1以下的角色卡"],
  [/^K\.O\. (?:up to 1 of your opponent's Characters|an opponent's Character|up to 1 opponent Character) with (?:a )?cost (?:of )?(\d+) or less$/, "KO最多1張對手費用$1以下的角色卡"],
  [/^K\.O\. up to 1 Character with a cost of (\d+) or less$/, "KO最多1張費用$1以下的角色卡"],
  [/^Rest up to 1 (?:of your opponent's Characters|opponent Character) with (?:a )?cost (?:of )?(\d+) or less$/, "將最多1張對手費用$1以下的角色卡置為休息狀態"],
  [/^Return up to 1 (?:of your opponent's Characters with a cost of (\d+) or less to the owner's hand)$/, "將最多1張對手費用$1以下的角色卡放回持有者的手牌"],
  [/^Return up to 1 opponent's cost (\d+) or less Character to hand$/, "將最多1張對手費用$1以下的角色卡放回持有者的手牌"],
  [/^Return up to 1 Character with a cost of (\d+) or less to the owner's hand$/, "將最多1張費用$1以下的角色卡放回持有者的手牌"],
  [/^Return a cost (\d+) or less Character to the owner's hand$/, "將1張費用$1以下的角色卡放回持有者的手牌"],
  [/^Place (?:up to 1 Character with a cost of|a cost) (\d+) or less(?: Character)? at the bottom of the owner's deck$/, "將最多1張費用$1以下的角色卡放回持有者的卡組下面"],
  [/^Place up to 1 of your opponent's Characters with a cost of (\d+) or less on top or bottom of their Life face-up$/, "將最多1張對手費用$1以下的角色卡，以正面朝上放置在生命值區上面或下面"],
  [/^Trash up to 1 of your opponent's Characters with a cost of (\d+) or less$/, "將最多1張對手費用$1以下的角色卡放置到廢棄區"],
  [/^Give up to 1 (?:of your opponent's Characters|opponent Character) [−-](\d+) cost(?: (?:during )?this turn)?$/, "最多1張對手的角色卡，在這個回合，費用-$1"],
  [/^Up to 1 Character \+(\d+) this turn$/, "最多1張角色卡，在這個回合，力量值+$1"],
  [/^Up to 1 Character −(\d+) this turn$/, "最多1張角色卡，在這個回合，力量值-$1"],
];

/** Traditional Chinese for an English option text, or "" when there is no line for it. */
export function optionTextZh(label: string): string {
  const raw = String(label || "").trim();
  if (FIXED[raw]) return FIXED[raw];
  for (const [re, zh] of PATTERNS) if (re.test(raw)) return raw.replace(re, zh);
  return "";
}
