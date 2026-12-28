import { mkdir, readFile, rename, writeFile } from 'node:fs/promises';
import { dirname } from 'node:path';

/** One text file that is always replaced as a whole. */
export class FileStorage {
  #path;

  constructor(path) {
    this.#path = path;
  }

  /** The file's content, or `null` when it does not exist yet. */
  async read() {
    try {
      return await readFile(this.#path, 'utf8');
    } catch (error) {
      if (error.code === 'ENOENT') {
        return null;
      }
      throw error;
    }
  }

  async write(text) {
    const partial = `${this.#path}.partial`;
    await mkdir(dirname(this.#path), { recursive: true });
    await writeFile(partial, text);
    await rename(partial, this.#path);
  }
}
