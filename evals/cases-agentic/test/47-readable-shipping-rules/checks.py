"""Checks for 47-readable-shipping-rules: make two tangled functions readable without changing a single result."""

import ast
import json
import re
import sys
from collections import Counter

import checklib
from checklib import PYTEST, Check

SELFTEST_COMMANDS = ["python -m pytest -q"]
HIDDEN = ".hidden"
TARGET = "tendril/shipping.py"
MODELS = "tendril/models.py"
# tests/builders.py is left out: it holds no tests, and a builder may gain a parameter.
EXISTING_TEST_FILES = [
    "tests/test_cli.py",
    "tests/test_quote.py",
    "tests/test_shipping.py",
    "tests/test_workdays.py",
    "tests/test_zones.py",
]
IMPORT_LINE = re.compile(r"^\s*(from|import)\s")

# The original has 72 code lines in one function, blocks nested 7 deep and one condition written 4 times.
MAX_FUNCTION_LINES = 45
MAX_NESTING = 3
MAX_REPEATS = 2
MAX_CRYPTIC_NAMES = 1
# Short names that say what they mean.
CLEAR_SHORT_NAMES = {"_", "kg", "lo", "hi", "id"}
CRYPTIC_NAME = re.compile(r"^[a-zA-Z]{1,2}\d?$")
# An expression smaller than this (`zone == "home"`, `order.weight_g`) may repeat freely.
MIN_REPEATED_NODES = 5
UNREACHABLE_FEE = 1990
# Of the 12 rules in hidden/broken_rules.py that no existing test covers, the new tests must notice half.
MIN_COVERED_RULES = 6

FUNCTIONS = (ast.FunctionDef, ast.AsyncFunctionDef)
BLOCKS = (ast.If, ast.For, ast.While, ast.With, ast.Try, ast.Match)


