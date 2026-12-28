I split `validate_entry` into one small function per part of the form, and entries get exactly the same results as before. No multihull rules are in there, and nothing is committed.

**Structure:** `validate_entry` now looks up the class, runs the checks in form order, and looks at the fee only if there are no errors. To add a rule, write a `_check_…` function that yields `Problem`s and add a line where it belongs in the list. Position matters, because the letter to the skipper quotes only the first error.

**How I checked it**
- **Tests:** I added 75 test cases that compare messages, limits and order. They passed on the old code first, and all 97 tests in the project pass on the new code.
- **Old against new:** I ran both versions on 400,000 random entries, many of them malformed. Problems, changes to the entry and even crashes were identical.
- **Do the tests catch mistakes?** I put 18 deliberate mistakes into copies of the new code, and the tests caught all of them.

**Oddities I kept, now covered by tests**
- The sail number is tidied up in the entry itself (`ned 412` becomes `NED412`), and the start list relies on that. This is now in the docstring.
- A sail number of only spaces gives " is not a sail number, …" with nothing in front, rather than "missing".
- A crew name of only spaces is accepted, but a skipper's is not.
- If a crew member's birth date is malformed, their licence isn't checked. The skipper's still is.

**Existing crashes, which I left alone and didn't add tests for**
- A malformed `valid_until` on a certificate raises an exception instead of reporting a problem. This applies to classes that need a certificate.
- An empty-string `weight_kg` does the same in classes with a weight limit, unless another weight is missing. The README says blank fields can arrive empty, so this could happen with real entries.

One such entry stops the whole batch in `take_in`, so I'd fix both before the multihull rules. Do you want me to? It would change what the website shows for those entries.