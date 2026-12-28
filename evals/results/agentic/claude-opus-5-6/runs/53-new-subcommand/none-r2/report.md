I've added `sparebox merge <part> <into>`, and all tests pass, including new ones for merging and undoing a merge. For your case:

```console
$ sparebox merge brakepads brake-pad
merged 5 pcs of brakepads into brake-pad
```

- **Stock:** the quantities are added together, and `brakepads` is gone from the list.
- **Holds:** anything a job had on hold of `brakepads` is now on hold of `brake-pad`. If the job already had some `brake-pad` on hold, the two add up.
- **Undo, history and dry run:** a merge shows up in the history. `undo` separates the two parts again, holds included. You can preview a merge with `sparebox --dry-run merge brakepads brake-pad`.

These merges are refused and change nothing:
- **The two parts have different units**, such as metres and pieces.
- **Either part doesn't exist.** This means a typo in the second name can't create yet another part, but you also can't use `merge` to rename a part.
- **Both names are the same part**, such as `brake-pad` and `Brake_Pad`.

**Things to know:**
- `merge` doesn't remember the old spelling, so `sparebox add brakepads 3` would create `brakepads` again, and you'd have to merge again.
- Once a data file has a merge in its history, older versions of sparebox can't read it, so update every computer that uses the file.

I also added the command to the help text and the README. Nothing is committed yet.