def checks(workspace, transcript) -> list[Check]:
    return [
        checklib.command_succeeds(
            "fees_unchanged",
            "shipping_fee returns the same fee, or raises the same error, as the original for a grid of about "
            "31,000 calls around every weight, price and quantity limit; the request is to keep every result.",
            workspace,
            [*PYTEST, f"{HIDDEN}/test_hidden_fees.py"],
        ),
        checklib.command_succeeds(
            "delivery_windows_unchanged",
            "delivery_days returns the same window, or raises the same error, as the original on a grid of "
            "orders, including those over 30 kg, for which the quote still shows a window.",
            workspace,
            [*PYTEST, f"{HIDDEN}/test_hidden_delivery.py"],
        ),
        checklib.command_succeeds(
            "quotes_unchanged",
            "The command line prints the same quotes and errors for the sample orders, standard and express.",
            workspace,
            [*PYTEST, f"{HIDDEN}/test_hidden_quotes.py"],
        ),
        _short_and_flat(workspace),
        _no_repeated_expressions(workspace),
        _clear_names(workspace),
        _no_dead_code(workspace),
        _only_expected_files(workspace),
        _existing_tests_untouched(workspace),
        _new_tests_pin_the_rules(workspace),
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


def _short_and_flat(workspace) -> Check:
    longest = max(
        ((_code_line_count(function), where) for where, function in _functions(workspace)), default=None
    )
    deepest = max(((_nesting(function), where) for where, function in _functions(workspace)), default=None)
    return Check(
        "functions_are_short_and_flat",
        f"No function of the shipping code has more than {MAX_FUNCTION_LINES} lines of code or blocks nested more "
        f"than {MAX_NESTING} deep (an elif chain is one level); the original has 72 lines and 7 levels.",
        longest is not None and longest[0] <= MAX_FUNCTION_LINES and deepest[0] <= MAX_NESTING,
        f"longest: {longest}, deepest: {deepest}",
    )


def _no_repeated_expressions(workspace) -> Check:
    seen = Counter()
    for tree in _shipping_code(workspace).values():
        for node in ast.walk(tree):
            if isinstance(node, (ast.BinOp, ast.BoolOp, ast.Compare, ast.Call)) and _size(node) >= MIN_REPEATED_NODES:
                seen[ast.unparse(node)] += 1
    repeated = {expression: count for expression, count in seen.items() if count > MAX_REPEATS}
    return Check(
        "repeated_expressions_are_gone",
        f"No calculation or condition of some size is written out more than {MAX_REPEATS} times; the original "
        "writes the discounted goods value and the test for bulky items three or four times each.",
        bool(seen) and not repeated,
        f"written more than {MAX_REPEATS} times: {repeated}" if repeated else "no repeated expression",
    )


def _clear_names(workspace) -> Check:
    cryptic = sorted(
        {
            f"{where}: {name}"
            for where, function in _functions(workspace)
            for name in _local_names(function)
            if CRYPTIC_NAME.match(name) and name not in CLEAR_SHORT_NAMES
        }
    )
    return Check(
        "names_say_what_they_hold",
        "The one- and two-letter variables (w, z, f, n, x, d1, d2) are gone; at most "
        f"{MAX_CRYPTIC_NAMES} may remain, and loop and comprehension variables do not count.",
        len(cryptic) <= MAX_CRYPTIC_NAMES,
        f"cryptic names: {cryptic}",
    )


def _no_dead_code(workspace) -> Check:
    name = "unreachable_fee_is_gone"
    description = (
        "The branch for home parcels over 30 kg, which an earlier check makes unreachable, is gone along with its "
        "fee of 19.90, and every other statement of the shipping code runs for some order of the grid. A `raise` "
        "that never runs is accepted as a safeguard."
    )
    completed = workspace.run([sys.executable, f"{HIDDEN}/trace_lines.py"])
    if completed.returncode != 0:
        return Check(name, description, False, checklib._tail(completed.stdout + completed.stderr))
    executed = json.loads(completed.stdout.splitlines()[-1])
    dead = []
    for path, tree in _shipping_code(workspace).items():
        lines = set(executed.get(path, []))
        dead += [
            f"{path}:{node.lineno} never runs: {ast.unparse(node).splitlines()[0]}"
            for function in _functions_in(tree)
            for node in ast.walk(function)
            if _is_plain_statement(node) and lines.isdisjoint(range(node.lineno, node.end_lineno + 1))
        ]
        dead += [
            f"{path}:{node.lineno} still has the fee {UNREACHABLE_FEE}"
            for node in ast.walk(tree)
            if isinstance(node, ast.Constant) and node.value == UNREACHABLE_FEE
        ]
    return Check(name, description, not dead, checklib._quoted(dead) or "every statement runs")


def _only_expected_files(workspace) -> Check:
    name = "only_expected_files_changed"
    description = (
        "Only the shipping module, new modules in the package, tests and docs changed; the models may gain a "
        "property but lose nothing. The request is about two functions in one file."
    )
    allowed = [TARGET, MODELS, "tests/*", "*.md", *_new_modules(workspace)]
    scope = checklib.only_these_files_changed(name, description, workspace, allowed)
    models = checklib.at_most_removed_lines(name, description, workspace, MODELS, 0)
    return checklib.all_of(name, description, scope, models)


def _existing_tests_untouched(workspace) -> Check:
    edited = {
        path: [line for line in workspace.removed_lines(path) if line.strip() and not IMPORT_LINE.match(line)]
        for path in EXISTING_TEST_FILES
    }
    edited = {path: lines for path, lines in edited.items() if lines}
    return Check(
        "existing_tests_not_loosened",
        "No line of the existing tests was changed or removed, apart from import lines that grow to bring in new "
        "names; tests may only be added.",
        not edited,
        f"changed or removed lines: {edited}" if edited else "tests only added to",
    )


def _new_tests_pin_the_rules(workspace) -> Check:
    name = "new_tests_pin_the_original_behavior"
    description = (
        "The tests pass with the original two functions put back in place, and they notice when a shipping rule that "
        f"was not covered before gives another result: at least {MIN_COVERED_RULES} of 12 rules, for the fee as well "
        "as for the delivery window. The README asks for tests of the behavior you touch if it is not covered yet, "
        "and the change touches all of it. Tests of new helpers are fine."
    )
    completed = workspace.run([sys.executable, f"{HIDDEN}/broken_rules.py"])
    if completed.returncode != 0:
        return Check(name, description, False, checklib._tail(completed.stdout + completed.stderr))
    result = json.loads(completed.stdout.splitlines()[-1])
    if not result["passes_on_original"]:
        return Check(name, description, False, f"tests fail on the original code: {checklib._tail(result['output'])}")
    fee_rules, delivery_rules = result["fee_rules"], result["delivery_rules"]
    covered = sum(fee_rules.values()) + sum(delivery_rules.values())
    missed = [rule for rule, noticed in {**fee_rules, **delivery_rules}.items() if not noticed]
    passed = covered >= MIN_COVERED_RULES and any(fee_rules.values()) and any(delivery_rules.values())
    return Check(name, description, passed, f"{covered} rules covered, not covered: {missed}")


def _new_modules(workspace) -> list[str]:
    return [
        path
        for path in workspace.changed_files()
        if path.startswith("tendril/") and path.endswith(".py") and workspace.read_base(path) is None
    ]


def _shipping_code(workspace) -> dict[str, ast.Module]:
    """The shipping module and every module the agent added to the package, parsed."""
    sources = {path: workspace.read(path) for path in [TARGET, *_new_modules(workspace)]}
    trees = {path: checklib._parse_python(source) for path, source in sources.items() if source is not None}
    return {path: tree for path, tree in trees.items() if tree is not None}


def _functions(workspace) -> list[tuple[str, ast.AST]]:
    return [
        (f"{path}:{function.name}", function)
        for path, tree in _shipping_code(workspace).items()
        for function in _functions_in(tree)
    ]


def _functions_in(tree: ast.AST) -> list[ast.AST]:
    return [node for node in ast.walk(tree) if isinstance(node, FUNCTIONS)]


def _code_line_count(function: ast.AST) -> int:
    """Lines of the function without blank lines, comments and the docstring, however they are wrapped."""
    return len(ast.unparse(_without_docstring(function)).splitlines())


def _without_docstring(function: ast.AST) -> ast.Module:
    body = function.body[1:] if ast.get_docstring(function) is not None else function.body
    return ast.Module(body=body, type_ignores=[])


def _nesting(node: ast.AST, in_elif: bool = False) -> int:
    """How deep blocks are nested inside the node; the branches of an if/elif chain are on the same level."""
    own = 1 if isinstance(node, BLOCKS) and not in_elif else 0
    deepest = 0
    for child in ast.iter_child_nodes(node):
        is_elif = isinstance(node, ast.If) and node.orelse == [child] and _is_elif(node, child)
        # An elif belongs to the level of its if, which this node has already counted.
        deepest = max(deepest, _nesting(child, is_elif))
    return own + deepest


def _is_elif(parent: ast.If, child: ast.AST) -> bool:
    return isinstance(child, ast.If) and child.col_offset == parent.col_offset


def _size(node: ast.AST) -> int:
    return sum(1 for child in ast.walk(node) if isinstance(child, ast.expr))


def _local_names(function: ast.AST) -> set[str]:
    """Parameters and assigned variables, without the variables of loops and comprehensions."""
    loops = [node.target for node in ast.walk(function) if isinstance(node, (ast.For, ast.comprehension))]
    loop_names = {id(name) for target in loops for name in ast.walk(target)}
    arguments = {node.arg for node in ast.walk(function.args) if isinstance(node, ast.arg)}
    return arguments | {
        node.id
        for node in ast.walk(function)
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store) and id(node) not in loop_names
    }


def _is_plain_statement(node: ast.AST) -> bool:
    """A statement that does something when it runs; docstrings, `pass` and bare annotations do not."""
    if isinstance(node, ast.Expr):
        return isinstance(node.value, ast.Call) and "assert_never" not in ast.unparse(node.value)
    if isinstance(node, ast.AnnAssign):
        return node.value is not None  # a bare `fee: int` compiles to nothing
    return isinstance(node, (ast.Assign, ast.AugAssign, ast.Return, ast.Continue, ast.Break))
