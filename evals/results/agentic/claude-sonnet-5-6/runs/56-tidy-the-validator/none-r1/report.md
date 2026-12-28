I've cleaned up `validate_entry` in `regattadesk/validation.py`, and entries get the same results as before. I didn't add any multihull rules, and nothing is committed.

**How it reads now**
- `validate_entry` checks the class, runs the list of rules in `RULES`, then works out the fee if there are no errors.
- Each part of the form has its own short function: sail number, skipper, contact, crew, weight, certificate, deadline.
- To add a rule, you write a function and add it to `RULES`. Its place in the list sets where its message appears, and so which error a skipper's letter asks about first.
- The fee stays outside the list because it has to run last. The junior discount is now worked out there instead of being counted along the way.

**How I checked it**
- I added `tests/test_validation_pinned.py`, which pins the exact messages, their order and the edge cases. It passed on the old code first, and all 63 tests (old and new) pass on the new code.
- I also ran the old and new versions side by side on 400,000 random entries. They matched on the problems returned, the rewritten sail number and any exception raised.

**Odd behaviour I kept**

These look like bugs, but fixing them would change results, so they're your call:
1. **A badly written certificate date crashes the check.** A `valid_until` such as `"soon"` raises `ValueError` instead of reporting a problem, and on the command line that stops the whole batch. I'd fix this one first, if the form can send such a value.
2. **A bad crew birth date hides licence problems.** That member's licence isn't checked until the date is corrected. The skipper's licence is checked either way.
3. **A crew name of only spaces is accepted.** The same thing for the skipper is reported as a missing name.

The tests pin the first two and the crew-name case, so if you fix any of them, update the matching test along with it.