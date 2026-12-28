`crew list` now takes `--sort due`, `--sort priority` or `--sort title`, and ties stay in file order. After the last edit, `npm test` passed all 23 tests, including the six new ones, and `npm run typecheck` reported no errors. I also ran `--sort due --group-by area` on your `tasks.json`; groups kept their order and each was sorted inside.

- **With other options:** it works with the filters, and `--json` output is sorted too.
- **Grouping:** sorting happens inside each group after the groups are formed. Sorting first could have swapped two assignee groups whose names differ only in case, such as `mara` and `Mara`.
- **Titles:** `title` uses the same comparison the project already uses for assignee names. It ignores accents as well as case, so `Cafe` and `Café` tie and stay in file order.

I also updated the help text, the README and the "Unreleased" section of the changelog. The main change is in `src/order.ts` and `src/commands/list.ts`. Nothing is committed.