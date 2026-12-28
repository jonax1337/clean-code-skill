import type { TaskGroup } from "./group.ts";
import { AREAS, PRIORITIES } from "./task.ts";
import type { Task } from "./task.ts";

const DATE_WIDTH = "YYYY-MM-DD".length;
const AREA_WIDTH = longest(AREAS);
const PRIORITY_WIDTH = longest(PRIORITIES);

/** One line for each task with aligned columns: id, priority, due date, area, title and assignee. */
export function formatTasks(tasks: readonly Task[]): string {
  const idWidth = longest(tasks.map((task) => String(task.id)));
  return tasks.map((task) => `${formatTask(task, idWidth)}\n`).join("");
}

export function formatGroups(groups: readonly TaskGroup[]): string {
  return groups.map((group) => `${group.heading}:\n${formatTasks(group.tasks)}`).join("\n");
}

/** Every field of a task on its own line. */
export function formatDetails(task: Task): string {
  return [
    `Task ${task.id}: ${task.title}`,
    `Area:     ${task.area}`,
    `Priority: ${task.priority}`,
    `Due:      ${task.due ?? "-"}`,
    `Assignee: ${task.assignee ?? "-"}`,
    `Status:   ${task.done ? "done" : "open"}`,
    "",
  ].join("\n");
}

function formatTask(task: Task, idWidth: number): string {
  const columns = [
    String(task.id).padStart(idWidth),
    task.priority.padEnd(PRIORITY_WIDTH),
    (task.due ?? "-").padEnd(DATE_WIDTH),
    task.area.padEnd(AREA_WIDTH),
    task.title,
  ];
  const line = columns.join("  ");
  return task.assignee === null ? line : `${line} (${task.assignee})`;
}

function longest(texts: readonly string[]): number {
  return Math.max(0, ...texts.map((text) => text.length));
}
