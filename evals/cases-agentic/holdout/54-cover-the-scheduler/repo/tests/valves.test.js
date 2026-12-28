import assert from "node:assert/strict";
import { test } from "node:test";
import { water } from "../src/valves.js";
import { FakeClock } from "./support/fake-clock.js";

function recordingBoard() {
  const commands = [];
  return {
    commands,
    setValve: async (valve, open) => {
      commands.push(`${open ? "open" : "close"} ${valve}`);
    },
  };
}

test("water keeps the valve open for the duration", async () => {
  const clock = new FakeClock();
  const board = recordingBoard();
  const watering = water(board, 2, 40_000, clock);

  await clock.advance(39_999);
  assert.deepEqual(board.commands, ["open 2"]);

  await clock.advance(1);
  await watering;
  assert.deepEqual(board.commands, ["open 2", "close 2"]);
});

test("water fails when the valve cannot be opened", async () => {
  const board = {
    setValve: async () => {
      throw new Error("stuck");
    },
  };
  await assert.rejects(water(board, 2, 40_000, new FakeClock()), /stuck/);
});
