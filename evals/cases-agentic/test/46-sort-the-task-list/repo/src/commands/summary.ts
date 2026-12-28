import { groupByAssignee } from "../group.ts";
import type { Io } from "../io.ts";
import { COMMON_OPTIONS, parseOptions, rejectPositionals } from "../options.ts";
import { loadTasks } from "../store.ts";

export function summary(args: string[], io: Io): string {
  const { values, positionals } = parseOptions(args, COMMON_OPTIONS);
  rejectPositionals(positionals);
  return groupByAssignee(loadTasks(values.file, io))
    .map(({ heading, tasks }) => {
      const done = tasks.filter((task) => task.done).length;
      return `${heading}: ${tasks.length - done} open, ${done} done\n`;
    })
    .join("");
}
