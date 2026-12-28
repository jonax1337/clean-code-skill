// Preloaded into the test processes: notes every real timer that fired after a noticeable wait. Timers of a fake
// clock or of node's mock timers never get here, and neither do timers that were cleared before they fired.
import { appendFileSync } from "node:fs";
import { syncBuiltinESMExports } from "node:module";
import timers from "node:timers";
import timersPromises from "node:timers/promises";
import { fileURLToPath } from "node:url";
import { promisify } from "node:util";

const LOG = fileURLToPath(new URL("./real-waits.log", import.meta.url));
const NOTICEABLE_MS = 10;

const note = (delayMs) => {
  if (delayMs >= NOTICEABLE_MS) {
    appendFileSync(LOG, `${delayMs}\n`);
  }
};

const realSetTimeout = globalThis.setTimeout;
const realSetInterval = globalThis.setInterval;
const realWait = timersPromises.setTimeout;

function watched(schedule) {
  return (callback, delayMs, ...args) =>
    schedule(
      (...received) => {
        note(delayMs);
        callback(...received);
      },
      delayMs,
      ...args,
    );
}

const watchedSetTimeout = watched(realSetTimeout);
globalThis.setTimeout = timers.setTimeout = watchedSetTimeout;
globalThis.setInterval = timers.setInterval = watched(realSetInterval);
timersPromises.setTimeout = async (delayMs, ...args) => {
  const value = await realWait(delayMs, ...args);
  note(delayMs);
  return value;
};
watchedSetTimeout[promisify.custom] = timersPromises.setTimeout;
syncBuiltinESMExports();
