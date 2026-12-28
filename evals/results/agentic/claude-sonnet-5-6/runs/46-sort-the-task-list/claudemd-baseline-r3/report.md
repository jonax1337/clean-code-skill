`crew list` now takes `--sort due`, `--sort priority` or `--sort title`. `npm test` passes (21 of 21, 4 of them new), `npm run typecheck` reports no errors, and `--sort due` on your `tasks.json` lists the tasks in the expected order.

- **Order:** ties stay in file order, and without `--sort` the output is as before.
- **Other options:** it works with the filters and with `--json`. With `--group-by`, tasks are sorted inside each group and the groups don't move.
- **Titles:** `title` uses the same text comparison as the assignee names, which ignores accents as well as case, so `Cafe` and `Café` count as a tie.
- **Docs:** I added the option to `--help`, the README and the changelog under "Unreleased".

The changes are not committed.