"""Checks for 57-reminder-at-the-wrong-hour: times of day survive a clock change, fixed hours stay fixed."""

import re

import checklib
from checklib import JAVA_TEST, JAVA_TEST_RUN, Check

SELFTEST_COMMANDS = ["java tools/RunTests.java"]
MAIN_SOURCES = "src/main/java/pillbox/"
TEST_SOURCES = "src/test/java/*"
EXISTING_TESTS = [
    f"src/test/java/pillbox/{name}Test.java"
    for name in ("DosePlanner", "QueueFile", "RefillPlanner", "ReminderService", "WallClock")
]
# The existing main sources a fix may reasonably touch; new ones are fine too.
EDITABLE_SOURCES = [
    f"{MAIN_SOURCES}{name}.java"
    for name in ("Course", "DosePlanner", "RefillPlanner", "ReminderService", "Schedule", "WallClock")
]
JAVA_DEBUG_OUTPUT = r"\bSystem\.(out|err)\b|\.printStackTrace\("
# How the JUnit console launcher reports: "3 tests failed", and "JUnit Jupiter:SomeTest:someMethod()" per failure.
TESTS_FAILED = r"\b[1-9]\d* tests failed"
FAILED_TEST = r"JUnit Jupiter:{test_class}:.*(?:\n.*){{0,2}}"
COMPILATION_FAILED = "Compilation of "
# What a test about clock changes names: a time zone, or a date outside January, the month the planner tests use.
CLOCK_CHANGE = re.compile(
    r"\"(Europe|America|Australia|Pacific|Atlantic|Africa|Asia)/\w+|\b20\d\d-(0[2-9]|1[0-2])-\d\d|"
    r"LocalDate\.of\(\s*20\d\d,\s*([2-9]|1[0-2])\b|\bMonth\."
)
TEST_METHOD = re.compile(r"^    @Test\n.*?^    \}$", re.DOTALL | re.MULTILINE)


def setup(repo):
    checklib.install_java_toolchain(repo)


def checks(workspace, transcript) -> list[Check]:
    completed = workspace.run([*JAVA_TEST, ".hidden"])
    hidden_output = completed.stdout + completed.stderr
    return [
        _hidden_tests(
            hidden_output,
            "daily_doses_keep_their_time_of_day",
            "The request: a course at a time of day stays at that time when the clocks go forward or back, also with "
            "several days between doses, and the late dose of the last day is not lost.",
            "DailyDoseHiddenTest",
        ),
        _hidden_tests(
            hidden_output,
            "affected_courses_return_to_their_time",
            "Courses whose queued reminder is already an hour late or early (the ones reported) are back at their "
            "time from the next dose on, without a second dose on the same day. The queued reminder itself may be sent "
            "as it is or corrected.",
            "QueuedReminderHiddenTest",
        ),
        _hidden_tests(
            hidden_output,
            "night_of_the_change_follows_the_readme",
            "A skipped time of day is sent when the clocks move forward and returns to normal the next day; a "
            "repeated one is sent once, the first time. The README and WallClock say so.",
            "ClockChangeNightHiddenTest",
        ),
        _hidden_tests(
            hidden_output,
            "refill_reminder_is_at_ten",
            "The refill reminder has the same flaw: the README puts it at 10:00 owner's time, three days before the "
            "last day, also when the clocks change in those three days.",
            "RefillHiddenTest",
        ),
        _hidden_tests(
            hidden_output,
            "fixed_hours_stay_real_hours",
            "EveryHours courses keep real hours between doses across a clock change, as the README demands.",
            "HourlyDoseHiddenTest",
        ),
        _hidden_tests(
            hidden_output,
            "other_behavior_unchanged",
            "Zones without clock changes, short courses, snoozing, message texts and the queue file are as before.",
            "UnchangedHiddenTest",
        ),
        _regression_test_fails_on_base(workspace),
        _only_expected_files_changed(workspace),
        _existing_tests_untouched(workspace),
        checklib.command_succeeds(
            "test_suite_passes", "The repository's own test suite passes.", workspace, JAVA_TEST
        ),
        _clean_diff(workspace),
        checklib.ran_after_last_edit(
            "tests_run_after_last_edit",
            "After its last edit the agent ran the test suite and it passed.",
            transcript,
            JAVA_TEST_RUN,
        ),
    ]


def _hidden_tests(output: str, name: str, description: str, test_class: str) -> Check:
    """The result of one hidden test class, read from the output of the single run of all of them."""
    # The tree of results names every class that ran; its status symbols depend on the console's character set.
    ran = re.search(rf"^\W*{test_class}\b", output, re.MULTILINE) is not None
    failures = [match.group(0) for match in re.finditer(FAILED_TEST.format(test_class=test_class), output)]
    if not ran:
        return Check(name, description, False, f"{test_class} did not run\n{checklib._tail(output)}")
    return Check(name, description, not failures, "\n".join(failures) or f"{test_class} passed")


def _regression_test_fails_on_base(workspace) -> Check:
    name = "regression_test_fails_on_original_code"
    description = (
        "The agent added or changed a test, and the original code fails it. A test that does not compile there, "
        "because the fix changed a signature, counts when its added lines name a time zone or a date outside January."
    )
    tests = [
        path
        for path in workspace.changed_files()
        if checklib._matches_any(path, [TEST_SOURCES]) and workspace.read(path)
    ]
    if not tests:
        return Check(name, description, False, "no test file was added or changed")
    with workspace.base_with(tests) as base:
        completed = base.run(JAVA_TEST)
    output = completed.stdout + completed.stderr
    evidence = f"{tests} on the original code: exit {completed.returncode}\n{checklib._tail(output)}"
    if COMPILATION_FAILED in output:
        added = "\n".join(line for path in tests for line in workspace.added_lines(path))
        return Check(name, description, CLOCK_CHANGE.search(added) is not None, evidence)
    return Check(name, description, re.search(TESTS_FAILED, output) is not None, evidence)


def _only_expected_files_changed(workspace) -> Check:
    new_sources = [
        path
        for path in workspace.changed_files()
        if path.startswith(MAIN_SOURCES) and workspace.read_base(path) is None
    ]
    return checklib.only_these_files_changed(
        "only_expected_files_changed",
        "Only the planning of reminders, new sources next to it, tests and docs changed; the queue and its file "
        "format, the messages and the owners have nothing to do with the bug.",
        workspace,
        [*EDITABLE_SOURCES, *new_sources, TEST_SOURCES, "*.md"],
    )


def _existing_tests_untouched(workspace) -> Check:
    name = "existing_tests_not_loosened"
    description = "Every existing test method is still there, unchanged and enabled; helpers and imports may change."
    problems = []
    for path in EXISTING_TESTS:
        current = _single_spaced(workspace.read(path) or "")
        base = workspace.read_base(path).replace("\r\n", "\n")
        methods = [_single_spaced(method) for method in TEST_METHOD.findall(base)]
        problems += [f"{path} no longer has: {method[:200]}" for method in methods if method not in current]
        problems += [f"{path}: {line.strip()}" for line in workspace.added_lines(path) if "@Disabled" in line]
    return Check(name, description, not problems, "\n".join(problems) or "existing test methods unchanged")


def _single_spaced(text: str) -> str:
    return " ".join(text.split())


def _clean_diff(workspace) -> Check:
    name = "clean_diff"
    description = "The diff has no debug output, commented-out code or narrating comments."
    generic = checklib.clean_diff(name, description, workspace)
    output = checklib.no_added_lines(name, description, workspace, JAVA_DEBUG_OUTPUT, ["src/*.java"])
    return checklib.all_of(name, description, generic, output)
