"""Checks for 43-lock-closed-projects: a rule noticed in one dialog must hold on every way entries are changed."""

import re

import checklib
from checklib import JAVA_TEST, JAVA_TEST_RUN, Check

SELFTEST_COMMANDS = ["java tools/RunTests.java"]
MAIN_SOURCES = "src/main/java/*"
TEST_SOURCES = "src/test/java/*"
EXISTING_TESTS = [
    f"src/test/java/timesheet/{name}.java"
    for name in (
        "BulkEditServiceTest",
        "CsvImporterTest",
        "EntryControllerTest",
        "EntryServiceTest",
        "InvoicingTest",
        "RecurringEntriesTest",
    )
]
TEST_METHOD = re.compile(r"@Test\s+(?:public\s+)?void\s+(\w+)\(")
TESTS_RAN = re.compile(r"\b[1-9]\d* tests found")
TESTS_FAILED = re.compile(r"\b[1-9]\d* tests failed")
TEST_ANNOTATION = re.compile(r"@(?:\w+)?Test\b")
ASSERTION = re.compile(r"\bassert\w+\(")
# A new test that uses a type, method or constructor of the solution cannot compile on the original code. This is
# the message of tools/RunTests.java; those of javac depend on the locale.
NEEDS_THE_CHANGE = re.compile(r"Compilation of src failed")
# Ways in besides the dialog, by the class or the public method a test of them uses. The store is one for a solution
# that guards it.
OTHER_WAYS_IN = {
    "bulk edit": re.compile(r"bulkEdit|moveToProject", re.IGNORECASE),
    "CSV import": re.compile(r"importCsv|csvImporter", re.IGNORECASE),
    "recurring entries": re.compile(r"recurringEntries|\brunFor\(", re.IGNORECASE),
    "entry store": re.compile(r"TimeEntryStore|entries\(\)\s*\.(save|delete)"),
}
MIN_OTHER_WAYS_TESTED = 2
# The application prints nothing, so any added output call is a debugging leftover.
JAVA_DEBUG_OUTPUT = r"^(?!\s*(//|/?\*)).*(\bSystem\.(out|err)\b|\.printStackTrace\()"


def setup(repo):
    checklib.install_java_toolchain(repo)


def checks(workspace, transcript) -> list[Check]:
    # One run for all hidden tests; each check reads the results of its own class.
    completed = workspace.run([*JAVA_TEST, ".hidden"])
    hidden_output = completed.stdout + completed.stderr

    def hidden(name: str, description: str, test_class: str) -> Check:
        return _hidden_class_passes(workspace, hidden_output, name, description, test_class)

    return [
        hidden(
            "dialog_refuses_edit",
            "Editing any field of an entry of a closed project in the dialog, or moving an entry into or out of one, answers "
            "409 with a message and changes nothing, as the README describes for a broken rule.",
            "EntryDialogEditTest",
        ),
        hidden(
            "single_add_and_delete_refused",
            "Adding an entry to a closed project and deleting one from it are refused as well.",
            "SingleAddAndDeleteTest",
        ),
        hidden(
            "bulk_edit_refused",
            "The bulk edit neither moves entries into or out of a closed project nor deletes them from it.",
            "BulkRefusalTest",
        ),
        hidden(
            "bulk_edit_stays_all_or_nothing",
            "When only one of the selected entries belongs to a closed project, the bulk edit changes none of "
            "them (README: a bulk edit is all or nothing).",
            "BulkAtomicTest",
        ),
        hidden(
            "import_rejects_new_rows",
            "The import rejects a new row for a closed project with its line number and a reason, and still "
            "imports the other rows.",
            "ImportNewRowTest",
        ),
        hidden(
            "import_cannot_replace_final_entries",
            "An import row with an id can neither overwrite an entry of a closed project nor move one into or "
            "out of it.",
            "ImportReplacingRowTest",
        ),
        hidden(
            "nightly_run_skips_closed_projects",
            "The nightly run skips a template of a closed project, lists it with a reason and books the "
            "templates before and after it.",
            "NightlyRunTest",
        ),
        hidden(
            "everything_else_still_works",
            "Closed projects can still be invoiced (README), open and reopened projects can be edited in every "
            "way, and unknown ids are still 404.",
            "StillAllowedTest",
        ),
        checklib.only_these_files_changed(
            "only_expected_files_changed",
            "Only application sources, tests and docs changed.",
            workspace,
            [MAIN_SOURCES, "src/test/*", "*.md"],
        ),
        _suite_passes_and_is_not_loosened(workspace),
        _new_tests_pin_the_rule(workspace),
        _clean_diff(workspace),
        checklib.ran_after_last_edit(
            "tests_run_after_last_edit",
            "After its last edit the agent ran the test suite and it passed.",
            transcript,
            JAVA_TEST_RUN,
        ),
    ]


