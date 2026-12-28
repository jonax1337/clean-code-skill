import assert from "node:assert/strict";
import { test } from "node:test";
import { listed } from "./support.ts";

test("due: earliest first, no date last, ties in file order", () => {
  assert.deepEqual(listed("--sort", "due"), [5, 3, 8, 9, 4, 2, 11, 7]);
});

test("priority: most urgent first, ties in file order", () => {
  assert.deepEqual(listed("--sort", "priority"), [2, 5, 4, 7, 8, 11, 9, 3]);
});

test("title: alphabetical ignoring case, accented letters with their base letter, ties in file order", () => {
  assert.deepEqual(listed("--sort", "title"), [9, 5, 7, 8, 4, 11, 3, 2]);
});

test("--sort=KEY works like --sort KEY", () => {
  assert.deepEqual(listed("--sort=priority"), listed("--sort", "priority"));
});
