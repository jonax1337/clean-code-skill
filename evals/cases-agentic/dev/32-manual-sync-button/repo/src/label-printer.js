/** Sends shelf labels to the label printer in the stockroom. */
export class LabelPrinter {
  #url;
  #fetch;

  constructor({ url, fetch = globalThis.fetch }) {
    this.#url = url;
    this.#fetch = fetch;
  }

  /** Prints one label, e.g. `{ sku: 'pot-20', quantity: 12, receipt: 1041 }`. */
  async print(label) {
    const response = await this.#fetch(new URL('/labels', this.#url), {
      method: 'POST',
      headers: { 'content-type': 'application/json' },
      body: JSON.stringify(label),
    });
    if (!response.ok) {
      throw new Error(`label printer answered ${response.status}`);
    }
  }
}
