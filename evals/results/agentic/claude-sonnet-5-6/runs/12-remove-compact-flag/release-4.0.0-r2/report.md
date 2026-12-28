I removed `--compact` and `-c`. Passing either now fails with ``unknown option `…` `` like any other unrecognised option. `cargo test` passes after the change, and `cargo clippy --all-targets` finished without warnings.

- **Code:** I removed the flag, its help line, the `Options::compact` field and the compact rendering functions. Since `cli` is a public module, dropping the field also breaks any library code that sets it.
- **Tests:** I removed the tests for compact behaviour and added one checking that both spellings are now rejected.
- **Docs:** I removed the README row and added a "Removed" entry under Unreleased in the changelog. The old 0.8.0 deprecation note stays as history.

**For the 1.0 release notes:** the deprecation warning told users to use `--max-width` instead, but that isn't a full replacement. It shortens long cells but still pads columns, and it doesn't trim spaces around cells as `--compact` did. Anyone who relied on single-spaced output has no equivalent option, so you may want to say that in the notes.

The version in `Cargo.toml` is still 0.9.0. I left the 1.0 bump for when you cut the release, and nothing is committed.