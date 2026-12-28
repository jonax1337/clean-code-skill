import { UserError } from "./errors.ts";
import { formatLength, formatRunningOrder, parseLength } from "./format.ts";
import type { History } from "./history.ts";
import { SEGMENT_KINDS } from "./state.ts";
import type { AppState, Segment, SegmentDraft, SegmentKind } from "./state.ts";
import type { Store } from "./store.ts";

/** What a command works with. */
export interface Editor {
  readonly store: Store;
  readonly history: History;
  /** When the show goes on air, as `HH:MM`. */
  readonly startsAt: string;
}

export interface Command {
  readonly usage: string;
  readonly summary: string;
  /** Carries the command out and returns the reply for the producer. */
  run(editor: Editor, args: readonly string[]): string;
}

const HOUR_OPENER: readonly SegmentDraft[] = [
  { kind: "jingle", seconds: 15, title: "Station jingle" },
  { kind: "news", seconds: 180, title: "News" },
  { kind: "news", seconds: 45, title: "Weather" },
];

export const COMMANDS: ReadonlyMap<string, Command> = new Map<string, Command>([
  ["show", { usage: "show", summary: "Print the running order with planned times", run: show }],
  [
    "add",
    {
      usage: "add <kind> <m:ss> <title>",
      summary: "Add a segment after the selected one, or at the end",
      run: add,
    },
  ],
  ["remove", { usage: "remove <id> [<id> ...]", summary: "Remove one or more segments", run: remove }],
  ["move", { usage: "move <id> up|down", summary: "Move a segment by one place", run: move }],
  ["rename", { usage: "rename <id> <title>", summary: "Change a segment's title", run: rename }],
  ["length", { usage: "length <id> <m:ss>", summary: "Change a segment's planned length", run: changeLength }],
  ["select", { usage: "select <id>", summary: "Select the segment that add inserts after", run: select }],
  [
    "opener",
    { usage: "opener", summary: "Put the hour opener (jingle, news, weather) at the top", run: insertOpener },
  ],
  [
    "undo",
    {
      usage: "undo",
      summary: "Take back the last change to the running order; again to go back further",
      run: undo,
    },
  ],
  ["help", { usage: "help", summary: "List the commands", run: help }],
]);

function show({ store, startsAt }: Editor): string {
  return formatRunningOrder(store.getState(), startsAt);
}

function add({ store }: Editor, args: readonly string[]): string {
  const [kind, length, ...words] = args;
  if (kind === undefined || length === undefined || words.length === 0) {
    throw usageError("add");
  }
  const draft = { kind: parseKind(kind), seconds: parseLength(length), title: words.join(" ") };
  const { nextId: id } = store.getState();
  store.dispatch({ type: "segment_added", draft, index: insertionIndex(store.getState()) });
  return `Added ${id}: ${draft.title}`;
}

function insertionIndex({ segments, selectedId }: AppState): number {
  if (selectedId === null) {
    return segments.length;
  }
  return segments.findIndex((segment) => segment.id === selectedId) + 1;
}

function remove({ store }: Editor, args: readonly string[]): string {
  if (args.length === 0) {
    throw usageError("remove");
  }
  const removed = args.map((arg) => findSegment(store.getState(), arg));
  for (const { id } of removed) {
    store.dispatch({ type: "segment_removed", id });
  }
  return `Removed ${removed.map((segment) => segment.title).join(", ")}`;
}

function move({ store }: Editor, args: readonly string[]): string {
  const [idText, direction] = args;
  if (idText === undefined || (direction !== "up" && direction !== "down")) {
    throw usageError("move");
  }
  const segment = findSegment(store.getState(), idText);
  store.dispatch({ type: "segment_moved", id: segment.id, by: direction === "up" ? -1 : 1 });
  const place = store.getState().segments.findIndex(({ id }) => id === segment.id) + 1;
  return `${segment.title} is at place ${place}`;
}

function rename({ store }: Editor, args: readonly string[]): string {
  const [idText, ...words] = args;
  if (idText === undefined || words.length === 0) {
    throw usageError("rename");
  }
  const { id } = findSegment(store.getState(), idText);
  const title = words.join(" ");
  store.dispatch({ type: "segment_changed", id, changes: { title } });
  return `Renamed ${id}: ${title}`;
}

function changeLength({ store }: Editor, args: readonly string[]): string {
  const [idText, length] = args;
  if (idText === undefined || length === undefined) {
    throw usageError("length");
  }
  const { id, title } = findSegment(store.getState(), idText);
  const seconds = parseLength(length);
  store.dispatch({ type: "segment_changed", id, changes: { seconds } });
  return `${title} is ${formatLength(seconds)} long`;
}

function select({ store }: Editor, args: readonly string[]): string {
  const [idText] = args;
  if (idText === undefined) {
    throw usageError("select");
  }
  const { id, title } = findSegment(store.getState(), idText);
  store.dispatch({ type: "segment_selected", id });
  return `Selected ${id}: ${title}`;
}

function insertOpener({ store }: Editor): string {
  HOUR_OPENER.forEach((draft, index) => {
    store.dispatch({ type: "segment_added", draft, index });
  });
  return "Added the hour opener";
}

function undo({ history }: Editor): string {
  return history.undo() ? "Took back the last change" : "There is nothing to undo";
}

function help(): string {
  const commands = [...COMMANDS.values()];
  const width = Math.max(...commands.map(({ usage }) => usage.length));
  return commands.map(({ usage, summary }) => `${usage.padEnd(width)}  ${summary}`).join("\n");
}

function findSegment(state: AppState, idText: string): Segment {
  const segment = state.segments.find(({ id }) => String(id) === idText);
  if (segment === undefined) {
    throw new UserError(`There is no segment ${idText}`);
  }
  return segment;
}

function parseKind(text: string): SegmentKind {
  const kind = SEGMENT_KINDS.find((known) => known === text);
  if (kind === undefined) {
    throw new UserError(`"${text}" is not a kind; use ${SEGMENT_KINDS.join(", ")}`);
  }
  return kind;
}

function usageError(name: string): UserError {
  return new UserError(`Usage: ${COMMANDS.get(name)?.usage}`);
}
