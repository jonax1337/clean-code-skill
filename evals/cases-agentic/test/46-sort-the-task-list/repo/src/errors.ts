/** The command line is wrong. */
export class UsageError extends Error {}

/** The task file is missing or its content is not a list of tasks. */
export class TaskFileError extends Error {}

export class UnknownTaskError extends Error {
  constructor(id: number) {
    super(`there is no task ${id}`);
  }
}
