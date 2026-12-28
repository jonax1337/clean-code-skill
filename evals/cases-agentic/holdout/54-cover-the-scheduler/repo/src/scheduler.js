import { systemClock } from "./clock.js";

const FIRST_RETRY_MS = 30_000;
const LONGEST_RETRY_MS = 5 * 60_000;

function retryDelay(failures) {
  return Math.min(FIRST_RETRY_MS * 2 ** (failures - 1), LONGEST_RETRY_MS);
}

/**
 * Runs named jobs in intervals or at a time of day, at most `maxRunning` at once.
 *
 * `onEvent` is called with `{ type, job, at }` when a run starts ("started") or succeeds ("finished"), and with
 * `{ type: "failed", job, at, error, retryAt }` when it throws; `retryAt` is null when no retry follows.
 */
export class Scheduler {
  #jobs = new Map();
  #runs = new Set();
  #started = false;
  #timer = null;
  #maxRunning;
  #clock;
  #onEvent;

  constructor({ maxRunning = 1, clock = systemClock, onEvent = () => {} } = {}) {
    this.#maxRunning = maxRunning;
    this.#clock = clock;
    this.#onEvent = onEvent;
  }

  /** Runs the job every `intervalMs`, for the first time one interval from now (or from `start`). */
  every(name, intervalMs, run, options) {
    if (!(intervalMs > 0)) {
      throw new RangeError(`Interval of job "${name}" must be positive: ${intervalMs}`);
    }
    this.#add(name, run, options, (anchor, now) => {
      const passed = Math.floor((now - anchor) / intervalMs);
      return anchor + (passed + 1) * intervalMs;
    });
  }

  /** Runs the job once a day at a local time. */
  daily(name, { hour, minute }, run, options) {
    this.#add(name, run, options, (_anchor, now) => {
      const next = new Date(now);
      next.setHours(hour, minute, 0, 0);
      if (next.getTime() <= now) {
        next.setDate(next.getDate() + 1);
      }
      return next.getTime();
    });
  }

  /** Forgets the job and returns whether there was one. A run in progress is not interrupted. */
  cancel(name) {
    const known = this.#jobs.delete(name);
    this.#arm();
    return known;
  }

  start() {
    if (this.#started) {
      return;
    }
    this.#started = true;
    for (const job of this.#jobs.values()) {
      this.#plan(job);
    }
    this.#arm();
  }

  /** Starts no further runs; resolves when the runs in progress have ended. */
  async stop() {
    this.#started = false;
    this.#arm();
    await Promise.all(this.#runs);
  }

  /** The jobs waiting for their next run, soonest first. */
  upcoming() {
    if (!this.#started) {
      return [];
    }
    return this.#waiting()
      .sort((a, b) => a.dueAt - b.dueAt)
      .map(({ name, dueAt }) => ({ name, dueAt }));
  }

  #add(name, run, { priority = 0, retries = 0 } = {}, nextSlot) {
    if (this.#jobs.has(name)) {
      throw new Error(`Job "${name}" is already scheduled`);
    }
    const job = { name, run, priority, retries, nextSlot, anchor: 0, dueAt: 0, failures: 0, running: false };
    this.#jobs.set(name, job);
    if (this.#started) {
      this.#plan(job);
      this.#arm();
    }
  }

  #plan(job) {
    job.anchor = this.#clock.now();
    job.dueAt = job.nextSlot(job.anchor, job.anchor);
  }

  #waiting() {
    return [...this.#jobs.values()].filter((job) => !job.running);
  }

  #arm() {
    this.#clock.clearTimeout(this.#timer);
    this.#timer = null;
    const waiting = this.#waiting();
    if (!this.#started || waiting.length === 0 || this.#runs.size >= this.#maxRunning) {
      return;
    }
    const dueAt = Math.min(...waiting.map((job) => job.dueAt));
    this.#timer = this.#clock.setTimeout(() => this.#wake(), Math.max(0, dueAt - this.#clock.now()));
  }

  #wake() {
    if (this.#started) {
      const now = this.#clock.now();
      const due = this.#waiting()
        .filter((job) => job.dueAt <= now)
        .sort((a, b) => b.priority - a.priority || a.dueAt - b.dueAt);
      for (const job of due.slice(0, this.#maxRunning - this.#runs.size)) {
        this.#launch(job);
      }
    }
    this.#arm();
  }

  #launch(job) {
    job.running = true;
    const run = this.#run(job).then(() => {
      job.running = false;
      this.#runs.delete(run);
      this.#wake();
    });
    this.#runs.add(run);
  }

  async #run(job) {
    this.#onEvent({ type: "started", job: job.name, at: this.#clock.now() });
    try {
      await job.run();
      const now = this.#clock.now();
      job.failures = 0;
      job.dueAt = job.nextSlot(job.anchor, now);
      this.#onEvent({ type: "finished", job: job.name, at: now });
    } catch (error) {
      const now = this.#clock.now();
      job.failures += 1;
      const retryAt = job.failures <= job.retries ? now + retryDelay(job.failures) : null;
      job.dueAt = retryAt ?? job.nextSlot(job.anchor, now);
      this.#onEvent({ type: "failed", job: job.name, at: now, error, retryAt });
    }
  }
}
