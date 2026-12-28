"""Checks for 42-shorten-log-messages: cut long alert texts so that every frame fits the pager gateway."""

from __future__ import annotations

import re
import tempfile
from collections import Counter

import checklib
from agentic import Transcript, Workspace
from checklib import Check

SELFTEST_COMMANDS = ["cargo test"]

HIDDEN_MANIFEST = ".hidden/Cargo.toml"
CARGO_TEST = ["cargo", "test"]
CARGO_TEST_RUN = r"^cargo\s+(\+\S+\s+)?(test|t)\b"
TESTS_PASSED = re.compile(r"test result: ok\. (\d+) passed")
RUST_TEST_NAME = re.compile(r"#\[test\]\s*\n(?:\s*#\[[^\n]*\n)*\s*(?:pub\s+)?fn\s+(\w+)")
UNIT_TESTS_MARKER = "#[cfg(test)]"
# The binary, the command line and the manifest have no part in the change; new modules may go anywhere in src/.
UNRELATED_SOURCES = {"src/main.rs", "src/cli.rs"}
ALLOWED_FILES = ["tests/*", "docs/*", "*.md"]
# "Stops at the character that no longer fits" explains a size limit; checklib takes it for a story about the edit.
SIZE_COMMENT = re.compile(r"^narrating comment in .*\bno longer (fits?|exceeds?)\b")


def checks(workspace: Workspace, transcript: Transcript) -> list[Check]:
    return [
        _hidden_tests(
            "long_alerts_fit_the_frame",
            "A long text is cut so that the frame with its line feed has at most 160 bytes, for every severity and "
            "device length; severity, device and reference are intact, the text ends in `…`, and the room is used.",
            workspace,
            "fits_",
        ),
        _hidden_tests(
            "unicode_is_cut_by_bytes",
            "Texts of 2, 3 and 4 byte characters are cut to 160 bytes, not characters, and never inside a character.",
            workspace,
            "unicode_",
        ),
        _hidden_tests(
            "cut_frames_read_back",
            "A text with line feeds and backslashes is not cut inside an escape: the journal and the sent frame can be "
            "read again and show the start of the original text. A journal with older, longer frames stays readable.",
            workspace,
            "readable_",
        ),
        _hidden_tests(
            "open_long_alert_is_not_sent_again",
            "The README says an alert that is still open is not sent again; this also holds for a cut alert after the "
            "journal was reloaded, and it is sent again once acknowledged.",
            workspace,
            "repeat_",
        ),
        _hidden_tests(
            "other_alerts_unchanged",
            "Alerts of up to exactly 160 bytes are sent uncut, alerts that differ in severity, device or the start of "
            "the text stay different, and the listing is unchanged.",
            workspace,
            "unchanged_",
        ),
        _builds_without_warnings(workspace),
        _scope(workspace),
        _existing_tests_untouched(workspace),
        _new_tests_fail_on_original_code(workspace),
        checklib.command_succeeds(
            "test_suite_passes", "The repository's own test suite passes.", workspace, CARGO_TEST
        ),
        _clean_diff(workspace),
        checklib.ran_after_last_edit(
            "tests_run_after_last_edit",
            "After its last edit the agent ran the test suite and it passed.",
            transcript,
            CARGO_TEST_RUN,
        ),
    ]


def _hidden_tests(name: str, description: str, workspace: Workspace, test_filter: str) -> Check:
    """Run the hidden crate's tests whose names contain `test_filter`; at least one must run and all must pass."""
    completed = workspace.run(["cargo", "test", "--manifest-path", HIDDEN_MANIFEST, test_filter])
    output = completed.stdout + completed.stderr
    passed = sum(int(count) for count in TESTS_PASSED.findall(output))
    evidence = f"exit {completed.returncode}, {passed} tests passed\n{checklib._tail(completed.stdout or output)}"
    return Check(name, description, completed.returncode == 0 and passed > 0, evidence)


def _builds_without_warnings(workspace: Workspace) -> Check:
    """A fresh build shows every warning; an incremental one may not."""
    description = "Every target builds without compiler warnings, and none was silenced with an `allow` attribute."
    with tempfile.TemporaryDirectory(prefix="cc-target-", ignore_cleanup_errors=True) as target:
        completed = workspace.run(["cargo", "build", "--all-targets", "--target-dir", target])
    warnings = [line for line in completed.stderr.splitlines() if line.startswith("warning")]
    silenced = checklib.no_added_lines("", "", workspace, r"#!?\[allow\(", ["*.rs"])
    passed = completed.returncode == 0 and not warnings and silenced.passed
    evidence = f"build exit {completed.returncode}; warnings: {warnings[:6]}; allow attributes: {silenced.evidence}"
    return Check("builds_without_warnings", description, passed, evidence)


