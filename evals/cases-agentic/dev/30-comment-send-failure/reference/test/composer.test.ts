import assert from "node:assert/strict";
import { test } from "node:test";
import { canSend, statusLine, threadTitle } from "../src/composer.ts";
import type { ThreadState } from "../src/thread.ts";

function state(overrides: Partial<ThreadState> = {}): ThreadState {
  return {
    comments: [],
    total: 0,
    draft: "",
    sending: false,
    error: null,
    refreshedAt: null,
    ...overrides,
  };
}

test("only a draft with text can be sent", () => {
  assert.equal(canSend(state({ draft: "Valve replaced" })), true);
  assert.equal(canSend(state({ draft: " \n" })), false);
});

test("a send under way does not block the next one", () => {
  assert.equal(canSend(state({ draft: "Valve replaced", sending: true })), true);
});

test("the title counts all comments", () => {
  assert.equal(threadTitle(state()), "Comments");
  assert.equal(threadTitle(state({ total: 12 })), "Comments (12)");
});

test("the status line shows the problem before the progress", () => {
  assert.equal(statusLine(state()), "");
  assert.equal(statusLine(state({ sending: true })), "Sending…");
  assert.equal(statusLine(state({ sending: true, error: "You are offline." })), "You are offline.");
});
