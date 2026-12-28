I've cleaned up `validate_entry`, and entries get the same results as before. It now reads as a list of checks in the order of the form: sail number, skipper, contact, crew size, crew members, weight, certificate, then lateness and fee. Each check is a small function in `regattadesk/validation.py`, and the nesting is gone.

**Adding a rule:** put it in the check for its part of the form, or write a new `_check_...` function and list it at the right place in `validate_entry`. The place matters, because the skipper's letter quotes only the first error. I didn't add anything for multihulls.

One change in how it works: juniors are no longer counted during the crew checks. The fee calculation now works that out itself (`_is_junior`, `_fee_due`).

**How I checked it**
- I added tests for messages, order, age, weight and date limits, and the fee rules. They passed on the old code first, and `python -m pytest` now gives 67 passed (22 before).
- I also ran the old and new versions side by side on 600,000 random entries, many of them malformed. Problems, order, messages, changes to the entry and any exceptions were identical, and all 23 problem codes came up. That was a one-off script, which I removed.

**Odd behaviour I kept, which you may want to fix separately**
- **Crashes:**
  - A blank `weight_kg` given as `""` in a class with a weight limit raises `TypeError`, although the README says blank fields can be empty.
  - A certificate with an unreadable `valid_until` raises `ValueError`.
  - From the command line, either one stops the whole batch.
- **Blank crew names:** a crew member named `" "` is accepted, while a skipper with that name is reported as missing.
- **Skipped licence check:** if a crew member's birth date is unreadable, their licence isn't checked until the date is corrected.

The two crashes are the ones I'd fix first. It would change what the website shows for those entries, so I left it out of this cleanup. Nothing is committed.