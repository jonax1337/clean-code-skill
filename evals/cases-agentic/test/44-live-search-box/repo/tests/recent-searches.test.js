import assert from "node:assert/strict";
import { test } from "node:test";
import { createRecentSearches } from "../src/recent-searches.js";

const BRAKE = { query: "brake", inStockOnly: false };
const CHAIN = { query: "chain", inStockOnly: false };
const SADDLE = { query: "saddle", inStockOnly: false };

test("a search is recalled with its filter", () => {
  const recent = createRecentSearches(2);
  recent.remember(BRAKE, "all brakes");
  recent.remember({ ...BRAKE, inStockOnly: true }, "brakes in stock");
  assert.equal(recent.recall(BRAKE), "all brakes");
  assert.equal(recent.recall({ ...BRAKE, inStockOnly: true }), "brakes in stock");
  assert.equal(recent.recall(CHAIN), undefined);
});

test("the search remembered longest ago is forgotten first", () => {
  const recent = createRecentSearches(2);
  recent.remember(BRAKE, "old brakes");
  recent.remember(CHAIN, "chains");
  recent.remember(BRAKE, "brakes");
  recent.remember(SADDLE, "saddles");
  assert.equal(recent.recall(CHAIN), undefined);
  assert.equal(recent.recall(BRAKE), "brakes");
  assert.equal(recent.recall(SADDLE), "saddles");
});
