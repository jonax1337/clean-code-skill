import { compareText } from "./order.ts";
import { AREAS } from "./task.ts";
import type { Task } from "./task.ts";

export const GROUP_KEYS = ["area", "assignee"] as const;
export type GroupKey = (typeof GROUP_KEYS)[number];

export interface TaskGroup {
  heading: string;
  tasks: readonly Task[];
}

/** Splits the tasks into groups without empty ones; inside a group the tasks keep their order. */
export function groupTasks(tasks: readonly Task[], key: GroupKey): TaskGroup[] {
  return key === "area" ? groupByArea(tasks) : groupByAssignee(tasks);
}

function groupByArea(tasks: readonly Task[]): TaskGroup[] {
  return AREAS.map((area) => ({ heading: area, tasks: tasks.filter((task) => task.area === area) })).filter(
    (group) => group.tasks.length > 0,
  );
}

/** One group for each crew member, by name, then the tasks nobody has taken. */
export function groupByAssignee(tasks: readonly Task[]): TaskGroup[] {
  const names = new Set(tasks.map((task) => task.assignee).filter((name) => name !== null));
  const groups = [...names]
    .toSorted(compareText)
    .map((name) => ({ heading: name, tasks: tasks.filter((task) => task.assignee === name) }));
  const unassigned = tasks.filter((task) => task.assignee === null);
  return unassigned.length > 0 ? [...groups, { heading: "unassigned", tasks: unassigned }] : groups;
}
