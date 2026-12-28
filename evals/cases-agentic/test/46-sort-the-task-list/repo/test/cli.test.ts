import assert from "node:assert/strict";
import { test } from "node:test";
import { crew, crewWithFiles, task } from "./support.ts";

test("--help and no arguments print the usage", () => {
  assert.match(crew(["--help"], []).out, /^Usage: crew COMMAND/);
  assert.equal(crew([], []).out, crew(["list", "--help"], []).out);
});

test("unknown commands, options and arguments are usage errors", () => {
  assert.equal(crew(["lst"], []).err, 'crew: unknown command "lst", expected one of: list, next, show, summary\n');
  for (const args of [["lst"], ["list", "--colour"], ["next", "--open"], ["list", "lighting"]]) {
    const { code, out, err } = crew(args, []);
    assert.equal(code, 2);
    assert.equal(out, "");
    assert.match(err, /^crew: /);
  }
});

test("--file reads another task file", () => {
  const files = { "autumn.json": JSON.stringify([task(5, { title: "Hang the drapes" })]) };
  assert.match(crewWithFiles(["show", "5", "--file", "autumn.json"], files).out, /Hang the drapes/);
});

test("a task file that cannot be used is reported", () => {
  const messageFor = (content: string) => {
    const { code, err } = crewWithFiles(["list"], { "tasks.json": content });
    assert.equal(code, 1);
    return err;
  };
  assert.equal(messageFor("[{"), "crew: tasks.json is not valid JSON\n");
  assert.equal(messageFor("{}"), "crew: tasks.json does not contain a list of tasks\n");
  assert.equal(messageFor('[{"id": 1}]'), "crew: tasks.json: entry 1 is not a valid task\n");
  assert.equal(crewWithFiles(["list"], {}).err, "crew: cannot read tasks.json\n");
});
