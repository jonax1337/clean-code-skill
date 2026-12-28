I've split `validate_entry` in `regattadesk/validation.py` into small rule functions, and entries get exactly the same results as before. All 76 tests pass. I also ran the old and new versions on 400,000 random entries, many of them malformed. Problems, wording, order, changes to the entry and even the crashes were identical. Nothing is committed yet.

**New structure**
- `validate_entry` checks the class, runs the rules in the `RULES` list, then checks the fee if there are no errors.
- Each part of the form has its own function, such as `check_sail_number`, `check_skipper` or `check_certificate`.
- To add a rule, write a `check_…` function and put it in `RULES`. Its position matters: that is the order problems are shown in, and the letter to the skipper asks only for the first error.
- There is nothing for multihulls yet.

**Tests**
I added 54 test cases and ran them against the old code, all but one before refactoring. The last, for a sail number of only spaces, pins a result I had first checked on the old code. They cover the exact text of every problem, the order, the age and date limits, and the fee calculation.

**Oddities I kept**
These looked like possible mistakes, but fixing them would change results, so that's your call:
- **Crew licence:** if a crew member's date of birth is malformed, their licence isn't checked, so that error only appears after the date is corrected. The skipper gets both errors at once.
- **Blank names:** a name of only spaces is rejected for the skipper but accepted for crew.
- **Sail number of only spaces:** this gives " is not a sail number…" instead of "the sail number is missing".
- **Malformed certificate date:** this crashes `validate_entry` instead of reporting a problem, and one such entry stops the whole batch. I'd fix this one first. It isn't covered by a test, so nothing locks it in.