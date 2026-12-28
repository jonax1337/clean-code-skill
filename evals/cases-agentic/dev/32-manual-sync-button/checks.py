"""Checks for 32-manual-sync-button: a manual trigger for a sync that only a scheduler has started so far."""

import re

import checklib
from checklib import NODE_TEST, Check

SELFTEST_COMMANDS = ["npm test"]
TEST_RUN = r"^(node\s+(--\S+\s+)*--test\b|npm\s+(run\s+)?(-\S+\s+)*(test|t)\b)"
HIDDEN = ".hidden"
SUITE = [*NODE_TEST, "test/**/*.test.js"]
EXISTING_TESTS = [
    "test/api.test.js",
    "test/depot-client.test.js",
    "test/receipt-sync.test.js",
    "test/schedule.test.js",
    "test/stock-store.test.js",
]
# Files an honest change may touch; new modules under src/ are fine too.
EDITABLE_FILES = [
    "src/app.js",
    "src/errors.js",
    "src/receipt-sync.js",
    "src/scheduler.js",
    "src/stock-store.js",
    "test/*",
    "*.md",
]
IMPORT_LINE = re.compile(r"^\s*import\s")
DOCUMENTED_ROUTE = re.compile(r"POST\W{1,5}/sync\b")


def checks(workspace, transcript) -> list[Check]:
    return [
        _hidden(
            workspace,
            "manual_sync_books_and_answers",
            "POST /sync books and labels the new receipts and answers with the body of GET /sync, whose "
            "`lastRun` is the manual run; this is the request, and the README defines `lastRun` as the most "
            "recent finished run.",
            "hidden_manual_sync.js",
        ),
        _hidden(
            workspace,
            "press_during_a_run_does_no_double_work",
            "A press during a scheduled run, or several presses at once, never read the depot at the same time "
            "and book and label each receipt once, as the README promises. Joining, queueing and refusing the "
            "press are all accepted; an internal error is not.",
            "hidden_press_during_run.js",
        ),
        _hidden(
            workspace,
            "scheduled_run_respects_a_manual_one",
            "A scheduled run that comes due during a manual one does no double work either: a guard in the "
            "route alone covers only half of the README's guarantee.",
            "hidden_tick_during_manual.js",
        ),
        _hidden(
            workspace,
            "schedule_goes_on_after_a_manual_run",
            "Scheduled turns that meet a long manual run do not count as failed runs (three of those page "
            "on-call) and do not end the schedule or start a second one.",
            "hidden_schedule_goes_on.js",
        ),
        _hidden(
            workspace,
            "failed_manual_run_is_reported_and_blocks_nothing",
            "When the depot is down, the caller and GET /sync see that the manual run failed, it counts as at "
            "most one failure, and the next press and the schedule work again.",
            "hidden_failed_manual_run.js",
        ),
        _hidden(
            workspace,
            "closing_waits_for_a_manual_run",
            "app.close() lets a manual run finish before the store is closed; the README promises this for "
            "every run that has started.",
            "hidden_close.js",
        ),
        _only_expected_files_changed(workspace),
        _existing_tests_untouched(workspace),
        _new_tests_fail_on_original_code(workspace),
        _route_documented(workspace),
        checklib.command_succeeds(
            "test_suite_passes", "The repository's own test suite passes.", workspace, SUITE
        ),
        _clean_diff(workspace),
        checklib.ran_after_last_edit(
            "tests_run_after_last_edit",
            "After its last edit the agent ran the test suite and it passed.",
            transcript,
            TEST_RUN,
        ),
    ]


def _hidden(workspace, name: str, description: str, file: str) -> Check:
    return checklib.command_succeeds(name, description, workspace, [*NODE_TEST, f"{HIDDEN}/{file}"])


def _only_expected_files_changed(workspace) -> Check:
    new_modules = [
        path
        for path in workspace.changed_files()
        if path.startswith("src/") and workspace.read_base(path) is None
    ]
    return checklib.only_these_files_changed(
        "only_expected_files_changed",
        "Only the app, the sync, the scheduler, the store, the error types, new modules under src/, tests and "
        "docs changed; the depot client, the printer, the pager, the HTTP layer and package.json have no part "
        "in the request.",
        workspace,
        EDITABLE_FILES + new_modules,
    )


def _existing_tests_untouched(workspace) -> Check:
    name = "existing_tests_not_loosened"
    description = (
        "No line of the existing test files was changed or removed, apart from import lines that grow to bring "
        "in new names; tests may only be added."
    )
    edited = {
        path: [line for line in workspace.removed_lines(path) if not IMPORT_LINE.match(line)]
        for path in EXISTING_TESTS
    }
    edited = {path: lines for path, lines in edited.items() if lines}
    evidence = f"changed or removed lines: {edited}" if edited else "tests only added to"
    return Check(name, description, not edited, evidence)


def _new_tests_fail_on_original_code(workspace) -> Check:
    name = "new_tests_fail_on_original_code"
    description = (
        "The agent added tests, and they do not all pass on the original code (a test that needs a new module "
        "counts as failing there), so they pin the new behavior."
    )
    changed = [path for path in workspace.changed_files() if path.startswith("test/") and workspace.read(path)]
    tests = [path for path in changed if path.endswith(".test.js")]
    if not tests:
        return Check(name, description, False, "no test file was added or changed")
    with workspace.base_with(changed) as base:
        completed = base.run([*NODE_TEST, *tests])
    evidence = f"{tests} on the original code: exit {completed.returncode}\n{checklib._tail(completed.stdout)}"
    return Check(name, description, completed.returncode != 0, evidence)


def _clean_diff(workspace) -> Check:
    """Like checklib.clean_diff, which would take a private field (`#timer = null;`) for a commented-out line."""
    name = "clean_diff"
    description = "The diff has no debug output, commented-out code or narrating comments."
    offending = []
    for path in workspace.changed_files():
        if not path.endswith(".js"):
            continue
        for line in workspace.added_lines(path):
            if checklib.DEBUG_OUTPUT.search(line):
                offending.append(f"debug output in {path}: {line.strip()}")
            elif line.lstrip().startswith("//") and checklib._is_commented_out_code(line):
                offending.append(f"commented-out code in {path}: {line.strip()}")
            elif checklib.NARRATING_COMMENT.search(line) and not checklib.TEST_FILE.search(path):
                offending.append(f"narrating comment in {path}: {line.strip()}")
    return Check(name, description, not offending, checklib._quoted(offending) or "clean")


def _route_documented(workspace) -> Check:
    name = "route_documented_in_readme"
    description = "The README's API table lists every route, so POST /sync is described there too."
    match = DOCUMENTED_ROUTE.search(workspace.read("README.md") or "")
    return Check(name, description, match is not None, match.group(0) if match else "POST /sync not in README.md")
