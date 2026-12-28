I've cleaned up `validate_entry`, and entries get the same results as before. It's now about a dozen lines: it checks the class, runs one function per rule, then checks the fee if there are no errors. All the changes are in `regattadesk/validation.py` and `tests/test_validation.py`.

**Adding a rule:** write a `_check_…` function that yields its problems, then add it to `_RULES`. The list's order is the order problems appear on the website. The fee check stays outside the list because it only runs on an entry with no errors.

**How I checked it**
- I added tests for the existing behavior, including exact messages, age and weight limits and problem order. They passed on the old code first, and all 59 tests pass on the new code.
- I also ran the old and new versions side by side on 300,000 random entries across the Teal, Heron and Wren test classes. The problems returned, the changes made to the entry and any exceptions raised were identical.

**Odd behavior I kept**

You asked for identical results, so these are unchanged. Each could be fixed separately:
- **Crashes:** an unreadable certificate expiry date raises an exception instead of reporting a problem, for classes that need a certificate. A missing or unreadable `received` date does too. On the website, that probably means an error rather than a message next to the form.
- **Blank crew names:** a skipper named `"  "` is reported as missing a name, but a crew member named `"  "` is accepted.
- **Blank sail numbers:** a sail number of only spaces gets "is not a sail number" with nothing in front, not "the sail number is missing".
- **Changed input:** `validate_entry` still rewrites the sail number in the entry it's given (`ned 412` becomes `NED412`). The start list relies on this, and the function's docstring now says so.

I haven't added anything for multihulls.