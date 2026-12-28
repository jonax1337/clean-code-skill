import { filterTasks } from "../filter.ts";
import { formatDetails } from "../format.ts";
import type { Io } from "../io.ts";
import { COMMON_OPTIONS, parseOptions, rejectPositionals } from "../options.ts";
import { compareDue, comparePriority } from "../order.ts";
import { loadTasks } from "../store.ts";

export function next(args: string[], io: Io): string {
  const { values, positionals } = parseOptions(args, COMMON_OPTIONS);
  rejectPositionals(positionals);
  const open = filterTasks(loadTasks(values.file, io), { openOnly: true });
  const [first] = open.toSorted((a, b) => compareDue(a, b) || comparePriority(a, b));
  return first === undefined ? "Nothing left to do.\n" : formatDetails(first);
}
