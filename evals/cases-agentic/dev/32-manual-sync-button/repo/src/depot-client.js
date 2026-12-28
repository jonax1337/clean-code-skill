import { DepotError } from './errors.js';

const PAGE_SIZE = 50;

/** Reads goods receipts from the depot's API. */
export class DepotClient {
  #baseUrl;
  #key;
  #fetch;

  constructor({ baseUrl, key, fetch = globalThis.fetch }) {
    this.#baseUrl = baseUrl;
    this.#key = key;
    this.#fetch = fetch;
  }

  /** Yields every receipt with a number above `number`, oldest first. */
  async *receiptsAfter(number) {
    let last = number;
    while (true) {
      const page = await this.#page(last);
      yield* page;
      if (page.length < PAGE_SIZE) {
        return;
      }
      last = page.at(-1).number;
    }
  }

  async #page(after) {
    const url = new URL('/receipts', this.#baseUrl);
    url.searchParams.set('after', String(after));
    url.searchParams.set('limit', String(PAGE_SIZE));
    let response;
    try {
      response = await this.#fetch(url, { headers: { authorization: `Bearer ${this.#key}` } });
    } catch (error) {
      throw new DepotError('depot is unreachable', { cause: error });
    }
    if (!response.ok) {
      throw new DepotError(`depot answered ${response.status}`);
    }
    const { receipts } = await response.json();
    return receipts;
  }
}
