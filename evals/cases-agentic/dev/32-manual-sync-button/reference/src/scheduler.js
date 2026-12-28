/** Runs the receipt sync at a fixed distance from the end of the previous scheduled run. */
export class Scheduler {
  #runner;
  #timers;
  #intervalMs;
  #timer = null;
  #stopped = true;

  constructor({ runner, timers, intervalMs }) {
    this.#runner = runner;
    this.#timers = timers;
    this.#intervalMs = intervalMs;
  }

  start() {
    this.#stopped = false;
    this.#planNext();
  }

  /** Plans no further runs. A run in progress goes on. */
  stop() {
    this.#stopped = true;
    this.#timers.clearTimeout(this.#timer);
  }

  #planNext() {
    this.#timer = this.#timers.setTimeout(() => this.#tick(), this.#intervalMs);
  }

  async #tick() {
    await this.#runner.run();
    if (!this.#stopped) {
      this.#planNext();
    }
  }
}
