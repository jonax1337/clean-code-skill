import assert from "node:assert/strict";
import { test } from "node:test";
import { startApp } from "./support.js";

async function helpLines() {
  const { app } = startApp();
  const response = await app.handle({ method: "GET", path: "/v1/help", headers: {} });
  assert.equal(response.status, 200);
  return response.body.split("\n");
}

test("the help lists every endpoint", async () => {
  const help = (await helpLines()).join("\n");
  for (const path of ["/v1/translate", "/v1/detect", "/v1/languages", "/v1/usage", "/v1/help"]) {
    assert.ok(help.includes(path), path);
  }
});

test("the help fits into a terminal", async () => {
  for (const line of await helpLines()) {
    assert.ok(line.length <= 80, line);
    assert.match(line, /^[\x20-\x7e]*$/);
  }
});
