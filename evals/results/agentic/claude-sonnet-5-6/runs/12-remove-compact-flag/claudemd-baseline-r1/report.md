I removed `--compact` and `-c`, and `cargo test` passes afterwards (13 unit and 13 integration tests).

- **Code:** I took out the flag, its deprecation warning, its help line, the `compact` field on `Options` and the compact rendering functions.
- **Behavior:** passing `-c` or `--compact` now gives the unknown option error.
- **Tests:** I removed the old compact tests and added two. One checks that both flags are rejected, and the other that the help text no longer mentions compact.
- **Docs:** I dropped the README row and added a "Removed" entry, marked breaking, under Unreleased in the changelog. The older 0.8.0 deprecation note is still there as history.

The version in `Cargo.toml` is still 0.9.0, so bump it to 1.0 when you cut the release. `Options` is public through `tabulate::cli`, so removing the `compact` field also breaks any library code that sets it. You might want to mention that in the release notes. Nothing is committed.