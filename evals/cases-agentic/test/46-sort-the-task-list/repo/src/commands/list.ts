import { filterTasks } from "../filter.ts";
import { formatGroups, formatTasks } from "../format.ts";
import { GROUP_KEYS, groupTasks } from "../group.ts";
import type { Io } from "../io.ts";
import { choice, COMMON_OPTIONS, dateOption, parseOptions, rejectPositionals } from "../options.ts";
import { loadTasks } from "../store.ts";
import { AREAS } from "../task.ts";

const OPTIONS = {
  ...COMMON_OPTIONS,
  area: { type: "string" },
  open: { type: "boolean", default: false },
  "due-before": { type: "string" },
  "group-by": { type: "string" },
  json: { type: "boolean", default: false },
} as const;

export function list(args: string[], io: Io): string {
  const { values, positionals } = parseOptions(args, OPTIONS);
  rejectPositionals(positionals);
  const filter = {
    area: choice("--area", values.area, AREAS),
    openOnly: values.open,
    dueBefore: dateOption("--due-before", values["due-before"]),
  };
  const groupKey = choice("--group-by", values["group-by"], GROUP_KEYS);

  const tasks = filterTasks(loadTasks(values.file, io), filter);
  if (values.json) {
    return `${JSON.stringify(tasks, null, 2)}\n`;
  }
  return groupKey === undefined ? formatTasks(tasks) : formatGroups(groupTasks(tasks, groupKey));
}
