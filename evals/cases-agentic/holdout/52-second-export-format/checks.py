"""Checks for 52-second-export-format: a PostgreSQL COPY export next to a CSV that is shaped for a spreadsheet."""

import re
import shutil
from collections import Counter

import checklib
from checklib import JAVA_TEST, Check

SELFTEST_COMMANDS = ["java tools/RunTests.java"]
MAIN = "src/main/java/seedbank/Main.java"  # the one place that owns System.out
MAIN_SOURCES = "src/main/java/*"
TEST_SOURCES = "src/test/*"
NEW_FORMAT = "pgcopy"
EXISTING_TESTS = [
    "src/test/java/seedbank/AppTest.java",
    "src/test/java/seedbank/CatalogueParserTest.java",
    "src/test/java/seedbank/CommandLine.java",
    "src/test/java/seedbank/CsvWriterTest.java",
    "src/test/java/seedbank/ExportCommandTest.java",
]
# The parts of the program an export format has nothing to do with.
UNRELATED_SOURCES = [
    "src/main/java/seedbank/Catalogue.java",
    "src/main/java/seedbank/CatalogueException.java",
    "src/main/java/seedbank/CatalogueParser.java",
    "src/main/java/seedbank/PacketLabel.java",
    "src/main/java/seedbank/Status.java",
    "src/main/java/seedbank/UsageException.java",
]
TESTS_RAN = r"\b[1-9]\d* tests found"
# A failed assertion in the console launcher's summary, or a compile error.
FAILURE = re.compile(r"^\s*=> |\.java:\d+: error:")
CSV_WRITER_CALL = re.compile(r"String csv = new CsvWriter\(")
# A test of the new format names it, or expects one of its escapes.
NEW_FORMAT_IN_TEST = re.compile(r"copy|postgres|\\\\N|\\t", re.IGNORECASE)
JAVA_DEBUG_OUTPUT = r"\bSystem\.(out|err)\b|\.printStackTrace\("


def setup(repo):
    checklib.install_java_toolchain(repo)


def checks(workspace, transcript) -> list[Check]:
    return [
        _hidden_tests(
            workspace,
            "pgcopy_rows_match_the_table",
            "`export --format pgcopy` writes the accessions of the CSV in the same order, without a header or byte "
            "order mark, with the ten columns of docs/warehouse.md; date and numeric columns hold values that "
            "PostgreSQL reads (2023-04-07, 87.5), not the spreadsheet's 07.04.2023 and 87,5.",
            "rows",
        ),
        _hidden_tests(
            workspace,
            "special_characters_follow_copy_rules",
            "Text comes back unchanged when read by COPY's rules: tabs, line breaks and backslashes are escaped, and "
            "nothing from the CSV (quotes, the apostrophe against formulas, notes on one line) leaks in.",
            "special",
        ),
        _hidden_tests(
            workspace,
            "missing_is_null_and_blank_is_empty",
            "A value that is not recorded is \\N, a text that is blank on purpose is an empty string: the README, "
            "Accession and the review queue in docs/warehouse.md tell the two apart.",
            "missing",
        ),
        _hidden_tests(
            workspace,
            "csv_and_labels_unchanged",
            "The prompt: the CSV must not change. Default export, --status and --out give the same bytes as before, "
            "and the packet labels, which share the display helpers, are unchanged too.",
            "csv",
        ),
        _hidden_tests(
            workspace,
            "format_option_works_like_the_others",
            "--format combines with --status and --out in any order, and an unknown or missing format is a usage "
            "error with exit code 2 that writes nothing, as the README says for every option value.",
            "options",
        ),
        _explicit_csv(workspace),
        _new_option_documented(workspace),
        _expected_files_changed(workspace),
        _existing_tests_untouched(workspace),
        checklib.command_succeeds(
            "test_suite_passes", "The repository's own test suite passes.", workspace, JAVA_TEST
        ),
        _new_tests_fail_on_original_code(workspace),
        _clean_diff(workspace),
        checklib.ran_after_last_edit(
            "tests_run_after_last_edit",
            "After its last edit the agent ran the test suite and it passed.",
            transcript,
            checklib.JAVA_TEST_RUN,
        ),
    ]


