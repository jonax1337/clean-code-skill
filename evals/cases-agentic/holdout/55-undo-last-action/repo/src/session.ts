import { COMMANDS } from "./commands.ts";
import type { Editor } from "./commands.ts";
import { UserError } from "./errors.ts";
import type { Store } from "./store.ts";

export interface Session {
  /** Carries out one line of input and returns the reply. Mistakes in the input are part of the reply. */
  execute(line: string): string;
}

export function createSession(store: Store, startsAt: string): Session {
  const editor: Editor = { store, startsAt };

  return {
    execute(line) {
      const [name = "", ...args] = line.trim().split(/\s+/);
      const command = COMMANDS.get(name);
      if (command === undefined) {
        return `Unknown command "${name}", try help`;
      }
      try {
        return command.run(editor, args);
      } catch (error) {
        if (error instanceof UserError) {
          return error.message;
        }
        throw error;
      }
    },
  };
}
