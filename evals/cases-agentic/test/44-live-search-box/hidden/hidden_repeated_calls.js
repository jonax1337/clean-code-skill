import assert from "node:assert/strict";
import { test } from "node:test";
import { assertShows, settle, setUp } from "./hidden_support.js";

test("a burst of calls loads one page, and the next burst the next one", async () => {
  const { finder, requests, show, replyAll } = setUp({ brake: [["B1"], ["B2"], ["B3"]] });
  await show("brake");
  for (const expected of [["B1", "B2"], ["B1", "B2", "B3"]]) {
    const before = requests.length;
    finder.loadMore();
    finder.loadMore();
    await settle();
    finder.loadMore();
    await settle();
    assert.equal(requests.length, before + 1);
    await replyAll();
    assertShows(finder, expected, { hasMore: expected.length < 3 });
  }
});
