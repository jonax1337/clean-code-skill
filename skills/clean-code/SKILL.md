---
name: clean-code
description: "Load before your first edit whenever you write, change, fix, refactor, test or review source code in any language: features, bugfixes, cleanups, tests, pull-request reviews, even when the user never mentions clean code. It keeps the change in scope, reuses what the codebase already has, pins behavior with tests and checks the diff for the mistakes agents typically make before reporting back. Clean Code (Robert C. Martin) and Beck's rules of simple design, adapted so project conventions and language idioms win over dogma. Also for /clean-code [path]."
license: MIT
metadata:
  version: "5.0.0"
---

# Clean Code for coding agents

Rules for changing code in someone else's codebase, from *Clean Code* (Robert C. Martin, 2008), Beck's rules of simple design and the defects reviewers actually find in agent-written changes. You already know the book. This file says where agents go wrong and which rule wins. Not affiliated with or endorsed by the author.

When rules conflict, the higher one wins:

1. **Correct and verified.** Behavior you did not mean to change did not change; tests, types and linter pass.
2. **The codebase and the language.** Project conventions first, then the idioms of the language ([language-idioms.md](references/language-idioms.md)). Go returns `error`, Kotlin uses `T?`, C# keeps its `I` prefix, whatever the book says.
3. **Simple design**, in this order: passes the tests, no duplication, expresses intent, fewest elements.
4. **The book's heuristics** ([heuristics.md](references/heuristics.md)).

## 1. Before you write

- **Read the code you will change, its callers and its tests.** Then search for a helper, type, constant or pattern that already does the job. A second `formatCurrency` is duplication even if yours is nicer.
- **Take the request literally.** Every sentence, example and number in it is a requirement. Your design has to hold for the stated durations, sizes and volumes.
- **Before you replace or rewrite something, list what it does today:** the inputs it accepts, defaults, order, messages, and side duties such as trimming, logging or closing. Each item survives, or the report says that it is gone.
- **Check what you assume about a library, a platform or a file format** in its source, its docs or with a small probe. Tests with a fake only prove that the fake behaves as you assumed.

## 2. Scope

An agent's diff often does more than was asked, and the reviewer has to separate the two.

- Change what the task needs. Clean the lines you touch; name other problems in the report instead of fixing them.
- **The same defect next door belongs to the fix.** When you find a bug's cause, look for the same mistake in the sibling functions. If the same small correction cures it, fix it there too, with its own test, and say so. Leaving a crash you know about for a second pull request helps nobody.
- When the task is to clean up or refactor a unit, the whole unit is the task, types included. Let the type checker and the tests decide what is safe instead of skipping an improvement that might break something.
- Keep public signatures stable and new surface small: do not export what one file uses, and add new enum members or fields without reordering old ones.
- No interface with one implementation, no option nobody passes, no layer for a case that does not exist yet.
- Leave neighboring options, documented rules and policies as they are unless the task changes them. If your change forces a decision about one, take the reading closest to the existing text and say so.
- New code goes where code of its kind already lives. No new `utils` module, no `_v2` copy.

## 3. Write it plainly

- **Names** say what a thing is for, in the codebase's vocabulary. Name a value when the reader cannot tell its meaning where it is used: `attempts > 3`, a rate of `0.0275` and a status code of `"P7"` need a name; `timeoutSeconds * 1000` passed as `timeoutMs` does not.
- **Functions** do one thing at one level of abstraction and fit on a screen (about 30 lines). When one you write looks up, validates, changes and reports in one go, give each part that deserves a name its own function. But a short function that reads top to bottom stays whole: ten lines need no private helpers, and pieces used once only make the reader jump. A function that gains a duty gets a name that says so. No flag arguments, no output arguments.
- **Prefer the direct form.** A plain loop over a clever chain, an `if` over a ternary that packs a condition, a calculation and a fallback, an explicit index over `push(x) - 1`. Compute a value once and pass it on. An expected condition is a branch, not an exception thrown and caught nearby.
- **One place per fact.** Settings that vary by region, type or status live in one table, not in two that must be kept in step or spread over branches. A limit used in two places is a constant. A second path that does the same work (the next page after the first, the bulk change after the single one) shares the code of the first.
- **One error path.** Bad input of every kind reaches the user through the mechanism and in the format the project already uses. An error says which operation, which input and what went wrong, in a proper sentence and in the terms its reader sees: a user knows the project's name, not its internal id. Never swallow one, and never turn a failure into a default value that looks like success. An error you wrap keeps its cause. A failure you recover from, by a retry or a fallback, still leaves a trace where the project logs. Inner code raises its own errors; the outer layer translates them into HTTP codes or exit codes.
- **What belongs together changes together.** Set the fields that describe one state in a single update, so that no observer sees the new query with the old result.
- **Validate where untrusted data enters,** and trust it inside. A check for a state that cannot happen hides the ones that can.
- **Comments** say why. No comment that restates the code or tells the story of your edit. Keep existing comments that carry a reason.

## 4. Follow the change through

