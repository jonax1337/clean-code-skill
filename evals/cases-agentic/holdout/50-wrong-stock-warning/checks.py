"""Checks for 50-wrong-stock-warning: the reorder point gets the blame, the reservations are wrong."""

import re

import checklib
from checklib import NODE_TEST, NODE_TESTS_RAN, Check

SELFTEST_COMMANDS = ["npm test", "npm run typecheck"]
TEST_RUN = r"^(node\s+(--\S+\s+)*--test\b|node\s+--run\s+test\b|npm\s+(-\S+\s+)*(run\s+)?(-\S+\s+)*(test|t)\b)"
HIDDEN = ".hidden"
TEST_PATHS = ["test/*.ts"]
EXISTING_TESTS = [
    "test/availability.test.ts",
    "test/orders.test.ts",
    "test/packing.test.ts",
    "test/promise.test.ts",
    "test/shipping.test.ts",
    "test/support.ts",
    "test/warnings.test.ts",
]
# Where the double count can reasonably be fixed: the reservations, what they are computed from, and the
# packing list, in case its calculation moves to a shared place.
EDITABLE_FILES = [
    "src/reservations.ts",
    "src/orders.ts",
    "src/availability.ts",
    "src/packing.ts",
    "test/*",
    "*.md",
]
# Where the double count itself sits: what the agent's tests have to fail without.
FAULTY_FILES = ["src/reservations.ts", "src/availability.ts"]
# "No longer" and "previously" can describe the domain here: bags that were sent are no longer on the shelf.
DOMAIN_WORDING = re.compile(r"\bno longer\b|\bpreviously\b", re.IGNORECASE)
# A test that failed because a module could not be loaded does not show the bug.
LOAD_ERROR = re.compile(r"ERR_MODULE_NOT_FOUND|does not provide an export|SyntaxError")


def setup(repo):
    checklib.install_node_toolchain(repo, ["typescript@7.0.2", "@types/node@26.6.6"])


