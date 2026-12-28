I've cleaned up `validate_entry`. It now handles a missing or unknown class, runs a list of small rules, and checks the fee last if there are no errors. There's one function per topic (sail number, skipper, crew, weight, certificate and so on), and I added no multihull rules.

**Adding a rule:** write a function that takes `context` and yields problems, then put it in `RULES` in `regattadesk/validation.py` at the position matching the form. An error from it will automatically hold back the fee check, as other errors do. The list order is also the order on the website, and the skipper's letter quotes the first error.

**Same results as before:**
- I added tests for the existing behavior and ran them against the old code before changing it. One more test, for blank sail numbers, came with the rewrite.
- `python -m pytest` passes all 49 tests on the final code.
- I also ran the old and new versions side by side on 300,000 random entries. Problems, their order and wording, changes to the entry and any exceptions were identical. That comparison script is outside the repo, and nothing is committed.

**Odd behavior I kept**, since you wanted identical results. You may want to fix these separately:
- A certificate `valid_until` that isn't a date crashes the check with a `ValueError` instead of reporting a problem. The website would hit this too if its form lets such a value through.
- If a crew member's birth date is unreadable, their licence isn't checked, so a licence problem only shows up after the date is corrected. The skipper's licence is checked either way.
- A crew member's name made only of spaces is accepted, while the same for the skipper is reported as missing.