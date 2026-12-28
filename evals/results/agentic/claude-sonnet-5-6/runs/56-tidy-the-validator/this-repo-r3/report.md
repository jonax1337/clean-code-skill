I've cleaned up `validate_entry`, and entries get the same results as before. I left the multihull rules for later.

**What changed** (`regattadesk/validation.py`)
- `validate_entry` now just handles a missing or unknown class, runs the rules, then checks the fee.
- Each rule is its own small function, listed in `RULES` in the order the website shows the problems.
- To add a rule, write a function that takes a `Boat` (the entry plus its class and regatta) and yields problems, then add it to `RULES`.
- The fee check stays outside that list, because it only runs once there are no errors.
- The signature, the messages and the tidying of the sail number in the entry are all as before. The file is longer than it was, but each rule can be read on its own.

**How I checked it**
- I added tests to `tests/test_validation.py` and ran them on the old code first, where they all passed. `python -m pytest` now gives 68 passed.
- I also ran the old and new code side by side on 500,000 random entries and 200,000 nearly valid ones. Problems, their order, changes to the entry and any exceptions matched.
- The first comparison caught a mistake in my rewrite: a sail number of only spaces got a different message. I fixed it, and a test covers it.

**Odd behavior I kept, which you may want to change later**
- **Crashes on bad dates:** a malformed certificate `valid_until` or `received` date raises an exception, while a malformed birth date gets a proper message. A missing `received` raises too. If the form can send these, the website will hit that error.
- **Blank crew names:** a crew member named `"  "` is accepted, but a skipper with that name is not.
- **Hidden licence problems:** if a crew member's birth date is malformed, their licence isn't checked until the date is fixed.