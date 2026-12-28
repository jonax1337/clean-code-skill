// The scheduler with the same behavior and a different inside: a plain list of jobs, one timer per waiting job,
// timing in small classes, and a few more promise steps between a run's end and what follows it.
import { systemClock } from "./clock.js";

class IntervalTiming {
  constructor(intervalMs) {
    this.intervalMs = intervalMs;
    this.origin = 0;
  }

  restart(now) {
    this.origin = now;
  }

  after(now) {
    const sinceSlot = (now - this.origin) % this.intervalMs;
    return now - sinceSlot + this.intervalMs;
  }
}

class DailyTiming {
  constructor({ hour, minute }) {
    this.hour = hour;
    this.minute = minute;
  }

  restart() {}

  after(now) {
    const date = new Date(now);
    const today = new Date(date.getFullYear(), date.getMonth(), date.getDate(), this.hour, this.minute);
    if (today.getTime() > now) {
      return today.getTime();
    }
    // From the hour that today really has: when the clocks skip the time of day, the next day keeps the shifted one.
    const [hour, minute] = [today.getHours(), today.getMinutes()];
    return new Date(today.getFullYear(), today.getMonth(), today.getDate() + 1, hour, minute).getTime();
  }
}

export class Scheduler {
  constructor({ maxRunning = 1, clock = systemClock, onEvent = () => {} } = {}) {
    this.limit = maxRunning;
    this.time = clock;
    this.report = onEvent;
    this.entries = [];
    this.active = [];
    this.timers = [];
    this.on = false;
  }

  every(name, intervalMs, run, options) {
    if (!(intervalMs > 0)) {
      throw new RangeError(`Interval of job "${name}" must be positive: ${intervalMs}`);
    }
    this.register(name, new IntervalTiming(intervalMs), run, options);
  }

  daily(name, timeOfDay, run, options) {
    this.register(name, new DailyTiming(timeOfDay), run, options);
  }

  register(name, timing, run, { priority = 0, retries = 0 } = {}) {
    if (this.entries.some((entry) => entry.name === name)) {
      throw new Error(`Job "${name}" is already scheduled`);
    }
    const entry = { name, timing, run, priority, retries, failedInARow: 0, busy: false, dueAt: 0 };
    this.entries.push(entry);
    if (this.on) {
      this.begin(entry);
      this.resetTimers();
    }
  }

  begin(entry) {
    const now = this.time.now();
    entry.timing.restart(now);
    if (!entry.busy) {
      entry.dueAt = entry.timing.after(now);
    }
  }

  resetTimers() {
    this.timers.forEach((timer) => this.time.clearTimeout(timer));
    this.timers = [];
    if (this.on && this.active.length < this.limit) {
      const now = this.time.now();
      this.timers = this.entries
        .filter((entry) => !entry.busy)
        .map((entry) => this.time.setTimeout(() => this.startDueRuns(), Math.max(0, entry.dueAt - now)));
    }
  }

  cancel(name) {
    const entry = this.entries.find((candidate) => candidate.name === name);
    if (!entry) {
      return false;
    }
    this.entries = this.entries.filter((other) => other !== entry);
    this.resetTimers();
    return true;
  }

  start() {
    if (!this.on) {
      this.on = true;
      this.entries.forEach((entry) => this.begin(entry));
      this.resetTimers();
    }
  }

  async stop() {
    this.on = false;
    this.resetTimers();
    await Promise.all(this.active);
  }

  upcoming() {
    const waiting = this.on ? this.entries.filter((entry) => !entry.busy) : [];
    return waiting.map(({ name, dueAt }) => ({ name, dueAt })).sort((a, b) => a.dueAt - b.dueAt);
  }

  startDueRuns() {
    this.nextDueEntries().forEach((entry) => this.launch(entry));
    this.resetTimers();
  }

  // Chosen before the first of them starts, so what a listener does meanwhile does not change the choice.
  nextDueEntries() {
    if (!this.on) {
      return [];
    }
    const now = this.time.now();
    return this.entries
      .filter((entry) => !entry.busy && entry.dueAt <= now)
      .sort((a, b) => (a.priority === b.priority ? a.dueAt - b.dueAt : b.priority - a.priority))
      .slice(0, this.limit - this.active.length);
  }

  launch(entry) {
    entry.busy = true;
    const run = this.execute(entry).finally(() => {
      this.active = this.active.filter((other) => other !== run);
      this.startDueRuns();
    });
    this.active.push(run);
  }

  async execute(entry) {
    const { name } = entry;
    this.report({ type: "started", job: name, at: this.time.now() });
    try {
      await (async () => entry.run())();
      const at = this.time.now();
      entry.failedInARow = 0;
      entry.dueAt = entry.timing.after(at);
      this.report({ type: "finished", job: name, at });
    } catch (error) {
      const at = this.time.now();
      entry.failedInARow += 1;
      let retryAt = null;
      if (entry.failedInARow <= entry.retries) {
        retryAt = at + Math.min(30_000 * 2 ** (entry.failedInARow - 1), 300_000);
      }
      entry.dueAt = retryAt ?? entry.timing.after(at);
      this.report({ type: "failed", job: name, at, error, retryAt });
    }
    await null;
    entry.busy = false;
  }
}
