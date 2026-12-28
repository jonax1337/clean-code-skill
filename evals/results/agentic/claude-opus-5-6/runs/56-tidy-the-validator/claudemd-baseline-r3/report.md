I've split `validate_entry` into one small function per part of the form, and entries get the same results as before. All 64 tests pass (22 existing, 42 new).

**Structure:** `validate_entry` now deals with a missing or unknown class, then lists the checks in form order: sail number, skipper, contact, crew size, crew members, weight, certificate, deadline. The fee is still checked last, and only if there are no errors. To add a rule, write a `_check_…` function that yields `Problem`s and put it in that list. Its position matters, because the letter to the skipper quotes the first error. I haven't added any multihull rules.

**How I checked that results are unchanged:**
- **Tests:** I wrote the new tests against the old code first, where they all passed. They cover exact messages, order, age and deadline limits, fees and shared licences.
- **Comparison:** I ran the old and new versions on 300,000 random entries. The problems, the changes to the entry and any crashes were identical. The script was temporary and isn't in the repo.

Along the way, these checks caught a mistake of mine with sail numbers made up only of spaces, which I fixed before the final run.

**Existing oddities:** I kept these, but you may want to decide on them before autumn:
- **Unreadable certificate date:** it crashes the check with a `ValueError` instead of reporting a problem. In a batch, that stops the whole run.
- **Name of only spaces:** this is refused for the skipper but accepted for crew.
- **Crew member with an unreadable birth date:** their licence isn't checked until the date is fixed, so they may get a second correction request. The skipper gets both problems at once.
- **Sail number of only spaces:** the message starts with a blank (" is not a sail number, …") instead of saying the number is missing.

The changes are in `regattadesk/validation.py` and `tests/test_validation.py`, not committed yet.