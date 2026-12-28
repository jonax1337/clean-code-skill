import assert from "node:assert/strict";
import { test } from "node:test";
import { scheduleBeds } from "../src/controller.js";
import { FakeClock } from "./support/fake-clock.js";

function recordingScheduler() {
  const jobs = [];
  return {
    jobs,
    every: (name, timing, run, options) => jobs.push({ name, timing, run, options }),
    daily: (name, timing, run, options) => jobs.push({ name, timing, run, options }),
  };
}

test("scheduleBeds registers every bed with its timing and options", () => {
  const scheduler = recordingScheduler();
  const plan = {
    pumps: 1,
    beds: [
      { name: "herbs", valve: 4, everyMs: 60_000, waterMs: 1000, priority: 0, retries: 0 },
      { name: "tomatoes", valve: 2, daily: { hour: 6, minute: 30 }, waterMs: 1000, priority: 5, retries: 2 },
    ],
  };
  scheduleBeds(plan, scheduler, {}, new FakeClock());
  assert.deepEqual(
    scheduler.jobs.map(({ name, timing, options }) => ({ name, timing, options })),
    [
      { name: "herbs", timing: 60_000, options: { priority: 0, retries: 0 } },
      { name: "tomatoes", timing: { hour: 6, minute: 30 }, options: { priority: 5, retries: 2 } },
    ],
  );
});

test("the registered job waters the valve of its bed", async () => {
  const clock = new FakeClock();
  const commands = [];
  const board = { setValve: async (valve, open) => commands.push([valve, open]) };
  const scheduler = recordingScheduler();
  const bed = { name: "herbs", valve: 4, everyMs: 60_000, waterMs: 1000, priority: 0, retries: 0 };
  scheduleBeds({ pumps: 1, beds: [bed] }, scheduler, board, clock);

  const watering = scheduler.jobs[0].run();
  await clock.advance(1000);
  await watering;
  assert.deepEqual(commands, [[4, true], [4, false]]);
});