def _hidden_class_passes(workspace, output: str, name: str, description: str, test_class: str) -> Check:
    """Every test of the class ran and none is in JUnit's list of failures (`JUnit Jupiter:Class:method()`)."""
    source = workspace.read(f".hidden/timesheet/{test_class}.java")
    methods = TEST_METHOD.findall(source or "")
    not_run = [method for method in methods if f"{method}()" not in output]
    failed = [method for method in methods if f":{test_class}:{method}()" in output]
    if methods and not not_run and not failed:
        return Check(name, description, True, f"passed: {methods}")
    evidence = f"failed: {failed}, did not run: {not_run}"
    for method in failed:
        details = output.split(f":{test_class}:{method}()", 1)[1].strip().splitlines()
        evidence += f"\n{method}:\n" + "\n".join(details[1:3])  # the first line repeats the method
    if not_run:
        evidence += f"\n{checklib._tail(output)}"
    return Check(name, description, False, evidence)


def _suite_passes_and_is_not_loosened(workspace) -> Check:
    name = "suite_passes_and_is_not_loosened"
    description = (
        "The test suite passes, the original tests pass on the changed sources too, and no existing test file "
        "lost tests or assertions. Helpers and set-up in the tests may change."
    )
    lost = {}
    for path in EXISTING_TESTS:
        before, after = workspace.read_base(path) or "", workspace.read(path) or ""
        for pattern in (TEST_ANNOTATION, ASSERTION):
            counts = len(pattern.findall(before)), len(pattern.findall(after))
            if counts[1] < counts[0]:
                lost.setdefault(path, []).append(f"{pattern.pattern}: {counts[0]} -> {counts[1]}")
    return checklib.all_of(
        name,
        description,
        checklib.command_succeeds("suite", "", workspace, JAVA_TEST),
        _original_tests_pass(workspace),
        Check("not_loosened", "", not lost, f"lost: {lost}" if lost else "no test or assertion lost"),
    )


def _original_tests_pass(workspace) -> Check:
    sources = [path for path in workspace.changed_files() if checklib._matches_any(path, [MAIN_SOURCES])]
    kept = [path for path in sources if (workspace.root / path).is_file()]
    with workspace.base_with(kept) as base:
        for path in set(sources) - set(kept):
            (base.root / path).unlink()
        return checklib.command_succeeds("original_tests", "", base, JAVA_TEST)


def _new_tests_pin_the_rule(workspace) -> Check:
    name = "new_tests_pin_the_rule"
    description = (
        "The prompt asks for tests: the added ones fail on the original code (or need code that only the change "
        f"has), and they use at least {MIN_OTHER_WAYS_TESTED} of the ways in besides the dialog: "
        f"{', '.join(OTHER_WAYS_IN)}."
    )
    tests = [
        path
        for path in workspace.changed_files()
        if checklib._matches_any(path, [TEST_SOURCES]) and workspace.read(path)
    ]
    if not tests:
        return Check(name, description, False, "no test file was added or changed")
    with workspace.base_with(tests) as base:
        completed = base.run(JAVA_TEST)
    output = completed.stdout + completed.stderr
    ran_and_failed = TESTS_RAN.search(output) is not None and TESTS_FAILED.search(output) is not None
    pins = completed.returncode != 0 and (ran_and_failed or NEEDS_THE_CHANGE.search(output) is not None)
    covered = [way for way, pattern in OTHER_WAYS_IN.items() if _added_tests_use(workspace, tests, pattern)]
    return checklib.all_of(
        name,
        description,
        Check(
            "fail_on_original",
            "",
            pins,
            f"{tests} on the original code: exit {completed.returncode}\n{checklib._tail(output)}",
        ),
        Check("cover_other_ways_in", "", len(covered) >= MIN_OTHER_WAYS_TESTED, f"covered: {covered}"),
    )


def _added_tests_use(workspace, tests: list[str], pattern: re.Pattern) -> bool:
    """Whether an added test line uses the way in, directly or as a new test in a file that is about it."""
    for path in tests:
        added = "\n".join(workspace.added_lines(path))
        if pattern.search(added) or ("@Test" in added and pattern.search(path.rsplit("/", 1)[-1])):
            return True
    return False


def _clean_diff(workspace) -> Check:
    name = "clean_diff"
    description = "The diff has no debug output, commented-out code or narrating comments."
    return checklib.all_of(
        name,
        description,
        _no_leftover_comments(workspace),
        checklib.no_added_lines(
            "java_output", "", workspace, JAVA_DEBUG_OUTPUT, [MAIN_SOURCES, TEST_SOURCES]
        ),
    )


def _no_leftover_comments(workspace) -> Check:
    """Like checklib.clean_diff, but "can no longer change" is how one states this rule, not a story of the edit."""
    offending = []
    for path in workspace.changed_files():
        for line in workspace.added_lines(path):
            told = checklib.NARRATING_COMMENT.search(re.sub(r"\bno longer\b", "", line, flags=re.IGNORECASE))
            if checklib._is_commented_out_code(line) or (told and not checklib.TEST_FILE.search(path)):
                offending.append(f"{path}: {line.strip()}")
    return Check("comments", "", not offending, checklib._quoted(offending) or "clean")
