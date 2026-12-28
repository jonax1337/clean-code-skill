import type { RunningOrder } from "./state.ts";
import type { Store } from "./store.ts";

export interface History {
  /** Remembers the running order as it is before a command, so that all the command does is one step. */
  checkpoint(): void;
  /** Goes back to the running order before the last change. Returns false when there is none. */
  undo(): boolean;
}

export function createHistory(store: Store): History {
  const past: RunningOrder[] = [];

  /** Forgets the last checkpoint when its command has not changed the running order. */
  function dropUnchanged(): void {
    if (past.at(-1)?.segments === store.getState().segments) {
      past.pop();
    }
  }

  return {
    checkpoint() {
      const { segments, selectedId } = store.getState();
      dropUnchanged();
      past.push({ segments, selectedId });
    },
    undo() {
      dropUnchanged();
      const before = past.pop();
      if (before === undefined) {
        return false;
      }
      store.dispatch({ type: "segments_restored", before });
      return true;
    },
  };
}
