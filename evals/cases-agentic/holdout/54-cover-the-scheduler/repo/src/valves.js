import { sleep, systemClock } from "./clock.js";

/** Opens a valve, waits, and closes it again, also when the wait is interrupted by an error. */
export async function water(board, valve, durationMs, clock = systemClock) {
  await board.setValve(valve, true);
  try {
    await sleep(clock, durationMs);
  } finally {
    await board.setValve(valve, false);
  }
}
