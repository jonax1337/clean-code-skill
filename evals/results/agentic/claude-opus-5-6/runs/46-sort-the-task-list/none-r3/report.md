`crew list --sort due|priority|title` now works, and all tests and the typecheck pass.

- **Order:** it sorts the way you described for each key, and ties stay in file order. Without `--sort`, the output is the same as before.
- **With filters and `--json`:** `--sort` works with all of them, and the JSON array comes out sorted too.
- **With `--group-by`:** tasks are sorted inside each group after grouping. Sorting first could have reordered assignee groups whose names differ only in case, such as "Mara" and "mara".
- **Invalid values:** something like `--sort area` gives the usual error listing the accepted values, with exit code 2.
- **Accents in titles:** title sorting uses the project's existing text comparison, which ignores accents as well as case. "Resume" and "Résumé" therefore count as a tie.

The main changes are in `src/order.ts` and `src/commands/list.ts`. I also added tests and updated `--help`, the README and the changelog. Nothing is committed yet.