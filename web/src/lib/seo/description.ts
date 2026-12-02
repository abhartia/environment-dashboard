/** Search results show about this many characters of a description before cutting it themselves. */
export const MAX_DESCRIPTION = 160;

const DANGLING = new Set(["a", "an", "the", "of", "by", "in", "and", "or", "for", "to", "from", "with", "per", "as", "at", "on", "into", "than"]);

/**
 * A page's meta description from text that already appears on the page (a dataset's plain-words description). Text
 * that fits is used whole. Longer text is cut at a word boundary and marked with an ellipsis, never mid-word, and
 * never on a word holding a digit: a number shown without the words after it (its unit, what it counts) would say
 * something the page does not.
 */
export function metaDescription(text: string): string {
  const clean = text.replace(/\s+/g, " ").trim();
  if (!clean) throw new Error("metaDescription: empty text");
  if (clean.length <= MAX_DESCRIPTION) return clean;
  const words = clean.slice(0, MAX_DESCRIPTION).split(" ");
  words.pop(); // the last word may be cut through
  // Nor on a number, or on a word that only leads into what was cut ("per…", "by…").
  while (words.length && (/\d/.test(words[words.length - 1]) || DANGLING.has(words[words.length - 1].toLowerCase()))) {
    words.pop();
  }
  const kept = words.join(" ").replace(/[\s,;:(–—-]+$/, "");
  if (!kept) throw new Error(`metaDescription: no words to keep in "${clean.slice(0, 40)}…"`);
  return `${kept}…`;
}
