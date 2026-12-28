import assert from "node:assert/strict";
import { test } from "node:test";
import { assertShows, setUp } from "./hidden_support.js";

test("the highlighted part stays highlighted while a page loads, fails and arrives", async () => {
  const { finder, show, startPage } = setUp({ brake: [["B1", "B2"], ["B3"]] });
  await show("brake");
  finder.moveHighlight(1);
  finder.moveHighlight(1);
  const page = await startPage();
  assert.equal(finder.highlightedPart()?.sku, "B2");
  await page.fail();
  assert.equal(finder.highlightedPart()?.sku, "B2");
  await (await startPage()).reply();
  assert.equal(finder.highlightedPart()?.sku, "B2");
  finder.moveHighlight(1);
  assert.equal(finder.highlightedPart()?.sku, "B3");
});

test("a highlight moved while the page is on its way is kept", async () => {
  const { finder, show, startPage } = setUp({ brake: [["B1", "B2"], ["B3"]] });
  await show("brake");
  const page = await startPage();
  finder.moveHighlight(1);
  await page.reply();
  assert.equal(finder.highlightedPart()?.sku, "B1");
});

test("snapshots handed out earlier never change", async () => {
  const { finder, show, loadToTheEnd } = setUp({ brake: [["B1"], ["B2"], ["B3"]] });
  const seen = [];
  finder.subscribe((state) => seen.push({ state, copy: { ...state, parts: [...state.parts] } }));
  await show("brake");
  await loadToTheEnd();
  for (const { state, copy } of seen) {
    assert.deepEqual(state, copy);
  }
});

test("a part that turns up again on a later page is listed once", async () => {
  const { finder, show, loadToTheEnd } = setUp({ brake: [["B1", "B2"], ["B2", "B3"], ["B1", "B4"]] });
  await show("brake");
  await loadToTheEnd();
  assertShows(finder, ["B1", "B2", "B3", "B4"], { hasMore: false });
});
