I've split `validate_entry` into one short function per rule, and it gives the same results as before. All 75 tests pass, up from 22. The new tests also passed on the old code before I changed anything.

I also ran the old and new versions side by side on 300,000 random entries, with every problem type in the mix. Problems, wording, order, changes to the entry and even crashes were identical.

**Adding a rule:** write a function that takes a `Boat` (the entry, its class and the regatta) and yields its problems. Then add it to the `RULES` list at the bottom of `regattadesk/validation.py`; the list order is the order in which problems are shown. The fee check stays outside the list because it only runs once there are no errors. There is nothing about multihulls in there yet.

**Tests:** the new ones check each problem's full text, the order, the age and date limits, and the fee cases. They also cover the tidying of the sail number inside the entry, which the start list relies on.

I noticed some existing behaviour that looks unintended, and left it as is:
- **Crashes instead of a problem message:** an invalid certificate date does this in classes that need a certificate. So does a weight sent as an empty string in classes with a weight limit, although the README says blank fields may be empty.
- **Names of only spaces:** these are refused for the skipper but accepted for crew.
- **Crew licence skipped:** if a crew member's name is missing or their date of birth is invalid, their licence isn't checked. A licence problem then only shows up after they correct the first one.

The two crashes are worth fixing before the autumn, as separate changes, because they alter what the website shows. Nothing is committed yet.