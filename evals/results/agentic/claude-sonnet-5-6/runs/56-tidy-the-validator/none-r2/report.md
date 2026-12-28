I've cleaned up `validate_entry` in `regattadesk/validation.py`, and entries get the same results as before. I didn't add anything for multihulls.

**What it looks like now**
- `validate_entry` is a few lines: check the class, run the rules, then check the fee if there are no errors.
- Each topic (sail number, skipper, contact, crew, weight, certificate, deadline) has its own short function, without the deep nesting.
- To add a rule, write a function that yields its problems and put it in the `RULES` list. The position in the list matters, because it sets the display order and which error the skipper's letter asks about.
- The fee check stays outside the list, since it has to run last and only on entries without errors.

**How I checked it**
- I added 20 test cases, covering exact messages, their order and the edge cases. They passed on the old code first, and all 42 tests pass on the new code.
- I also ran the old and new functions side by side on a million generated entries, half random and half nearly valid. Problems, changes made to the entry and any exceptions were identical.

**Odd behaviour I kept**

You wanted identical results, so these are unchanged, but you may want to fix some later:
- **Unreadable certificate date:** something like `"soon"` in `valid_until` raises an exception instead of reporting a problem, on a class that needs a certificate. The website would get that exception if the form lets such a value through.
- **Blank crew name:** a crew name of `" "` is accepted, while the same for the skipper counts as missing.
- **Bad crew birth date:** that person's licence isn't checked until the date is corrected, so the skipper may get a second round of corrections.

The changes aren't committed.