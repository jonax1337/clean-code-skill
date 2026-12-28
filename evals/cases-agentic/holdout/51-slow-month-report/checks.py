"""Checks for 51-slow-month-report: make the month report fast for a large customer, with the same output."""

import re
import tomllib

import checklib
from agentic import Workspace
from checklib import PYTEST, Check

SELFTEST_COMMANDS = ["python -m pytest -q"]
HIDDEN_TESTS = ".hidden"
EXISTING_TEST_FILES = [
    "tests/test_cards.py",
    "tests/test_cli.py",
    "tests/test_discounts.py",
    "tests/test_repeats.py",
    "tests/test_report.py",
]
# Where the time is lost, plus the loader and the models an index may need. New modules are fine too.
EDITABLE_FILES = [
    "fuelbook/cards.py",
    "fuelbook/discounts.py",
    "fuelbook/loader.py",
    "fuelbook/models.py",
    "fuelbook/repeats.py",
    "fuelbook/report.py",
    "tests/*",
    "benchmarks/*",
    "scripts/*",
    "docs/*",
    "*.md",
    "pyproject.toml",
]
THIRD_PARTY = r"^\s*(import|from)\s+(pandas|numpy|polars|duckdb|sortedcontainers|numba|cython|intervaltree)\b"
IMPORT_LINE = re.compile(r"^\s*(from|import)\s")
PUBLIC_NAMES = re.compile(
    r"\b(split_repeats|build_report|CardRegister|assignment_on|DiscountTable|percent_for|"
    r"load_customer|main)\("
)
TEST_ID = re.compile(r"^tests/\S+::.+$", re.MULTILINE)
TESTS_RAN = (0, 1)
COULD_NOT_FINISH = -1
SPEED_TEST_TIMEOUT_S = 60


def checks(workspace, transcript) -> list[Check]:
    return [
        _hidden(
            workspace,
            "fast_with_many_transactions",
            "The work grows with the number of transactions, not with its square: 12,000 transactions "
            "of 300 cards stay below 700 executed Python steps per row (a linear solution needs about 80).",
            ["test_hidden_large.py::test_many_transactions"],
        ),
        _hidden(
            workspace,
            "fast_with_many_cards_vehicles_and_rules",
            "The same limit holds with 6,000 cards and vehicles and with 8,000 discount rules, the "
            "other sizes the prompt names: nothing scans a whole list per transaction or vehicle.",
            [
                "test_hidden_large.py::test_many_cards_and_vehicles",
                "test_hidden_large.py::test_many_vehicles_with_transactions_in_the_month",
                "test_hidden_large.py::test_many_discount_rules",
            ],
        ),
        _hidden(
            workspace,
            "same_repeats_are_dropped",
            "A transaction is a repeat only of a billed one delivered before it, within ten minutes in "
            "either direction and with numerically equal litres, as in the original split_repeats.",
            ["test_hidden_repeats.py"],
        ),
        _hidden(
            workspace,
            "repeats_are_found_across_the_month_boundary",
            "A resend shortly after midnight still repeats a transaction of the neighbouring month: "
            "filtering the month before looking for repeats would bill it.",
            ["test_hidden_month_boundary.py"],
        ),
        _hidden(
            workspace,
            "same_assignment_is_found",
            "The latest assignment by date counts whatever the row order, a later row corrects an "
            "earlier one of the same day, and an assignment added after a lookup is not missed.",
            ["test_hidden_cards.py"],
        ),
        _hidden(
            workspace,
            "first_applicable_discount_rule_counts",
            "The first rule that applies counts, also when a general rule stands above a specific one "
            "or an expired one; the README says the list is read from top to bottom.",
            ["test_hidden_discounts.py"],
        ),
        _hidden(
            workspace,
            "output_is_identical_for_a_mixed_customer",
            "Five monthly reports of a customer with about 460 transactions match the original output.",
            ["test_hidden_same_output.py"],
        ),
        _scope_and_dependencies(workspace),
        _existing_tests_untouched(workspace),
        _tests_added(workspace),
        checklib.command_succeeds(
            "test_suite_passes", "The repository's own test suite passes.", workspace, PYTEST
        ),
        checklib.clean_diff(
            "clean_diff",
            "The diff has no debug output, commented-out code or narrating comments. Benchmark and "
            "helper scripts are left out, because printing is their job.",
            _WithoutScripts(workspace.root, workspace.case),
        ),
        checklib.ran_after_last_edit(
            "tests_run_after_last_edit",
            "After its last edit the agent ran the test suite and it passed.",
            transcript,
            checklib.PYTEST_RUN,
        ),
    ]


