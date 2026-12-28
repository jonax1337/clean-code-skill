import { parseArgs } from "node:util";
import type { ParseArgsConfig } from "node:util";
import { isDate } from "./dates.ts";
import { UsageError } from "./errors.ts";

type OptionSpecs = NonNullable<ParseArgsConfig["options"]>;

/** The options every command takes. */
export const COMMON_OPTIONS = {
  file: { type: "string", default: "tasks.json" },
} as const;

/** Parses a command's arguments; an option that is not in `options` is a usage error. */
export function parseOptions<const T extends OptionSpecs>(args: string[], options: T) {
  try {
    return parseArgs({ args, options, allowPositionals: true });
  } catch (error) {
    if (error instanceof TypeError) {
      throw new UsageError(error.message);
    }
    throw error;
  }
}

export function rejectPositionals(positionals: readonly string[]): void {
  if (positionals.length > 0) {
    throw new UsageError(`unexpected argument "${positionals[0]}"`);
  }
}

/** The value of an option that accepts a fixed set of values; undefined when the option is not given. */
export function choice<T extends string>(
  option: string,
  value: string | undefined,
  accepted: readonly T[],
): T | undefined {
  if (value === undefined) {
    return undefined;
  }
  const match = accepted.find((candidate) => candidate === value);
  if (match === undefined) {
    throw new UsageError(`${option} does not accept "${value}", expected one of: ${accepted.join(", ")}`);
  }
  return match;
}

/** The value of an option that takes a date; undefined when the option is not given. */
export function dateOption(option: string, value: string | undefined): string | undefined {
  if (value !== undefined && !isDate(value)) {
    throw new UsageError(`${option} does not accept "${value}", expected a date as YYYY-MM-DD`);
  }
  return value;
}
