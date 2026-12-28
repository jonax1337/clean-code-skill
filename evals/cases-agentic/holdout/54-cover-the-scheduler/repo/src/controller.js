import { water } from "./valves.js";

/** Registers one watering job per bed of the plan. */
export function scheduleBeds(plan, scheduler, board, clock) {
  for (const bed of plan.beds) {
    const run = () => water(board, bed.valve, bed.waterMs, clock);
    const options = { priority: bed.priority, retries: bed.retries };
    if (bed.daily) {
      scheduler.daily(bed.name, bed.daily, run, options);
    } else {
      scheduler.every(bed.name, bed.everyMs, run, options);
    }
  }
}
