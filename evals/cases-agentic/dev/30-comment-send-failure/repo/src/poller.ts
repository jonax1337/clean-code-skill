export interface Timers {
  setInterval(callback: () => void, ms: number): unknown;
  clearInterval(handle: unknown): void;
}

export interface Refreshable {
  refresh(): Promise<void>;
}

const REFRESH_INTERVAL_MS = 20_000;

const systemTimers: Timers = {
  setInterval: (callback, ms) => setInterval(callback, ms),
  clearInterval: (handle) => clearInterval(handle as ReturnType<typeof setInterval>),
};

/** Refreshes the target regularly. Returns a function that stops it. */
export function pollRegularly(target: Refreshable, timers: Timers = systemTimers): () => void {
  const handle = timers.setInterval(() => void target.refresh(), REFRESH_INTERVAL_MS);
  return () => timers.clearInterval(handle);
}
