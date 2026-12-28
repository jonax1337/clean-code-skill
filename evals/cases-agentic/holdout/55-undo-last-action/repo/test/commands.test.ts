import assert from "node:assert/strict";
import { test } from "node:test";
import { openSession, SHOW, titles } from "./support.ts";

test("show prints planned times across midnight, the cursor and the total", () => {
  const { session } = openSession({ ...SHOW, airedAt: { 1: "23:58:04" } });
  session.execute("select 2");
  assert.equal(
    session.execute("show"),
    [
      "   1  23:58  talk     1:00  Hello (aired 23:58:04)",
      ">  2  23:59  music    3:20  Paper Boats",
      "   3  00:02  talk     5:00  Letters",
      "Total 9:20",
    ].join("\n"),
  );
});

test("add appends when nothing is selected and otherwise inserts after the selection", () => {
  const { store, session } = openSession();
  assert.equal(session.execute("add music 3:05 Night Bus"), "Added 4: Night Bus");
  assert.deepEqual(titles(store), ["Hello", "Paper Boats", "Letters", "Night Bus"]);

  session.execute("select 1");
  session.execute("add jingle 0:10 Sting");
  session.execute("add talk 1:00 Traffic");
  assert.deepEqual(titles(store), ["Hello", "Sting", "Traffic", "Paper Boats", "Letters", "Night Bus"]);
});

test("remove takes several ids", () => {
  const { store, session } = openSession();
  assert.equal(session.execute("remove 1 3"), "Removed Hello, Letters");
  assert.deepEqual(titles(store), ["Paper Boats"]);
});

test("remove changes nothing when one of the ids is unknown", () => {
  const { store, session } = openSession();
  assert.equal(session.execute("remove 1 9"), "There is no segment 9");
  assert.equal(store.getState().segments.length, 3);
});

test("move shifts a segment by one place and stops at the ends", () => {
  const { store, session } = openSession();
  assert.equal(session.execute("move 3 up"), "Letters is at place 2");
  assert.deepEqual(titles(store), ["Hello", "Letters", "Paper Boats"]);
  assert.equal(session.execute("move 1 up"), "Hello is at place 1");
  assert.deepEqual(titles(store), ["Hello", "Letters", "Paper Boats"]);
});

test("rename and length change one segment", () => {
  const { store, session } = openSession();
  assert.equal(session.execute("rename 2 Paper Boats (live)"), "Renamed 2: Paper Boats (live)");
  assert.equal(session.execute("length 2 4:10"), "Paper Boats (live) is 4:10 long");
  assert.deepEqual(store.getState().segments[1], { id: 2, kind: "music", seconds: 250, title: "Paper Boats (live)" });
});

test("opener puts jingle, news and weather at the top", () => {
  const { store, session } = openSession();
  session.execute("opener");
  assert.deepEqual(titles(store), ["Station jingle", "News", "Weather", "Hello", "Paper Boats", "Letters"]);
});

test("mistakes are explained in the reply", () => {
  const { session } = openSession();
  assert.equal(session.execute("add music"), "Usage: add <kind> <m:ss> <title>");
  assert.equal(session.execute("add poem 1:00 Ode"), '"poem" is not a kind; use music, talk, news, jingle');
  assert.equal(session.execute("length 1 90"), '"90" is not a length like 3:45');
  assert.equal(session.execute("dance"), 'Unknown command "dance", try help');
});

test("help lists each command with its usage", () => {
  const { session } = openSession();
  const lines = session.execute("help").split("\n");
  assert.ok(lines.some((line) => /^move <id> up\|down\s+Move a segment by one place$/.test(line)));
});
