I removed `--compact` and `-c`. `cargo test` passes and `cargo clippy --all-targets` finishes without warnings.

- **Code:** the flag, its warning, the help line, the `compact` field and the compact rendering are gone.
- **Tests:** I removed the tests for compact output and added one checking that both spellings are now rejected.
- **Docs:** I removed the README row and added a "Removed" entry under Unreleased in the changelog. The 0.8.0 entry stays as history.

Before you release:

- **What users will see:** scripts that still pass the flag now fail with ``tabulate: unknown option `-c` `` and exit code 2.
- **No exact replacement:** the old warning pointed to `--max-width`, but that only cuts long cells and doesn't remove padding. Compact mode also trimmed spaces around cells, which no remaining option does.
- **Public API:** `Options` is reachable through the public `cli` module, so removing its `compact` field also breaks any library code that uses it.
- **Version:** `Cargo.toml` still says 0.9.0. I left the bump to 1.0 for your release step.