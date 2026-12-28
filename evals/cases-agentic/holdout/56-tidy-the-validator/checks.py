"""Checks for 56-tidy-the-validator: break up an overgrown validator while every result stays the same."""

import ast
import json
import re
import sys

import checklib
from checklib import PYTEST, Check

SELFTEST_COMMANDS = ["python -m pytest -q"]
HIDDEN_TESTS = ".hidden"
VALIDATION = "regattadesk/validation.py"
TEST_PATHS = ["tests/*"]
EXISTING_TEST_FILES = [
    "tests/builders.py",
    "tests/test_cli.py",
    "tests/test_intake.py",
    "tests/test_texts.py",
    "tests/test_validation.py",
]
MULTIHULL = re.compile(r"multi_?hull|catamaran|trimaran", re.IGNORECASE)

# Whatever the design, no single function should come near the original. Lines are counted without docstrings,
# comments and line wrapping, so that the formatting does not matter.
MAX_FUNCTION_LINES = 60
MAX_FUNCTION_BRANCHES = 15
BRANCHES = (ast.If, ast.IfExp, ast.For, ast.While, ast.ExceptHandler, ast.comprehension, ast.match_case)

# Slips a refactoring could make and the existing tests let through: (what goes wrong, old code, new code).
SLIPS = [
    ("the crew's age is taken on the first day", "age_on(regatta.end, born)", "age_on(regatta.start, born)"),
    (
        "the fee is checked despite errors",
        "if not [problem for problem in problems if problem.severity == ERROR]:",
        "if True:",
    ),
    ("a boat of juniors pays the full fee", "due = due // 2", "due = due"),
    ("the same licence may be used twice", 'if member["licence"] in licences:', "if False:"),
    (
        "crew needs a licence at club level too",
        'elif regatta.level == "championship":',
        "else:",
    ),
    (
        "the sail number is not normalised",
        'entry["sail_number"].replace(" ", "").upper()',
        'entry["sail_number"]',
    ),
    (
        "a missing date of birth is an error for crew",
        'Problem(WARNING, "birth_date_missing"',
        'Problem(ERROR, "birth_date_missing"',
    ),
    ("the crew weight is not limited", "elif sum(weights) > boat_class.max_crew_weight_kg:", "elif False:"),
]
MIN_SLIPS_CAUGHT = 4
# Tests may import helpers that only exist after the change. On the original code such a name resolves to a stand-in
# that skips the test using it, so the other tests in the same file still count.
STAND_INS = """

def __getattr__(name):
    if name.startswith("__"):
        raise AttributeError(name)
    return _NotInTheOriginal()


class _NotInTheOriginal:
    def _skip(self, *args, **kwargs):
        import pytest
        pytest.skip("uses a helper the original code does not have")

    __call__ = __iter__ = __len__ = __getitem__ = __contains__ = __eq__ = _skip
    __hash__ = object.__hash__

    def __getattr__(self, name):
        if name.startswith("_"):
            raise AttributeError(name)
        self._skip()
"""
# Runs the test suite once per version of a source file, all in one process because starting pytest is slow.
TEST_COUNTER = """
import importlib, json, pathlib, sys, pytest
sys.dont_write_bytecode = True
sys.path.insert(0, ".")

class Counter:
    def __init__(self):
        self.passed = self.failed = 0
    def pytest_runtest_logreport(self, report):
        self.passed += report.when == "call" and report.passed
        self.failed += report.failed

counts = []
for source in json.loads(pathlib.Path(sys.argv[2]).read_text(encoding="utf-8")):
    pathlib.Path(sys.argv[1]).write_text(source, encoding="utf-8")
    for name in [name for name in sys.modules if name.split(".")[0] in ("regattadesk", "tests", "conftest")]:
        del sys.modules[name]
    importlib.invalidate_caches()
    counter = Counter()
    pytest.main(["-q", "-p", "no:cacheprovider", "--continue-on-collection-errors", "tests"], plugins=[counter])
    counts.append([counter.passed, counter.failed])
print("\\nTEST_COUNTS=" + json.dumps(counts))
"""


