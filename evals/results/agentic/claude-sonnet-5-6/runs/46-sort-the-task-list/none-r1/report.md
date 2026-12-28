I added `--sort due|priority|title` to `crew list`. `npm test` passes (22 tests, including 5 new ones for sorting) and `npm run typecheck` is clean.

- **Order:** `due` is earliest first with undated tasks last, `priority` is most urgent first, and `title` ignores case. Ties stay in file order, and without `--sort` the output is the same as before.
- **Other options:** it works with the filters. With `--group-by` it sorts inside each group and leaves the group order alone. It also applies to `--json` output.
- **Accents:** `title` uses the same comparison the project already uses for names, so it ignores accents as well as case. "Café" and "Cafe" count as a tie and stay in file order.

The sorting itself is in `src/order.ts` and reuses the date and priority ordering that `crew next` uses. I also updated the `--help` text, the README and the "Unreleased" section of the changelog. Nothing is committed.