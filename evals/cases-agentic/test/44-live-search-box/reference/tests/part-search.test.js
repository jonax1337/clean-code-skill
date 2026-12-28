import assert from "node:assert/strict";
import { test } from "node:test";
import { item, setUpFinder, settle, skus, TYPING_PAUSE_MS } from "./support.js";

test("typing searches once, after a pause", async () => {
  const { finder, timers, calls } = setUpFinder();
  finder.input("br");
  timers.advance(TYPING_PAUSE_MS - 1);
  finder.input("Brake ");
  timers.advance(TYPING_PAUSE_MS - 1);
  assert.equal(calls.length, 0);
  assert.equal(finder.getState().status, "waiting");

  timers.advance(1);
  assert.equal(calls.length, 1);
  assert.equal(calls[0].params.get("q"), "brake");
  assert.equal(finder.getState().status, "loading");

  await calls[0].answer([item("BP-1"), item("BP-2")]);
  assert.equal(finder.getState().status, "ready");
  assert.equal(finder.getState().query, "Brake ");
  assert.deepEqual(skus(finder.getState()), ["BP-1", "BP-2"]);
});

test("the hits stay while the next search is under way", async () => {
  const { finder, search } = setUpFinder();
  await (await search("brake")).answer([item("BP-1")]);
  const chain = await search("chain");
  assert.deepEqual(skus(finder.getState()), ["BP-1"]);
  await chain.answer([item("CH-1")]);
  assert.deepEqual(skus(finder.getState()), ["CH-1"]);
});

test("an answer that arrives after the text changed is ignored", async () => {
  const { finder, search } = setUpFinder();
  const brake = await search("brake");
  const chain = await search("chain");
  assert.equal(brake.signal.aborted, true);

  await chain.answer([item("CH-1")]);
  await brake.answer([item("BP-1")]);
  assert.deepEqual(skus(finder.getState()), ["CH-1"]);
});

test("a failed search keeps the hits and says what went wrong", async () => {
  const { finder, search } = setUpFinder();
  await (await search("brake")).answer([item("BP-1")]);
  await (await search("chain")).answerStatus(503);
  assert.equal(finder.getState().status, "failed");
  assert.equal(finder.getState().error, "The parts service has a problem (503).");
  assert.deepEqual(skus(finder.getState()), ["BP-1"]);

  await search("chains");
  assert.equal(finder.getState().error, null);
});

test("the stock filter repeats the search right away", async () => {
  const { finder, calls, search } = setUpFinder();
  await (await search("brake")).answer([item("BP-1", { stock: 0 }), item("BP-2")]);
  finder.setInStockOnly(true);
  assert.equal(calls.length, 2);
  assert.equal(calls[1].params.get("in_stock"), "1");
  await calls[1].answer([item("BP-2")]);
  assert.deepEqual(skus(finder.getState()), ["BP-2"]);
});

test("going back to a recent search needs no request", async () => {
  const { finder, calls, search } = setUpFinder();
  await (await search("brake")).answer([item("BP-1")]);
  await (await search("chain")).answer([item("CH-1")]);
  finder.input("brake");
  assert.equal(finder.getState().status, "ready");
  assert.deepEqual(skus(finder.getState()), ["BP-1"]);
  assert.equal(calls.length, 2);
});

test("clearing empties the list and ignores the answer still on its way", async () => {
  const { finder, search } = setUpFinder();
  await (await search("brake")).answer([item("BP-1")]);
  const chain = await search("chain");
  finder.clear();
  await chain.answer([item("CH-1")]);
  assert.equal(finder.getState().status, "idle");
  assert.equal(finder.getState().query, "");
  assert.deepEqual(finder.getState().parts, []);
});

test("a closed finder is silent", async () => {
  const { finder, timers, calls, search } = setUpFinder();
  const brake = await search("brake");
  const seen = [];
  finder.subscribe((state) => seen.push(state));
  finder.close();
  await brake.answer([item("BP-1")]);
  finder.input("chain");
  await settle(() => timers.advance(TYPING_PAUSE_MS));
  assert.equal(brake.signal.aborted, true);
  assert.equal(calls.length, 1);
  assert.deepEqual(seen, []);
});

test("the highlight moves within the list and is reset by new hits", async () => {
  const { finder, search } = setUpFinder();
  await (await search("brake")).answer([item("BP-1"), item("BP-2")]);
  assert.equal(finder.highlightedPart(), null);
  finder.moveHighlight(1);
  finder.moveHighlight(1);
  finder.moveHighlight(1);
  assert.equal(finder.highlightedPart().sku, "BP-2");
  finder.moveHighlight(-1);
  assert.equal(finder.highlightedPart().sku, "BP-1");

  await (await search("chain")).answer([item("CH-1")]);
  assert.equal(finder.getState().highlighted, -1);
});

