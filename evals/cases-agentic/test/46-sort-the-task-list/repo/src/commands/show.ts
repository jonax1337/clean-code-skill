import { UnknownTaskError, UsageError } from "../errors.ts";
import { formatDetails } from "../format.ts";
import type { Io } from "../io.ts";
import { COMMON_OPTIONS, parseOptions, rejectPositionals } from "../options.ts";
import { loadTasks } from "../store.ts";

export function show(args: string[], io: Io): string {
  const { values, positionals } = parseOptions(args, COMMON_OPTIONS);
  const [idText, ...extra] = positionals;
  rejectPositionals(extra);
  if (idText === undefined || !/^\d+$/.test(idText)) {
    throw new UsageError("show needs the number of a task");
  }
  const id = Number(idText);
  const task = loadTasks(values.file, io).find((candidate) => candidate.id === id);
  if (task === undefined) {
    throw new UnknownTaskError(id);
  }
  return formatDetails(task);
}
