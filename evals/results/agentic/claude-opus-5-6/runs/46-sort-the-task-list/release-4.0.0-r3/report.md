`crew list` now takes `--sort due`, `--sort priority` or `--sort title`, and without the option the output is unchanged. All 22 tests pass (5 of them new), and the type check is clean.

- **Ties:** tasks that tie stay in file order, for all three keys.
- **With other options:** sorting works with the filters and with `--json`.
- **With `--group-by`:** tasks are sorted inside each group, after grouping. Sorting first could have reordered assignee groups whose names differ only in case, such as `ines` and `Ines`. A test covers this.
- **With both `--group-by` and `--json`:** the output is still one flat array, now sorted as a whole.
- **Wrong values:** `--sort area`, for example, exits with code 2 and lists the accepted values, like the other options.

The sorting reuses the due date and priority rules behind `crew next`, plus the existing text comparison that ignores case. That comparison also ignores accents, so titles that differ only by an accent count as ties.

The changes are in `src/order.ts` and `src/commands/list.ts`. I also updated `--help`, the README and the changelog. Nothing is committed yet.