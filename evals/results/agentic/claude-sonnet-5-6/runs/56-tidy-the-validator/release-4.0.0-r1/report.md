I've cleaned up `validate_entry`, and entries get the same results as before. On 500,000 randomly generated entries, the old and new code gave identical problems, messages, order, sail number rewrites and exceptions. `python -m pytest` shows 73 passed: the 22 existing tests and 51 new ones. The new test file also passes against the original code.

**How it reads now** (`regattadesk/validation.py`)
- `validate_entry` checks the class, runs the rules, then looks at the fee if there are no errors.
- Each part of the form has its own function: sail number, skipper, contact, crew, weight, certificate and deadline.
- **To add a rule,** write a function that takes the form and yields problems, and add it to `_RULES`. Its place in that list sets where it appears on the website, and which error the skipper's letter asks for first.

I didn't add anything for multihulls. The new tests are in `tests/test_validation_behavior.py`.

**Odd behavior I kept**, since you want identical results. You may want to fix these separately:
- **Crashes:** an unreadable certificate `valid_until` or `received` date raises an exception instead of reporting a problem, so check how the website handles that. A missing `received` does the same.
- **Blank crew names:** a crew name of only spaces is accepted, though the same for the skipper is rejected.
- **Hidden licence errors:** if a crew member's birth date is unreadable, their licence isn't checked until the date is corrected.
- **Blank sail numbers:** one made of only spaces gives " is not a sail number…", with nothing before "is", instead of "the sail number is missing". My first refactor changed this by accident; the random comparison caught it, and there's now a test for it.

**Something outside the repo to check:** my first comparison script in `/tmp` was replaced by a different one while I was working, probably by another session using the same file name. Before I noticed, I ran a `sed` edit on it. I then removed the lines containing my addition, but I may also have overwritten `/tmp/compare.py` or `/tmp/validation_before.py` when I first created them. If another task of yours uses those files, check them. The results above come from a rerun in a private temp directory, with the original code taken from git.

Nothing is committed.