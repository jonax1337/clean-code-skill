I cleaned up `validate_entry` in `regattadesk/validation.py`, and it gives the same results as before. The multihull rules are untouched.

**How it reads now**
- `validate_entry` checks the class, runs a list of rules (`_RULES`) in form order, then looks at the fee if there are no errors.
- Each rule is a small `_check_...` function. To add one, write the function and put it in `_RULES` at the position where its message should appear.
- The junior count for the half fee is now worked out in the fee code, instead of being tallied while the other checks run.

**How I checked it**
- I added `tests/test_validation_behaviour.py`, which pins the messages, their order, the age, fee and weight limits, and some odd cases. It passed on the old code before I changed anything.
- `python -m pytest`: 73 passed with the new code.
- I also ran the old and new versions side by side on 300,000 random entries, covering all 23 problem codes. Results, exceptions and the rewritten sail number were identical in every case. That comparison was a one-off and isn't in the repo.

**Things that look wrong, kept as they are**

You may want to fix these separately, since each fix would change what entrants see:
- **Crashes instead of messages:** a malformed certificate date raises `ValueError`, and a missing `received` raises `KeyError`. The tests for these are named `test_known_bug_...`.
- **Blank crew names:** a crew member named `" "` passes, while a skipper with that name is rejected.
- **Hidden licence errors:** if a crew member's birth date is malformed, their licence isn't checked until the date is corrected.

**For the autumn:** if the multihull rules need new per-class settings, such as a limit only some classes have, add them as `BoatClass` fields with a default, as `max_crew_weight_kg` does. Existing `regatta.json` files will then still load.

Nothing is committed.