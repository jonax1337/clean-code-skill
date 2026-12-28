/** The part of the browser's `Storage` that drafts need. */
export interface KeyValueStorage {
  getItem(key: string): string | null;
  setItem(key: string, value: string): void;
  removeItem(key: string): void;
}

/** Unsent comment text, one draft per work order. */
export class DraftStorage {
  readonly #storage: KeyValueStorage;

  constructor(storage: KeyValueStorage) {
    this.#storage = storage;
  }

  load(orderId: string): string {
    return this.#storage.getItem(storageKey(orderId)) ?? "";
  }

  save(orderId: string, text: string): void {
    if (text === "") {
      this.#storage.removeItem(storageKey(orderId));
    } else {
      this.#storage.setItem(storageKey(orderId), text);
    }
  }
}

function storageKey(orderId: string): string {
  return `comment-draft:${orderId}`;
}
