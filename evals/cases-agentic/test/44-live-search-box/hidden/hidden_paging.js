import assert from "node:assert/strict";
import { test } from "node:test";
import { assertShows, setUp, skus } from "./hidden_support.js";

const CATALOGUE = { "brake pad": [["B1", "B2"], ["B3", "B4"], ["B5"]], bell: [["L1"]] };

test("pages are appended in order until the last one", async () => {
  const { finder, requests, refused, show, startPage } = setUp(CATALOGUE);
  await show("  Brake   Pad ");
  assertShows(finder, ["B1", "B2"], { hasMore: true });

  const second = await startPage();
  assert.equal(finder.getState().loadingMore, true);
  assert.deepEqual(skus(finder), ["B1", "B2"]);
  await second.reply();
  assertShows(finder, ["B1", "B2", "B3", "B4"], { hasMore: true });

  await (await startPage()).reply();
  assertShows(finder, ["B1", "B2", "B3", "B4", "B5"], { hasMore: false });
  assert.deepEqual(refused, []);

  const sent = requests.length;
  finder.loadMore();
  assert.equal(requests.length, sent, "nothing is requested after the last page");
});

test("a search with a single page has no more", async () => {
  const { finder, requests, show } = setUp(CATALOGUE);
  await show("bell");
  assertShows(finder, ["L1"], { hasMore: false });
  finder.loadMore();
  assert.equal(requests.length, 1);
});

test("without a search there is nothing to load", () => {
  const { finder, requests } = setUp(CATALOGUE);
  assert.equal(finder.getState().hasMore, false);
  assert.equal(finder.getState().loadingMore, false);
  finder.loadMore();
  assert.equal(requests.length, 0);
});

test("the next page keeps the stock filter", async () => {
  const { finder, refused, show, startPage } = setUp(CATALOGUE);
  finder.setInStockOnly(true);
  await show("brake pad");
  const page = await startPage();
  assert.equal(page.inStock, "1");
  await page.reply();
  assertShows(finder, ["B1", "B2", "B3", "B4"], { hasMore: true });
  assert.deepEqual(refused, []);
});
