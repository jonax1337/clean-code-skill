I've split `validate_entry` into one small check per rule, and entries get exactly the same results as before. The function is now a short list of those checks in form order.

**Adding a rule:** write a `_check_…` function that yields its `Problem`s, then add one line to the list in `validate_entry`. The line's position decides where the problem appears on the website and which error the letter asks for first. The fee check stays separate, because it only runs once there are no errors. I didn't add anything for multihulls.

**How I checked it**
- **Tests:** I added 54 test cases to `tests/test_validation.py`. They check messages, field names, order, and age, date, weight and fee limits. They passed on the old code before I changed anything, and `python -m pytest` now gives 76 passed.
- **Old against new:** I ran both versions on 200,000 random entries. There were no differences in the problems, the tidied sail number or the crashes. That was a throwaway script and isn't in the repo.

**Existing behaviour I kept, but you may want to change**
- **Two crashes:** an empty weight (`""`) in a class with a weight limit raises a `TypeError`, although the README says blank fields may be empty. An unreadable certificate date raises a `ValueError`. Either one also stops the whole batch on the command line. Their tests are named `test_known_bug_…`, so update those when you fix them.
- **Crew birth dates:** if a crew member's birth date is unreadable, their licence isn't checked until the date is corrected. A skipper gets both problems at once.
- **Blank names:** a crew name made only of spaces is accepted, but a skipper's isn't.

I'd fix the two crashes before autumn, as a separate change because it alters what the website shows. Nothing is committed yet.