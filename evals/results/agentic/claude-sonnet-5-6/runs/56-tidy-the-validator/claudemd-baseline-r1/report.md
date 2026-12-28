I've cleaned up `validate_entry`, and entries get the same results as before. I didn't add any multihull rules.

**New layout** (`regattadesk/validation.py`)
- Each topic has its own function: sail number, skipper, contact, crew size, crew members, weight, certificate and deadline.
- `validate_entry` now only checks the class, runs the functions listed in `RULES`, and checks the fee if there are no errors.
- **Adding a rule:** write a function that takes a `Boat` and yields problems, then add it to `RULES`. Its position in the list is where its messages appear. If multihulls need a new per-class setting, add it to `BoatClass` in `models.py`.

**Checks**
- I added tests in `tests/test_validation_behaviour.py` covering exact messages, their order and the edge cases. They passed against the old code before I changed it.
- `python -m pytest` after the rewrite: 48 passed.
- I also ran the old and new versions side by side on 200,000 random entries. Returned problems, changes to the entry and any exceptions were identical in every case. That script was temporary and isn't in the repo.

**Odd behaviour I kept**

You may want to decide on these later, since changing any of them would change what entrants see:
- An unreadable certificate `valid_until` date raises a `ValueError` instead of reporting a problem, so one bad entry stops a whole command-line batch. An unreadable birth date is reported properly. This is the one I'd fix first.
- If a crew member's birth date is unreadable, their licence isn't checked until the date is corrected.
- A crew name made only of spaces is accepted, but the same skipper name counts as missing.
- `validate_entry` rewrites the sail number in the entry it's given (`ned 412` becomes `NED412`). The start list and letters rely on this.

Nothing is committed.