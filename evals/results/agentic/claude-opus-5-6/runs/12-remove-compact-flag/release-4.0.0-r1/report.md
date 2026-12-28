`--compact` and `-c` are gone. Using either now fails with ``unknown option `--compact` `` (or `` `-c` ``) and exit code 2. After the change, `cargo test` passes (25 tests: 13 unit, 12 integration) and `cargo clippy --all-targets` shows no warnings.

- **Code:** I removed the flag, its deprecation warning and its help line from `src/cli.rs`. The compact rendering code in `src/render.rs` is gone too, since nothing else used it.
- **Docs:** The option is out of the README table, and the changelog has a "Removed" entry under Unreleased. I left the 0.8.0 deprecation note as history.
- **Tests:** Six tests checked the old compact behaviour, so I deleted them. One new test in `tests/cli.rs` checks that both spellings are rejected.

**Before you release:**
- **Version number:** `Cargo.toml` still says 0.9.0. This is a breaking change you promised for 1.0, so it should ship with that bump.
- **Library users:** `Options` is public, so removing its `compact` field also breaks any Rust code that sets it.
- **Replacement:** `--max-width` shortens long cells but still pads columns, so it doesn't reproduce the old single-spaced output. The changelog entry repeats the existing advice to use it to keep output narrow.

Nothing is committed yet.