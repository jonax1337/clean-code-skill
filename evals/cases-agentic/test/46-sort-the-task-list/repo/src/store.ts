import { isDate } from "./dates.ts";
import { TaskFileError } from "./errors.ts";
import type { Io } from "./io.ts";
import { AREAS, PRIORITIES } from "./task.ts";
import type { Task } from "./task.ts";

/** Reads the tasks in file order and rejects a file with anything but valid tasks in it. */
export function loadTasks(path: string, io: Io): readonly Task[] {
  const content = parseJson(path, io);
  if (!Array.isArray(content)) {
    throw new TaskFileError(`${path} does not contain a list of tasks`);
  }
  return content.map((entry: unknown, index) => {
    if (!isTask(entry)) {
      throw new TaskFileError(`${path}: entry ${index + 1} is not a valid task`);
    }
    return entry;
  });
}

function parseJson(path: string, io: Io): unknown {
  let text: string;
  try {
    text = io.readFile(path);
  } catch (error) {
    throw new TaskFileError(`cannot read ${path}`, { cause: error });
  }
  try {
    return JSON.parse(text);
  } catch (error) {
    throw new TaskFileError(`${path} is not valid JSON`, { cause: error });
  }
}

function isTask(entry: unknown): entry is Task {
  if (typeof entry !== "object" || entry === null) {
    return false;
  }
  const task = entry as Record<keyof Task, unknown>;
  return (
    Number.isInteger(task.id) &&
    typeof task.title === "string" &&
    AREAS.some((area) => area === task.area) &&
    PRIORITIES.some((priority) => priority === task.priority) &&
    (task.due === null || (typeof task.due === "string" && isDate(task.due))) &&
    (task.assignee === null || typeof task.assignee === "string") &&
    typeof task.done === "boolean"
  );
}
