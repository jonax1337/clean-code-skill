`crew list` now takes `--sort due`, `--sort priority` or `--sort title`, ordered as you described. Ties stay in file order, and output without the option is unchanged. All tests pass, including the new ones for sorting, and so does the typecheck.

- **With other options:** it works with the filters, and `--json` output is sorted too. An unknown sort key gives the usual error listing the accepted values, with exit code 2.
- **With `--group-by`:** tasks are sorted inside each group after the groups are formed. Sorting first could have swapped groups whose names differ only in case, such as "mara" and "Mara".
- **Titles with accents:** `--sort title` uses the same text comparison as the assignee names, so it ignores accents as well as case. "Resume" and "Résumé" count as a tie and stay in file order.

The sorting is in `src/order.ts` and the option in `src/commands/list.ts`. I also updated the `--help` text, the README and the changelog. Nothing is committed yet.