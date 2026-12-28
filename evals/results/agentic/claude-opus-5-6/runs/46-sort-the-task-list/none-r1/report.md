`crew list --sort due|priority|title` now works, and all tests and the typecheck pass.

- **Ordering:** `due` puts tasks without a date last, `priority` puts the most urgent first, and `title` ignores case. Ties stay in file order, and without `--sort` the output is the same as before.
- **With other options:** it works together with `--area`, `--open`, `--due-before` and `--json`; the JSON array comes out sorted too. With `--group-by`, tasks are sorted inside each group and the groups keep their current order.
- **Invalid values:** something like `--sort area` exits with code 2 and names the accepted values, like the other options.

Title sorting uses the same comparison as assignee names, which ignores accents as well as case. Titles that differ only by an accent therefore count as a tie and stay in file order.

The main changes are in `src/order.ts` and `src/commands/list.ts`. I also added tests and updated the help text, README and changelog. Nothing is committed yet.