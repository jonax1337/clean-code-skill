I removed `--compact` and `-c`. `cargo test` passes (13 unit and 12 CLI tests) and `cargo clippy --all-targets` finished cleanly.

- **Code:** the flag, its deprecation warning, the `Options::compact` field, the compact renderer and its help line are gone.
- **Behavior:** both spellings now fail like any other unknown option (``tabulate: unknown option `-c` ``, exit code 2).
- **Tests:** I removed the tests for compact output and added one checking that both spellings are rejected.
- **Docs:** I dropped the README row and added a "Removed" entry under Unreleased in the changelog. The older 0.8.0 deprecation note is unchanged.

Before you release:

- **No exact replacement:** `--max-width`, which the old warning suggested, only cuts long cells. Output stays padded, and spaces around cells are no longer trimmed, which only `--compact` did.
- **Library users:** `cli::Options` is public, so removing its `compact` field also breaks any Rust code that sets or reads it.
- **Version:** `Cargo.toml` still says 0.9.0. I left the bump to 1.0 for your release step.