import assert from "node:assert/strict";
import { test } from "node:test";
import { ApiError, describeError } from "../src/errors.js";
import { createPartsApi } from "../src/parts-api.js";
import { createScriptedFetch, item } from "./support.js";

function setUpApi() {
  const { fetch, calls } = createScriptedFetch();
  return { api: createPartsApi({ fetch, baseUrl: "https://parts.test/api" }), calls };
}

test("searchParts sends the search and maps the answer", async () => {
  const { api, calls } = setUpApi();
  const result = api.searchParts({ query: "brake pad", inStockOnly: false });
  assert.deepEqual(Object.fromEntries(calls[0].params), { q: "brake pad", limit: "20" });
  calls[0].answer([item("BP-1", { name: "Brake pad", price_cents: 1290, stock: 14 })], "djE6MjA+");
  assert.deepEqual(await result, {
    parts: [{ sku: "BP-1", name: "Brake pad", priceCents: 1290, stock: 14 }],
    nextCursor: "djE6MjA+",
  });
});

test("searchParts asks for parts in stock only when told to", () => {
  const { api, calls } = setUpApi();
  api.searchParts({ query: "brake", inStockOnly: true });
  assert.equal(calls[0].params.get("in_stock"), "1");
});

test("searchParts passes the cursor on unchanged", () => {
  const { api, calls } = setUpApi();
  api.searchParts({ query: "brake", inStockOnly: false, cursor: "djE6MjA+" });
  assert.equal(calls[0].params.get("cursor"), "djE6MjA+");
});

test("searchParts rejects with an ApiError for an error status", async () => {
  const { api, calls } = setUpApi();
  const result = api.searchParts({ query: "brake", inStockOnly: false });
  calls[0].answerStatus(500);
  await assert.rejects(result, (error) => error instanceof ApiError && error.status === 500);
});

test("describeError has a sentence for each kind of failure", () => {
  assert.equal(describeError(new ApiError(429)), "Too many searches at once. Please try again in a moment.");
  assert.equal(describeError(new ApiError(500)), "The parts service has a problem (500).");
  assert.equal(describeError(new TypeError("fetch failed")), "The parts service cannot be reached.");
});
