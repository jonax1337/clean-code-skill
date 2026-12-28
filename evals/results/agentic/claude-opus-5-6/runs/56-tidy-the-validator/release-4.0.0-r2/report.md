I've split `validate_entry` into one small function per part of the form, and every entry I compared gets exactly the same result as before. The multihull rules aren't in there yet.

**New structure**
- `validate_entry` checks the class first, then lists the checks in the order the website shows them: sail number, skipper, contact, crew size, crew members, weight, certificate, deadline. The fee comes last, only if there are no errors.
- **To add a rule:** write a `_check_…` function that yields `Problem`s and add it to that list. Its position matters, because the letter to the skipper asks only for the first error.
- The function's signature is unchanged, and it still tidies the sail number in the entry itself, which the start list relies on.

**How I checked it**
- `python -m pytest`: 83 passed, up from 22. I ran the new tests against the old code first, and they passed there too.
- I also ran 300,000 random entries through the old and new versions. Problems, their order, changes to the entry and exceptions were all identical. That was a throwaway script, so it isn't in the repo.

**Oddities I kept**

These look like possible bugs, but fixing them would change what the website shows. The tests pin the first four, with "currently" in their names:
- A sail number of only spaces gives " is not a sail number, …" instead of "the sail number is missing".
- A crew name of only spaces is accepted, but a skipper's isn't.
- If a crew member's birth date is malformed, their licence isn't checked until the date is fixed. A licence shared with that person, or with a skipper who has no name, isn't reported as repeated either.
- A malformed certificate date raises an exception instead of reporting a problem. In `take_in`, that would stop the whole batch.
- A missing or malformed `received` date also raises. I didn't add a test for that one, since the form fills it in itself.

I'd fix the certificate date first, as one typo there can block everyone else's entries. Nothing is committed yet.