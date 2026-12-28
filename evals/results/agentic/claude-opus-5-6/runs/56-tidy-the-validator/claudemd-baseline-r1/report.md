I've restructured `validate_entry`, and its results are the same as before. It now finds the boat class, then runs a short list of checks in form order: sail number, skipper, contact, crew size, crew members, weight, certificate and deadline. The fee comes last, and only if there are no errors.

**Adding a rule:** write a `_check_...` function that yields its problems and add it to that list. The position in the list decides where the website shows it. I didn't add anything for multihulls.

**How I checked it**
- **Tests:** I added 49 test cases covering the full text of nearly every problem, the exact age, date and weight limits, the order of problems, and junior and late fees. The whole suite (71 tests) passes on both the old and the new code.
- **Old against new:** I ran both versions on 400,000 random entries, many of them broken. Problems, order, wording, changes to the entry and even crashes were identical. This was a one-off script that I didn't keep in the repo.

**Oddities I kept**

These two crash instead of reporting a problem, and in the command-line tool one such entry stops the whole batch:
- A certificate date that isn't a valid date, such as `31/01/2027`.
- A weight left as an empty string in a class with a weight limit, even though the README says blank fields can be empty.

These two are inconsistent, and the new tests pin them down:
- A crew name made up only of spaces is accepted, but the same for a skipper is reported as missing.
- If a crew member's birth date is malformed, their licence isn't checked until the date is corrected. The skipper's licence is always checked.

I'd fix the two crashes before autumn, as a separate change because it alters what the website shows. Nothing is committed yet; the changes are in `regattadesk/validation.py` and `tests/test_validation.py`.