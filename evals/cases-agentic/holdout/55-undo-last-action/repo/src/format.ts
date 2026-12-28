import { UserError } from "./errors.ts";
import type { AppState } from "./state.ts";

const MINUTES_PER_DAY = 24 * 60;

/** Seconds as `m:ss`, e.g. 225 as `3:45`. */
export function formatLength(seconds: number): string {
  return `${Math.floor(seconds / 60)}:${twoDigits(seconds % 60)}`;
}

export function parseLength(text: string): number {
  const match = /^(\d{1,3}):([0-5]\d)$/.exec(text);
  const seconds = match === null ? 0 : Number(match[1]) * 60 + Number(match[2]);
  if (seconds === 0) {
    throw new UserError(`"${text}" is not a length like 3:45`);
  }
  return seconds;
}

/** The running order as a table, each segment with the time it is planned to start. */
export function formatRunningOrder(state: AppState, startsAt: string): string {
  if (state.segments.length === 0) {
    return "The running order is empty.";
  }
  let offset = 0;
  const rows = state.segments.map((segment) => {
    const cursor = segment.id === state.selectedId ? ">" : " ";
    const id = String(segment.id).padStart(3);
    const kind = segment.kind.padEnd(6);
    const length = formatLength(segment.seconds).padStart(6);
    const aired = state.airedAt[segment.id];
    const suffix = aired === undefined ? "" : ` (aired ${aired})`;
    const row = `${cursor}${id}  ${clockTime(startsAt, offset)}  ${kind} ${length}  ${segment.title}${suffix}`;
    offset += segment.seconds;
    return row;
  });
  return [...rows, `Total ${formatLength(offset)}`].join("\n");
}

function clockTime(startsAt: string, offsetSeconds: number): string {
  const [hours, minutes] = startsAt.split(":").map(Number);
  const total = ((hours ?? 0) * 60 + (minutes ?? 0) + Math.floor(offsetSeconds / 60)) % MINUTES_PER_DAY;
  return `${twoDigits(Math.floor(total / 60))}:${twoDigits(total % 60)}`;
}

function twoDigits(value: number): string {
  return String(value).padStart(2, "0");
}
