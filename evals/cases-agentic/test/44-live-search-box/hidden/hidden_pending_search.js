import assert from "node:assert/strict";
import { test } from "node:test";
import { assertShows, settle, setUp, skus } from "./hidden_support.js";

const CATALOGUE = { brake: [["B1"], ["B2"]], chain: [["C1"], ["C2"]] };

test("scrolling the old hits before the typing pause is over does not disturb the new search", async () => {
  const { finder, refused, show, pause, replyAll, loadToTheEnd } = setUp(CATALOGUE);
  await show("brake");
  finder.input("chain");
  finder.loadMore();
  await settle();
  await pause();
  await replyAll();
  assertShows(finder, ["C1"], { hasMore: true });
  await loadToTheEnd();
  assertShows(finder, ["C1", "C2"], { hasMore: false });
  assert.deepEqual(refused, []);
});

test("scrolling the old hits while the new search runs does not disturb it", async () => {
  const { finder, requests, refused, show, pause, replyAll, loadToTheEnd } = setUp(CATALOGUE);
  await show("brake");
  finder.input("chain");
  await pause();
  finder.loadMore();
  await settle();
  assert.equal(requests.find((request) => request.q === "chain").signal.aborted, false);
  await replyAll();
  assertShows(finder, ["C1"], { hasMore: true });
  await loadToTheEnd();
  assertShows(finder, ["C1", "C2"], { hasMore: false });
  assert.deepEqual(refused, []);
});

test("scrolling the old hits after the new search failed never mixes the two", async () => {
  const { finder, requests, refused, show, pause, replyAll } = setUp(CATALOGUE);
  await show("brake");
  finder.input("chain");
  await pause();
  await requests.at(-1).replyStatus(503);
  finder.loadMore();
  await settle();
  await replyAll();
  // Doing nothing, going on with the old search and trying the new one again are all fine.
  assert.ok(["B1", "B1,B2", "C1"].includes(skus(finder).join()), `the list shows ${skus(finder)}`);
  assert.deepEqual(refused, []);
});
