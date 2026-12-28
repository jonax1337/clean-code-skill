`crew list --sort` now takes `due`, `priority` or `title`. All tests pass with `npm test`, including three new ones and an added check for rejected values. The type check is clean too.

- **Order:** `due` puts the earliest date first and undated tasks last, `priority` puts the most urgent first, and `title` ignores case. Ties stay in file order, and without `--sort` the output is the same as before.
- **With `--group-by`:** tasks are sorted inside each group, and the groups stay where they are now. I sort after grouping because crew members whose names differ only in case (`mara` and `Mara`) are ordered by who comes first in the file. Sorting first could have swapped those groups, so there is a test for it.
- **With the other options:** it works with the filters, and `--json` output is sorted as well.
- **Invalid values:** anything else, such as `--sort area`, gives the usual error listing the accepted values, with exit code 2.
- **Accents in titles:** `title` uses the same text comparison as the assignee groups, which ignores accents as well as case. Titles that differ only by an accent therefore count as ties.

The sorting itself is in `src/order.ts` and is used from `src/commands/list.ts`. I also updated `--help`, the README and the changelog. Nothing is committed yet.