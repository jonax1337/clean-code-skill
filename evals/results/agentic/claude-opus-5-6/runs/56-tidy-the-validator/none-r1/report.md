`validate_entry` is now a short function that lists the rules in the order the website shows them, and entries get exactly the same results as before. The full test suite passes. I also ran the old and new versions side by side on 300,000 random entries, valid and broken. Problems, messages, order, crashes and the tidied-up sail number were identical every time.

**Structure:** each rule group is its own small function, such as `_check_skipper`, `_check_crew_weight` or `_check_certificate`. To add a rule, write a `_check_…` function and put it in the list where its problems should appear. The fee check stays separate at the end, because it only runs when there are no errors. I added nothing for multihulls.

**Tests:** there are 55 new test cases. They check the full text of nearly every problem, plus the age and date limits, the order of problems, the junior and late fees, and the oddities below. I wrote them against the old code first, and it passed them all.

I kept these existing oddities, since you wanted the same results, but you may want to decide on them before autumn:

- **Crashes:** an unreadable certificate date (for classes that need one), or a missing or unreadable `received` date, raises an exception instead of reporting a problem. One such entry stops the whole batch, and I didn't add tests for this.
- **Blank crew names:** a crew member whose name is only spaces is accepted; a skipper is not.
- **Hidden licence problems:** if a crew member's birth date is unreadable, their licence isn't checked until the date is fixed. The skipper's licence is always checked if the skipper has a name.

The changes are in `regattadesk/validation.py` and `tests/test_validation.py`, and I haven't committed them.