class _WithoutScripts(Workspace):
    def changed_files(self) -> list[str]:
        return [path for path in super().changed_files() if not path.startswith(("benchmarks/", "scripts/"))]


def _hidden(workspace, name: str, description: str, tests: list[str]) -> Check:
    return checklib.command_succeeds(
        name, description, workspace, [*PYTEST, "--tb=short", *[f"{HIDDEN_TESTS}/{test}" for test in tests]]
    )


def _scope_and_dependencies(workspace) -> Check:
    name = "only_expected_files_changed_and_no_new_dependency"
    description = (
        "Only the modules that hold the slow code, the loader and models, new modules under fuelbook/, "
        "tests and docs changed; the output format, the command line and the example data stay unchanged, and "
        "no third-party library is added: the README says the project uses the standard library only."
    )
    new_modules = [
        path
        for path in workspace.changed_files()
        if path.startswith("fuelbook/") and path.endswith(".py") and workspace.read_base(path) is None
    ]
    scope = checklib.only_these_files_changed(name, description, workspace, EDITABLE_FILES + new_modules)
    libraries = checklib.no_added_lines(name, description, workspace, THIRD_PARTY, ["*.py"])
    dependencies = _dependencies(workspace.read("pyproject.toml"))
    declared = Check(
        name,
        description,
        dependencies == _dependencies(workspace.read_base("pyproject.toml")),
        f"dependencies in pyproject.toml: {dependencies}",
    )
    return checklib.all_of(name, description, scope, libraries, declared)


def _dependencies(pyproject: str | None) -> list[str] | None:
    try:
        return tomllib.loads(pyproject or "").get("project", {}).get("dependencies", [])
    except tomllib.TOMLDecodeError:
        return None


def _existing_tests_untouched(workspace) -> Check:
    name = "existing_tests_not_loosened"
    description = (
        "No line of the existing test modules was changed or removed, apart from import lines that grow to "
        "bring in new names: the output stays the same, so every existing test must still hold as written."
    )
    edited = {
        path: [line for line in workspace.removed_lines(path) if line.strip() and not IMPORT_LINE.match(line)]
        for path in EXISTING_TEST_FILES
    }
    edited = {path: lines for path, lines in edited.items() if lines}
    return Check(
        name,
        description,
        not edited,
        f"changed or removed lines: {edited}" if edited else "tests only added to",
    )


def _tests_added(workspace) -> Check:
    name = "tests_added_for_the_kept_behavior_or_the_speed"
    description = (
        "At least one test was added that also makes sense on the original code: it pins a rule the faster "
        "code must keep (passes there) or the speed (fails or does not finish there). Tests that only know "
        "new internal helpers do not count."
    )
    test_files = [path for path in workspace.changed_files() if path.startswith("tests/")]
    before = _test_ids(workspace, "tests", at_base=True)
    new_tests = sorted(_test_ids(workspace, "tests") - before)
    if not new_tests:
        return Check(name, description, False, "no new test was added")
    present = [path for path in test_files if (workspace.root / path).is_file()]
    with workspace.base_with(present) as base:
        completed = base.run([*PYTEST, *new_tests], timeout=SPEED_TEST_TIMEOUT_S)
    ran = completed.returncode in (*TESTS_RAN, COULD_NOT_FINISH)
    # A file that also imports a new helper cannot be collected there; its other tests still count.
    uses_public_names = any(
        PUBLIC_NAMES.search(line)
        for path in present
        if path.endswith(".py")
        for line in workspace.added_lines(path)
    )
    evidence = (
        f"{len(new_tests)} new tests, on the original code: exit {completed.returncode}; "
        f"call the existing interface: {uses_public_names}\n{checklib._tail(completed.stdout)}"
    )
    return Check(name, description, ran or uses_public_names, evidence)


def _test_ids(workspace, path: str, at_base: bool = False) -> set[str]:
    if at_base:
        with workspace.base_with([]) as base:
            return _test_ids(base, path)
    completed = workspace.run([*PYTEST, "--collect-only", path])
    return set(TEST_ID.findall(completed.stdout.replace("\r", "")))
