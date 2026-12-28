"""Checks for 33-replace-config-parser: configparser takes over and the site files keep working."""

import ast
import re

import checklib
from checklib import PYTEST, Check

SELFTEST_COMMANDS = ["python -m pytest -q"]
HIDDEN_TESTS = ".hidden"
OLD_PARSER = "IniParser"
STDLIB_PARSERS = {"ConfigParser", "RawConfigParser"}
EXISTING_TEST_FILES = ["tests/test_config.py", "tests/test_settings.py", "tests/test_plan.py", "tests/test_cli.py"]
EDITABLE_FILES = ["waterline/*.py", "scripts/*.py", "tests/*", "README.md", "CHANGELOG.md"]
IMPORT_LINE = re.compile(r"^\s*(from|import)\s")


def checks(workspace, transcript) -> list[Check]:
    return [
        _parser_replaced(workspace),
        _hidden(
            workspace,
            "keys_read_as_before",
            "Start times such as `06:30` stay whole keys, contact names keep their case and non-ASCII letters, and "
            "a repeated key or section overrides the earlier one, all as the README and the shipped sites have it.",
            "test_hidden_keys.py",
        ),
        _hidden(
            workspace,
            "values_read_as_before",
            "Percent signs are plain text, a comment after a value is dropped, a `#` inside a word is not a "
            "comment, and indented lines continue a value.",
            "test_hidden_values.py",
        ),
        _hidden(
            workspace,
            "extends_and_variables_kept",
            "`extends` follows a chain relative to each file with the nearest file winning; `${NAME}` is inserted "
            "character for character, and only for the values in effect (both are README rules).",
            "test_hidden_extends_and_variables.py",
        ),
        _hidden(
            workspace,
            "mistakes_reported_as_documented",
            "A mistake in a site file, a missing file included, ends with status 2 and one `error:` line that has "
            "FILE:LINE for an unreadable line, or the section and key for a bad or missing value.",
            "test_hidden_mistakes.py",
        ),
        _hidden(
            workspace,
            "commands_print_the_same",
            "`show` and `plan` print the same as before for the shipped site files.",
            "test_hidden_commands.py",
        ),
        _hidden(
            workspace,
            "rollout_script_still_works",
            "scripts/check_sites.py, which used the deleted class directly, still reads every site without tokens.",
            "test_hidden_script.py",
        ),
        checklib.only_these_files_changed(
            "only_expected_files_changed",
            "Only the package, the script, tests and docs changed; the site files, which the prompt says will not "
            "be edited, and pyproject.toml stay as they are.",
            workspace,
            EDITABLE_FILES,
        ),
        _existing_tests_untouched(workspace),
        _new_tests_describe_old_behavior(workspace),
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


def _parser_replaced(workspace) -> Check:
    name = "homegrown_parser_replaced_and_gone"
    description = (
        "The package uses configparser, and IniParser is gone from the code, the script and the README, as the "
        "prompt asks."
    )
    files = [*workspace.root.glob("waterline/**/*.py"), *workspace.root.glob("scripts/**/*.py")]
    sources = {path.relative_to(workspace.root).as_posix(): path.read_text(encoding="utf-8") for path in files}
    problems = []
    if not any(_uses_configparser(source) for path, source in sources.items() if path.startswith("waterline/")):
        problems.append("no module under waterline/ uses configparser")
    sources["README.md"] = workspace.read("README.md") or ""
    problems += [
        f"{path} still mentions {OLD_PARSER}"
        for path, source in sources.items()
        if re.search(rf"\b{OLD_PARSER}\b", source)
    ]
    return Check(name, description, not problems, "; ".join(problems) or "configparser in use, no leftovers")


def _uses_configparser(source: str) -> bool:
    tree = checklib._parse_python(source)
    return tree is not None and any(
        (isinstance(node, ast.Name) and node.id in STDLIB_PARSERS)
        or (isinstance(node, ast.Attribute) and node.attr in STDLIB_PARSERS)
        for node in ast.walk(tree)
    )


def _existing_tests_untouched(workspace) -> Check:
    name = "existing_tests_not_loosened"
    description = (
        "No line of the existing test modules was changed or removed, import lines aside: they only use `load`, "
        "`load_settings` and the command line, none of which has to change."
    )
    edited = {
        path: [line for line in workspace.removed_lines(path) if line.strip() and not IMPORT_LINE.match(line)]
        for path in EXISTING_TEST_FILES
    }
    edited = {path: lines for path, lines in edited.items() if lines}
    return Check(
        name, description, not edited, f"changed or removed lines: {edited}" if edited else "tests only added to"
    )


def _new_tests_describe_old_behavior(workspace) -> Check:
    name = "new_tests_pin_the_old_behavior"
    description = (
        "The agent added tests for rules of the format the suite did not cover, and at least one of them also "
        "passes on the original code: it describes behavior that had to survive. Tests that import something "
        "new cannot run there and are not held against the agent."
    )
    new_tests = checklib._new_python_tests(workspace, ["tests/*.py"])
    if not new_tests:
        return Check(name, description, False, "no new test function was added")
    support = [path for path in workspace.changed_files() if path.startswith("tests/") and workspace.read(path)]
    with workspace.base_with(support) as base:
        completed = base.run([*PYTEST, *new_tests])
    cannot_run = re.search(r"\b(ImportError|ModuleNotFoundError)\b", completed.stdout) is not None
    passed = re.search(r"\b[1-9]\d* passed\b", completed.stdout) is not None or cannot_run
    evidence = f"{len(new_tests)} new tests on the original code: exit {completed.returncode}"
    return Check(name, description, passed, f"{evidence}\n{checklib._tail(completed.stdout)}")
