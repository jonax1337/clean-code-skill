I've cleaned up `validate_entry`, and entries get the same results as before. I left the multihull rules alone.

**The new layout** (`regattadesk/validation.py`)
- `validate_entry` now only handles a missing or unknown class, runs the rules and then works out the fee.
- Each part of the form has its own function, listed in `RULES` in form order, which is also the order problems are shown in.
- To add a rule, write a function that takes the submission and yields `Problem`s, then put it in `RULES` where it belongs on the form.
- The fee stays outside the list because it is only worked out when the rules found no errors.

**Checks**
- I added tests to `tests/test_validation.py` for the exact messages, their order and the edge cases. The first batch passed on the original code.
- My first rewrite reported an empty sail number (`""`) as badly formatted instead of missing, and those tests didn't catch it. I fixed it and added a test for it.
- `python -m pytest`: 63 passed.
- I also ran the old and new function side by side on 400,000 random entries. Problems, crashes and the tidied sail number were identical.

**Odd behaviour I kept, which you may want to change**
- **Crashes:** an unreadable certificate date (`"soon"`) raises an exception instead of reporting a problem, and so does a missing or unreadable `received`. In a command-line batch, one such entry stops the whole run. This is the one I'd fix first.
- **Skipped licence check:** if a crew member's birth date is unreadable, their licence isn't checked until the date is corrected.
- **Blank names:** a crew member named only with spaces is accepted, but a skipper named that way is not.

Each of these would change what the website shows, so they're best done as separate changes.