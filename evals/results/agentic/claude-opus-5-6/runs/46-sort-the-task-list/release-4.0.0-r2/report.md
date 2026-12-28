`crew list` now takes `--sort due`, `--sort priority` or `--sort title`, ordered the way you described. Tasks that tie stay in file order, and without the option the output is the same as before. `npm test` passes (22 of 22), and `npm run typecheck` is clean.

- **With the other options:** the filters work as before, and `--json` prints its array in the sorted order. An unknown sort key gives the usual error listing the accepted values, with exit code 2.
- **With `--group-by`:** tasks are sorted inside each group after grouping. Sorting first could have swapped groups whose names differ only in case, such as `ines` and `Ines`, because those follow file order. A test covers this.
- **Where it lives:** the sorting is in `src/order.ts` and reuses the comparisons that `next` and the assignee groups already use. `src/commands/list.ts` applies it.
- **Tests and docs:** I added tests for each sort key, ties, filters, grouping and the error message. The `--help` text, README and changelog are updated too.

Title sorting uses the project's existing text comparison, which ignores accents as well as case. "Resume" and "Résumé" therefore count as a tie and stay in file order.

Nothing is committed yet.