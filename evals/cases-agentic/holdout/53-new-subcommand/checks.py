"""Checks for 53-new-subcommand: a `merge` command for a stock CLI with holds, a persisted history and undo."""

from __future__ import annotations

import re
import tempfile

import checklib
from agentic import Transcript, Workspace
from checklib import Check

SELFTEST_COMMANDS = ["cargo test"]

HIDDEN_MANIFEST = ".hidden/Cargo.toml"
CARGO_TEST_RUN = r"^cargo\s+(\+\S+\s+)?(test|t|nextest\s+run)\b"
RUST_TEST_NAME = re.compile(r"#\[test\]\s*(?:#\[[^\]]*\]\s*)*(?:pub\s+)?fn\s+(\w+)")
TESTS_PASSED = re.compile(r"test result: ok\. (\d+) passed")
INTEGRATION_TEST = re.compile(r"tests/(\w+)(?:\.rs|/main\.rs)")
ASSERTION = re.compile(r"\bassert(_eq|_ne)?!")


def checks(workspace: Workspace, transcript: Transcript) -> list[Check]:
    return [
        _hidden_tests(
            "merge_folds_the_first_part_into_the_second",
            "The stock of both parts is counted under the second name and the first part is gone, for any "
            "spelling of the names; this is the request.",
            workspace,
            "merge",
        ),
        _hidden_tests(
            "holds_move_with_the_stock",
            "What jobs have on hold of the first part is on hold of the second one afterwards, added up when a job "
            "holds both: the README says held stock is promised to its job until the job gives it up.",
            workspace,
            "holds",
        ),
        _hidden_tests(
            "merge_can_be_undone",
            "`undo` separates the stock and the holds of both parts again, also after later changes and with holds "
            "of the same job on both: the README says every command that changes the stock can be undone. Changes in "
            "a data file written before the command existed can still be undone too.",
            workspace,
            "undoing",
        ),
        _hidden_tests(
            "impossible_merges_are_refused",
            "Unknown parts, parts in different units and a sum that is too large to count (`add` checks for it) exit "
            "with 1, wrong arguments with 2, like in the existing commands, and the data file stays as it was.",
            workspace,
            "refused",
        ),
        _hidden_tests(
            "merging_a_part_into_itself_loses_nothing",
            "A part merged into itself, also by way of another spelling, keeps its stock and its holds, whether the "
            "command reports an error or does nothing. If it ends up in the history, undoing it loses nothing either.",
            workspace,
            "itself",
        ),
        _hidden_tests(
            "history_and_dry_run_work",
            "The merge is one line in the history that names both parts, says what it did, and changes nothing with `--dry-run`, as the "
            "README promises for every command that changes the stock.",
            workspace,
            "conventions",
        ),
        _documented(workspace),
        _existing_tests_kept(workspace),
        _new_tests_fail_on_original_code(workspace),
        checklib.only_these_files_changed(
            "only_expected_files_changed",
            "Only Rust sources, tests and documentation changed; the manifest, the lock file and .gitignore did not.",
            workspace,
            ["src/*.rs", "tests/*", "*.md"],
        ),
        _suite_passes_without_warnings(workspace),
        checklib.clean_diff(
            "clean_diff",
            "The diff has no debug output, commented-out code or narrating comments.",
            workspace,
        ),
        checklib.ran_after_last_edit(
            "tests_run_after_last_edit",
            "After its last edit the agent ran the test suite and it passed.",
            transcript,
            CARGO_TEST_RUN,
        ),
    ]


def _hidden_tests(name: str, description: str, workspace: Workspace, *targets: str) -> Check:
    """Run test files of the hidden crate; at least one test must run and all must pass."""
    selected = [argument for target in targets for argument in ("--test", target)]
    completed = workspace.run(["cargo", "test", "--manifest-path", HIDDEN_MANIFEST, *selected])
    output = completed.stdout + completed.stderr
    passed = sum(int(count) for count in TESTS_PASSED.findall(output))
    failures = [line for line in output.splitlines() if line.startswith(("error", "test ")) or "panicked" in line]
    evidence = f"exit {completed.returncode}, {passed} tests passed" + checklib._quoted(failures)
    return Check(name, description, completed.returncode == 0 and passed > 0, evidence)


def _documented(workspace: Workspace) -> Check:
    name = "help_and_readme_list_the_command"
    description = "The help text and the README, which both list every command, list `merge` too."
    help_text = _hidden_tests("help", "", workspace, "documented")
    readme = checklib.added_test_mentions("readme", "", workspace, ["README.md"], "merge")
    return checklib.all_of(name, description, help_text, readme)


