import assert from "node:assert/strict";
import { test } from "node:test";
import { panelLines } from "../src/index.js";
import { assertShows, setUp, skus } from "./hidden_support.js";

const FAILURES = {
  "a 503": (page) => page.replyStatus(503),
  "a lost connection": (page) => page.fail(),
};

for (const [what, fail] of Object.entries(FAILURES)) {
  test(`${what} keeps the hits, is reported, and the page can be tried again`, async () => {
    const { finder, refused, show, startPage } = setUp({ brake: [["B1"], ["B2"], ["B3"]] });
    await show("brake");
    await (await startPage()).reply();
    const failed = await startPage();
    await fail(failed);
    const state = finder.getState();
    assert.deepEqual(skus(finder), ["B1", "B2"]);
    assert.equal(state.loadingMore, false);
    assert.equal(state.hasMore, true);
    assert.ok(typeof state.error === "string" && state.error !== "", "the state says what went wrong");

    const retry = await startPage();
    assert.equal(retry.cursor, failed.cursor);
    assert.equal(finder.getState().error, null, "a new attempt clears the error");
    assert.ok(
      panelLines(finder.getState()).every((line) => typeof line === "string"),
      "the panel can draw the new attempt: `failed` goes together with an error",
    );
    await retry.reply();
    assertShows(finder, ["B1", "B2", "B3"], { hasMore: false });
    assert.deepEqual(refused, []);
  });
}
