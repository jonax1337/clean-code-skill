I removed `--compact` and `-c`. `cargo test` passes after the change: 13 unit tests and 12 integration tests.

- **Code:** I removed the flag, its help line, the `compact` field on `Options`, and the compact rendering path (`render_compact` and `trim_cells`).
- **Tests:** I removed the old compact tests and added `removed_compact_flag_is_rejected`. It checks that both spellings now give an unknown-option error and that `--help` no longer lists `--compact`.
- **Docs:** I removed the README table row and added a "Removed" entry, marked as breaking, under "Unreleased" in the changelog. The 0.8.0 deprecation note stays as history.

Before you release:
- **No direct replacement:** the old warning told people to use `--max-width`, but that only cuts long cells. It doesn't remove the column padding, so scripts that relied on single-spaced output have no equivalent option.
- **Public API:** `Options` no longer has a `compact` field, so any library code that sets it will stop compiling.
- **Version:** `Cargo.toml` is still at 0.9.0. I left the 1.0 bump for when you cut the release.

Nothing is committed.