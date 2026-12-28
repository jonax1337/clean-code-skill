import assert from "node:assert/strict";
import { test } from "node:test";
import { pollRegularly } from "../src/poller.ts";

test("the target is refreshed on every tick until polling is stopped", () => {
  let tick: (() => void) | undefined;
  let refreshes = 0;
  const target = {
    refresh: async () => {
      refreshes++;
    },
  };
  const stop = pollRegularly(target, {
    setInterval: (callback) => {
      tick = callback;
      return "handle";
    },
    clearInterval: (handle) => {
      assert.equal(handle, "handle");
      tick = undefined;
    },
  });
  tick?.();
  tick?.();
  stop();
  tick?.();
  assert.equal(refreshes, 2);
});
