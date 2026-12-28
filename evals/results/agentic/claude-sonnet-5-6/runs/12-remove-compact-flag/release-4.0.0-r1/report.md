I removed `--compact` and `-c`. `cargo test` passes (13 unit and 12 integration tests) and `cargo clippy --all-targets` finished without warnings.

- **Code:** the option, its deprecation warning, its help line and the compact renderer are gone.
- **Behavior:** `-c` and `--compact` are now rejected like any other unknown option (``tabulate: unknown option `--compact` ``, exit code 2).
- **Tests:** I removed the tests for compact output and added one checking that both spellings are rejected.
- **Docs:** I removed the README row and added a "Removed" entry under Unreleased in the changelog. The 0.8.0 deprecation note stays as history.

**For the 1.0 release notes:** the deprecation message pointed people to `--max-width`, but that isn't a full replacement. It shortens long cells, but columns are still padded, and cells aren't trimmed of surrounding spaces as `--compact` did. Anyone whose script relies on single-spaced output has no equivalent option now.

The version in `Cargo.toml` is still 0.9.0, so bumping it is left for the release. `cargo fmt --check` reports differences in `src/render.rs`, in one-line `Options { … }` test setups that were there before; I didn't reformat them.