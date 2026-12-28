`--compact` and `-c` are gone. Passing either one now fails with ``unknown option `--compact` `` (or `` `-c` ``) and exit code 2. `cargo test` passes (13 unit, 12 integration) and clippy reports no warnings. Nothing is committed yet.

- **Code:** I removed the flag, its deprecation warning, the `Options.compact` field, the help line, and the rendering code only it used. `Options` is public in `tabulate::cli`, so any library user who sets `compact` will get a compile error.
- **Docs:** the option is out of the README table, and the changelog has a "Removed" entry under Unreleased. I left the 0.8.0 deprecation note as history.
- **Tests:** I deleted the six tests that covered compact output, since that behavior no longer exists. One new test checks that both spellings are rejected.

**Before you release:**
- **Version:** `Cargo.toml` still says 0.9.0. I didn't bump it, so this needs to ship as 1.0.
- **Migration advice:** the changelog points people to `--max-width`, as the deprecation notice did, but it isn't a like-for-like replacement. It cuts long cells and still pads columns, whereas `--compact` trimmed cells and joined them with single spaces. Scripts that parse the compact output will need adjusting.