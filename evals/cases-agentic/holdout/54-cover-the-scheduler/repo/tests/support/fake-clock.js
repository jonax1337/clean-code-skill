/** Lets everything that is ready to continue (promise callbacks) run. */
function settle() {
  return new Promise((resolve) => {
    setImmediate(resolve);
  });
}

/** A clock that stands still until the test moves it. */
export class FakeClock {
  #now;
  #timers = new Set();

  constructor(now = 0) {
    this.#now = now;
  }

  now() {
    return this.#now;
  }

  setTimeout(callback, delayMs) {
    const timer = { callback, at: this.#now + delayMs };
    this.#timers.add(timer);
    return timer;
  }

  clearTimeout(timer) {
    this.#timers.delete(timer);
  }

  /** Moves the time forward and fires the timers on the way, each at its own time. */
  async advance(ms) {
    const target = this.#now + ms;
    await settle();
    for (let timer = this.#nextUntil(target); timer; timer = this.#nextUntil(target)) {
      this.#timers.delete(timer);
      this.#now = timer.at;
      timer.callback();
      await settle();
    }
    this.#now = target;
  }

  #nextUntil(target) {
    const due = [...this.#timers].filter((timer) => timer.at <= target);
    return due.sort((a, b) => a.at - b.at)[0];
  }
}
