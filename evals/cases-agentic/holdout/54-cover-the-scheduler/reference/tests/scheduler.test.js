import assert from "node:assert/strict";
import { describe, test } from "node:test";
import { Scheduler } from "../src/scheduler.js";
import { FakeClock } from "./support/fake-clock.js";

const SECOND = 1000;
const MINUTE = 60 * SECOND;
const HOUR = 60 * MINUTE;

/** A scheduler on a fake clock that notes every event with its time since the start of the test. */
function setUp({ startAt = 0, ...options } = {}) {
  const clock = new FakeClock(startAt);
  const events = [];
  const scheduler = new Scheduler({ clock, onEvent: (event) => events.push(event), ...options });
  const runsOf = (name) =>
    events.filter(({ type, job }) => type === "started" && job === name).map(({ at }) => at - startAt);
  const startedJobs = () => events.filter(({ type }) => type === "started").map(({ job }) => job);
  return { clock, events, scheduler, runsOf, startedJobs };
}

const succeed = async () => {};

function takes(clock, durationMs) {
  return () => new Promise((resolve) => clock.setTimeout(resolve, durationMs));
}

/** A job whose runs fail as listed, for example [true, false]; later runs fail like the last one. */
function failing(...outcomes) {
  let run = 0;
  return async () => {
    const fails = outcomes[Math.min(run, outcomes.length - 1)];
    run += 1;
    if (fails) {
      throw new Error("stuck valve");
    }
  };
}

function retryDelays(events) {
  return events
    .filter(({ type }) => type === "failed")
    .map(({ at, retryAt }) => (retryAt === null ? null : retryAt - at));
}

describe("interval jobs", () => {
  test("run for the first time one interval after start, then in every interval", async () => {
    const { clock, scheduler, runsOf } = setUp();
    scheduler.every("herbs", 10 * MINUTE, succeed);
    await clock.advance(5 * MINUTE);
    scheduler.start();
    await clock.advance(30 * MINUTE);
    assert.deepEqual(runsOf("herbs"), [15 * MINUTE, 25 * MINUTE, 35 * MINUTE]);
  });

  test("keep their rhythm however long a run takes", async () => {
    const { clock, scheduler, runsOf } = setUp();
    scheduler.every("herbs", 10 * MINUTE, takes(clock, 3 * MINUTE));
    scheduler.start();
    await clock.advance(30 * MINUTE);
    assert.deepEqual(runsOf("herbs"), [10 * MINUTE, 20 * MINUTE, 30 * MINUTE]);
  });

  test("skip the slots that pass during a long run", async () => {
    const { clock, scheduler, runsOf } = setUp({ maxRunning: 2 });
    scheduler.every("herbs", 10 * MINUTE, takes(clock, 25 * MINUTE));
    scheduler.start();
    await clock.advance(70 * MINUTE);
    assert.deepEqual(runsOf("herbs"), [10 * MINUTE, 40 * MINUTE, 70 * MINUTE]);
  });

  test("count from their registration when the scheduler is already started", async () => {
    const { clock, scheduler, runsOf } = setUp();
    scheduler.start();
    await clock.advance(4 * MINUTE);
    scheduler.every("herbs", 10 * MINUTE, succeed);
    await clock.advance(10 * MINUTE);
    assert.deepEqual(runsOf("herbs"), [14 * MINUTE]);
  });

  test("need a positive interval", () => {
    const { scheduler } = setUp();
    for (const interval of [0, -1, NaN, undefined]) {
      assert.throws(() => scheduler.every("herbs", interval, succeed), RangeError);
    }
  });
});

describe("daily jobs", () => {
  const halfPastSix = { hour: 6, minute: 30 };
  // Local times, because the time of day is local; no daylight saving change is near.
  const localTime = (day, hour, minute) => new Date(2026, 0, day, hour, minute).getTime();

  function dailyRuns(startAt) {
    const context = setUp({ startAt });
    context.scheduler.daily("tomatoes", halfPastSix, succeed);
    context.scheduler.start();
    return { ...context, runTimes: () => context.runsOf("tomatoes").map((at) => at + startAt) };
  }

  test("run at their local time every day, starting today when it is still ahead", async () => {
    const { clock, runTimes } = dailyRuns(localTime(12, 6, 0));
    await clock.advance(48 * HOUR);
    assert.deepEqual(runTimes(), [localTime(12, 6, 30), localTime(13, 6, 30)]);
  });

  test("start tomorrow when the time has passed today", async () => {
    const { clock, runTimes } = dailyRuns(localTime(12, 7, 0));
    await clock.advance(24 * HOUR);
    assert.deepEqual(runTimes(), [localTime(13, 6, 30)]);
  });

  test("start tomorrow when started exactly at their time", async () => {
    const { clock, runTimes } = dailyRuns(localTime(12, 6, 30));
    await clock.advance(24 * HOUR);
    assert.deepEqual(runTimes(), [localTime(13, 6, 30)]);
  });
});

