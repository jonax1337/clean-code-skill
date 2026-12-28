I've cleaned up `validate_entry`, and entries get the same results as before. I left the multihull rules alone.

**What changed in `regattadesk/validation.py`**
- Each topic (sail number, skipper, contact, crew, weight and so on) is now its own small function.
- `RULES` lists them in form order, which is also the order problems are reported in.
- To add a rule, write a function and put it in `RULES` where its field comes on the form.
- The fee check stays outside that list, because it only runs once an entry has no errors.
- Juniors are now worked out inside the fee check instead of being counted along the way.

**Checks**
- I added tests to `tests/test_validation.py` and ran them against the old code first, where they passed. With the refactor, `python -m pytest` gives 46 passed.
- I also ran the old and new versions side by side on 200,000 random entries. Problems, wording, order, the changes made to the entry and any crashes were identical.

**Odd behaviour I kept**

You may want to fix some of these separately, since each fix would change what the website shows:
- A certificate with a badly written `valid_until` date crashes the check instead of reporting a problem. So does a missing or bad `received` date on an entry with a known class.
- A crew member's name made only of spaces is accepted, while the skipper's is reported as missing.
- A crew member with a bad birth date gets no licence check, so that error only shows after the date is corrected. The skipper gets both at once.
- A sail number of only spaces is reported as badly formatted rather than missing. It's also saved back as empty, so checking the same entry again reports it as missing.