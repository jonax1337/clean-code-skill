import { PRIORITIES } from "./task.ts";
import type { Task } from "./task.ts";

const collator = new Intl.Collator("en", { sensitivity: "base" });

/** Alphabetical, ignoring case. */
export function compareText(a: string, b: string): number {
  return collator.compare(a, b);
}

/** Earliest due date first, tasks without one last. */
export function compareDue(a: Task, b: Task): number {
  if (a.due === b.due) {
    return 0;
  }
  if (a.due === null) {
    return 1;
  }
  if (b.due === null) {
    return -1;
  }
  return a.due < b.due ? -1 : 1;
}

/** Most urgent first. */
export function comparePriority(a: Task, b: Task): number {
  return PRIORITIES.indexOf(a.priority) - PRIORITIES.indexOf(b.priority);
}

export const SORT_KEYS = ["due", "priority", "title"] as const;
export type SortKey = (typeof SORT_KEYS)[number];

const COMPARATORS: Record<SortKey, (a: Task, b: Task) => number> = {
  due: compareDue,
  priority: comparePriority,
  title: (a, b) => compareText(a.title, b.title),
};

/** The tasks ordered by the key; tasks that tie keep their order. */
export function sortTasks(tasks: readonly Task[], key: SortKey): readonly Task[] {
  return tasks.toSorted(COMPARATORS[key]);
}
