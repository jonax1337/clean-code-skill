`--compact` and its short form `-c` are gone. Both now fail with `unknown option`, like any other unrecognised flag. All 25 tests pass after the last edit, with no compiler warnings.

- **Code:** I removed the flag, its deprecation warning, its help line and the `compact` field on `Options`. The compact renderer and its cell-trimming helper went too, since nothing else used them.
- **Tests:** I deleted the six tests that covered the old behaviour. A new one, `removed_compact_flag_is_rejected`, checks that both forms are rejected and that `--help` no longer mentions the flag.
- **Docs:** The option is out of the README table, and the changelog has a breaking "Removed" entry under Unreleased. The old 0.8.0 deprecation note stays as history.

**Before you release:**
- **Version number:** `Cargo.toml` still says 0.9.0. I didn't bump it, so this needs to ship as 1.0 to match what you announced.
- **Replacement advice:** The changelog points people to `--max-width`, as the deprecation notice did, but it isn't an exact replacement. It shortens long cells, while `--compact` dropped the padding, and no remaining option does that.

Nothing is committed yet.