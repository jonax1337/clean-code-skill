const UNIT_MS = { s: 1000, m: 60_000, h: 3_600_000 };

/** Milliseconds of a duration such as "40s", "12m" or "6h"; null when the text is not a duration. */
export function parseDuration(text) {
  const match = /^([1-9]\d*)([smh])$/.exec(text);
  return match ? Number(match[1]) * UNIT_MS[match[2]] : null;
}

/** Hour and minute of a time of day such as "06:30"; null when the text is not a time of day. */
export function parseTimeOfDay(text) {
  const match = /^([01]\d|2[0-3]):([0-5]\d)$/.exec(text);
  return match ? { hour: Number(match[1]), minute: Number(match[2]) } : null;
}
