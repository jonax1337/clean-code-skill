I've split `validate_entry` into one short function per rule group, and entries get exactly the same results as before. All 83 tests pass, 61 of them new; I wrote those first and they passed on the old code too.

I also ran 400,000 random entries, many of them deliberately broken, through the old and new versions. Problems, texts, order, crashes and the tidied sail number were identical every time.

**Adding a rule:** `validate_entry` now deals with a missing or unknown class, then lists the checks in form order: sail number, skipper, contact, crew size, crew members, weight, certificate and deadline. The fee comes last, once there are no errors. For the multihull rules, write a `_check_…` function and add it to that list where its problems should appear. I haven't added anything for multihulls yet.

**Oddities I kept, now covered by tests:**
- A name of only spaces is refused for the skipper but accepted for crew.
- If the date of birth is malformed, the skipper's licence is still checked, but a crew member's isn't.
- A licence used twice goes unnoticed if its first holder has no name, or is a crew member with a malformed date of birth.
- The sail number is tidied in the entry itself, but only when the class is known.

**Existing problem, not fixed:** a malformed certificate date, or a missing or malformed `received` date, crashes the check instead of reporting a problem. On the command line, one such entry stops the whole batch. The certificate date is the likelier one, as the form fills in `received` itself. Do you want that reported like a malformed date of birth? It would change what the website shows, so I left it and didn't write a test for it.

**Not done:** I wanted to break rules on purpose in throwaway copies to confirm the new tests catch it, but permission for that command was denied. The same command would have deleted my scratch files, so `validation_original.py`, `rd_old.py` and `rd_diff.py` are still in your temp folder, outside the repo, and can be deleted. Nothing is committed.