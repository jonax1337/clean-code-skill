/** What a command needs from the outside world, so tests can run commands without a process or files. */
export interface Io {
  readFile(path: string): string;
  out(text: string): void;
  err(text: string): void;
}
