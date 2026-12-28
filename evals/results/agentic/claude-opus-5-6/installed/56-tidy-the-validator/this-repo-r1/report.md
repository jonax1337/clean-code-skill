I've split `validate_entry` into one short function per part of the form, and entries get exactly the same results as before. All 100 tests pass (22 before, 78 new).

**New structure** (`regattadesk/validation.py`)
- `validate_entry` deals with a missing or unknown class, then lists the checks in form order: sail number, skipper, contact, crew, weight, certificate and deadline. The fee check runs only if there are no errors.
- To add a rule, write a `_check_…` function that yields `Problem`s and add one line to that list. Its place in the list matters, because the letter to the skipper asks for the first error only.
- There are no multihull rules or hooks for them yet.

**How I checked it**
- **Tests:** I wrote the new tests against the old code first. They cover the messages, order, exact limits and blank values.
- **Old against new:** I ran both versions on 300,000 random entries, many of them broken. Problems, exceptions and changes to the entry itself were all identical.
- **Deliberate mistakes:** I broke the new code in seven ways, such as `>` to `>=` or the wrong day for an age. The tests caught each one.

**Oddities I kept**

You may want to decide on these before autumn:
- A malformed certificate date raises an exception instead of reporting a problem. So does a missing or malformed `received`. In the command line tool, one such entry stops the whole batch.
- A malformed birth date hides licence problems for a crew member, but not for the skipper. A crew member then only hears about the licence after correcting the date.
- A crew name made only of spaces is accepted, while the same name for a skipper is rejected.
- `validate_entry` tidies the sail number in the entry it is given (`ned 412` becomes `NED412`). The start list relies on this, so I noted it in the docstring.

The first three are pinned by tests, except a malformed `received`, which only the random comparison covered. If you change one on purpose, its test will fail and need updating. Nothing is committed yet.