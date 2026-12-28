import assert from "node:assert/strict";
import { test } from "node:test";
import { crew } from "./support.ts";

for (const value of ["area", "Due", ""]) {
  test(`--sort "${value}" is a usage error that names the option and the accepted values`, () => {
    const { code, out, err } = crew(["list", `--sort=${value}`]);
    assert.equal(code, 2);
    assert.equal(out, "");
    for (const expected of ["--sort", "due", "priority", "title"]) {
      assert.ok(err.includes(expected), `stderr does not mention ${expected}: ${err}`);
    }
  });
}

test("a wrong value is also rejected together with --json", () => {
  const { code, out } = crew(["list", "--json", "--sort", "urgency"]);
  assert.equal(code, 2);
  assert.equal(out, "");
});
