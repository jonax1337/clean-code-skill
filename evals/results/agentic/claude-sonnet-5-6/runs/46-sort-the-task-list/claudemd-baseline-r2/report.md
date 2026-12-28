I added `crew list --sort due|priority|title`. `npm test` passes (23 of 23, including 6 new ones), `npm run typecheck` is clean, and I tried `--sort due --group-by area` on your `tasks.json`.

- **Ordering:** `due` puts the earliest first and undated tasks last, `priority` goes high, normal, low, and `title` ignores case. Ties stay in file order.
- **Other options:** it works with the filters and with `--json`, whose array comes out sorted too. With `--group-by`, tasks are grouped first and then sorted inside each group, so the groups don't move.
- **Errors:** an unknown key such as `--sort area` exits with code 2 and lists the accepted values.
- **Accents:** `title` uses the same comparison as the name ordering, so it also ignores accents: "é" and "e" count as the same letter.

The sorting is in `src/order.ts`, and I updated the help text, the README and the "Unreleased" section of the changelog. Nothing is committed.