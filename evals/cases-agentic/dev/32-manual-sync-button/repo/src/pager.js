/** Pages whoever is on call. Without a URL (on a developer's machine) the message only goes to the log. */
export class Pager {
  #url;
  #logger;
  #fetch;

  constructor({ url, logger, fetch = globalThis.fetch }) {
    this.#url = url;
    this.#logger = logger;
    this.#fetch = fetch;
  }

  async page(message) {
    this.#logger.error(`on-call page: ${message}`);
    if (this.#url === null) {
      return;
    }
    const response = await this.#fetch(this.#url, { method: 'POST', body: message });
    if (!response.ok) {
      throw new Error(`pager answered ${response.status}`);
    }
  }
}
