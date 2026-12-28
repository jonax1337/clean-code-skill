`crew list` now takes `--sort due`, `--sort priority` or `--sort title`. All 23 tests and the type check pass, and with the `src` changes stashed, the six new tests and the extended usage-error test fail.

- **Behavior:** ties stay in file order, and without `--sort` the output is as before. It works with the filters and with `--json`, which then prints the array in sorted order.
- **Grouping:** each group is sorted after the tasks are grouped, so the groups can't move. Sorting first could have swapped two assignee groups whose names differ only in case, such as `Ines` and `ines`.
- **Errors:** any other value, such as `--sort area`, exits with code 2 and lists the three accepted ones.
- **Docs:** I updated the README, the `--help` text and the changelog.

Title sorting uses the same comparison the project already uses for names, which has two effects you might notice:
- Accents are ignored as well as case, so `cafe` and `café` tie.
- Numbers are compared character by character, so `Cue 10` comes before `Cue 2`. If your titles are numbered like that, I can make the title sort compare the numbers by value.