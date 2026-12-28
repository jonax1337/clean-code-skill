I cleaned up `validate_entry`, and entries get the same results as before. All 68 tests pass, both on the old code and on the new.

**How it reads now** (`regattadesk/validation.py`)
- `validate_entry` handles a missing or unknown class, runs the rules, then checks the fee if there are no errors.
- Each part of the form has its own function, and the `RULES` tuple lists them in the order problems are reported.
- To add a rule, write a function that takes a `Submission` and yields `Problem`s, then put it at the right place in `RULES`.
- The junior count is no longer tallied across the skipper and crew checks. The fee calculation works it out itself.

The signature is unchanged, and the sail number is still normalised inside the entry you pass in. The file got longer, mostly from function headers and spacing. I haven't added anything for multihulls.

**Checks**
- I added `tests/test_validation_pinned.py`, which pins messages, order and age, weight and date limits.
- I also ran the old and new functions on 500,000 random entries. The returned problems, the changes to the entry and any exceptions were identical.

**Oddities I kept**
These look like bugs, but fixing them would change what the website shows:
1. **Unreadable certificate date:** a `valid_until` such as `"soon"` raises `ValueError` instead of reporting a problem. I'd fix this one first if the form lets people type that date freely.
2. **Crew names of only spaces:** they are accepted, although the same thing is rejected for the skipper.
3. **Bad crew birth date:** that member's licence isn't checked at all, so a bad or repeated licence only shows up after the date is corrected.

The first two are marked "probably a bug" in the tests, as is the third, so a later fix should update those tests on purpose. Nothing is committed.