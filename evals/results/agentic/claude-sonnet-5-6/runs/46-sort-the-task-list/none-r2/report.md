`crew list` now takes `--sort due`, `--sort priority` or `--sort title`. `npm test` passes (22 tests, including 5 new ones) and `npm run typecheck` reports no errors.

- **Order:** `due` puts the earliest date first and undated tasks last, `priority` goes from high to low, and `title` ignores case. Ties stay in file order, and without `--sort` the output is as before.
- **Other options:** it works with the filters and `--json`. With `--group-by`, it sorts inside each group and the groups stay where they were. `--json` output is still one flat list, sorted as a whole.
- **Accented titles:** `title` sorting also ignores accents, so "Cafe" and "Café" count as a tie. It uses the same comparison that already orders crew names.

The sorting is in `src/order.ts`, reusing the due date and priority comparisons that `crew next` uses, and the option is wired up in `src/commands/list.ts`. I also updated the help text, the README and the "Unreleased" section of the changelog. Nothing is committed.