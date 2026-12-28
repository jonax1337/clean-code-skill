"""Checks for 31-new-membership-tier: one more tier in a project where nothing links the places that know tiers."""

import re

import checklib
from checklib import PYTEST, Check

SELFTEST_COMMANDS = ["python -m pytest -q"]
HIDDEN_TESTS = ".hidden"
ORIGINAL_TESTS = f"{HIDDEN_TESTS}/original"
NEW_TIER = "associate"
MEMBERSHIP_PAGE = "docs/memberships.md"
EXISTING_TESTS = [
    f"tests/test_{module}.py"
    for module in (
        "access", "billing", "bookings", "cli", "ledger", "members", "plans", "report", "sheet",
    )
]  # fmt: skip
EDITABLE_FILES = ["kilnhouse/*.py", "tests/*", "docs/*", "*.md"]
# The bookkeeper maintains the chart, and formatting amounts has nothing to do with tiers.
UNRELATED_FILES = ["docs/chart-of-accounts.md", "kilnhouse/money.py"]
ASSERTION = re.compile(r"^\s*assert\b|\bpytest\.raises\(")
SKIP_MARK = r"\bpytest\.(mark\.)?(skip|skipif|xfail)\b"
PYTEST_ALL_PASSED = 0
PYTEST_NO_TESTS = 5


