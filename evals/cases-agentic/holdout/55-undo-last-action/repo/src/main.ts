import { createInterface } from "node:readline";
import { openPlayoutLog } from "./playout.ts";
import { createSession } from "./session.ts";
import { autosave, initialState, readShow, writeShow } from "./show-file.ts";
import { createStore } from "./store.ts";

const [showPath, playoutPath] = process.argv.slice(2);
if (showPath === undefined) {
  console.error("Usage: npm start -- <show.json> [playout.log]");
  process.exit(1);
}

const show = readShow(showPath);
const store = createStore(initialState(show));
autosave(store, show, (changed) => writeShow(showPath, changed));
const playout = playoutPath === undefined ? undefined : openPlayoutLog(playoutPath);
const session = createSession(store, show.startsAt);

console.log(`${show.title}, on air at ${show.startsAt}`);
for await (const line of createInterface({ input: process.stdin })) {
  if (line.trim() === "") {
    continue;
  }
  playout?.catchUp(store);
  console.log(session.execute(line));
}
