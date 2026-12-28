import { run } from "../src/cli.ts";
import type { Task } from "../src/task.ts";

export interface Result {
  code: number;
  out: string;
  err: string;
}

/** Runs `crew` on the given tasks as if they were the content of `tasks.json`. */
export function crew(args: string[], tasks: readonly Task[]): Result {
  return crewWithFiles(args, { "tasks.json": JSON.stringify(tasks) });
}

export function crewWithFiles(args: string[], files: Record<string, string>): Result {
  const result: Result = { code: 0, out: "", err: "" };
  result.code = run(args, {
    readFile: (path) => {
      const content = files[path];
      if (content === undefined) {
        throw new Error(`ENOENT: ${path}`);
      }
      return content;
    },
    out: (text) => {
      result.out += text;
    },
    err: (text) => {
      result.err += text;
    },
  });
  return result;
}

/** A task with unremarkable values for everything the test does not care about. */
export function task(id: number, fields: Partial<Task> = {}): Task {
  return {
    id,
    title: `Task ${id}`,
    area: "set",
    priority: "normal",
    due: null,
    assignee: null,
    done: false,
    ...fields,
  };
}
