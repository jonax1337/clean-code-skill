import { list } from "./commands/list.ts";
import { next } from "./commands/next.ts";
import { show } from "./commands/show.ts";
import { summary } from "./commands/summary.ts";
import { TaskFileError, UnknownTaskError, UsageError } from "./errors.ts";
import { HELP } from "./help.ts";
import type { Io } from "./io.ts";

/** Runs a command and returns what it prints. */
type Command = (args: string[], io: Io) => string;

const COMMANDS = new Map<string, Command>([
  ["list", list],
  ["next", next],
  ["show", show],
  ["summary", summary],
]);

/** Runs `crew` with the given arguments and returns the exit code. */
export function run(args: string[], io: Io): number {
  if (args.length === 0 || args.includes("--help")) {
    io.out(HELP);
    return 0;
  }
  try {
    const [name = "", ...rest] = args;
    const command = COMMANDS.get(name);
    if (command === undefined) {
      throw new UsageError(`unknown command "${name}", expected one of: ${[...COMMANDS.keys()].join(", ")}`);
    }
    io.out(command(rest, io));
    return 0;
  } catch (error) {
    if (error instanceof UsageError) {
      io.err(`crew: ${error.message}\n`);
      return 2;
    }
    if (error instanceof TaskFileError || error instanceof UnknownTaskError) {
      io.err(`crew: ${error.message}\n`);
      return 1;
    }
    throw error;
  }
}
