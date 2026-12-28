/**
 * Limits how fast requests come in, with one token bucket per account.
 *
 * A bucket starts full. Every request takes a token, and a new token arrives every `refillIntervalMs` until the
 * bucket holds `bucketSize` again.
 */
export class RequestLimiter {
  #buckets = new Map();
  #now;

  constructor(now) {
    this.#now = now;
  }

  /** Takes a token for a request. Returns false, and takes nothing, when there is none left. */
  tryTake(id, { bucketSize, refillIntervalMs }) {
    const now = this.#now();
    const bucket = this.#buckets.get(id) ?? { tokens: bucketSize, updatedAt: now };
    const refilled = (now - bucket.updatedAt) / refillIntervalMs;
    const tokens = Math.min(bucketSize, bucket.tokens + refilled);
    const admitted = tokens >= 1;
    this.#buckets.set(id, { tokens: admitted ? tokens - 1 : tokens, updatedAt: now });
    return admitted;
  }

  /** Milliseconds until the bucket holds a whole token again. */
  msUntilToken(id, { refillIntervalMs }) {
    const bucket = this.#buckets.get(id);
    if (!bucket) {
      return 0;
    }
    const readyAt = bucket.updatedAt + Math.round((1 - bucket.tokens) * refillIntervalMs);
    return Math.max(0, readyAt - this.#now());
  }
}
