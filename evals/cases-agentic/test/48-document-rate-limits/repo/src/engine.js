import { ApiError } from "./errors.js";

/** Talks to the translation engine. */
export function createEngineClient(baseUrl, fetch = globalThis.fetch) {
  async function post(path, payload) {
    let response;
    try {
      response = await fetch(new URL(path, baseUrl), {
        method: "POST",
        headers: { "content-type": "application/json" },
        body: JSON.stringify(payload),
      });
    } catch {
      throw new ApiError(502, "engine_failed", "The translation engine cannot be reached");
    }
    if (!response.ok) {
      throw new ApiError(502, "engine_failed", `The translation engine answered with status ${response.status}`);
    }
    return response.json();
  }

  return {
    async translate(text, target) {
      const { translation } = await post("/translate", { text, target });
      return translation;
    },
    async detect(text) {
      const { language } = await post("/detect", { text });
      return language;
    },
  };
}
