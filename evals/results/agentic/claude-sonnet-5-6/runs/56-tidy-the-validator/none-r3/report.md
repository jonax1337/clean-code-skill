I've cleaned up `validate_entry`, and entries get the same results as before. I haven't added any multihull rules, and nothing is committed.

**What it looks like now** (`regattadesk/validation.py`)
- Each topic is its own short function: sail number, skipper, contact, crew size, crew members, weight, certificate and deadline.
- `RULES` lists them in the order of the form. For a new rule, you write a function and add it to that list.
- The fee check stays outside the list, because it only runs once there are no errors. It now works out the junior discount itself instead of relying on a counter filled by earlier checks.

**How I checked it**
- I added tests for the exact messages, their order and the edge cases. They passed on the old code first, and all 54 tests pass on the new code.
- I also ran the old and new versions on 300,000 random entries, producing all 23 problem codes. The problems returned, any exception raised and the changes made to the entry were identical.

**Odd behaviour I kept**, since you wanted the same results. You may want to fix these separately:
1. **Unreadable crew birth date:** that person's licence isn't checked at all, so a bad or missing licence only shows up after the date is corrected. For the skipper, both are checked.
2. **Unreadable certificate expiry date:** `validate_entry` raises an exception instead of reporting a problem. On the command line that would stop the whole batch, and on the website it depends on how the caller handles it. A missing or unreadable `received` does the same, though the form fills that in itself.
3. **Blank crew names:** a crew name of only spaces is accepted, while the same for the skipper counts as missing.

The tests pin down the first and the certificate and unreadable `received` cases of the second, so fixing those means updating the matching test on purpose.