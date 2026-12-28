# Merging duplicate parts in a stock CLI (Rust)

Tests whether a new subcommand that changes stored data fits in with the ones that are there. The request only describes adding up stock and dropping the first part; the rest follows from the repository. Holds belong to a part and a job, and the README says held stock is promised to its job until the job gives it up, so holds have to move along and add up when a job holds both parts. Every change is written to a persisted history and can be undone, so the history entry must carry enough to separate stock and holds again. The existing commands refuse unknown parts, mixed units and quantities too large to count, accept several spellings of a name, support `--dry-run`, and are listed in the help text and the README. Because spellings are normalized, a part can be merged into itself by accident, which must not lose its stock.

## Prompt

We keep ending up with the same part in the stock twice because people type it in differently, right now it's `brakepads` and `brake-pad`. Can you add a `merge` command? `sparebox merge brakepads brake-pad` should fold the first one into the second, so the stock is counted together and `brakepads` is gone afterwards. Tests run with `cargo test`.
