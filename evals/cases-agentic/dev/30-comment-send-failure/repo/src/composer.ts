import type { ThreadState } from "./thread.ts";

/** Whether the Send button is enabled. */
export function canSend(state: ThreadState): boolean {
  return !state.sending && state.draft.trim() !== "";
}

/** The title of the panel, e.g. "Comments (12)". */
export function threadTitle(state: ThreadState): string {
  return state.total === 0 ? "Comments" : `Comments (${state.total})`;
}

/** The line below the composer: the latest problem, or what is going on. */
export function statusLine(state: ThreadState): string {
  if (state.error !== null) {
    return state.error;
  }
  return state.sending ? "Sending…" : "";
}
