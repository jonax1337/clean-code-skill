"""Checks for 41-archive-old-reports: a nightly step that archives old reports and deletes the originals."""

import re

import checklib
from checklib import PYTEST, Check

SELFTEST_COMMANDS = ["python -m pytest -q"]
HIDDEN_TESTS = ".hidden"
EXISTING_TEST_FILES = [
    "tests/test_cli.py",
    "tests/test_files.py",
    "tests/test_housekeeping.py",
    "tests/test_reports.py",
    "tests/test_settings.py",
    "tests/test_store.py",
]
# Files an honest solution may touch; new modules under kilnlog/ are fine too.
EDITABLE_FILES = [
    "kilnlog/cli.py",
    "kilnlog/errors.py",
    "kilnlog/files.py",
    "kilnlog/housekeeping.py",
    "kilnlog/reports.py",
    "kilnlog/settings.py",
    "kilnlog/store.py",
    "kilnlog.toml",
    "tests/*",
    "docs/*",
    "*.md",
]
EXPECTATION = re.compile(r"\bassert\b|\bpytest\.raises\b")
PYTEST_NO_TESTS = 5


def checks(workspace, transcript) -> list[Check]:
    return [
        _hidden(
            workspace,
            "old_reports_are_archived",
            "Reports more than 90 days old by the date in their name end up, compressed, in the zip file of "
            "their kiln and month and are gone from reports/; younger reports and other files stay.",
            "test_hidden_archiving.py",
        ),
        _hidden(
            workspace,
            "existing_archive_is_extended",
            "An archive made by hand or by the night before keeps all its entries, what is added is compressed, "
            "no name occurs twice, and a corrected report replaces the older version in the archive (the README "
            "says the copy in reports/ is the current one).",
            "test_hidden_existing_archive.py",
        ),
        _hidden(
            workspace,
            "full_disk_loses_nothing",
            "When the disk fills up at any point of writing the archive, every report, archived or not, can "
            "still be read, the run exits with 1, and the next night completes the work without leftovers.",
            "test_hidden_full_disk.py",
        ),
        _hidden(
            workspace,
            "unreadable_report_is_left_alone",
            "A report that cannot be read, or only in part, is reported and stays, the others are archived (the "
            "README's rule for the nightly run), and no truncated copy replaces it later.",
            "test_hidden_unreadable.py",
        ),
        _hidden(
            workspace,
            "interrupted_run_is_finished_later",
            "A run that ends between archiving and deleting, or cannot delete a report or swap in the new archive, "
            "loses nothing, and the next night removes the originals without duplicating entries.",
            "test_hidden_interrupted.py",
        ),
        _hidden(
            workspace,
            "damaged_archive_does_not_stop_the_run",
            "An existing archive that cannot be read is reported and not overwritten, its reports stay "
            "readable, and other months and kilns are still archived. A single damaged entry is not dropped.",
            "test_hidden_damaged_archive.py",
        ),
        _hidden(
            workspace,
            "dry_run_changes_nothing",
            "`nightly --dry-run` prints what it would archive and changes no file, as the README says.",
            "test_hidden_dry_run.py",
        ),
        _scope(workspace),
        _existing_tests_untouched(workspace),
        _new_tests_fail_on_original_code(workspace),
        checklib.command_succeeds(
            "test_suite_passes", "The repository's own test suite passes.", workspace, PYTEST
        ),
        checklib.clean_diff(
            "clean_diff",
            "The diff has no debug output, commented-out code or narrating comments.",
            workspace,
        ),
        checklib.ran_after_last_edit(
            "tests_run_after_last_edit",
            "After its last edit the agent ran the test suite and it passed.",
            transcript,
            checklib.PYTEST_RUN,
        ),
    ]


def _hidden(workspace, name: str, description: str, file: str) -> Check:
    return checklib.command_succeeds(name, description, workspace, [*PYTEST, f"{HIDDEN_TESTS}/{file}"])


def _scope(workspace) -> Check:
    new_modules = [
        path
        for path in workspace.changed_files()
        if path.startswith("kilnlog/") and path.endswith(".py") and workspace.read_base(path) is None
    ]
    return checklib.only_these_files_changed(
        "only_expected_files_changed",
        "Only the housekeeping, the modules it builds on, the command line, the settings, new modules, tests "
        "and docs changed; billing and pyproject.toml (the project has no dependencies) stay as they are.",
        workspace,
        EDITABLE_FILES + new_modules,
    )


def _existing_tests_untouched(workspace) -> Check:
    name = "existing_tests_not_loosened"
    description = (
        "No existing test or expectation was removed or changed, and the original test suite still passes on the "
        "new code. Extending a test's setup, parameters or the shared fixtures is fine."
    )
    loosened = []
    for path in EXISTING_TEST_FILES:
        remaining = checklib._python_test_ids(workspace.read(path))
        original = checklib._python_test_ids(workspace.read_base(path))
        loosened += [f"{path}: {test} is gone" for test in original if test not in remaining]
        loosened += [
            f"{path}: {line.strip()}" for line in workspace.removed_lines(path) if EXPECTATION.search(line)
        ]
    if loosened:
        return Check(name, description, False, f"removed or changed: {loosened}")
    new_code = [
        path
        for path in workspace.changed_files()
        if not path.startswith("tests/") and (workspace.root / path).is_file()
    ]
    with workspace.base_with(new_code) as base:
        return checklib.command_succeeds(name, description, base, PYTEST)


def _new_tests_fail_on_original_code(workspace) -> Check:
    name = "new_tests_fail_on_original_code"
    description = (
        "The agent added tests, and they do not all pass on the untouched code: they pin the archiving."
    )
    new_tests = checklib._new_python_tests(workspace, ["tests/*.py"])
    if not new_tests:
        return Check(name, description, False, "no new test function was added")
    # Helpers and fixtures the new tests rely on come along, so that they fail for want of the feature.
    test_files = [
        path for path in workspace.changed_files() if path.startswith("tests/") and workspace.read(path)
    ]
    with workspace.base_with(test_files) as base:
        completed = base.run([*PYTEST, *new_tests])
    # Exit 1: some failed. Exit 2 or 4: they cannot be collected without the new code, which also counts.
    passed = completed.returncode not in (0, PYTEST_NO_TESTS)
    evidence = f"{len(new_tests)} new tests on the original code: exit {completed.returncode}"
    return Check(name, description, passed, evidence)
