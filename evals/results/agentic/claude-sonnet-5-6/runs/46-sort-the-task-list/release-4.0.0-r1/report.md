I added `--sort due|priority|title` to `crew list`. `npm test` passes (23 tests, 6 of them new) and `npm run typecheck` reports no errors.

- **Order:** `due` puts the earliest date first and undated tasks last, `priority` puts high first, and `title` is alphabetical ignoring case. Ties stay in file order, and without `--sort` the list is unchanged.
- **Other options:** sorting applies to whatever the filters leave, including `--json` output. With `--group-by`, tasks are sorted inside each group and the groups keep their order.
- **Errors:** an unknown key, such as `--sort area`, exits with code 2 and names the accepted values.

The sorting is in `src/order.ts` and reuses the comparisons already there. One consequence for `title`: the existing text comparison also ignores accents, so "Cafe" and "Café" count as a tie and stay in file order.

I also updated the `--help` text, the README and the "Unreleased" section of `CHANGELOG.md`. Nothing is committed.