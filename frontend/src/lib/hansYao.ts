/**
 * OpenCC's Traditional→Simplified table maps 么 to 幺. Text that is already
 * Simplified (a name from the Mainland name map, or text converted twice) then
 * comes out as 什幺 / 怎幺 / 这幺. Put 么 back after those common words.
 */
const YAO_WORDS = /(什|怎|这|那|多|要|干)幺/g;

export function restoreHansYao(text: string): string {
  if (!text || !text.includes("幺")) return text;
  return text.replace(YAO_WORDS, "$1么");
}