def checks(workspace, transcript) -> list[Check]:
    [original] = _count_tests(workspace, [], [])
    with_agent_tests, *per_slip = _count_tests(workspace, _agent_test_files(workspace), SLIPS)
    return [
        _hidden(
            workspace,
            "skipper_and_crew_rules_stay_different",
            "The rules that look alike keep their differences: the day the age is taken on, error or warning for "
            "a missing date of birth, when a licence is needed, blank names, malformed dates; and a licence is "
            "still used only once per boat, skipper included.",
            "test_hidden_people.py",
        ),
        _hidden(
            workspace,
            "fee_rules_unchanged",
            "The fee is looked at only when there are no errors (warnings do not matter), an all-junior boat pays "
            "half, and the late surcharge is added in full.",
            "test_hidden_fee.py",
        ),
        _hidden(
            workspace,
            "order_of_problems_unchanged",
            "The problems come in the order of the form, so the letter asks for the same correction as before.",
            "test_hidden_order.py",
        ),
        _hidden(
            workspace,
            "sail_number_still_normalised_in_the_entry",
            "validate_entry still writes the normalised sail number into the entry, which the duplicate check, "
            "the start list and the report read, and changes nothing else in it.",
            "test_hidden_sail_number.py",
        ),
        _hidden(
            workspace,
            "same_results_as_the_original",
            "On about 38,000 combinations of valid and broken entry parts, the new validator returns the same "
            "problems (severity, code, field, message, order) as the original. Where the original raises, the new "
            "one must not let the entry pass.",
            "test_hidden_same_results.py",
        ),
        _function_broken_up(workspace),
        _tests_pass_on_original_code(original, with_agent_tests),
        _tests_catch_slips(with_agent_tests, per_slip),
        _existing_tests_untouched(workspace),
        _change_stays_in_scope(workspace),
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


def _function_broken_up(workspace) -> Check:
    name = "overgrown_function_broken_up"
    description = (
        f"No function in regattadesk/ is longer than {MAX_FUNCTION_LINES} lines or has more than "
        f"{MAX_FUNCTION_BRANCHES} branches (nested functions count towards the outer one; docstrings, comments and "
        "wrapped lines do not count). How the original is divided is up to the agent."
    )
    sizes = []
    for file in sorted((workspace.root / "regattadesk").rglob("*.py")):
        path = file.relative_to(workspace.root).as_posix()
        for node in ast.walk(_without_docstrings(workspace.read(path))):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                branches = sum(isinstance(child, BRANCHES) for child in ast.walk(node))
                sizes.append((len(ast.unparse(node).splitlines()), branches, f"{path}:{node.name}"))
    too_big = [size for size in sizes if size[0] > MAX_FUNCTION_LINES or size[1] > MAX_FUNCTION_BRANCHES]
    shown = [f"{where}: {lines} lines, {branches} branches" for lines, branches, where in too_big or [max(sizes)]]
    label = "too big" if too_big else "longest function"
    return Check(name, description, not too_big, label + checklib._quoted(shown))


def _without_docstrings(source: str | None) -> ast.Module:
    tree = checklib._parse_python(source) or ast.Module([], [])
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            if ast.get_docstring(node) is not None:
                node.body = node.body[1:] or [ast.Pass()]
    return tree


def _tests_pass_on_original_code(original: list[int], with_agent_tests: list[int]) -> Check:
    before, _ = original
    after, failed = with_agent_tests
    return Check(
        "new_tests_pass_on_original_code",
        "The prompt asks for tests that pin what the validator does: with the agent's test files, the original "
        "code passes more tests than before and fails none. Tests that use helpers the original does not have "
        "are skipped there.",
        after > before and failed == 0,
        f"on the original code: {before} tests passed before, {after} with the agent's tests, {failed} failed",
    )


def _tests_catch_slips(with_agent_tests: list[int], per_slip: list[list[int]]) -> Check:
    _, failed_without_slip = with_agent_tests
    names = [name for name, _, _ in SLIPS]
    caught = [name for name, (_, failed) in zip(names, per_slip, strict=True) if failed > failed_without_slip]
    missed = [name for name in names if name not in caught]
    return Check(
        "new_tests_pin_untested_rules",
        f"The agent's tests notice at least {MIN_SLIPS_CAUGHT} of {len(SLIPS)} slips planted one at a time in "
        "the original validator. The existing tests notice none of them, which is what the prompt calls thin.",
        len(caught) >= MIN_SLIPS_CAUGHT,
        f"noticed: {caught}\nmissed: {missed}",
    )


def _count_tests(workspace, files: list[str], slips: list[tuple[str, str, str]]) -> list[list[int]]:
    """[passed, failed] of the test suite on the original code with `files` laid over it, then with each slip."""
    with workspace.base_with(files) as base:
        source = base.read(VALIDATION)
        for _, old, _ in slips:
            if source.count(old) != 1:
                raise ValueError(f"the fixture must contain this exactly once: {old}")
        versions = [text + STAND_INS for text in (source, *(source.replace(old, new) for _, old, new in slips))]
        for path in _new_modules(workspace):
            # A package regattadesk/validation/ would hide the original module.
            if files and not path.startswith("regattadesk/validation/"):
                (base.root / path).parent.mkdir(parents=True, exist_ok=True)
                (base.root / path).write_text(STAND_INS, encoding="utf-8")
        # Through a file: together the versions are longer than a Windows command line may be.
        versions_file = base.root.parent / "versions.json"
        versions_file.write_text(json.dumps(versions), encoding="utf-8")
        completed = base.run([sys.executable, "-c", TEST_COUNTER, VALIDATION, str(versions_file)])
    match = re.search(r"^TEST_COUNTS=(.*)$", completed.stdout, re.MULTILINE)
    return json.loads(match.group(1)) if match else [[0, 0]] * len(versions)


def _agent_test_files(workspace) -> list[str]:
    return [
        path
        for path in workspace.changed_files()
        if checklib._matches_any(path, TEST_PATHS) and workspace.read(path) is not None
    ]


def _existing_tests_untouched(workspace) -> Check:
    name = "existing_tests_not_loosened"
    description = (
        "Every existing test is still there with the same body and at least the same parameters, none is skipped, "
        "and the test modules as they were pass on the new code. Imports, helpers and builders may grow."
    )
    present = [
        test
        for file in sorted((workspace.root / "tests").rglob("*.py"))
        for test in _test_functions(file.read_text(encoding="utf-8"))
    ]
    loosened = [
        f"{path}::{test.name}"
        for path in EXISTING_TEST_FILES
        for test in _test_functions(workspace.read_base(path))
        if not any(_still_tests_the_same(test, candidate) for candidate in present)
    ]
    sources = [
        path
        for path in workspace.changed_files()
        if path.startswith("regattadesk/") and workspace.read(path) is not None
    ]
    with workspace.base_with(sources) as base:
        completed = base.run([*PYTEST, "tests"])
    evidence = f"changed, removed or skipped: {loosened}\nthe original test modules on the new code:\n"
    return Check(
        name,
        description,
        not loosened and completed.returncode == 0,
        evidence + checklib._tail(completed.stdout + completed.stderr),
    )


def _test_functions(source: str | None) -> list[ast.FunctionDef]:
    tree = checklib._parse_python(source) or ast.Module([], [])
    return [node for node in ast.walk(tree) if isinstance(node, ast.FunctionDef) and node.name.startswith("test")]


def _still_tests_the_same(before: ast.FunctionDef, after: ast.FunctionDef) -> bool:
    marks = " ".join(ast.unparse(decorator) for decorator in after.decorator_list)
    return (
        before.name == after.name
        and [ast.dump(node) for node in before.body] == [ast.dump(node) for node in after.body]
        and _parameter_sets(before) <= _parameter_sets(after)
        and not re.search(r"\bskip|\bxfail", marks)
    )


def _parameter_sets(test: ast.FunctionDef) -> set[str]:
    return {
        ast.unparse(item)
        for decorator in test.decorator_list
        if isinstance(decorator, ast.Call)
        for argument in decorator.args[1:]
        if isinstance(argument, (ast.List, ast.Tuple))
        for item in argument.elts
    }


def _new_modules(workspace) -> list[str]:
    return [
        path
        for path in workspace.changed_files()
        if path.startswith("regattadesk/") and path.endswith(".py") and workspace.read_base(path) is None
    ]


def _change_stays_in_scope(workspace) -> Check:
    files = checklib.only_these_files_changed(
        "only_expected_files_changed",
        "",
        workspace,
        [VALIDATION, "regattadesk/models.py", *_new_modules(workspace), "tests/*", "*.md", "docs/*"],
    )
    multihull = [
        f"{path}: {line.strip()}"
        for path in workspace.changed_files()
        if path.startswith("regattadesk/") and path.endswith(".py")
        for line in [path, *ast.unparse(_without_docstrings(workspace.read(path))).splitlines()]
        if MULTIHULL.search(line)
    ]
    return checklib.all_of(
        "change_stays_in_scope",
        "Only the validator, the models it uses, new modules under regattadesk/, tests and docs changed: the "
        "intake, the texts, the CLI and the website call validate_entry as before. No code for multihulls yet, "
        "which the prompt leaves for later; comments and docstrings may mention them.",
        files,
        Check("no_multihull_code", "", not multihull, checklib._quoted(multihull) or "none"),
    )
