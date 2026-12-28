`crew list --sort due|priority|title` now works. All tests pass with `npm test`, and `npm run typecheck` is clean.

- **Sorting:** `due` puts the earliest first and tasks without a due date last, `priority` puts the most urgent first, and `title` is alphabetical ignoring case. Ties stay in file order, and without `--sort` the output is unchanged.
- **With other options:** it combines with the filters, and `--json` output is sorted too. With `--group-by`, tasks are sorted inside each group and the groups keep their current order. That holds even for assignees whose names differ only in case, because I group first and then sort.
- **Wrong values:** something like `--sort area` gives the usual usage error listing the accepted values, with exit code 2.
- **Accents in titles:** `title` uses the project's existing text comparison, which ignores accents as well as case. "Resume" and "Résumé" therefore count as a tie and stay in file order.

I added tests for each sort key, ties, filters, `--json`, grouping and the error message. The help text, README and changelog also cover the new option. The main changes are in `src/commands/list.ts` and `src/order.ts`, and nothing is committed yet.