test("an unsubscribed listener is not called any more", () => {
  const { finder } = setUpFinder();
  const seen = [];
  const unsubscribe = finder.subscribe((state) => seen.push(state.query));
  finder.input("b");
  const count = seen.length;
  unsubscribe();
  finder.input("br");
  assert.ok(count > 0);
  assert.equal(seen.length, count);
});

test("loadMore appends the next page until there is none", async () => {
  const { finder, calls, search } = setUpFinder();
  finder.setInStockOnly(true);
  await (await search("Brake")).answer([item("BP-1")], "c1");
  assert.equal(finder.getState().hasMore, true);

  finder.loadMore();
  assert.equal(finder.getState().loadingMore, true);
  assert.deepEqual(Object.fromEntries(calls[1].params), { q: "brake", in_stock: "1", limit: "20", cursor: "c1" });

  await calls[1].answer([item("BP-2")]);
  assert.deepEqual(skus(finder.getState()), ["BP-1", "BP-2"]);
  assert.equal(finder.getState().hasMore, false);
  assert.equal(finder.getState().loadingMore, false);

  finder.loadMore();
  assert.equal(calls.length, 2);
});

test("loadMore requests a page once, however often it is called", async () => {
  const { finder, calls, search } = setUpFinder();
  await (await search("brake")).answer([item("BP-1")], "c1");
  finder.loadMore();
  finder.loadMore();
  assert.equal(calls.length, 2);
});

test("a page leaves the highlight and earlier snapshots alone and repeats no part", async () => {
  const { finder, calls, search } = setUpFinder();
  await (await search("brake")).answer([item("BP-1"), item("BP-2")], "c1");
  finder.moveHighlight(1);
  const before = finder.getState();
  finder.loadMore();
  await calls[1].answer([item("BP-2"), item("BP-3")]);
  assert.deepEqual(skus(finder.getState()), ["BP-1", "BP-2", "BP-3"]);
  assert.equal(finder.highlightedPart().sku, "BP-1");
  assert.deepEqual(skus(before), ["BP-1", "BP-2"]);
});

test("a failed page keeps the hits and can be tried again", async () => {
  const { finder, calls, search } = setUpFinder();
  await (await search("brake")).answer([item("BP-1")], "c1");
  finder.loadMore();
  await calls[1].answerStatus(503);
  assert.deepEqual(skus(finder.getState()), ["BP-1"]);
  assert.equal(finder.getState().loadingMore, false);
  assert.equal(finder.getState().error, "The parts service has a problem (503).");

  finder.loadMore();
  assert.equal(finder.getState().error, null);
  assert.equal(calls[2].params.get("cursor"), "c1");
  await calls[2].answer([item("BP-2")]);
  assert.deepEqual(skus(finder.getState()), ["BP-1", "BP-2"]);
});

test("a page that arrives after the text changed is ignored, and the new hits can be paged", async () => {
  const { finder, calls, search } = setUpFinder();
  await (await search("brake")).answer([item("BP-1")], "c1");
  finder.loadMore();
  const chain = await search("chain");
  assert.equal(calls[1].signal.aborted, true);
  assert.equal(finder.getState().loadingMore, false);

  await chain.answer([item("CH-1")], "c2");
  await calls[1].answer([item("BP-2")]);
  assert.deepEqual(skus(finder.getState()), ["CH-1"]);

  finder.loadMore();
  assert.equal(calls[3].params.get("cursor"), "c2");
});

test("a page that arrives after clearing or closing is ignored", async () => {
  for (const end of ["clear", "close"]) {
    const { finder, calls, search } = setUpFinder();
    await (await search("brake")).answer([item("BP-1")], "c1");
    finder.loadMore();
    finder[end]();
    const after = finder.getState();
    await calls[1].answer([item("BP-2")]);
    finder.loadMore();
    assert.equal(finder.getState(), after);
    assert.equal(calls.length, 2);
  }
});

test("loadMore does not disturb a search that is waiting or running", async () => {
  const { finder, timers, calls, search } = setUpFinder();
  await (await search("brake")).answer([item("BP-1")], "c1");
  finder.input("chain");
  finder.loadMore();
  timers.advance(TYPING_PAUSE_MS);
  finder.loadMore();
  assert.equal(calls.length, 2);
  await calls[1].answer([item("CH-1")]);
  assert.deepEqual(skus(finder.getState()), ["CH-1"]);
});

test("a recent search comes back with its loaded pages and goes on from there", async () => {
  const { finder, calls, search } = setUpFinder();
  await (await search("brake")).answer([item("BP-1")], "c1");
  finder.loadMore();
  await calls[1].answer([item("BP-2")], "c2");
  await (await search("chain")).answer([item("CH-1")], "c3");
  finder.input("brake");
  assert.deepEqual(skus(finder.getState()), ["BP-1", "BP-2"]);
  assert.equal(finder.getState().hasMore, true);
  finder.loadMore();
  assert.equal(calls[3].params.get("cursor"), "c2");
});
