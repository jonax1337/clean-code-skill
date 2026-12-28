const FAILURES_BEFORE_PAGE = 3;

/** Runs the receipt sync at a fixed distance from the end of the previous run. */
export class Scheduler {
  #sync;
  #pager;
  #timers;
  #clock;
  #logger;
  #intervalMs;
  #timer = null;
  #current = null;
  #stopped = true;
  #failures = 0;
  #lastRun = null;

  constructor({ sync, pager, timers, clock, logger, intervalMs }) {
    this.#sync = sync;
    this.#pager = pager;
    this.#timers = timers;
    this.#clock = clock;
    this.#logger = logger;
    this.#intervalMs = intervalMs;
  }

  /** The most recent finished run, or `null`. */
  get lastRun() {
    return this.#lastRun;
  }

  start() {
    this.#stopped = false;
    this.#planNext();
  }

  /** Plans no further runs and waits for the one in progress. */
  async stop() {
    this.#stopped = true;
    this.#timers.clearTimeout(this.#timer);
    await this.#current;
  }

  #planNext() {
    this.#timer = this.#timers.setTimeout(() => this.#tick(), this.#intervalMs);
  }

  async #tick() {
    this.#current = this.#runOnce();
    await this.#current;
    this.#current = null;
    if (!this.#stopped) {
      this.#planNext();
    }
  }

  async #runOnce() {
    const startedAt = this.#clock.now();
    try {
      const receipts = await this.#sync.run();
      this.#failures = 0;
      this.#record({ startedAt, outcome: 'ok', receipts, error: null });
    } catch (error) {
      this.#failures += 1;
      this.#logger.error(`receipt sync failed: ${error.message}`);
      this.#record({ startedAt, outcome: 'failed', receipts: 0, error: error.message });
      if (this.#failures === FAILURES_BEFORE_PAGE) {
        await this.#page(`receipt sync failed ${this.#failures} times in a row: ${error.message}`);
      }
    }
  }

  #record({ startedAt, ...result }) {
    this.#lastRun = {
      startedAt: startedAt.toISOString(),
      finishedAt: this.#clock.now().toISOString(),
      ...result,
    };
  }

  async #page(message) {
    try {
      await this.#pager.page(message);
    } catch (error) {
      this.#logger.error(`could not page on-call: ${error.message}`);
    }
  }
}
