import assert from "node:assert/strict";
import { test } from "node:test";
import { assertShows, settle, setUp } from "./hidden_support.js";

const CATALOGUE = { brake: [["B1"], ["B2"], ["B3"]], chain: [["C1"], ["C2"]], bell: [["L1"]] };
const ALL_BRAKES = ["B1", "B2", "B3"];

// Whether a recalled search shows its first page or every page loaded before is left open. Either way the list has no
// gaps, and loading on completes it.
for (const other of ["chain", "bell"]) {
  for (const loaded of [0, 1, 2]) {
    test(`back from "${other}", a search with ${loaded} more pages loaded can be completed`, async () => {
      const { finder, requests, refused, show, startPage, loadToTheEnd } = setUp(CATALOGUE);
      await show("brake");
      for (let page = 0; page < loaded; page += 1) {
        await (await startPage()).reply();
      }
      await show(other);
      const sent = requests.length;
      await show("brake");
      assert.equal(requests.length, sent, "a recent search is shown without a request");
      const shown = finder.getState().parts.length;
      assert.ok(shown >= 1);
      assertShows(finder, ALL_BRAKES.slice(0, shown), { hasMore: shown < ALL_BRAKES.length });
      await loadToTheEnd();
      assertShows(finder, ALL_BRAKES, { hasMore: false });
      assert.deepEqual(refused, []);
    });
  }
}

test("a page left behind does not disturb the same search when it is recalled", async () => {
  const { finder, refused, show, startPage, loadToTheEnd } = setUp(CATALOGUE);
  await show("brake");
  const left = await startPage();
  finder.input("chain");
  finder.input("brake");
  await settle();
  assertShows(finder, ["B1"], { hasMore: true });
  const page = await startPage();
  await left.reply();
  await page.reply();
  await loadToTheEnd();
  assertShows(finder, ALL_BRAKES, { hasMore: false });
  assert.deepEqual(refused, []);
});
