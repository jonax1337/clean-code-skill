import assert from "node:assert/strict";
import { test } from "node:test";
import { createEngineClient } from "../src/engine.js";
import { ApiError } from "../src/errors.js";

const isEngineFailure = (error) => error instanceof ApiError && error.code === "engine_failed";

test("asks the engine for a translation", async () => {
  const requests = [];
  const engine = createEngineClient("http://engine.invalid", async (url, options) => {
    requests.push([url.href, JSON.parse(options.body)]);
    return Response.json({ translation: "Hallo" });
  });
  assert.equal(await engine.translate("Hello", "de"), "Hallo");
  assert.deepEqual(requests, [["http://engine.invalid/translate", { text: "Hello", target: "de" }]]);
});

test("reports an engine that answers with an error", async () => {
  const engine = createEngineClient("http://engine.invalid", async () => new Response("", { status: 503 }));
  await assert.rejects(engine.detect("Hello"), isEngineFailure);
});

test("reports an engine that cannot be reached", async () => {
  const engine = createEngineClient("http://engine.invalid", async () => {
    throw new TypeError("fetch failed");
  });
  await assert.rejects(engine.detect("Hello"), isEngineFailure);
});
