// A zone that is not UTC and has a half-hour offset: the daily quota must not depend on the server's zone.
process.env.TZ = "Asia/Kolkata";

const { createAccountDirectory } = await import("../src/accounts.js");
const { createApp } = await import("../src/app.js");

const ACCOUNTS = [
  { id: "acc_a", plan: "free", keys: ["free-1", "free-2"] },
  { id: "acc_b", plan: "free", keys: ["other"] },
  { id: "acc_c", plan: "team", keys: ["team"] },
];

const engine = {
  translate: async (text, target) => `${target}:${text}`,
  detect: async () => "en",
};

export const LONG_TEXT = "a".repeat(5_000);
export const FOUR_TARGETS = ["de", "fr", "it", "nl"];

/** Calls the app as the HTTP server does; a body is returned as the caller would parse it from the wire. */
export function startApp(at = "2025-06-03T09:00:00Z") {
  let time = Date.parse(at);
  const app = createApp({ accounts: createAccountDirectory(ACCOUNTS), engine, now: () => time });

  async function call(method, path, key, body) {
    const response = await app.handle({ method, path, headers: { authorization: `Bearer ${key}` }, body });
    return { status: response.status, body: JSON.parse(JSON.stringify(response.body)) };
  }

  return {
    advance: (milliseconds) => {
      time += milliseconds;
    },
    get: (path, key = "free-1") => call("GET", path, key),
    detect: (key = "free-1") => call("POST", "/v1/detect", key, { text: "Hello" }),
    translate: (text, targets, key = "free-1") => call("POST", "/v1/translate", key, { text, targets }),
  };
}

export async function times(count, action) {
  const responses = [];
  for (let i = 0; i < count; i += 1) {
    responses.push(await action());
  }
  return responses;
}