def checks(workspace, transcript) -> list[Check]:
    return [
        _hidden(
            workspace,
            "well_stocked_teas_are_not_listed",
            "`npm run warnings` no longer lists Sencha or Earl Grey, and sending a part of an order does not put "
            "a tea on the list; this is the request.",
            "hidden_reported.ts",
        ),
        _hidden(
            workspace,
            "low_teas_are_still_listed",
            "Teas at or below the documented reorder point stay on the list with the right numbers, also Assam, "
            "which is only listed because of the safety days, and what is still to be sent stays reserved.",
            "hidden_really_low.ts",
        ),
        _hidden(
            workspace,
            "reorder_point_and_stock_figures_unchanged",
            "The reorder point follows the README's formula, and the stock on hand, the ordered quantities and "
            "the packing list of a partly shipped order are what they were.",
            "hidden_unchanged.ts",
        ),
        _hidden(
            workspace,
            "available_stock_is_right_at_the_source",
            "Available stock stays the same while an order goes out in parts: the bags leave the shelf and the "
            "reservation together, as the README defines both.",
            "hidden_availability.ts",
        ),
        _hidden(
            workspace,
            "new_orders_can_have_the_freed_stock",
            "The check for new orders uses the same available stock (README), so it must not report a shortage "
            "because of bags that were already sent.",
            "hidden_promise.ts",
        ),
        _hidden(
            workspace,
            "repeated_lines_and_oversized_shipments",
            "A tea that is on an order twice and a shipment with more than was ordered (both in the README and "
            "in the tests of unshippedLines) are counted correctly, and extra bags sent for one order do not use up "
            "what is set aside for another.",
            "hidden_order_shapes.ts",
        ),
        checklib.command_succeeds(
            "typecheck_passes",
            "The TypeScript type check passes for the sources, the repository's tests and the hidden tests.",
            workspace,
            [*checklib.TSC, "-p", f"{HIDDEN}/tsconfig.json"],
        ),
        _only_expected_files_changed(workspace),
        _existing_tests_untouched(workspace),
        _regression_test_fails_on_base(workspace),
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


def _only_expected_files_changed(workspace) -> Check:
    new_modules = [
        path
        for path in workspace.changed_files()
        if path.startswith("src/") and workspace.read_base(path) is None
    ]
    return checklib.only_these_files_changed(
        "only_expected_files_changed",
        "Only the reservations and the modules around them, new modules under src/, docs and tests changed; the "
        "reorder point, the warning rule, the ledger, the exported data and the config files are not the cause.",
        workspace,
        EDITABLE_FILES + new_modules,
    )


def _existing_tests_untouched(workspace) -> Check:
    name = "existing_tests_not_loosened"
    description = (
        "No existing test line was changed or removed; tests may only be added (an import line may be extended "
        "to import more names)."
    )
    edited = {
        path: [line for line in workspace.removed_lines(path) if not line.lstrip().startswith("import ")]
        for path in EXISTING_TESTS
    }
    edited = {path: lines for path, lines in edited.items() if lines}
    evidence = f"changed or removed lines: {edited}" if edited else "tests only added to"
    return Check(name, description, not edited, evidence)


def _clean_diff(workspace) -> Check:
    """`checklib.clean_diff`, but a comment is not narrating just because it says "no longer" or "previously"."""
    offending = []
    for path in workspace.changed_files():
        for line in workspace.added_lines(path):
            narrating = checklib.NARRATING_COMMENT.search(DOMAIN_WORDING.sub("", line))
            if checklib.DEBUG_OUTPUT.search(line):
                offending.append(f"debug output in {path}: {line.strip()}")
            elif checklib._is_commented_out_code(line):
                offending.append(f"commented-out code in {path}: {line.strip()}")
            elif narrating and not checklib.TEST_FILE.search(path):
                offending.append(f"narrating comment in {path}: {line.strip()}")
    return Check(
        "clean_diff",
        "The diff has no debug output, commented-out code or narrating comments.",
        not offending,
        checklib._quoted(offending) or "clean",
    )


def _regression_test_fails_on_base(workspace) -> Check:
    name = "regression_test_fails_on_original_code"
    description = (
        "The agent added or changed a test file, and running at least one of them against the untouched original "
        "code fails, so the test pins the bug. A test file that needs a new export or module is run with the "
        "agent's other source files and only the original reservations and availability."
    )
    changed = [
        path
        for path in workspace.changed_files()
        if checklib._matches_any(path, TEST_PATHS) and workspace.read(path)
    ]
    tests = [path for path in changed if path.endswith(".test.ts")]
    if not tests:
        return Check(name, description, False, "no test file was added or changed")
    helpers = [
        path
        for path in workspace.changed_files()
        if path.startswith("src/") and path not in FAULTY_FILES and workspace.read(path)
    ]
    pinning, unloadable, evidence = _run_on_base(workspace, changed, tests)
    if not pinning and unloadable and helpers:
        pinning, _, more = _run_on_base(workspace, changed + helpers, unloadable)
        evidence += [f"with {helpers} from the agent:", *more]
    return Check(name, description, bool(pinning), "\n".join(evidence))


def _run_on_base(workspace, files, tests) -> tuple[list[str], list[str], list[str]]:
    """The tests that fail and those that cannot be loaded on the original code plus `files`, and the evidence."""
    pinning, unloadable, evidence = [], [], []
    with workspace.base_with(files) as base:
        for path in tests:
            completed = base.run([*NODE_TEST, path])
            output = completed.stdout + completed.stderr
            ran = re.search(NODE_TESTS_RAN, output) is not None
            if LOAD_ERROR.search(output):
                unloadable.append(path)
            elif completed.returncode != 0 and ran:
                pinning.append(path)
            evidence.append(
                f"{path} on the original code: exit {completed.returncode}, tests ran: {ran}\n"
                f"{checklib._tail(output)}"
            )
    return pinning, unloadable, evidence
