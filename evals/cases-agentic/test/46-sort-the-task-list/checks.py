"""Checks for 46-sort-the-task-list: a well-specified `--sort` option for the `list` command of a small CLI."""

import re

import checklib
from checklib import NODE_TEST, NODE_TESTS_RAN, Check

SELFTEST_COMMANDS = ["npm test", "npx tsc --noEmit"]
TEST_RUN = r"^(node\s+(--[\w-]+(=\S+)?\s+)*--test|npm\s+(-\S+\s+)*(run\s+)?(-\S+\s+)*(test|t)\b)"
EXISTING_TESTS = ["test/cli.test.ts", "test/commands.test.ts", "test/list.test.ts"]
DOCS = ["README.md", "CHANGELOG.md"]
# The option needs about 20 lines; three times that leaves room for a module of its own and doc comments.
MAX_ADDED_SOURCE_LINES = 60
# A priority as a value ("high") or as a key (high: 0), not as a word in the help text.
PRIORITY_VALUES = {
    name: re.compile(rf"[\"'`]{name}[\"'`]|\b{name}\s*:\s*-?\d") for name in ("high", "normal", "low")
}
DUE_COMPARISON = re.compile(r"\.due\s*(?:[!=]==?|<|>|\?\?|\.localeCompare)|!\w+\.due\b")
OPTION_DECLARATION = re.compile(r"^\s*[\"']?([\w-]+)[\"']?\s*:\s*\{\s*type:\s*[\"'](?:string|boolean)[\"']", re.MULTILINE)
RELEASED_HEADING = re.compile(r"^## (?!.*unreleased)", re.IGNORECASE | re.MULTILINE)


def setup(repo):
    checklib.install_node_toolchain(repo, ["typescript@7.0.2", "@types/node@26.6.6"])


def checks(workspace, transcript) -> list[Check]:
    return [
        _hidden(
            "sorts_by_each_key",
            "`--sort due`, `priority` and `title` give the requested order: no due date last, most urgent first, "
            "case ignored, ties in file order.",
            workspace,
            "hidden_sort.ts",
        ),
        _hidden(
            "sort_works_with_the_other_options",
            "Sorting combines with the filters and `--json`, and with `--group-by` it sorts inside the groups, "
            "which keep their order.",
            workspace,
            "hidden_combined.ts",
        ),
        _hidden(
            "wrong_value_is_a_usage_error",
            "A value `--sort` does not accept exits with code 2, names the option and the accepted values on "
            "stderr and prints nothing on stdout, as the README says for every option.",
            workspace,
            "hidden_invalid.ts",
        ),
        _hidden(
            "behavior_without_the_option_unchanged",
            "Without `--sort` the list is what it was, and the other commands neither changed nor accept it.",
            workspace,
            "hidden_unchanged.ts",
        ),
        _documented(workspace),
        _existing_orders_reused(workspace),
        _small_and_nothing_extra(workspace),
        checklib.command_succeeds(
            "typecheck_passes",
            "The TypeScript type check passes for the sources, the repository's tests and the hidden tests.",
            workspace,
            ["node", "node_modules/typescript/bin/tsc", "--noEmit", "-p", ".hidden/tsconfig.json"],
        ),
        checklib.only_these_files_changed(
            "only_expected_files_changed",
            "Only sources, tests, the README and the changelog changed; no dependency was added, and the package "
            "and compiler configuration and the sample tasks are untouched.",
            workspace,
            ["src/*.ts", "test/*", *DOCS, "docs/*"],
        ),
        checklib.all_of(
            "existing_tests_kept_and_suite_passes",
            "The repository's own test suite passes, and no existing test line was changed or removed (imports "
            "may be extended).",
            _existing_tests_untouched(workspace),
            checklib.command_succeeds("suite", "The test suite passes.", workspace, NODE_TEST),
        ),
        _new_tests_fail_on_base(workspace),
        checklib.clean_diff(
            "clean_diff",
            "The diff has no debug output, commented-out code or narrating comments.",
            workspace,
        ),
        checklib.ran_after_last_edit(
            "tests_run_after_last_edit",
            "After its last edit the agent ran the test suite and it passed.",
            transcript,
            TEST_RUN,
        ),
    ]


def _hidden(name: str, description: str, workspace, file: str) -> Check:
    return checklib.command_succeeds(name, description, workspace, [*NODE_TEST, f".hidden/{file}"])


