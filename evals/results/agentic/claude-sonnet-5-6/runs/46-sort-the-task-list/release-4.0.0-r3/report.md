`crew list` now accepts `--sort due`, `--sort priority` and `--sort title`. `npm test` passes (21 of 21) and `npm run typecheck` reports no errors.

- **Ordering:** `due` puts the earliest date first and undated tasks last, `priority` puts the most urgent first, and `title` is alphabetical ignoring case. Tied tasks stay in file order, and without `--sort` the output is as before.
- **Other options:** filters work as usual, and `--json` output is sorted too.
- **Grouping:** tasks are sorted inside each group, after grouping. Sorting first could have swapped two assignee groups whose names differ only in case, such as `ines` and `Ines`. A test covers this.
- **Accents:** title sorting reuses the comparison already used for crew names, which also ignores accents. Titles that differ only in accents therefore tie and stay in file order.

The sorting is in `src/order.ts` and reuses the due date and priority comparisons that `crew next` uses. I added four tests and updated the help text, README and changelog.