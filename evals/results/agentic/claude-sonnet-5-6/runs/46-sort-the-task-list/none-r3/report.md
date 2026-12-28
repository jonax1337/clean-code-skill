`crew list` now takes `--sort due`, `--sort priority` or `--sort title`. `npm test` passes (21 tests, including 4 new ones) and `npm run typecheck` reports no errors.

- **Ties and defaults:** tasks that tie stay in file order, and without `--sort` the output is as before.
- **Other options:** it works with the filters. With `--group-by` it sorts inside each group and leaves the group order alone. `--json` output comes out sorted too.
- **Titles:** sorting uses the project's existing text comparison, which ignores accents as well as case, so "e" and "é" count as the same letter.
- **Docs:** I added the option to `--help`, the README and the "Unreleased" section of the changelog.

The main change is `sortTasks` in `src/order.ts`, which reuses the due date and priority ordering that `crew next` already uses. Nothing is committed.