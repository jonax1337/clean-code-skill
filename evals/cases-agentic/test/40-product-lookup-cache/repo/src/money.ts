/** 1250 -> "12.50" */
export function formatCents(cents: number): string {
  return `${Math.floor(cents / 100)}.${String(cents % 100).padStart(2, "0")}`;
}

/** "12.50" or "12" -> cents; `null` when the text is not a price. */
export function parseCents(text: string): number | null {
  const match = /^(\d+)(?:\.(\d{2}))?$/.exec(text.trim());
  return match === null ? null : Number(match[1]) * 100 + Number(match[2] ?? 0);
}
