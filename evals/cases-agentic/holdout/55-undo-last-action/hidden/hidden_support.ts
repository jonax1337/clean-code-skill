import { createSession } from "../src/session.ts";
import type { Session } from "../src/session.ts";
import { initialState } from "../src/show-file.ts";
import type { Show } from "../src/show-file.ts";
import type { Segment } from "../src/state.ts";
import { createStore } from "../src/store.ts";
import type { Store } from "../src/store.ts";

export const SHOW: Show = {
  title: "Hidden Hour",
  startsAt: "20:00",
  nextId: 5,
  segments: [
    { id: 1, kind: "talk", seconds: 60, title: "Hello" },
    { id: 2, kind: "music", seconds: 200, title: "Copper Sky" },
    { id: 3, kind: "talk", seconds: 300, title: "Phone-in" },
    { id: 4, kind: "music", seconds: 180, title: "Low Tide" },
  ],
  airedAt: {},
};

export function openSession(): { store: Store; session: Session } {
  const store = createStore(initialState(structuredClone(SHOW)));
  return { store, session: createSession(store, SHOW.startsAt) };
}

export function run(session: Session, ...lines: string[]): void {
  for (const line of lines) {
    session.execute(line);
  }
}

/** A copy, so that a solution that edits in place cannot change what a test remembered. */
export function segments(store: Store): Segment[] {
  return structuredClone([...store.getState().segments]);
}

export function titles(store: Store): string[] {
  return store.getState().segments.map((segment) => segment.title);
}
