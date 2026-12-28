import assert from "node:assert/strict";
import { test } from "node:test";
import { crew } from "./support.ts";

test("the help lists --sort", () => {
  assert.match(crew(["--help"]).out, /^\s+--sort\b/m);
});
