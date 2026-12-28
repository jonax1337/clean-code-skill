import { createAccountDirectory } from "../src/accounts.js";
import { createApp } from "../src/app.js";

const ACCOUNTS = [
  { id: "acc_free", plan: "free", keys: ["free-1", "free-2"] },
  { id: "acc_other", plan: "free", keys: ["other"] },
  { id: "acc_team", plan: "team", keys: ["team"] },
];

const engine = {
  translate: async (text, target) => `${target}:${text}`,
  detect: async () => "en",
};

/** An app with a clock that only moves when a test calls `advance`. */
export function startApp({ at = "2025-03-10T09:00:00Z" } = {}) {
  let time = Date.parse(at);
  const app = createApp({ accounts: createAccountDirectory(ACCOUNTS), engine, now: () => time });

  function call(method, path, { key = "free-1", body } = {}) {
    return app.handle({ method, path, headers: { authorization: `Bearer ${key}` }, body });
  }

  return {
    app,
    advance: (milliseconds) => {
      time += milliseconds;
    },
    get: (path, key) => call("GET", path, { key }),
    translate: (body, key) => call("POST", "/v1/translate", { key, body }),
    detect: (text, key) => call("POST", "/v1/detect", { key, body: { text } }),
  };
}

export async function repeat(times, action) {
  const responses = [];
  for (let i = 0; i < times; i += 1) {
    responses.push(await action());
  }
  return responses;
}
