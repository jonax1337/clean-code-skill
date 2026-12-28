import { existsSync, readFileSync } from "node:fs";
import type { Store } from "./store.ts";

/** e.g. `22:01:30 AIRED 2`. The log has other lines too, which do not concern the running order. */
const AIRED_LINE = /^(\d{2}:\d{2}:\d{2}) AIRED (\d+)$/;

export function applyPlayoutLine(store: Store, line: string): void {
  const match = AIRED_LINE.exec(line.trim());
  if (match?.[1] !== undefined) {
    store.dispatch({ type: "segment_aired", id: Number(match[2]), at: match[1] });
  }
}

export interface PlayoutLog {
  /** Applies the lines that playout has written since the last call. */
  catchUp(store: Store): void;
}

export function openPlayoutLog(path: string): PlayoutLog {
  let seen = 0;
  return {
    catchUp(store) {
      if (!existsSync(path)) {
        return;
      }
      // What follows the last line break is a line that playout is still writing.
      const lines = readFileSync(path, "utf8").split("\n").slice(0, -1);
      for (const line of lines.slice(seen)) {
        applyPlayoutLine(store, line);
      }
      seen = lines.length;
    },
  };
}
