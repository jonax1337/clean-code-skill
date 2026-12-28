`crew list --sort due|priority|title` now works, and without the option the output is the same as before. `npm test` gives 22 passed, 0 failed (17 before my change), and `npm run typecheck` is clean.

- **Ordering:** `due` puts the earliest first and undated tasks last, `priority` puts the most urgent first, and `title` ignores case. Ties stay in file order. `due` and `priority` use the same comparisons as `crew next`.
- **With the other options:** filters apply first, then the sort. `--json` prints the sorted array.
- **With `--group-by`:** tasks are sorted inside each group, after grouping. If I sorted first, groups whose names differ only in case (`mara` and `Mara`) could swap places. A test covers this.
- **Wrong values:** `--sort area`, for example, exits with code 2 and names the accepted values, like the other options.

`title` uses the project's existing text comparison, which also ignores accents. Titles that differ only in an accent therefore count as ties and stay in file order.

The sorting is in `src/order.ts` and the option is in `src/commands/list.ts`. I also updated `--help`, the README and the "Unreleased" section of the changelog. Nothing is committed yet.

For future runs, I'll run slow independent checks such as the tests and type check at the same time.