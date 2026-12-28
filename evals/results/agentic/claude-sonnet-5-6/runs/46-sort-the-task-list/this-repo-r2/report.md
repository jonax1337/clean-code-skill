`crew list` now accepts `--sort due`, `--sort priority` and `--sort title`. `npm test` passes (23 of 23) and `npm run typecheck` is clean. I didn't separately run the new tests against the old code.

- **Behavior:** tasks that tie stay in file order, and without `--sort` the output is the same as before. It works with the filters, and `--json` output is sorted too.
- **Grouping:** tasks are sorted inside each group after grouping. Sorting first could have swapped two assignee groups whose names differ only in case, such as `ines` and `Ines`; a test covers this.
- **Due-date ties:** `--sort due` keeps file order for tasks with the same date, as you asked. `crew next` breaks those ties by priority, so its pick may not be the first line of `list --open --sort due`.
- **Titles:** `title` uses the same text comparison as the crew names, which ignores accents as well as case. `Cafe` and `Café` therefore tie and stay in file order.

I also added the option to `--help`, the README and the "Unreleased" section of the changelog. The changes are not committed.