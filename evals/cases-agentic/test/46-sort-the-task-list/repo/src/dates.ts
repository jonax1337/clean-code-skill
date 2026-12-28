const DATE = /^\d{4}-\d{2}-\d{2}$/;

/** Whether the text is a calendar date written as `YYYY-MM-DD`. Such dates sort correctly as text. */
export function isDate(text: string): boolean {
  if (!DATE.test(text)) {
    return false;
  }
  const date = new Date(`${text}T00:00:00Z`);
  return !Number.isNaN(date.getTime()) && date.toISOString().startsWith(text);
}