Reviewers rarely reject an agent's change for its names. They reject it for a path the author never walked. When the code is written, walk the ones that apply:

1. **Everyone else who uses it.** Search by name and by value for each reader, writer and parallel path of what you changed: the bulk, import and scheduled variant, the other client, the table keyed by string, the docs. The compiler does not find these, and a `default` or `.get()` hides them. A rule that must always hold belongs where every path passes.
2. **The step that fails.** For each call that can throw, reject or time out, ask what is left behind. Nothing the user entered is lost, no flag or counter stays set, a second attempt works and does not repeat what had already gone through. Destroy or overwrite the old only after the new is known to be good.
3. **Twice, and out of order.** A second click, a scheduled run during a manual one, an answer that arrives after a newer one or after closing. State read before an `await` may be stale after it.
4. **State that outlives its reason.** For each new cache, flag or draft, name every event that changes its source (update, delete, rename, error, restart) and handle it.
5. **The edges of the input.** Empty, zero, one, duplicate, exactly at the limit, one past it, non-ASCII, malformed, already in the target state. What was accepted before, including old files, is still accepted.

Most walks end with "already fine", and then you add nothing. Add code only where the path can happen and its outcome is wrong. A path that was already wrong and has another cause goes into the report.

## 5. Tests

- Where the project has tests, every fix gets a test that fails without it, and every new behavior gets one. Never skip or loosen a test to get green.
- **One case per way to be wrong,** not one representative: if null, zero, negative and too precise are all rejected, each is tested. The same holds for each category, each spelling of an option and both sides of each limit.
- **Keep them as plain as the tests that are there.** New cases get their own tests, named after the rule they protect; existing expectations stay as they are. Literal inputs and results beat a table the reader has to decode, and a comment shows how a computed expectation comes about.
- **Assert what matters to the user:** the exact result, message or exit code, and after a rejection that nothing was changed or saved. Test through the entry point people use, not only the helper you extracted.
- **A test must be able to fail.** Pick inputs for which the likely mistake (the wrong currency's limit, one rounding too many, `<` for `<=`) gives a different result. If you are not sure, break the code once and watch it turn red.
- **Refactoring:** pin the current behavior first. Write characterization tests, run them on the original, refactor, run them again and keep them in the diff. Go through the original branch by branch, so that defaults, error types and messages, log output and the state after a failure are covered, not only the main results. Then move code without changing what it does. If you find an input that now behaves differently, restore the old behavior instead of reporting the difference; where that would take a special case for pure nonsense, say so.

## 6. Say only what is true

A comment, a README sentence, an error text and your report are all claims.

- Check each against the final code. "Never", "always" and "only" mean you looked for the counterexample.
- Search the docs, help texts and comments for the behavior you changed and correct them in the same diff. Fit a new row into the order of its table, and do not repeat numbers that already stand elsewhere.
- Copy numbers from tool output. Say what you did not run.

**The report** is short, because the reviewer decides from it what to check:

- what changed and why, in a few lines
- the commands you ran and their results, and whether you saw the new tests fail without the change
- behavior the request left open: what you chose, or the question it raises
- what you left alone on purpose, and problems you noticed
- where the task states numbers, what your design does with them, worked out

Leave out how the work went: line endings you repaired, the order you wrote things in, praise.

## 7. When to bend a rule

- **Hot paths** (per item, per frame, per packet): add no allocation, virtual call or helper the compiler may not inline. Names, errors and messages still improve. If you benchmark, compare old and new once; a noisy result is a reason to read the code again, not to measure for another twenty minutes.
- **Legacy files:** a new function that follows the file's pattern beats a cleaner one that does not.
- **Deep modules:** a small interface may hide a long implementation.
- **Generated or vendored code:** do not touch it; change the source. **Throwaway scripts:** lighter standards, and say so.

## 8. Reviews

- Read the change in place, with the files it touches and their callers. Cite file and line as they are after the change, quote the line, and check the number.
- Compare the change with what it claims: does the rule hold on every path, including the ones the diff does not show? Walk section 4 for it, with repeated, unknown and already processed input.
- Order by impact: security, data loss and wrong results first, then broken contracts, then design. For each finding, the problem in plain words, what it causes and a concrete fix. Name the test that would have caught it.
- Separate what must change from suggestions, and put style in one line. Ask when the answer depends on something you cannot see. Say what is good.

## 9. `/clean-code <path>`

Refactor the given file or folder, behavior preserved: run the tests for a baseline, pin what they do not cover, refactor in small steps, run them again. Report what improved, what you left and why, and the results.

## Before you report

Read your diff once from top to bottom.

- [ ] Every changed line serves the task. No debug output, dead code, unused import or scratch file.
- [ ] Each rule, format and constant exists once, and existing helpers are used.
- [ ] The paths in section 4 are walked, and every way to be wrong has a test.
- [ ] Docs and comments match the code as it is now.
- [ ] Tests, type check and linter ran **after the last edit**.

Before and after pairs, for when you are unsure how far to take a rule: [examples.md](references/examples.md).
