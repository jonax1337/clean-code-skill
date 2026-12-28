import { createPartSearch } from "./part-search.js";
import { createPartsApi } from "./parts-api.js";

export { panelLines } from "./panel.js";

/**
 * The part finder as the counter app uses it.
 *
 * @param {object} options
 * @param {typeof globalThis.fetch} options.fetch
 * @param {string} options.baseUrl
 * @param {{ setTimeout: Function, clearTimeout: Function }} [options.timers]
 */
export function createPartFinder({ fetch, baseUrl, timers }) {
  return createPartSearch({ api: createPartsApi({ fetch, baseUrl }), timers });
}
