import { readFileSync, writeFileSync } from "node:fs";
import type { AppState, Segment } from "./state.ts";
import type { Store } from "./store.ts";

/** A show as it is stored on disk. */
export interface Show {
  readonly title: string;
  /** When the show goes on air, as `HH:MM`. */
  readonly startsAt: string;
  readonly nextId: number;
  readonly segments: readonly Segment[];
  readonly airedAt: Readonly<Record<number, string>>;
}

export function readShow(path: string): Show {
  return JSON.parse(readFileSync(path, "utf8")) as Show;
}

export function writeShow(path: string, show: Show): void {
  writeFileSync(path, `${JSON.stringify(show, null, 2)}\n`);
}

export function initialState({ segments, nextId, airedAt }: Show): AppState {
  return { segments, nextId, airedAt, selectedId: null };
}

/** Saves the show after every change that belongs in its file. */
export function autosave(store: Store, show: Show, save: (show: Show) => void): void {
  store.subscribe((state, previous) => {
    const { segments, nextId, airedAt } = state;
    if (segments !== previous.segments || airedAt !== previous.airedAt) {
      save({ title: show.title, startsAt: show.startsAt, nextId, segments, airedAt });
    }
  });
}
