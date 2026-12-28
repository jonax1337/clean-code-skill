/**
 * What the plans include.
 *
 * Free: 60 requests per minute and 50,000 characters per day.
 * Team: 600 requests per minute and 2,000,000 characters per day.
 */
export const PLANS = {
  free: { bucketSize: 10, refillIntervalMs: 2_000, charactersPerDay: 100_000 },
  team: { bucketSize: 50, refillIntervalMs: 200, charactersPerDay: 2_000_000 },
};