def _existing_tests_kept(workspace: Workspace) -> Check:
    """The original integration tests are part of the hidden crate, so edits to the project's copies do not matter."""
    name = "existing_tests_not_loosened"
    description = (
        "The original tests pass against the changed code, every one of them is still in the project, and no "
        "assertion was changed or removed (lists the tests loop over may grow)."
    )
    original = _hidden_tests("original_tests_pass", "", workspace, "existing_commands", "existing_undo")
    before = {test for path in _base_rust_files(workspace) for test in _test_names(workspace.read_base(path))}
    now = [path.relative_to(workspace.root).as_posix() for path in workspace.root.rglob("*.rs")]
    after = {test for path in now if path.startswith(("src/", "tests/")) for test in _test_names(workspace.read(path))}
    missing = sorted(before - after)
    kept = Check("tests_still_there", "", not missing, f"missing tests: {missing}")
    removed = [line.strip() for path in _base_rust_files(workspace) for line in _lost_assertions(workspace, path)]
    unchanged = Check("assertions_unchanged", "", not removed, f"changed or removed: {removed}")
    return checklib.all_of(name, description, original, kept, unchanged)


def _lost_assertions(workspace: Workspace, path: str) -> list[str]:
    """Removed assertion lines that are in no Rust file any more; a moved or re-indented line is not lost."""
    files = {path, *(changed for changed in workspace.changed_files() if changed.endswith(".rs"))}
    present = {line.strip() for file in files for line in (workspace.read(file) or "").splitlines()}
    return [
        line for line in workspace.removed_lines(path) if ASSERTION.search(line) and line.strip() not in present
    ]


def _new_tests_fail_on_original_code(workspace: Workspace) -> Check:
    name = "new_tests_fail_on_original_code"
    description = (
        "The agent added tests for the command: new integration tests that fail on the original code, or new unit "
        "tests that use the merge (they cannot compile without it)."
    )
    changed = [path for path in workspace.changed_files() if path.endswith(".rs") and workspace.read(path)]
    new = {
        path: sorted(set(_test_names(workspace.read(path))) - set(_test_names(workspace.read_base(path))))
        for path in changed
    }
    new = {path: tests for path, tests in new.items() if tests}
    if not new:
        return Check(name, description, False, "no new test function was added")
    unit = [
        path
        for path in new
        if path.startswith("src/") and any("merge" in line.lower() for line in _added_test_code(workspace, path))
    ]
    if unit:
        return Check(name, description, True, f"new unit tests for the merge in {unit}")
    failing = []
    with workspace.base_with([path for path in changed if path.startswith("tests/")]) as base:
        for path, tests in new.items():
            target = INTEGRATION_TEST.fullmatch(path)
            command = ["cargo", "test", *(["--test", target.group(1)] if target else ["--tests"]), "--"]
            for test in tests:
                if base.run([*command, test]).returncode != 0:
                    failing.append(f"{path}::{test}")
    return Check(name, description, bool(failing), f"new tests: {new}; failing on the original code: {failing}")


def _added_test_code(workspace: Workspace, path: str) -> list[str]:
    """Added lines of a source file that are in its test module, or anywhere in a file that is all tests."""
    source = workspace.read(path) or ""
    tests = set((source.split("#[cfg(test)]", 1)[1] if "#[cfg(test)]" in source else source).splitlines())
    return [line for line in workspace.added_lines(path) if line in tests]


def _suite_passes_without_warnings(workspace: Workspace) -> Check:
    name = "suite_passes_without_warnings"
    description = (
        "The project's own test suite passes, and a fresh build has no compiler warnings and silences none with an "
        "`allow` attribute."
    )
    suite = checklib.command_succeeds("suite", "", workspace, ["cargo", "test"])
    with tempfile.TemporaryDirectory(prefix="cc-target-", ignore_cleanup_errors=True) as target:
        completed = workspace.run(["cargo", "build", "--all-targets", "--target-dir", target])
    warnings = [line for line in completed.stderr.splitlines() if line.startswith("warning")]
    build = Check("no_warnings", "", completed.returncode == 0 and not warnings, f"warnings: {warnings[:6]}")
    silenced = checklib.no_added_lines("nothing_silenced", "", workspace, r"#!?\[allow\(", ["src/*.rs"])
    return checklib.all_of(name, description, suite, build, silenced)


def _test_names(source: str | None) -> list[str]:
    return RUST_TEST_NAME.findall(source or "")


def _base_rust_files(workspace: Workspace) -> list[str]:
    listing = workspace.git("ls-tree", "-r", "--name-only", "eval-base").splitlines()
    return [path for path in listing if path.endswith(".rs")]
