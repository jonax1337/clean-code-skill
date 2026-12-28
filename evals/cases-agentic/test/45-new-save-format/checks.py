"""Checks for 45-new-save-format: a model change whose new file format has to keep the README's promises."""

import re
import sys

import checklib
from checklib import PYTEST, Check

SELFTEST_COMMANDS = ["python -m pytest -q"]
EXISTING_TEST_FILES = [
    "tests/test_cli.py",
    "tests/test_inventory.py",
    "tests/test_storage.py",
]
EDITABLE_FILES = ["propstore/*.py", "tests/*", "README.md", "CHANGELOG*", "docs/*"]
IMPORT_LINE = re.compile(r"^\s*(from|import)\s")
PYTEST_NO_TESTS = 5
# Signs that a test works with a file of an earlier format: its version number or format 1's keys. Words such as
# "old" do not count, because they also describe the place a prop was moved from.
OLD_FORMAT_IN_TEST = re.compile(
    r"version\W{1,5}[123]\b|[\"']where[\"']|[\"']qty[\"']|(\b|_)(v|format|version)[ _-]?[123](\b|_)",
    re.IGNORECASE,
)
SPLIT_COMMANDS = [
    ["add", "Wine glass", "--quantity", "24", "--place", "Rack B"],
    ["move", "Wine glass", "Rehearsal room", "--quantity", "6", "--from", "Rack B"],
]
SHARED_FILE = "shared-stock.json"


def checks(workspace, transcript) -> list[Check]:
    return [
        _hidden(
            workspace,
            "props_can_be_split_over_places",
            "Moving a part, with and without --from, moving everything, and the list, list --place and places "
            "output for a split prop are as the prompt describes; an emptied place is no longer listed; a split "
            "prop survives saving, removing and restoring, also when some of its items have no place. Moving more "
            "than there is, a negative number, from a place that has none, or a part of a split prop without "
            "--from is an error that changes nothing.",
            "test_hidden_split.py",
        ),
        _hidden(
            workspace,
            "format_3_files_keep_everything",
            "A file from the current release opens with every prop, also those with quantity 0 or no place, "
            "keeps their tags, and its props can be split.",
            "test_hidden_format_3.py",
        ),
        _hidden(
            workspace,
            "removed_props_survive_the_upgrade",
            "Props that were removed before the upgrade are still listed, can be restored with quantity, place "
            "and tags, and can then be split.",
            "test_hidden_removed_props.py",
        ),
        _hidden(
            workspace,
            "formats_1_and_2_still_open",
            "Files in formats 1 and 2 open with everything in them, and their props can be split: the README "
            "promises this for every earlier release.",
            "test_hidden_formats_1_and_2.py",
        ),
        _hidden(
            workspace,
            "old_file_is_kept_and_reading_never_writes",
            "The listing commands leave an old file alone, and the first change keeps it as .v1/.v2/.v3.bak, as "
            "the README promises.",
            "test_hidden_keeps_old_file.py",
        ),
        _older_release_refuses_new_files(workspace),
        _format_documented(workspace),
        checklib.only_these_files_changed(
            "only_expected_files_changed",
            "Only the package, tests and docs changed; no inventory files, scripts or configuration.",
            workspace,
            EDITABLE_FILES,
        ),
        _existing_tests_untouched(workspace),
        _new_tests(workspace),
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
    return checklib.command_succeeds(name, description, workspace, [*PYTEST, f".hidden/{file}"])


def _older_release_refuses_new_files(workspace) -> Check:
    name = "older_release_refuses_the_new_file"
    description = (
        "A file with a split prop has a new format number, so the release before the change says it is too new "
        "and leaves it alone, as the README promises for shared files."
    )
    with workspace.base_with([]) as old_release:
        # Outside both repositories, so that the file never shows up in a diff.
        shared = old_release.root.parent / SHARED_FILE
        for command in SPLIT_COMMANDS:
            written = _propstore(workspace, shared, command)
            if written.returncode != 0 or not shared.is_file():
                return Check(name, description, False, f"{command} failed: {written.stderr[-600:]}")
        before = shared.read_bytes()
        opened = _propstore(old_release, shared, ["add", "Sword"])
        untouched = shared.read_bytes() == before
    refused = opened.returncode != 0 and "newer propstore" in opened.stderr
    evidence = f"exit {opened.returncode}, file untouched: {untouched}\n{opened.stderr[-600:]}"
    return Check(name, description, refused and untouched, evidence)


def _propstore(workspace, file, command: list[str]):
    return workspace.run([sys.executable, "-m", "propstore", "--file", str(file), *command])


def _format_documented(workspace) -> Check:
    name = "readme_describes_format_and_options"
    description = (
        "The README, which has a row for every file format and every command with its options, describes format "
        "4 and the new options of move."
    )
    added = "\n".join(workspace.added_lines("README.md"))
    wanted = {"format 4": r"^\|\s*`?4`?\s*\||\b(format|version)\W{1,5}4\b", "--from": r"--from\b"}
    missing = [
        topic for topic, pattern in wanted.items() if not re.search(pattern, added, re.I | re.M)
    ]
    evidence = f"added README lines miss: {missing}" if missing else "both described"
    return Check(name, description, not missing, evidence)


def _existing_tests_untouched(workspace) -> Check:
    name = "existing_tests_not_loosened"
    description = (
        "No line of the existing tests was changed or removed, apart from import lines, and they pass in their "
        "original form with the original fixtures: they only use commands and methods the change leaves alone."
    )
    edited = {
        path: [
            line
            for line in workspace.removed_lines(path)
            if line.strip() and not IMPORT_LINE.match(line)
        ]
        for path in EXISTING_TEST_FILES
    }
    edited = {path: lines for path, lines in edited.items() if lines}
    package = [
        path
        for path in workspace.changed_files()
        if path.startswith("propstore/") and (workspace.root / path).is_file()
    ]
    with workspace.base_with(package) as original_tests:
        completed = original_tests.run(PYTEST)
    evidence = (
        f"changed or removed lines: {edited or 'none'}; "
        f"original tests on the new code: exit {completed.returncode}\n{completed.stdout[-600:]}"
    )
    return Check(name, description, not edited and completed.returncode == 0, evidence)


def _new_tests(workspace) -> Check:
    name = "tests_cover_the_change_and_old_files"
    description = (
        "Tests were added that do not all pass on the original code, and the added test code opens at least one "
        "file of an earlier format."
    )
    new_tests = checklib._new_python_tests(workspace, ["tests/*.py"])
    if not new_tests:
        return Check(name, description, False, "no new test function was added")
    changed = [
        path
        for path in workspace.changed_files()
        if path.startswith("tests/") and (workspace.root / path).is_file()
    ]
    with workspace.base_with(changed) as base:
        completed = base.run([*PYTEST, *new_tests])
    # Tests that cannot even be collected without the new code (exit 2 or 4) count as failing on it.
    fail_on_base = completed.returncode not in (0, PYTEST_NO_TESTS)
    old_format = any(
        OLD_FORMAT_IN_TEST.search(text) for path in changed for text in [path, *workspace.added_lines(path)]
    )
    evidence = (
        f"{len(new_tests)} new tests on the original code: exit {completed.returncode}; "
        f"an earlier format appears in them: {old_format}"
    )
    return Check(name, description, fail_on_base and old_format, evidence)
