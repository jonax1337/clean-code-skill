`crew list` now takes `--sort due`, `--sort priority` or `--sort title`. `npm test` passes (24 tests, 0 failures) and `npm run typecheck` reports no errors.

- **Ordering:** `due` puts the earliest date first and undated tasks last, `priority` puts the most urgent first, and `title` ignores case. Ties stay in file order, and output without `--sort` is unchanged.
- **Other options:** it works with the filters and with `--json`. With `--group-by`, it sorts inside each group. I group first and sort afterwards, so the groups can't change places, even with names that differ only in case, such as `Ines` and `ines`.
- **Accents:** `title` also treats letters that differ only by accent (`e` and `é`) as equal, because it uses the same text comparison as the crew names.

The sorting is in `src/order.ts`, reusing the comparisons `crew next` already uses, and `src/commands/list.ts` applies it. I added tests to `test/list.test.ts` and updated the help text, README and changelog.