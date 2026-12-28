`validate_entry` is now a short function that runs a list of small rule functions, and its results are the same as before. I ran the old and new versions side by side on 400,000 random entries, and everything matched: problems, texts, order, changes to the entry, and even the crashes. That mix triggered every kind of problem. Nothing is committed yet.

**New structure in `validation.py`**
- There is one function per part of the form: `check_sail_number`, `check_skipper`, `check_contact` and so on. They are listed in form order in `RULES`.
- To add a rule, write a function like the others and put it in `RULES` at the right position. The position matters because the letter to the skipper asks for the first error only.
- Each rule gets a `Submission`, which holds the entry, the regatta, the boat class and the sail numbers already taken.
- The fee check stays outside `RULES`, because it only runs once an entry has no errors.
- I added nothing for multihulls.

**Tests**
- I added 55 test cases (77 in total, all passing) and ran them against the old code before changing anything.
- They pin the exact text of every problem except the unknown-class one, which was already tested. They also cover the order, the age and date limits, and the fee calculations.

**Oddities I kept, which you may want to change**
- **Crash on a bad date:** a malformed certificate `valid_until` date, or a malformed or missing `received` date, raises an exception instead of reporting a problem. On the command line, one such entry stops the whole batch. I didn't pin this in a test, so you can fix it freely.
- **Blank sail number:** a sail number of only spaces gives the message " is not a sail number, …" with nothing in front, not "the sail number is missing".
- **Blank crew name:** a crew name of only spaces is accepted, but a skipper's is not.
- **Hidden licence problem:** if a crew member's birth date is malformed, their licence isn't checked until the date is fixed. The skipper's licence is always checked.

I'd fix the crash first, as a separate change, since the website calls this code too.