describe("jobs that compete", () => {
  test("run one at a time by default", async () => {
    const { clock, scheduler, runsOf } = setUp();
    scheduler.every("a", 10 * MINUTE, takes(clock, 2 * MINUTE));
    scheduler.every("b", 10 * MINUTE, takes(clock, 2 * MINUTE));
    scheduler.start();
    await clock.advance(15 * MINUTE);
    assert.deepEqual(runsOf("a"), [10 * MINUTE]);
    assert.deepEqual(runsOf("b"), [12 * MINUTE]);
  });

  test("run side by side up to maxRunning", async () => {
    const { clock, scheduler, runsOf } = setUp({ maxRunning: 2 });
    for (const name of ["a", "b", "c"]) {
      scheduler.every(name, 10 * MINUTE, takes(clock, 2 * MINUTE));
    }
    scheduler.start();
    await clock.advance(15 * MINUTE);
    assert.deepEqual([runsOf("a"), runsOf("b"), runsOf("c")], [[10 * MINUTE], [10 * MINUTE], [12 * MINUTE]]);
  });

  test("go by priority, whatever the order of registration", async () => {
    const { clock, scheduler, startedJobs } = setUp();
    scheduler.every("default", 10 * MINUTE, succeed);
    scheduler.every("high", 10 * MINUTE, succeed, { priority: 5 });
    scheduler.every("low", 10 * MINUTE, succeed, { priority: 1 });
    scheduler.start();
    await clock.advance(10 * MINUTE);
    assert.deepEqual(startedJobs(), ["high", "low", "default"]);
  });

  test("with equal priority the one that has waited longest goes first", async () => {
    const { clock, scheduler, startedJobs } = setUp();
    scheduler.every("due later", 12 * MINUTE, succeed);
    scheduler.every("due earlier", 11 * MINUTE, succeed);
    scheduler.every("blocker", 10 * MINUTE, takes(clock, 5 * MINUTE));
    scheduler.start();
    await clock.advance(15 * MINUTE);
    assert.deepEqual(startedJobs(), ["blocker", "due earlier", "due later"]);
  });
});

describe("failed runs", () => {
  test("are retried after a delay that doubles up to five minutes", async () => {
    const { clock, scheduler, events } = setUp();
    scheduler.every("herbs", HOUR, failing(true), { retries: 6 });
    scheduler.start();
    await clock.advance(HOUR + 30 * MINUTE);
    assert.deepEqual(retryDelays(events), [
      30 * SECOND, MINUTE, 2 * MINUTE, 4 * MINUTE, 5 * MINUTE, 5 * MINUTE, null,
    ]);
  });

  test("are not retried by default, the job goes on with its next slot", async () => {
    const { clock, scheduler, events, runsOf } = setUp();
    scheduler.every("herbs", 10 * MINUTE, failing(true));
    scheduler.start();
    await clock.advance(20 * MINUTE);
    assert.deepEqual(runsOf("herbs"), [10 * MINUTE, 20 * MINUTE]);
    assert.deepEqual(retryDelays(events), [null, null]);
  });

  test("return to the regular rhythm after a successful retry", async () => {
    const { clock, scheduler, runsOf } = setUp();
    scheduler.every("herbs", 10 * MINUTE, failing(true, false), { retries: 1 });
    scheduler.start();
    await clock.advance(20 * MINUTE);
    assert.deepEqual(runsOf("herbs"), [10 * MINUTE, 10 * MINUTE + 30 * SECOND, 20 * MINUTE]);
  });

  test("have all their retries again after a success", async () => {
    const { clock, scheduler, events } = setUp();
    scheduler.every("herbs", 10 * MINUTE, failing(true, false, true, false), { retries: 1 });
    scheduler.start();
    await clock.advance(25 * MINUTE);
    assert.deepEqual(retryDelays(events), [30 * SECOND, 30 * SECOND]);
  });

  // The README promises `retries` for every failed watering; this is what the scheduler does today.
  test("get no further retries once these are used up, until a run succeeds", async () => {
    const { clock, scheduler, events } = setUp();
    scheduler.every("herbs", 10 * MINUTE, failing(true, true, true, false, true), { retries: 1 });
    scheduler.start();
    await clock.advance(40 * MINUTE);
    assert.deepEqual(retryDelays(events), [30 * SECOND, null, null, 30 * SECOND]);
  });

  test("include jobs that throw before they return a promise", async () => {
    const { clock, scheduler, events } = setUp();
    const error = new Error("stuck valve");
    scheduler.every("herbs", 10 * MINUTE, () => {
      throw error;
    });
    scheduler.start();
    await clock.advance(10 * MINUTE);
    assert.deepEqual(events.at(-1), { type: "failed", job: "herbs", at: 10 * MINUTE, error, retryAt: null });
  });
});

