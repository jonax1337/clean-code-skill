import assert from "node:assert/strict";
import { test } from "node:test";
import { panelLines } from "../src/index.js";

const PARTS = [
  { sku: "BP-1", name: "Brake pad", priceCents: 1290, stock: 14 },
  { sku: "BP-2", name: "Brake disc", priceCents: 3405, stock: 2 },
  { sku: "BP-3", name: "Brake lever", priceCents: 900, stock: 0 },
];

function state(overrides) {
  return { query: "brake", status: "ready", parts: [], highlighted: -1, error: null, ...overrides };
}

test("one line per part, with the highlighted one marked", () => {
  assert.deepEqual(panelLines(state({ parts: PARTS, highlighted: 1 })), [
    "  BP-1  Brake pad  EUR 12.90  in stock",
    "> BP-2  Brake disc  EUR 34.05  only 2 left",
    "  BP-3  Brake lever  EUR 9.00  out of stock",
  ]);
});

test("a search without hits says so", () => {
  assert.deepEqual(panelLines(state({ query: "brakke " })), ['No parts found for "brakke".']);
});

test("a running or failed search is reported below the hits", () => {
  const parts = PARTS.slice(0, 1);
  const line = "  BP-1  Brake pad  EUR 12.90  in stock";
  assert.deepEqual(panelLines(state({ parts, status: "loading" })), [line, "Searching..."]);
  assert.deepEqual(panelLines(state({ parts, status: "failed", error: "No luck." })), [line, "No luck."]);
});
