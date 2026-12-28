import assert from "node:assert/strict";
import { test } from "node:test";
import { createShopfloor } from "../src/shopfloor.ts";
import { FakeErp, gloves, pottingSoil } from "./fake-erp.ts";

test("a label shows the name, the prices and the codes", async () => {
  const { labels } = createShopfloor(new FakeErp(pottingSoil()));
  assert.equal(
    await labels.printLabel("so-2200"),
    "Potting soil 40 l\n8.00\nfrom 3: 7.00\nfrom 10: 6.00\nSO-2200 | 4006001022001",
  );
});

test("a markdown lowers every price on the label", async () => {
  const { labels } = createShopfloor(new FakeErp(pottingSoil()));
  assert.equal(
    await labels.printLabel("SO-2200", { markdownPercent: 25 }),
    "Potting soil 40 l\n6.00\nfrom 3: 5.25\nfrom 10: 4.50\nSO-2200 | 4006001022001",
  );
});

test("a sheet has the labels in shelf order with cut marks between them", async () => {
  const { labels } = createShopfloor(new FakeErp(gloves(), pottingSoil()));
  const sheet = await labels.printSheet(["SO-2200", "GL-1040"]);
  assert.deepEqual(
    sheet.split("\n---\n").map((label) => label.split("\n")[0]),
    ["Potting soil 40 l", "Rose gloves"],
  );
});
