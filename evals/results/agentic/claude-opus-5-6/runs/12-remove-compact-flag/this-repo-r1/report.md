`--compact` and `-c` are gone. Using either now fails with ``tabulate: unknown option `-c` `` (or `--compact`) and exit code 2, like any other unknown option. `cargo test` passes (25 tests) and `cargo clippy --all-targets` is clean. Nothing is committed.

- **Code:** I removed the flag, its deprecation warning and the help line from `src/cli.rs`, and the compact rendering with its trimming helper from `src/render.rs`.
- **Tests:** Six tests covered the compact output itself, so I deleted them. One new test in `tests/cli.rs` checks that both spellings are rejected.
- **Docs:** The option is out of the README table. The changelog has a "Removed" entry under Unreleased, and I left the 0.8.0 deprecation note as history.

**Before you release:**
- **Version number:** `Cargo.toml` still says 0.9.0. I didn't bump it, but this removal should ship as 1.0.0, as announced.
- **Replacement advice:** The changelog points users to `--max-width`, as the old warning did, but it isn't an equivalent. It shortens long cells, while `--compact` dropped the padding and trimmed whitespace. No remaining option does that, so you may want to mention it in the release notes.