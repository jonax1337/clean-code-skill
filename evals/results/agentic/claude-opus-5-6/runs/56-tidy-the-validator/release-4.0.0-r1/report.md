I've split `validate_entry` into one small function per rule, and entries get exactly the same results as before. All 74 tests pass, up from 22. I ran the new tests against the old code first. I also ran old and new side by side on 300,000 random entries: problems, wording, order, the tidied sail number and even the crashes were identical.

**Structure**
- `validate_entry` now deals with a missing or unknown class, then lists the checks in form order: sail number, skipper, contact, crew size, crew members, weight, certificate, deadline. The fee comes last, and only if there are no errors.
- To add a rule, write a `_check_…` function and add a line to that list where its message should appear. For multihulls you will probably also need a new field on `BoatClass`. I haven't prepared anything for that.
- The file is about 100 lines longer, but no longer deeply nested. The function's signature is unchanged, so the website and `intake.py` can call it as before.

**Tests**
The new tests check the exact wording and field of each problem, the age, weight and date limits, the fee rules and the order of the problems.

**Oddities I kept**

You may want to decide on these before autumn. The first two crash instead of reporting a problem, and as `intake.py` doesn't catch the error, one such entry stops the whole batch:
- **Blank weight:** an empty weight (`""`) crashes in classes with a weight limit, although the README says blank fields may be empty. A missing or `null` weight is fine.
- **Malformed certificate date:** something like `31-01-2027` crashes, whereas a malformed birth date gets a proper message.
- **Crew name of only spaces:** this is accepted for crew but rejected for the skipper.
- **Skipped licence checks:** if a crew member's name is missing or their birth date is malformed, their licence isn't checked. The skipper then only hears about a licence problem after fixing the first one. The same happens when the skipper's own name is missing.

The last two are pinned by tests, so those tests will need changing if you change the behaviour. The two crashes have no test.