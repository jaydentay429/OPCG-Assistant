const CJK_RE = /[一-鿿]/;

/**
 * Traditional strings inside card data that the client converts on /zh-hans.
 * Collected on the server so the page can send their Simplified forms with the
 * first render (see `seedHansConversions`). Bounded walk; trims too, because
 * some callers trim before converting.
 */
export function collectCjkStrings(values: unknown[], limit = 400): string[] {
  const out = new Set<string>();
  const seen = new Set<unknown>();
  const visit = (value: unknown, depth: number) => {
    if (out.size >= limit || depth > 6 || value == null) return;
    if (typeof value === "string") {
      if (value.length > 4000 || !CJK_RE.test(value)) return;
      out.add(value);
      const trimmed = value.trim();
      if (trimmed && trimmed !== value) out.add(trimmed);
      return;
    }
    if (typeof value !== "object" || seen.has(value)) return;
    seen.add(value);
    if (Array.isArray(value)) {
      for (const item of value) visit(item, depth + 1);
      return;
    }
    for (const item of Object.values(value as Record<string, unknown>)) visit(item, depth + 1);
  };
  for (const value of values) visit(value, 0);
  return [...out];
}

/** `{traditional: simplified}` for strings the converter changes. */
export function hansSeedFor(values: unknown[], convert: (text: string) => string): Record<string, string> {
  const pairs: Record<string, string> = {};
  for (const text of collectCjkStrings(values)) {
    const converted = convert(text);
    if (converted && converted !== text) pairs[text] = converted;
  }
  return pairs;
}
