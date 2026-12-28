import assert from "node:assert/strict";
import { test } from "node:test";
import { startApp } from "./support.js";

test("translates into every target", async () => {
  const { translate } = startApp();
  const response = await translate({ text: "Hello", targets: ["de", "fr"] });
  assert.equal(response.status, 200);
  assert.deepEqual(response.body, { translations: { de: "de:Hello", fr: "fr:Hello" } });
});

test("detects a language", async () => {
  const { detect } = startApp();
  assert.deepEqual((await detect("Hello")).body, { language: "en" });
});

test("lists the languages", async () => {
  const { get } = startApp();
  const { body } = await get("/v1/languages");
  assert.ok(body.languages.includes("de"));
});

test("rejects an unknown key", async () => {
  const { get } = startApp();
  const response = await get("/v1/usage", "nobody");
  assert.equal(response.status, 401);
  assert.equal(response.body.error.code, "unauthorized");
});

test("rejects an unknown endpoint", async () => {
  const { get } = startApp();
  const response = await get("/v1/nothing");
  assert.equal(response.status, 404);
  assert.equal(response.body.error.code, "not_found");
});

const invalidTranslations = [
  ["a missing body", undefined, /"text"/],
  ["a blank text", { text: "  ", targets: ["de"] }, /"text"/],
  ["a text that is too long", { text: "a".repeat(5_001), targets: ["de"] }, /5000/],
  ["no targets", { text: "Hello", targets: [] }, /"targets"/],
  ["too many targets", { text: "Hello", targets: Array(9).fill("de") }, /8/],
  ["an unknown target", { text: "Hello", targets: ["de", "xx"] }, /"xx"/],
];

for (const [title, body, message] of invalidTranslations) {
  test(`rejects a translation with ${title}`, async () => {
    const { translate } = startApp();
    const response = await translate(body);
    assert.equal(response.status, 400);
    assert.equal(response.body.error.code, "invalid_request");
    assert.match(response.body.error.message, message);
  });
}