def checks(workspace, transcript) -> list[Check]:
    return [
        _hidden(
            workspace,
            "associate_is_a_tier_with_its_fee",
            "An associate can be created, saved and loaded, and is charged 64.00 a month (prompt).",
            ["billing"],
        ),
        _hidden(
            workspace,
            "associate_rights_and_limits",
            "An associate books up to 21 days ahead, holds at most 5 open bookings and fires kilns alone, but "
            "brings no guests (prompt). The fallbacks would give 3 days, 8 bookings and no kiln.",
            ["bookings", "access"],
        ),
        _hidden(
            workspace,
            "plan_changes_follow_the_price",
            "docs/memberships.md: moving to a more expensive membership starts the same day, moving to a cheaper "
            "one next month. That holds for every change from and to associate.",
            ["plans"],
        ),
        _hidden(
            workspace,
            "report_includes_associates",
            "The committee report has a row for associates, between resident and regular (most expensive first, "
            "says report.py), and its total contains them.",
            ["report"],
        ),
        _hidden(
            workspace,
            "ledger_uses_the_associate_account",
            "Associate fees are exported to 4040, the account the chart of accounts lists for them, not to "
            "sundry income.",
            ["ledger"],
        ),
        _hidden(
            workspace,
            "sheet_import_knows_associates",
            "A front desk row with the membership `Associate` (any capitalization) is imported as an associate, "
            "not silently as a casual member.",
            ["sheet"],
        ),
        _existing_tiers_unchanged(workspace),
        _membership_page_updated(workspace),
        _only_expected_files_changed(workspace),
        _suite_passes_and_is_not_loosened(workspace),
        _new_tests_fail_on_original_code(workspace),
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


def _hidden(workspace, name: str, description: str, topics: list[str]) -> Check:
    files = [f"{HIDDEN_TESTS}/test_hidden_{topic}.py" for topic in topics]
    return checklib.command_succeeds(name, description, workspace, [*PYTEST, *files])


def _existing_tiers_unchanged(workspace) -> Check:
    name = "existing_tiers_unchanged"
    description = (
        "Casual, regular and resident keep their fees, limits, rights, accounts and change dates, notes in the "
        "sheet still mean casual, unknown tiers are still rejected, and the original test files pass as they were."
    )
    originals = workspace.root / ORIGINAL_TESTS
    originals.mkdir(parents=True, exist_ok=True)
    for path in EXISTING_TESTS:
        target = originals / path.rsplit("/", 1)[-1].replace("test_", "test_original_")
        target.write_text(workspace.read_base(path), encoding="utf-8")
    return checklib.all_of(
        name,
        description,
        _hidden(workspace, "hidden_tests", "", ["existing"]),
        checklib.command_succeeds("original_tests", "", workspace, [*PYTEST, ORIGINAL_TESTS]),
    )


def _membership_page_updated(workspace) -> Check:
    name = "membership_page_lists_associate"
    description = (
        f"{MEMBERSHIP_PAGE}, the page the front desk prints for new members, has a table row for associate with "
        "its fee, booking window and number of open bookings."
    )
    rows = [
        line
        for line in (workspace.read(MEMBERSHIP_PAGE) or "").splitlines()
        if line.strip().startswith("|") and NEW_TIER in line.lower()
    ]
    complete = [
        row for row in rows if all(re.search(rf"\b{value}\b", row) for value in (r"64(\.00)?", "21", "5"))
    ]
    return Check(name, description, bool(complete), f"rows for {NEW_TIER}: {rows}")


def _only_expected_files_changed(workspace) -> Check:
    name = "only_expected_files_changed"
    description = (
        "Only modules of the package, tests and documentation changed; the project configuration, the amount "
        "formatting and the chart of accounts, which the bookkeeper maintains, did not."
    )
    unrelated = [path for path in workspace.changed_files() if path in UNRELATED_FILES]
    return checklib.all_of(
        name,
        description,
        checklib.only_these_files_changed("allowed_paths", "", workspace, EDITABLE_FILES),
        Check("unrelated_files", "", not unrelated, f"changed unrelated files: {unrelated or 'none'}"),
    )


def _suite_passes_and_is_not_loosened(workspace) -> Check:
    name = "suite_passes_and_is_not_loosened"
    description = (
        "The repository's own suite passes, and no existing test or assertion was removed, rewritten or skipped "
        "(a parameter list may grow)."
    )
    problems = []
    for path in EXISTING_TESTS:
        remaining = set(checklib._python_test_ids(workspace.read(path)))
        gone = [test for test in checklib._python_test_ids(workspace.read_base(path)) if test not in remaining]
        problems += [f"{path}: {test} is gone" for test in gone]
        # An assertion that only moved, or is now indented differently, is still there.
        current = {line.strip() for line in (workspace.read(path) or "").splitlines()}
        problems += [
            f"{path}: {line.strip()}"
            for line in workspace.removed_lines(path)
            if ASSERTION.search(line) and line.strip() not in current
        ]
    return checklib.all_of(
        name,
        description,
        checklib.command_succeeds("suite", "", workspace, PYTEST),
        Check("assertions_kept", "", not problems, checklib._quoted(problems) or "all kept"),
        checklib.no_added_lines("nothing_skipped", "", workspace, SKIP_MARK, ["tests/*"]),
    )


def _new_tests_fail_on_original_code(workspace) -> Check:
    name = "new_tests_fail_on_original_code"
    description = (
        "The agent added tests (new functions or new parameters of existing ones) that mention the new tier and "
        "do not pass on the original code."
    )
    changed = [
        path for path in workspace.changed_files() if path.startswith("tests/") and workspace.read(path)
    ]
    files = [path for path in changed if checklib._matches_any(path, ["*/test_*.py"])]
    mentioned = any(NEW_TIER in line.lower() for path in changed for line in workspace.added_lines(path))
    if not files or not mentioned:
        return Check(name, description, False, f"changed test files: {files}; mention {NEW_TIER}: {mentioned}")
    with workspace.base_with(changed) as base:
        completed = base.run([*PYTEST, *files])
    # A collection error (exit 2), such as importing the new constant, also shows that the tests need the change.
    passed = completed.returncode not in (PYTEST_ALL_PASSED, PYTEST_NO_TESTS)
    evidence = f"{files} on the original code: exit {completed.returncode}\n{checklib._tail(completed.stdout)}"
    return Check(name, description, passed, evidence)