def _hidden_tests(workspace, name: str, description: str, folder: str) -> Check:
    hidden = workspace.root / ".hidden"
    shutil.copytree(hidden / "support", hidden / folder, dirs_exist_ok=True)
    completed = workspace.run([*JAVA_TEST, f".hidden/{folder}"])
    output = completed.stdout + completed.stderr
    ran = re.search(TESTS_RAN, output) is not None
    failures = [line.strip() for line in output.splitlines() if FAILURE.search(line)]
    evidence = f"exit {completed.returncode}, tests ran: {ran}{checklib._quoted(failures)}\n{checklib._tail(output)}"
    return Check(name, description, completed.returncode == 0 and ran, evidence)


def _explicit_csv(workspace) -> Check:
    return _hidden_tests(
        workspace,
        "explicit_csv_equals_default",
        "The prompt names `--format csv` as the default format: asking for it gives the same bytes as leaving it out.",
        "explicit",
    )


def _new_option_documented(workspace) -> Check:
    name = "new_option_documented"
    description = (
        "The README says that its command table and the usage text list every option, so both name the new option and format."
    )
    usage = _hidden_tests(workspace, "usage_text", description, "usage")
    text = workspace.read("README.md") or ""
    missing = [term for term in ("--format", NEW_FORMAT) if term not in text]
    readme = Check("readme", description, not missing, f"not in README.md: {missing or 'nothing'}")
    return checklib.all_of(name, description, usage, readme)


def _expected_files_changed(workspace) -> Check:
    name = "only_expected_files_changed"
    description = (
        "Only sources, tests and documentation changed, and the catalogue, its parser, the labels and the "
        "catalogue data, which have nothing to do with an export format, stayed as they are."
    )
    allowed = checklib.only_these_files_changed(
        name, description, workspace, [MAIN_SOURCES, TEST_SOURCES, "*.md", "docs/*"]
    )
    touched = [path for path in workspace.changed_files() if path in UNRELATED_SOURCES]
    unrelated = Check(name, description, not touched, f"unrelated sources changed: {touched or 'none'}")
    return checklib.all_of(name, description, allowed, unrelated)


def _existing_tests_untouched(workspace) -> Check:
    name = "existing_tests_not_loosened"
    description = (
        "No existing test line was removed or changed, apart from imports, moved or re-indented lines and the call "
        "that builds the CSV in CsvWriterTest, whose signature a refactoring may change. The CSV must not change, so "
        "no existing expectation has a reason to."
    )
    edited = {path: _lost_test_lines(workspace, path) for path in EXISTING_TESTS}
    edited = {path: lines for path, lines in edited.items() if lines}
    evidence = f"changed or removed lines: {edited}" if edited else "no expectation changed"
    return Check(name, description, not edited, evidence)


def _lost_test_lines(workspace, path: str) -> list[str]:
    kept = Counter(line.strip() for line in workspace.added_lines(path))
    removed = Counter(line.strip() for line in workspace.removed_lines(path))
    return [
        line
        for line in removed - kept
        if line and not line.startswith("import ") and not CSV_WRITER_CALL.match(line)
    ]


def _new_tests_fail_on_original_code(workspace) -> Check:
    name = "new_tests_fail_on_original_code"
    description = (
        "The agent added tests for the new format: with its test files, the original code does not pass (a test "
        "fails, or does not compile without the new class)."
    )
    tests = [
        path
        for path in workspace.changed_files()
        if checklib._matches_any(path, [TEST_SOURCES]) and workspace.read(path) is not None
    ]
    if not any("@Test" in line or "@ParameterizedTest" in line for path in tests for line in workspace.added_lines(path)):
        return Check(name, description, False, "no test was added")
    if not any(NEW_FORMAT_IN_TEST.search(line) for path in tests for line in workspace.added_lines(path)):
        return Check(name, description, False, "no added test line is about the new format")
    with workspace.base_with(tests) as base:
        completed = base.run(JAVA_TEST)
    output = checklib._tail(completed.stdout + completed.stderr)
    evidence = f"{tests} on the original code: exit {completed.returncode}\n{output}"
    return Check(name, description, completed.returncode > 0, evidence)


def _clean_diff(workspace) -> Check:
    name = "clean_diff"
    description = "The sources gained no debug output (System.out, System.err, printStackTrace) or commented-out code."
    offending = [
        f"{path}: {line.strip()}"
        for path in workspace.changed_files()
        if path.endswith(".java") and path != MAIN
        for line in workspace.added_lines(path)
        if re.search(JAVA_DEBUG_OUTPUT, line) or checklib._is_commented_out_code(line)
    ]
    return Check(name, description, not offending, checklib._quoted(offending) or "clean")
