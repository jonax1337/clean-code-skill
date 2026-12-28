I added `sparebox merge <from> <into>`, and `cargo test` passes, including the new tests. I haven't run it on your real stock, so to fix the current duplicate:

```console
sparebox --dry-run merge brakepads brake-pad   # preview
sparebox merge brakepads brake-pad
```

- **Stock and holds:** both move to `brake-pad`. If a job had holds on both parts, they're added together. `brakepads` is then gone from the list.
- **Undo:** `sparebox undo` splits the two parts again, with each job's holds back where they were.
- **Refused merges:** nothing changes if either part doesn't exist, the units differ (say `m` and `pcs`), both names mean the same part, or the total is too large to count.
- **History:** earlier lines still say `brakepads`, since that's what was typed at the time.

I also updated the help text and README.

Two things to watch:
- If someone types `add brakepads` again later, it creates a new part, because `merge` doesn't remember the old name as an alias. If the same misspellings keep coming back, aliases would be a possible next step.
- Once you've merged, the data file has a new kind of line that an older `sparebox` build can't read. If it's installed on more than one computer, update them all.