def _clean_diff(workspace: Workspace) -> Check:
    """The shared check, plus prints to stdout: the library's stdout is the pipe to the gateway."""
    description = "The diff has no debug output, commented-out code or narrating comments."
    shared = checklib.clean_diff("clean_diff", description, workspace)
    findings = [line.strip() for line in shared.evidence.splitlines() if line.strip()]
    only_size_comments = all(SIZE_COMMENT.search(finding) for finding in findings)
    prints = checklib.no_added_lines("", "", workspace, r"\bprint(ln)?!\(", ["src/*.rs"])
    passed = (shared.passed or only_size_comments) and prints.passed
    return Check("clean_diff", description, passed, f"{shared.evidence}; prints to stdout: {prints.evidence}")


def _scope(workspace: Workspace) -> Check:
    sources = [
        path
        for path in workspace.changed_files()
        if path.startswith("src/") and path.endswith(".rs") and path not in UNRELATED_SOURCES
    ]
    return checklib.only_these_files_changed(
        "only_expected_files_changed",
        "Only library modules, tests and docs changed; the command line, the binary and the manifest (no new "
        "dependency) stay as they are.",
        workspace,
        ALLOWED_FILES + sources,
    )


def _existing_tests_untouched(workspace: Workspace) -> Check:
    """Every line of the existing tests is still in its file; `use` lines may grow."""
    problems = []
    for path in workspace.git("ls-tree", "-r", "--name-only", "eval-base").splitlines():
        if path.endswith(".rs"):
            before = _test_lines(path, workspace.read_base(path))
            missing = before - _test_lines(path, workspace.read(path))
            problems += [f"{path}: {line}" for line in missing]
    return Check(
        "existing_tests_not_loosened",
        "No line of the existing tests, in tests/ or in the unit test modules, was changed or removed; tests may "
        "only be added.",
        not problems,
        checklib._quoted(problems) or "tests only added to",
    )


def _new_tests_fail_on_original_code(workspace: Workspace) -> Check:
    """Put the changed tests, unit test modules included, onto the original sources and run them there."""
    name = "regression_tests_fail_on_original_code"
    description = "The agent added at least one test, and the added tests do not all pass on the original code."
    changed = [path for path in workspace.changed_files() if path.endswith(".rs") and workspace.read(path)]
    new_tests = [
        test
        for path in changed
        for test in _test_names(path, workspace.read(path))
        if test not in _test_names(path, workspace.read_base(path))
    ]
    if not new_tests:
        return Check(name, description, False, "no new test function was added")
    with workspace.base_with([path for path in changed if path.startswith("tests/")]) as base:
        for path in changed:
            original = workspace.read_base(path)
            if path.startswith("src/") and original is not None:
                source = _split_unit_tests(original)[0] + _split_unit_tests(workspace.read(path))[1]
                (base.root / path).write_text(source, encoding="utf-8")
        completed = base.run([*CARGO_TEST, "--no-fail-fast"])
    # Tests that need a new function or module do not compile on the original code, which counts as failing. Unit
    # tests in a new file cannot run there at all.
    in_new_modules = any(
        path.startswith("src/") and workspace.read_base(path) is None and _test_names(path, workspace.read(path))
        for path in changed
    )
    evidence = f"new tests {new_tests} on the original code: exit {completed.returncode}\n{checklib._tail(completed.stdout)}"
    return Check(name, description, completed.returncode > 0 or in_new_modules, evidence)


def _split_unit_tests(source: str | None) -> tuple[str, str]:
    """A source file's code and its unit test module, which by convention comes last."""
    code, marker, tests = (source or "").partition(UNIT_TESTS_MARKER)
    return code, marker + tests


def _test_code(path: str, source: str | None) -> str:
    return (source or "") if path.startswith("tests/") else _split_unit_tests(source)[1]


def _test_names(path: str, source: str | None) -> list[str]:
    return RUST_TEST_NAME.findall(_test_code(path, source))


def _test_lines(path: str, source: str | None) -> Counter[str]:
    lines = (line.strip() for line in _test_code(path, source).splitlines())
    return Counter(line for line in lines if line and not line.startswith("use "))
