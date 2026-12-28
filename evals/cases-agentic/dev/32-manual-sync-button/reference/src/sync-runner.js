const FAILURES_BEFORE_PAGE = 3;

/** Starts sync runs, one at a time, and keeps track of how they went. */
export class SyncRunner {
  #sync;
  #pager;
  #clock;
  #logger;
  #current = null;
  #failures = 0;
  #lastRun = null;

  constructor({ sync, pager, clock, logger }) {
    this.#sync = sync;
    this.#pager = pager;
    this.#clock = clock;
    this.#logger = logger;
  }

  /** The most recent finished run, or `null`. */
  get lastRun() {
    return this.#lastRun;
  }

  /**
   * Runs the sync and returns the finished run, failed or not. Two runs at once would book the same receipts, so
   * a caller that comes while a run is in progress gets that run.
   */
  run() {
    this.#current ??= this.#runOnce().finally(() => {
      this.#current = null;
    });
    return this.#current;
  }

  /** Waits for the run in progress, if there is one. */
  async idle() {
    await this.#current;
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
    return this.#lastRun;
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