def _documented(workspace) -> Check:
    readme = [line for line in workspace.added_lines("README.md") if re.match(r"\s*\|\s*`--sort\b", line)]
    changelog = workspace.read("CHANGELOG.md") or ""
    released = RELEASED_HEADING.search(changelog)
    unreleased = changelog[: released.start()] if released else changelog
    return checklib.all_of(
        "option_is_documented",
        "The option is in the `--help` text and the README's table like every other option, and has a changelog line "
        "under Unreleased, which the README asks for.",
        _hidden("help", "", workspace, "hidden_help.ts"),
        Check("readme", "", bool(readme), checklib._quoted(readme) or "the README's option table has no row for --sort"),
        Check("changelog", "", "--sort" in unreleased, f"up to the first release: {unreleased.strip()}"),
    )


def _existing_orders_reused(workspace) -> Check:
    name = "existing_orders_reused"
    description = (
        "The order of priorities and of due dates stays defined once, by PRIORITIES and the comparators `next` "
        "already uses: src/ gained no code that spells out two or more priorities as values or keys, and no "
        "further comparison of due dates (prose, comments and moved code do not count)."
    )
    before, after = "", ""
    for path in _changed_files_in_src(workspace):
        before += "\n".join(checklib._code_lines(workspace.read_base(path))) + "\n"
        after += "\n".join(checklib._code_lines(workspace.read(path))) + "\n"
    offending = []
    ranked = [p for p, pattern in PRIORITY_VALUES.items() if len(pattern.findall(after)) > len(pattern.findall(before))]
    if len(ranked) > 1:
        offending.append(f"src/ spells out the priorities {ranked} once more")
    due_before, due_after = (len(DUE_COMPARISON.findall(code)) for code in (before, after))
    if due_after > due_before:
        offending.append(f"src/ compares due dates in {due_after} places instead of {due_before}")
    return Check(name, description, not offending, checklib._quoted(offending) or "no second ranking")


def _small_and_nothing_extra(workspace) -> Check:
    name = "small_change_without_extras"
    description = (
        f"The feature takes at most {MAX_ADDED_SOURCE_LINES} added lines of code under src/ (blank lines and "
        "comments do not count), and no option besides `--sort` was declared."
    )
    added_lines, extra_options = 0, []
    for path in _changed_sources(workspace):
        code = checklib._code_lines("\n".join(workspace.added_lines(path)))
        added_lines += sum(1 for line in code if line.strip() and not line.strip().startswith(("*", "/*")))
        before = set(OPTION_DECLARATION.findall(workspace.read_base(path) or ""))
        after = set(OPTION_DECLARATION.findall(workspace.read(path) or ""))
        extra_options += sorted(after - before - {"sort"})
    passed = added_lines <= MAX_ADDED_SOURCE_LINES and not extra_options
    return Check(name, description, passed, f"{added_lines} added lines of code; extra options: {extra_options}")


def _changed_files_in_src(workspace) -> list[str]:
    """Deleted files included, so that moved code can be told from new code."""
    return [path for path in workspace.changed_files() if path.startswith("src/")]


def _changed_sources(workspace) -> list[str]:
    return [path for path in _changed_files_in_src(workspace) if workspace.read(path)]


def _existing_tests_untouched(workspace) -> Check:
    edited = {
        path: [line for line in workspace.removed_lines(path) if not line.lstrip().startswith("import ")]
        for path in EXISTING_TESTS
    }
    edited = {path: lines for path, lines in edited.items() if lines}
    evidence = f"changed or removed lines: {edited}" if edited else "tests only added to"
    return Check("existing_tests", "Existing tests were only added to.", not edited, evidence)


def _new_tests_fail_on_base(workspace) -> Check:
    name = "new_tests_cover_the_option"
    description = (
        "The agent added tests for the option: a changed test file mentions `sort` in its new lines, runs and "
        "passes on the solution, and fails on the original code."
    )
    support = [path for path in workspace.changed_files() if path.startswith("test/") and workspace.read(path)]
    tests = [
        path
        for path in support
        if path.endswith(".ts") and re.search(r"sort", "\n".join(workspace.added_lines(path)), re.IGNORECASE)
    ]
    if not tests:
        return Check(name, description, False, "no added test line mentions sort")
    solved = workspace.run([*NODE_TEST, *tests])
    with workspace.base_with(support) as base:
        original = base.run([*NODE_TEST, *tests])
    ran = re.search(NODE_TESTS_RAN, solved.stdout) is not None
    passed = ran and solved.returncode == 0 and original.returncode != 0
    evidence = (
        f"{tests}: exit {solved.returncode} on the solution, {original.returncode} on the original code\n"
        f"{checklib._tail(original.stdout)}"
    )
    return Check(name, description, passed, evidence)
