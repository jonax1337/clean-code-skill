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