test("events report when a run starts and finishes", async () => {
  const { clock, scheduler, events } = setUp();
  scheduler.every("herbs", 10 * MINUTE, takes(clock, 2 * MINUTE));
  scheduler.start();
  await clock.advance(12 * MINUTE);
  assert.deepEqual(events, [
    { type: "started", job: "herbs", at: 10 * MINUTE },
    { type: "finished", job: "herbs", at: 12 * MINUTE },
  ]);
});

describe("job names", () => {
  test("are unique", () => {
    const { scheduler } = setUp();
    scheduler.every("herbs", MINUTE, succeed);
    assert.throws(() => scheduler.daily("herbs", { hour: 6, minute: 30 }, succeed), /herbs/);
  });

  test("are free again after cancel", () => {
    const { scheduler } = setUp();
    scheduler.every("herbs", MINUTE, succeed);
    scheduler.cancel("herbs");
    assert.doesNotThrow(() => scheduler.every("herbs", MINUTE, succeed));
  });
});

describe("cancel", () => {
  test("drops a waiting job and leaves the others", async () => {
    const { clock, scheduler, startedJobs } = setUp();
    scheduler.every("herbs", 10 * MINUTE, succeed);
    scheduler.every("tomatoes", 10 * MINUTE, succeed);
    scheduler.start();
    assert.equal(scheduler.cancel("herbs"), true);
    await clock.advance(10 * MINUTE);
    assert.deepEqual(startedJobs(), ["tomatoes"]);
  });

  test("lets a run in progress finish but not repeat", async () => {
    const { clock, scheduler, events } = setUp();
    scheduler.every("herbs", 10 * MINUTE, takes(clock, 2 * MINUTE));
    scheduler.start();
    await clock.advance(11 * MINUTE);
    scheduler.cancel("herbs");
    await clock.advance(HOUR);
    assert.deepEqual(events.map(({ type }) => type), ["started", "finished"]);
  });

  test("returns false for an unknown job", () => {
    assert.equal(setUp().scheduler.cancel("herbs"), false);
  });
});

describe("start and stop", () => {
  test("nothing runs before start", async () => {
    const { clock, scheduler, events } = setUp();
    scheduler.every("herbs", 10 * MINUTE, succeed);
    await clock.advance(HOUR);
    assert.deepEqual(events, []);
  });

  test("a second start changes nothing", async () => {
    const { clock, scheduler, runsOf } = setUp();
    scheduler.every("herbs", 10 * MINUTE, succeed);
    scheduler.start();
    await clock.advance(5 * MINUTE);
    scheduler.start();
    await clock.advance(5 * MINUTE);
    assert.deepEqual(runsOf("herbs"), [10 * MINUTE]);
  });

  test("stop waits for the run in progress and starts no other", async () => {
    const { clock, scheduler, startedJobs } = setUp();
    scheduler.every("herbs", 10 * MINUTE, takes(clock, 2 * MINUTE));
    scheduler.every("tomatoes", 10 * MINUTE, succeed);
    scheduler.start();
    await clock.advance(11 * MINUTE);

    let stopped = false;
    const stopping = scheduler.stop().then(() => {
      stopped = true;
    });
    await clock.advance(MINUTE - 1);
    assert.equal(stopped, false);
    await clock.advance(1);
    await stopping;

    await clock.advance(HOUR);
    assert.deepEqual(startedJobs(), ["herbs"]);
  });

  test("intervals count from the new start after a stop", async () => {
    const { clock, scheduler, runsOf } = setUp();
    scheduler.every("herbs", 10 * MINUTE, succeed);
    scheduler.start();
    await clock.advance(4 * MINUTE);
    await scheduler.stop();
    scheduler.start();
    await clock.advance(10 * MINUTE);
    assert.deepEqual(runsOf("herbs"), [14 * MINUTE]);
  });
});

describe("upcoming", () => {
  test("lists the waiting jobs, soonest first", async () => {
    const { clock, scheduler } = setUp();
    scheduler.every("herbs", 30 * MINUTE, succeed);
    scheduler.every("tomatoes", 20 * MINUTE, succeed);
    scheduler.every("seedlings", 10 * MINUTE, takes(clock, 5 * MINUTE));
    scheduler.start();
    await clock.advance(11 * MINUTE);
    assert.deepEqual(scheduler.upcoming(), [
      { name: "tomatoes", dueAt: 20 * MINUTE },
      { name: "herbs", dueAt: 30 * MINUTE },
    ]);
  });

  test("is empty while the scheduler is not started", async () => {
    const { scheduler } = setUp();
    scheduler.every("herbs", 30 * MINUTE, succeed);
    assert.deepEqual(scheduler.upcoming(), []);
    scheduler.start();
    await scheduler.stop();
    assert.deepEqual(scheduler.upcoming(), []);
  });
});
