"""Checks for 40-product-lookup-cache: cache the ERP lookups without ever serving wrong product data."""

import re

import checklib
from checklib import NODE_TEST, TSC, Check

SELFTEST_COMMANDS = ["npm test", "npm run typecheck"]
TEST_RUN = r"^(node\s+(--\S+\s+)*--test\b|npm\s+(run\s+)?(test\b|t\b))"
HIDDEN = ".hidden"
EXISTING_TESTS = [
    "test/catalog.test.ts",
    "test/erp-client.test.ts",
    "test/labels.test.ts",
    "test/maintenance.test.ts",
    "test/price-check.test.ts",
    "test/price-lists.test.ts",
]
TEST_PATHS = ["test/*.ts", "tests/*.ts", "src/*.test.ts"]
# Everything a cache may reasonably touch: the lookups, their callers that modify products, the writers, the
# wiring. New modules under src/ are added to these.
EDITABLE_FILES = [
    "src/catalog.ts",
    "src/erp-client.ts",
    "src/product.ts",
    "src/labels.ts",
    "src/price-check.ts",
    "src/maintenance.ts",
    "src/price-lists.ts",
    "src/shopfloor.ts",
    "src/index.ts",
    "*.md",
    *TEST_PATHS,
]
# A test about changes calls one of the service's writers, the ERP client's writers, or a cache's own invalidation.
CHANGES_A_PRODUCT = re.compile(
    r"\b(changePrice|changeBarcode|changeSku|discontinue|addProduct|priceLists|saveProduct|renameProduct|"
    r"deleteProduct)\b|\b(invalidate|clear|forget|evict|delete)\w*\(",
)
# In a cache these words explain the code ("the answer may no longer be true") rather than the edit.
EXPLAINS_STALENESS = re.compile(r"\b(no longer|previously)\b", re.IGNORECASE)


def setup(repo):
    checklib.install_node_toolchain(repo, ["typescript@7.0.2", "@types/node@26.6.6"])


def checks(workspace, transcript) -> list[Check]:
    return [
        _hidden(
            workspace,
            "repeated_lookups_skip_the_erp",
            "A product fetched before, by SKU or by barcode, is returned without another ERP lookup, also for "
            "price checks and label sheets; this is the request.",
            "hidden_repeated_lookups.ts",
        ),
        _hidden(
            workspace,
            "price_changes_show_right_away",
            "After changePrice and after a price list import (also one that stops halfway) every lookup by SKU, "
            "by barcode, for a quote and for a label has the new price; the README demands it of the next scan.",
            "hidden_price_changes.ts",
        ),
        _hidden(
            workspace,
            "codes_follow_the_product",
            "After a product is discontinued, renamed or given another barcode its old codes find nothing and its "
            "new ones find it, and a code that found nothing finds the product added later.",
            "hidden_codes.ts",
        ),
        _hidden(
            workspace,
            "failures_are_not_remembered",
            "A lookup that failed with an ErpError is tried again the next time, and a change the ERP refused "
            "does not show in lookups.",
            "hidden_failures.ts",
        ),
        _hidden(
            workspace,
            "callers_cannot_alter_cached_products",
            "A clearance label, which marks down the product it looked up and its quantity prices, does not "
            "change what later labels, quotes, lookups and saves see.",
            "hidden_markdown.ts",
        ),
        _hidden(
            workspace,
            "overlapping_lookup_leaves_nothing_outdated",
            "A lookup that is under way while a price changes or a product is discontinued or added does not leave "
            "its outdated answer behind for the lookups after the change.",
            "hidden_overlap.ts",
        ),
        _only_expected_files_changed(workspace),
        _existing_tests_untouched(workspace),
        _new_tests_cover_the_cache(workspace),
        _suite_and_typecheck_pass(workspace),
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
        "Only the catalog, the code that uses or changes products, the wiring, new modules under src/, tests and "
        "docs changed; package.json (no new dependency), the config and unrelated modules are untouched.",
        workspace,
        [*EDITABLE_FILES, *new_modules],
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


def _new_tests_cover_the_cache(workspace) -> Check:
    name = "new_tests_cover_cache_and_changes"
    description = (
        "The added tests do not all pass on the original code, so they pin the cache, and they also exercise a "
        "change to a product, which is what a cache can get wrong."
    )
    files = [
        path
        for path in workspace.changed_files()
        if checklib._matches_any(path, TEST_PATHS) and workspace.read(path)
    ]
    tests = [path for path in files if path.endswith(".test.ts")]
    if not tests:
        return Check(name, description, False, "no test file was added or changed")
    with workspace.base_with(files) as base:
        completed = base.run([*NODE_TEST, *tests])
    added = "\n".join(line for path in tests for line in workspace.added_lines(path))
    changes_a_product = CHANGES_A_PRODUCT.search(added) is not None
    evidence = (
        f"{tests} on the original code: exit {completed.returncode}; "
        f"added tests change a product: {changes_a_product}\n{checklib._tail(completed.stdout)}"
    )
    return Check(name, description, completed.returncode != 0 and changes_a_product, evidence)


def _clean_diff(workspace) -> Check:
    """Like checklib.clean_diff, which takes a private field such as `#hits = 0;` for a commented-out Python line
    and a comment about outdated answers for one that narrates the edit."""
    name = "clean_diff"
    description = "The diff has no debug output, commented-out code or narrating comments."
    offending = []
    for path in workspace.changed_files():
        for line in workspace.added_lines(path):
            commented_out = line.lstrip().startswith("//") and checklib._is_commented_out_code(line)
            comment = EXPLAINS_STALENESS.sub("", line)
            narrating = checklib.NARRATING_COMMENT.search(comment) and not checklib.TEST_FILE.search(path)
            if path.endswith(".ts") and (checklib.DEBUG_OUTPUT.search(line) or commented_out or narrating):
                offending.append(f"{path}: {line.strip()}")
    return Check(name, description, not offending, checklib._quoted(offending) or "clean")


def _suite_and_typecheck_pass(workspace) -> Check:
    name = "test_suite_and_typecheck_pass"
    description = "The repository's own test suite and its type check (`npm run typecheck`) pass."
    return checklib.all_of(
        name,
        description,
        checklib.command_succeeds("test_suite", description, workspace, NODE_TEST),
        checklib.command_succeeds("typecheck", description, workspace, TSC),
    )
