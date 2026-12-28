I've cleaned up `validate_entry`, and entries get exactly the same results as before. It's now a short list of checks in form order, with one small function per topic (skipper, contact, crew size, certificate and so on). Nothing outside `validation.py` and its tests changed, and there are no multihull rules in it.

**Adding a rule:** write a `_check_…` function that returns a list of problems, and add one line for it in `validate_entry`. Where you put that line matters, because the letter to the skipper asks only for the first error. The docstring says so.

**How I checked it**
- **Tests:** I added 70 test cases and ran them on the old code first, where they all passed. All 92 tests pass on the new code. They caught one slip of mine along the way, now fixed.
- **Old against new:** 300,000 random entries, many of them incomplete or malformed, gave identical problems, order, wording, tidied sail numbers and crashes. That script isn't in the repo.
- **Can the tests fail?** I broke eight rules on purpose, such as age limits, the deadline and repeated licences. A test failed each time.
- **Type check:** Pyright still complains about the crew weight sum, as it did with the old code.

**Oddities I kept, since results had to stay the same**
- A malformed certificate date (`31.1.2027`), or a missing or malformed `received` date, crashes instead of being reported as a problem. In the command-line tool, one such entry stops the whole batch. I'd fix this one first.
- A crew name of only spaces is accepted, but a skipper's isn't.
- A sail number of only spaces gives the message " is not a sail number, …" with nothing in front, instead of "the sail number is missing".
- If someone's name is missing, or a crew member's date of birth is malformed, their licence isn't checked. A bad or shared licence only shows up once that's corrected.

All but the `received` crash are pinned by tests, so if you fix one of those, its test has to change too.

The changes aren't committed yet.