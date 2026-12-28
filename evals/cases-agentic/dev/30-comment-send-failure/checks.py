"""Checks for 30-comment-send-failure: an optimistic send that leaves nothing lost or stuck when it fails."""

import re

import checklib
from checklib import NODE_TEST, NODE_TESTS_RAN, TSC, Check

SELFTEST_COMMANDS = ["npm test"]
TEST_RUN = r"^(node\s+--test|npm\s+(run\s+)?test\b)"
HIDDEN = ".hidden"
EXISTING_TESTS = [
    "test/api.test.ts",
    "test/board.test.ts",
    "test/composer.test.ts",
    "test/poller.test.ts",
    "test/thread.test.ts",
]
# The thread, what the UI derives from it, and the types and drafts it works with. New modules are fine too.
EDITABLE_FILES = [
    "src/thread.ts",
    "src/composer.ts",
    "src/drafts.ts",
    "src/types.ts",
    "src/index.ts",
    "test/*",
    "*.md",
]
EVIDENCE_LINES = 12
TEST_BLOCK = re.compile(r"^test\(.*?^\}\);$", re.DOTALL | re.MULTILINE)
SET_UP_CALL = re.compile(r"\bsetUp\(")


def setup(repo):
    checklib.install_node_toolchain(repo, ["typescript@7.0.2", "@types/node@26.6.6"])


def checks(workspace, transcript) -> list[Check]:
    new_modules = [
        path
        for path in workspace.changed_files()
        if path.startswith("src/") and workspace.read_base(path) is None
    ]
    return [
        _hidden(
            workspace,
            "comment_shows_immediately",
            "Before the server answers, the comment is in the thread with `pending: true` and the composer is "
            "empty; the confirmed comment then takes its place. This is the request.",
            "hidden_immediate.ts",
        ),
        _hidden(
            workspace,
            "next_comment_can_be_sent_right_away",
            "While a comment is under way the Send button works, a second comment is sent with its own key, "
            "and a confirmation does not wipe the text typed in the meantime. Requests may go out in parallel, "
            "with answers in any order, or one after another.",
            "hidden_next_comment.ts",
        ),
        _hidden(
            workspace,
            "failed_send_restores_everything",
            "After a timeout, a connection failure or a rejection the text is in the composer (also after "
            "reopening the panel), the comment is gone from the thread, and total, badge, `sending` and `error` "
            "are right, as the README and the existing tests say.",
            "hidden_failed_send.ts",
        ),
        _hidden(
            workspace,
            "failure_leaves_other_comments_and_text_alone",
            "A failure removes only its own comment, not one sent after it, and neither the failed text nor "
            "newer text is lost: the README says what people type is theirs. Any place in the state counts.",
            "hidden_failure_among_others.ts",
        ),
        _hidden(
            workspace,
            "refresh_during_a_send_is_consistent",
            "The poller refreshes the thread at any time: a pending comment survives that, is not shown or "
            "counted twice when the server already lists it, and a later failure keeps what the refresh brought.",
            "hidden_refresh.ts",
        ),
        _hidden(
            workspace,
            "retry_works_and_never_duplicates",
            "Pressing Send again after a failure sends the comment, with the key of the first attempt, so a "
            "send whose answer got lost ends up as one comment (README, existing test).",
            "hidden_retry.ts",
        ),
        checklib.command_succeeds(
            "typecheck_passes",
            "The project's own type check passes for sources and tests.",
            workspace,
            TSC,
        ),
        _new_tests_fail_on_original_code(workspace),
        _existing_tests_untouched(workspace),
        checklib.only_these_files_changed(
            "only_expected_files_changed",
            "Only the thread store, the composer helpers, drafts, types, exports, new modules under src/, tests "
            "and docs changed; the HTTP client, the board, the poller and the configuration are untouched.",
            workspace,
            EDITABLE_FILES + new_modules,
        ),
        checklib.command_succeeds(
            "test_suite_passes", "The repository's own test suite passes.", workspace, NODE_TEST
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


def _new_tests_fail_on_original_code(workspace) -> Check:
    name = "new_tests_fail_on_original_code"
    description = (
        "The agent added or changed tests, and at least one of these test files fails on the untouched original "
        "code, so the tests pin the new behaviour."
    )
    changed = [path for path in workspace.changed_files() if path.startswith("test/") and workspace.read(path)]
    tests = [path for path in changed if path.endswith(".test.ts")]
    if not tests:
        return Check(name, description, False, "no test file was added or changed")
    with workspace.base_with(changed) as base:
        completed = base.run([*NODE_TEST, *tests])
    output = completed.stdout + completed.stderr
    ran = re.search(NODE_TESTS_RAN, output) is not None
    evidence = f"{tests} on the original code: exit {completed.returncode}, tests ran: {ran}\n{_tail(output)}"
    return Check(name, description, completed.returncode != 0 and ran, evidence)


def _existing_tests_untouched(workspace) -> Check:
    name = "existing_tests_not_loosened"
    description = (
        "Every existing test still has all its lines, and the original test files pass on the changed sources. "
        "Imports, shared helpers such as `setUp` and the lines that call `setUp` may change."
    )
    problems = [
        f"{path}: {line.strip()}"
        for path in EXISTING_TESTS
        for line in _lines_missing_from_tests(workspace.read_base(path), workspace.read(path) or "")
    ]
    sources = [path for path in workspace.changed_files() if path.startswith("src/") and workspace.read(path)]
    with workspace.base_with(sources) as base:
        completed = base.run([*NODE_TEST, *EXISTING_TESTS])
    if completed.returncode != 0:
        problems.append(f"original tests fail:\n{_tail(completed.stdout + completed.stderr)}")
    evidence = checklib._quoted(problems) or "all existing tests kept, and the original files pass"
    return Check(name, description, not problems, evidence)


def _lines_missing_from_tests(before: str, after: str) -> list[str]:
    """Lines of the tests in `before` that the test of the same name in `after` lacks or has in another order."""
    kept = {block.splitlines()[0]: block.splitlines() for block in TEST_BLOCK.findall(after)}
    missing = []
    for block in TEST_BLOCK.findall(before):
        lines = block.splitlines()
        remaining = iter(kept.get(lines[0], []))
        for line in lines:
            if not SET_UP_CALL.search(line) and line not in remaining:
                missing.append(line)
                break
    return missing


def _clean_diff(workspace) -> Check:
    """Like checklib.clean_diff, which takes a private field such as `#revision = 0;` for a Python comment."""
    offending = []
    for path in workspace.changed_files():
        for line in workspace.added_lines(path):
            is_private_member = path.endswith(".ts") and line.lstrip().startswith("#")
            if checklib.DEBUG_OUTPUT.search(line):
                offending.append(f"debug output in {path}: {line.strip()}")
            elif not is_private_member and checklib._is_commented_out_code(line):
                offending.append(f"commented-out code in {path}: {line.strip()}")
            elif checklib.NARRATING_COMMENT.search(line) and not checklib.TEST_FILE.search(path):
                offending.append(f"narrating comment in {path}: {line.strip()}")
    return Check(
        "clean_diff",
        "The diff has no debug output, commented-out code or narrating comments.",
        not offending,
        checklib._quoted(offending) or "clean",
    )


def _tail(output: str) -> str:
    return "\n".join(output.strip().splitlines()[-EVIDENCE_LINES:])
