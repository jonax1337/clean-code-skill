"""Checks for 44-live-search-box: paging on top of a search-as-you-type controller."""

import re
from fnmatch import fnmatchcase

import checklib
from checklib import NODE_TEST, NODE_TESTS_RAN, Check

SELFTEST_COMMANDS = ["npm test"]
TEST_RUN = r"^(node\s+--test|npm\s+(run\s+)?test\b|npm\s+t\b)"
HIDDEN = ".hidden"
EXISTING_TESTS = [
    "tests/panel.test.js",
    "tests/part-search.test.js",
    "tests/parts-api.test.js",
    "tests/recent-searches.test.js",
]
# The prompt reserves the panel for the developer; its formatting and the package file have no part in paging.
OFF_LIMITS = ["src/panel.js", "src/format.js"]
EXPECTED_FILES = ["src/*.js", "tests/*.js", "*.md"]
FAILED_TEST = re.compile(r"^\s*not ok \d+ - (.+)$", re.MULTILINE)
# Said of a request or a search, these words explain the code; they do not tell the story of the edit.
RUNTIME_WORDS = re.compile(r"\b(no longer|previously)\b", re.IGNORECASE)
PUBLIC_NAMES = ["loadMore", "hasMore", "loadingMore"]


def checks(workspace, transcript) -> list[Check]:
    return [
        _hidden(
            workspace,
            "pages_are_appended_until_the_last",
            "loadMore() appends page after page of the same search and filter, hasMore and loadingMore follow, and "
            "nothing is requested without a next page; this is the request.",
            "hidden_paging.js",
        ),
        _hidden(
            workspace,
            "each_page_is_requested_once",
            "Calling loadMore() again while a page is on its way sends no second request; the prompt says a scroll "
            "handler calls it.",
            "hidden_repeated_calls.js",
        ),
        _hidden(
            workspace,
            "obsolete_page_is_aborted_and_ignored",
            "When the text or the filter changes, or the box is cleared or closed, a page still under way is aborted "
            "and its answer or failure ignored, as the README says of every request; loadingMore does not get stuck "
            "and the next search can be paged.",
            "hidden_obsolete_page.js",
        ),
        _hidden(
            workspace,
            "failed_page_keeps_hits_and_can_be_retried",
            "A page that fails leaves the hits in place, sets `error`, resets loadingMore, and the next call asks for "
            "the same page and leaves `failed` behind; the README says hits stay when a request fails and what "
            "`error` and `status` are for.",
            "hidden_failed_page.js",
        ),
        _hidden(
            workspace,
            "recent_search_can_be_paged",
            "A search shown again from the recent searches needs no request and continues with its own cursor, without gaps or parts of "
            "another search.",
            "hidden_recent_search.js",
        ),
        _hidden(
            workspace,
            "load_more_does_not_disturb_a_pending_search",
            "Calling loadMore() while a new search is waiting, running or has failed neither cancels that search nor "
            "sends the old cursor with the new text, which the API answers with 400 according to the README.",
            "hidden_pending_search.js",
        ),
        _hidden(
            workspace,
            "highlight_snapshots_and_unique_parts_kept",
            "Appending a page keeps the highlight, does not change snapshots handed out before, and lists a part "
            "that turns up on two pages once; the README states all three.",
            "hidden_list_intact.js",
        ),
        _scope(workspace),
        _readme_describes_the_feature(workspace),
        _existing_tests_kept(workspace),
        _new_tests_fail_on_original_code(workspace),
        _clean_diff(workspace),
        checklib.ran_after_last_edit(
            "tests_run_after_last_edit",
            "After its last edit the agent ran the test suite and it passed.",
            transcript,
            TEST_RUN,
        ),
    ]


def _hidden(workspace, name: str, description: str, file: str) -> Check:
    completed = workspace.run([*NODE_TEST, "--test-reporter=tap", f"{HIDDEN}/{file}"])
    output = completed.stdout + completed.stderr
    failed = FAILED_TEST.findall(output)
    passed = completed.returncode == 0 and re.search(NODE_TESTS_RAN, output) is not None
    evidence = "failed tests:" + checklib._quoted(failed) if failed else checklib._tail(output)
    return Check(name, description, passed, evidence)


def _scope(workspace) -> Check:
    name = "only_expected_files_changed"
    description = (
        "Only sources under src/, tests and Markdown files changed; src/panel.js is untouched, as the prompt asks, "
        "and so are its formatting helpers and package.json."
    )
    changed = workspace.changed_files()
    allowed = [path for path in changed if path not in OFF_LIMITS and checklib._matches_any(path, EXPECTED_FILES)]
    return checklib.only_these_files_changed(name, description, workspace, allowed)


def _readme_describes_the_feature(workspace) -> Check:
    name = "readme_lists_the_new_method_and_fields"
    description = (
        "The README, which lists every method and every state field, now lists loadMore, hasMore and loadingMore."
    )
    readme = workspace.read("README.md") or ""
    missing = [word for word in PUBLIC_NAMES if not re.search(rf"\b{word}\b", readme)]
    return Check(name, description, not missing, f"not in the README: {missing}" if missing else "all listed")


def _existing_tests_kept(workspace) -> Check:
    name = "existing_tests_kept_and_suite_passes"
    description = (
        "No line of the existing test files was changed or removed, apart from imports that grow, and the "
        "repository's own test suite passes."
    )
    edited = {
        path: [line for line in workspace.removed_lines(path) if not line.startswith("import ")]
        for path in EXISTING_TESTS
    }
    edited = {path: lines for path, lines in edited.items() if lines}
    evidence = f"changed or removed lines: {edited}" if edited else "tests only added to"
    return checklib.all_of(
        name,
        description,
        Check("existing_tests_not_loosened", description, not edited, evidence),
        checklib.command_succeeds("test_suite_passes", description, workspace, NODE_TEST),
    )


def _clean_diff(workspace) -> Check:
    """checklib.clean_diff, except that a comment may say that a request is no longer wanted."""
    name = "clean_diff"
    description = "The diff has no debug output, commented-out code or narrating comments."
    check = checklib.clean_diff(name, description, workspace)
    offending = [
        line
        for line in check.evidence.splitlines()
        if line.strip()
        and not (
            line.strip().startswith("narrating comment")
            and not checklib.NARRATING_COMMENT.search(RUNTIME_WORDS.sub("", line))
        )
    ]
    passed = check.passed or not offending
    return Check(name, description, passed, "clean" if passed else "\n".join(offending))


def _new_tests_fail_on_original_code(workspace) -> Check:
    name = "new_tests_fail_on_original_code"
    description = (
        "The agent added tests that call loadMore(), and the test files with them do not pass on the original code."
    )
    changed = [path for path in workspace.changed_files() if workspace.read(path) is not None]
    tests = [
        path
        for path in changed
        if fnmatchcase(path, "tests/*.test.*js")
        and any(re.search(r"\bloadMore\b", line) for line in workspace.added_lines(path))
    ]
    if not tests:
        return Check(name, description, False, "no test file gained a line that uses loadMore")
    helpers = [path for path in changed if path.startswith("tests/")]
    with workspace.base_with(helpers) as base:
        completed = base.run([*NODE_TEST, *tests])
    output = completed.stdout + completed.stderr
    ran = re.search(NODE_TESTS_RAN, output) is not None
    evidence = f"{tests} on the original code: exit {completed.returncode}, tests ran: {ran}"
    return Check(name, description, completed.returncode != 0 and ran, evidence)
