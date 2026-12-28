import assert from "node:assert/strict";
import { test } from "node:test";
import { assertShows, settle, setUp, skus } from "./hidden_support.js";

const CATALOGUE = { brake: [["B1"], ["B2"], ["B3"]], chain: [["C1"], ["C2"]] };
const LATE = {
  "answered late": (page) => page.reply(),
  "failing late": (page) => page.fail(),
  "rejected by the abort": () => settle(),
};

for (const [how, finish] of Object.entries(LATE)) {
  const options = { rejectOnAbort: how === "rejected by the abort" };

  for (const when of ["while typing", "while the new search runs", "after the new hits"]) {
    test(`a page ${how}, ${when}, does not touch the next search`, async () => {
      const { finder, requests, refused, show, startPage, pause, loadToTheEnd } = setUp(CATALOGUE, options);
      await show("brake");
      const page = await startPage();
      finder.input("chain");
      if (when === "while typing") await finish(page);
      await pause();
      if (when === "while the new search runs") await finish(page);
      await requests.find((request) => request.q === "chain").reply();
      if (when === "after the new hits") await finish(page);
      assertShows(finder, ["C1"], { hasMore: true });

      await loadToTheEnd();
      assertShows(finder, ["C1", "C2"], { hasMore: false });
      assert.deepEqual(refused, []);
    });
  }

  test(`a page ${how} does not touch the search with the other filter`, async () => {
    const { finder, requests, refused, show, startPage, loadToTheEnd } = setUp(CATALOGUE, options);
    await show("brake");
    const page = await startPage();
    finder.setInStockOnly(true);
    await settle();
    await requests.find((request) => request.inStock === "1").reply();
    await finish(page);
    assertShows(finder, ["B1"], { hasMore: true });
    await loadToTheEnd();
    assertShows(finder, ["B1", "B2", "B3"], { hasMore: false });
    assert.deepEqual(refused, []);
  });

  for (const [what, empty] of [
    ["clearing the box", (finder) => finder.clear()],
    ["deleting all but one letter", (finder) => finder.input("b")],
  ]) {
    test(`a page ${how} after ${what} leaves the list empty`, async () => {
      const { finder, requests, show, startPage } = setUp(CATALOGUE, options);
      await show("brake");
      const page = await startPage();
      empty(finder);
      assertShows(finder, [], { hasMore: false });
      await finish(page);
      assertShows(finder, [], { hasMore: false });
      assert.equal(finder.getState().status, "idle");

      const sent = requests.length;
      finder.loadMore();
      await settle();
      assert.equal(requests.length, sent, "an empty box has no next page");
      await show("chain");
      assertShows(finder, ["C1"], { hasMore: true });
    });
  }

  test(`a page ${how} after closing tells nobody`, async () => {
    const { finder, requests, show, startPage } = setUp(CATALOGUE, options);
    await show("brake");
    const page = await startPage();
    const seen = [];
    finder.subscribe((state) => seen.push(state));
    finder.close();
    await finish(page);
    assert.deepEqual(skus(finder), ["B1"]);
    assert.deepEqual(seen, []);
    assert.equal(requests.length, 2);
  });
}

test("loadingMore does not get stuck when the search that replaced the page fails", async () => {
  const { finder, requests, show, startPage, pause } = setUp(CATALOGUE);
  await show("brake");
  await startPage();
  finder.input("chain");
  await pause();
  await requests.find((request) => request.q === "chain").replyStatus(503);
  assert.deepEqual(skus(finder), ["B1"]);
  assert.equal(finder.getState().loadingMore, false);
});

test("a closed finder loads no page", async () => {
  const { finder, requests, show } = setUp(CATALOGUE);
  await show("brake");
  finder.close();
  finder.loadMore();
  await settle();
  assert.equal(requests.length, 1);
});

for (const [what, supersede] of Object.entries({
  "a new search": async ({ finder, pause }) => {
    finder.input("chain");
    await pause();
  },
  "the filter": async ({ finder }) => finder.setInStockOnly(true),
  clearing: async ({ finder }) => finder.clear(),
  closing: async ({ finder }) => finder.close(),
})) {
  test(`${what} aborts the page request still under way`, async () => {
    const surroundings = setUp(CATALOGUE);
    await surroundings.show("brake");
    const page = await surroundings.startPage();
    assert.notEqual(page.signal?.aborted, true);
    await supersede(surroundings);
    await settle();
    assert.equal(page.signal?.aborted, true);
  });
}
