import type { Area, Task } from "./task.ts";

export interface TaskFilter {
  area?: Area | undefined;
  openOnly: boolean;
  /** Only tasks due before this date; a task without a due date never is. */
  dueBefore?: string | undefined;
}

/** The tasks that match every given criterion, in their original order. */
export function filterTasks(tasks: readonly Task[], filter: TaskFilter): readonly Task[] {
  const { area, openOnly, dueBefore } = filter;
  return tasks.filter(
    (task) =>
      (area === undefined || task.area === area) &&
      (!openOnly || !task.done) &&
      (dueBefore === undefined || (task.due !== null && task.due < dueBefore)),
  );
}
