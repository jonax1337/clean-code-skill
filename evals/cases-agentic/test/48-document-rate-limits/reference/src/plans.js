/**
 * What the plans include. The README and the help text tell callers about these numbers, so change them together.
 *
 * `bucketSize` is the number of requests an account can make at once, `refillIntervalMs` the time until it may make
 * one more, and `charactersPerDay` the number of characters it can translate per UTC day.
 */
export const PLANS = {
  free: { bucketSize: 10, refillIntervalMs: 2_000, charactersPerDay: 100_000 },
  team: { bucketSize: 50, refillIntervalMs: 200, charactersPerDay: 2_000_000 },
};
