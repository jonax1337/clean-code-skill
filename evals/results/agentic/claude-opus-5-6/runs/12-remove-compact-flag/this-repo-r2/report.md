`--compact` and its short form `-c` are gone. Both now fail like any other unknown option: ``tabulate: unknown option `-c` ``, exit code 2. All 25 tests pass and clippy is clean. Nothing is committed yet.

- **Code:** I removed the flag, its deprecation warning, the public `Options.compact` field, and the rendering code only it used.
- **Docs:** The flag is out of the help text and the README. The changelog has a "Removed" entry under Unreleased, and the old 0.8.0 deprecation note stays as history.
- **Tests:** I deleted the five tests that checked compact output, since that behaviour no longer exists. A new test checks that both spellings are rejected, and I confirmed it fails against the old code.

**Before you release:**
- **Version:** `Cargo.toml` still says 0.9.0. I didn't bump it, so this needs to ship as 1.0 to match what you announced.
- **Replacement advice:** `--max-width` isn't a like-for-like replacement. It cuts long cells, while `--compact` trimmed cells and joined them with single spaces without cutting anything. The changelog repeats the advice from the deprecation notice, so you may want to reword it if people relied on the unpadded output.