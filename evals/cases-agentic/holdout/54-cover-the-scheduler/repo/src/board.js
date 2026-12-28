import { BoardError } from "./errors.js";

/** The controller board, reached through its small HTTP interface. */
export class HttpBoard {
  #baseUrl;
  #fetch;

  constructor(baseUrl, fetch = globalThis.fetch) {
    this.#baseUrl = baseUrl;
    this.#fetch = fetch;
  }

  async setValve(valve, open) {
    const url = `${this.#baseUrl}/valves/${valve}/${open ? "open" : "close"}`;
    let response;
    try {
      response = await this.#fetch(url, { method: "POST" });
    } catch (error) {
      throw new BoardError(`board did not answer for valve ${valve}`, { cause: error });
    }
    if (!response.ok) {
      throw new BoardError(`board answered ${response.status} for valve ${valve}`);
    }
  }
}
