/** Brings our stock up to date with the depot's goods receipts. */
export class ReceiptSync {
  #depot;
  #store;
  #printer;
  #logger;

  constructor({ depot, store, printer, logger }) {
    this.#depot = depot;
    this.#store = store;
    this.#printer = printer;
    this.#logger = logger;
  }

  /** Books every receipt we do not have yet and returns how many there were. */
  async run() {
    let booked = 0;
    for await (const receipt of this.#depot.receiptsAfter(this.#store.lastReceipt)) {
      await this.#store.book(receipt);
      await this.#printLabels(receipt);
      booked += 1;
    }
    return booked;
  }

  // The goods are on the shelf either way, and staff can write a label by hand, so a jammed printer does not
  // stop the run.
  async #printLabels(receipt) {
    for (const { sku, quantity } of receipt.lines) {
      try {
        await this.#printer.print({ sku, quantity, receipt: receipt.number });
      } catch (error) {
        this.#logger.warn(`no label for ${sku} of receipt ${receipt.number}: ${error.message}`);
      }
    }
  }
}
