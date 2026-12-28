`--compact` and `-c` are gone. Using either one now fails with ``unknown option `--compact` `` (or `` `-c` ``), like any other unrecognised flag. After the change, `cargo test` passes: 13 unit tests and 12 integration tests, with no compiler warnings.

- **Code:** I removed the flag, its deprecation warning and its help line from `src/cli.rs`, and the compact rendering code from `src/render.rs`. The public `Options::compact` field went too, so any library code that sets it will stop compiling.
- **Tests:** I deleted the six tests that covered compact behaviour, since they would no longer apply. A new one, `removed_compact_flag_is_rejected`, checks that both spellings are refused.
- **Docs:** The option is out of the README table, and the changelog has a "Removed" entry under Unreleased that points to `--max-width`. I left the 0.8.0 deprecation note as history.

The version in `Cargo.toml` is still 0.9.0, so this needs to ship with the bump to 1.0. Nothing is committed yet.

`--max-width` isn't an exact replacement: it cuts long cells but still pads the columns. Anyone relying on single-space output has no equivalent flag now, which may be worth mentioning in the release notes.