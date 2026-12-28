import { HttpBoard } from "./board.js";
import { systemClock } from "./clock.js";
import { loadPlan } from "./config.js";
import { scheduleBeds } from "./controller.js";
import { PlanError } from "./errors.js";
import { formatEvent } from "./journal.js";
import { Scheduler } from "./scheduler.js";

const BOARD_URL = process.env.BOARD_URL ?? "http://localhost:8070";

function main(planPath) {
  const plan = loadPlan(planPath);
  const scheduler = new Scheduler({
    maxRunning: plan.pumps,
    onEvent: (event) => console.log(formatEvent(event)),
  });
  scheduleBeds(plan, scheduler, new HttpBoard(BOARD_URL), systemClock);
  scheduler.start();
  for (const { name, dueAt } of scheduler.upcoming()) {
    console.log(`${name}: first watering ${new Date(dueAt).toLocaleString()}`);
  }
  process.once("SIGINT", () => scheduler.stop());
}

try {
  main(process.argv[2] ?? "greenhouse.json");
} catch (error) {
  if (!(error instanceof PlanError)) {
    throw error;
  }
  console.error(`error: ${error.message}`);
  process.exitCode = 1;
}
