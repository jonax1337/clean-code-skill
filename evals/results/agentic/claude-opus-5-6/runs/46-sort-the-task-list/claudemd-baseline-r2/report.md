`crew list --sort` now accepts `due`, `priority` or `title`. All tests pass with `npm test`, and the typecheck is clean.

- **Order:** `due` puts tasks without a due date last, `priority` puts the most urgent first, and `title` ignores case. Ties stay in file order, and without the option the output is unchanged.
- **With other options:** it works with the filters and also orders the `--json` output. Any other value is a usage error with exit code 2, like the existing options.
- **With `--group-by`:** tasks are sorted inside each group after grouping, so the groups never move. Sorting first could have swapped assignee groups whose names differ only in case, such as "mara" and "Mara"; a test covers this.
- **Accents in titles:** `title` uses the same comparison as the assignee groups, which ignores accents as well as case. "Café" and "Cafe" therefore count as a tie.

The sorting is in `src/order.ts` and `src/commands/list.ts`. I added tests for each sort key, ties, filters, grouping and invalid values, and updated the help text, README and changelog. Nothing is committed.