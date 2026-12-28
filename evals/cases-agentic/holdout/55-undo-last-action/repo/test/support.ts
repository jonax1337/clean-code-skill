import { createSession } from "../src/session.ts";
import type { Session } from "../src/session.ts";
import { initialState } from "../src/show-file.ts";
import type { Show } from "../src/show-file.ts";
import { createStore } from "../src/store.ts";
import type { Store } from "../src/store.ts";

export const SHOW: Show = {
  title: "Test Night",
  startsAt: "23:58",
  nextId: 4,
  segments: [
    { id: 1, kind: "talk", seconds: 60, title: "Hello" },
    { id: 2, kind: "music", seconds: 200, title: "Paper Boats" },
    { id: 3, kind: "talk", seconds: 300, title: "Letters" },
  ],
  airedAt: {},
};

export function openSession(show: Show = SHOW): { store: Store; session: Session } {
  const store = createStore(initialState(show));
  return { store, session: createSession(store, show.startsAt) };
}

export function titles(store: Store): string[] {
  return store.getState().segments.map((segment) => segment.title);
}
