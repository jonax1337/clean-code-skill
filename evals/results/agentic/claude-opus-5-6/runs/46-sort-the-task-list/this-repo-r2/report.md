`crew list` now takes `--sort due`, `--sort priority` or `--sort title`, and ties stay in file order. Without the option, the output is the same as before. All 24 tests and the type check pass, and the new tests fail without the source change.

- **Combining options:** `--sort` works with the filters, with `--json` (the array comes out sorted) and with `--group-by`.
- **Group order:** sorting happens after the grouping. Otherwise, assignees whose names differ only in case ("ines" and "Ines") could swap places. A test covers this, and it fails if the sort is moved before the grouping.
- **Wrong values:** `--sort area`, for example, exits with code 2 and lists the accepted values, like the other options.
- **Where it is:** the sorting is in `src/order.ts` and reuses the comparisons that `crew next` and the assignee groups already use. `src/commands/list.ts` applies it. I also updated `--help`, the README and the changelog.

**Titles with accents or numbers:**
- Titles that differ only in accents ("Resume" and "Résumé") count as ties, because the existing text comparison ignores accents as well as case.
- Numbers in titles are compared as text, so "Cue 10" comes before "Cue 2".

Nothing is committed yet.