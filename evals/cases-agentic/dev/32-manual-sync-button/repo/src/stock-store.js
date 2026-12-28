const EMPTY = { lastReceipt: 0, levels: {} };

/** Stock levels and the number of the last booked receipt, saved together after every receipt. */
export class StockStore {
  #storage;
  #state = EMPTY;
  #open = false;

  constructor(storage) {
    this.#storage = storage;
  }

  async open() {
    const text = await this.#storage.read();
    this.#state = text === null ? EMPTY : JSON.parse(text);
    this.#open = true;
  }

  close() {
    this.#open = false;
  }

  get lastReceipt() {
    return this.#state.lastReceipt;
  }

  levels() {
    return { ...this.#state.levels };
  }

  /** Adds a receipt's quantities to the stock levels. */
  async book(receipt) {
    if (!this.#open) {
      throw new Error('stock store is closed');
    }
    const levels = this.levels();
    for (const { sku, quantity } of receipt.lines) {
      levels[sku] = (levels[sku] ?? 0) + quantity;
    }
    const state = { lastReceipt: receipt.number, levels };
    await this.#storage.write(JSON.stringify(state));
    this.#state = state;
  }
}
