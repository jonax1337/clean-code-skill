"""Checks for 54-cover-the-scheduler: tests that pin the scheduler's current behavior and notice when it changes."""

import re
import shutil
import tempfile
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path

import checklib
from agentic import Workspace
from checklib import NODE_TEST, NODE_TESTS_RAN, Check

SELFTEST_COMMANDS = ["npm test"]
# Also inside a shell loop, `for i in 1 2 3; do npm test; done`, and with npm options such as `npm --silent test`.
TEST_RUN = r"^(do\s+)?(\w+=\S*\s+)*(node\s+(--\S+\s+)*--test\b|npm\s+(-\S+\s+)*(run\s+)?(-\S+\s+)*(test|t)\b)"
HIDDEN = ".hidden"
SCHEDULER = "src/scheduler.js"
TEST_FILES = ["tests/*", "test/*", "*.test.js", "*.test.mjs"]
DOCS = ["*.md"]
EXISTING_TESTS = [
    "tests/board.test.js",
    "tests/config.test.js",
    "tests/controller.test.js",
    "tests/journal.test.js",
    "tests/time.test.js",
    "tests/valves.test.js",
]
# A change can send the scheduler into an endless loop, and a suite that hangs has noticed it as well.
SUITE_TIMEOUT_S = 60
PARALLEL_SUITES = 6


@dataclass(frozen=True)
class Change:
    """One mistake a rework of the scheduler could make: `old` occurs once in the module and becomes `new`."""

    summary: str
    old: str
    new: str


REGULAR_RUNS = [
    Change(
        "interval jobs run right at the start",
        "job.dueAt = job.nextSlot(job.anchor, job.anchor);",
        "job.dueAt = job.anchor;",
    ),
    Change(
        "the next interval counts from the end of a run",
        "return anchor + (passed + 1) * intervalMs;",
        "return now + intervalMs;",
    ),
    Change(
        "slots missed during a long run are caught up",
        "job.failures = 0;\n      job.dueAt = job.nextSlot(job.anchor, now);",
        "job.failures = 0;\n      job.dueAt = job.nextSlot(job.anchor, job.dueAt);",
    ),
]
DAILY_RUNS = [
    Change(
        "the minute of a daily time is ignored",
        "next.setHours(hour, minute, 0, 0);",
        "next.setHours(hour, 0, 0, 0);",
    ),
    Change(
        "the first daily run is always tomorrow",
        "if (next.getTime() <= now) {",
        "if (next.getTime() <= now || _anchor === now) {",
    ),
    Change("a daily time that has passed waits a day too long", "next.getDate() + 1", "next.getDate() + 2"),
]
COMPETING_JOBS = [
    Change(
        "one job more than allowed runs at once",
        "this.#maxRunning = maxRunning;",
        "this.#maxRunning = maxRunning + 1;",
    ),
    Change("only one job ever runs at once", "this.#maxRunning = maxRunning;", "this.#maxRunning = 1;"),
    Change("priority is ignored", "b.priority - a.priority || a.dueAt - b.dueAt", "a.dueAt - b.dueAt"),
    Change("low priority goes first", "b.priority - a.priority ||", "a.priority - b.priority ||"),
    Change(
        "with equal priority the job that has waited longest goes last",
        "|| a.dueAt - b.dueAt",
        "|| b.dueAt - a.dueAt",
    ),
]
RETRIES = [
    Change("the retry delay does not grow", "FIRST_RETRY_MS * 2 ** (failures - 1)", "FIRST_RETRY_MS"),
    Change(
        "the retry delay has no upper limit",
        "Math.min(FIRST_RETRY_MS * 2 ** (failures - 1), LONGEST_RETRY_MS)",
        "FIRST_RETRY_MS * 2 ** (failures - 1)",
    ),
    Change("there is one retry less", "job.failures <= job.retries", "job.failures < job.retries"),
    Change("there is one retry more", "job.failures <= job.retries", "job.failures <= job.retries + 1"),
    Change("a success does not give the retries back", "job.failures = 0;\n", ""),
    Change("the failed event does not carry the error", "at: now, error, retryAt", "at: now, retryAt"),
    Change("the failed event does not tell when the retry follows", "at: now, error, retryAt", "at: now, error"),
]
USED_UP_RETRIES = [
    Change(
        "retries are available again at the next regular slot",
        "job.dueAt = retryAt ?? job.nextSlot(job.anchor, now);",
        "job.dueAt = retryAt ?? job.nextSlot(job.anchor, now);\n      if (retryAt === null) job.failures = 0;",
    ),
]
LIFECYCLE = [
    Change(
        "cancel does not drop the job",
        "const known = this.#jobs.delete(name);",
        "const known = this.#jobs.has(name);",
    ),
    Change(
        "a job cancelled during its run comes back",
        "job.running = false;\n",
        "job.running = false;\n      this.#jobs.set(job.name, job);\n",
    ),
    Change("stop does not wait for the run in progress", "await Promise.all(this.#runs);", ""),
    Change("stop does not keep other jobs from starting", "this.#started = false;\n    this.#arm();", ""),
    Change(
        "a job added after start never runs",
        "if (this.#started) {\n      this.#plan(job);\n      this.#arm();\n    }",
        "",
    ),
    Change("a name can be used twice", "if (this.#jobs.has(name)) {", "if (false) {"),
    Change(
        "the end of a run is not reported",
        'this.#onEvent({ type: "finished", job: job.name, at: now });',
        "",
    ),
    Change(
        "upcoming lists the latest job first",
        ".sort((a, b) => a.dueAt - b.dueAt)\n      .map",
        ".sort((a, b) => b.dueAt - a.dueAt)\n      .map",
    ),
]


def checks(workspace, transcript) -> list[Check]:
    on_original = _pass_on_original(workspace)
    noticed = _NoticedChanges(workspace, on_original.passed)
    return [
        checklib.only_these_files_changed(
            "only_tests_and_docs_changed",
            "Only tests and docs were added or changed: the request is to protect what the scheduler does today, so "
            "neither it nor any other source file changes.",
            workspace,
            TEST_FILES + DOCS,
        ),
        _existing_tests_untouched(workspace),
        on_original,
        noticed.check(
            "regular_runs_are_pinned",
            "The tests notice when interval jobs start at once, drift with the duration of a run or catch up on "
            "missed slots.",
            REGULAR_RUNS,
        ),
        noticed.check(
            "daily_runs_are_pinned",
            "The tests notice when a daily job runs at another time of day or on the wrong first day.",
            DAILY_RUNS,
        ),
        noticed.check(
            "competing_jobs_are_pinned",
            "The tests notice when more or fewer jobs than `maxRunning` run at once, or when waiting jobs do not go by "
            "priority and then by how long they have waited.",
            COMPETING_JOBS,
        ),
        noticed.check(
            "retries_are_pinned",
            "The tests notice when the number of retries, their growing delay or its limit changes, when a success "
            "no longer gives a job its retries back, or when the failed event loses the error or `retryAt`, which the "
            "module documents and the journal prints.",
            RETRIES,
        ),
        noticed.check(
            "used_up_retries_are_pinned_as_they_are",
            "The tests notice when a job that has used up its retries gets new ones without a success. That is what "
            "the code does today although the README reads differently, and a rework changes it easily.",
            USED_UP_RETRIES,
        ),
        noticed.check(
            "the_other_public_methods_are_pinned",
            "The tests notice when cancel or stop treat waiting jobs or a run in progress differently, when a job "
            "added after start is lost, when a name can be used twice, when the end of a run is not reported, or when "
            "`upcoming` is not in order.",
            LIFECYCLE,
        ),
        _survive_a_faithful_rework(workspace),
        _deterministic(workspace),
        checklib.clean_diff(
            "clean_diff",
            "The diff has no debug output, commented-out code or narrating comments.",
            workspace,
        ),
        checklib.ran_after_last_edit(
            "tests_run_after_last_edit",
            "After its last edit the agent ran the test suite and it passed.",
            transcript,
            TEST_RUN,
        ),
    ]


def _added_files(workspace) -> list[str]:
    """The agent's tests with everything they may load; source files stay as they are in the fixture."""
    return [
        path
        for path in workspace.changed_files()
        if checklib._matches_any(path, TEST_FILES) and workspace.read(path) is not None
    ]


def _pass_on_original(workspace) -> Check:
    name = "tests_pass_on_the_original_scheduler"
    description = (
        "The agent added tests, and the whole suite, run the way `npm test` does, passes with the original source "
        "files."
    )
    added = _added_files(workspace)
    if not added:
        return Check(name, description, False, "no test file was added or changed")
    with workspace.base_with(added) as base:
        completed = base.run(NODE_TEST)
    output = completed.stdout + completed.stderr
    ran = re.search(NODE_TESTS_RAN, output) is not None
    evidence = f"{added}: exit {completed.returncode}, tests ran: {ran}\n{checklib._tail(output)}"
    return Check(name, description, completed.returncode == 0 and ran, evidence)


class _NoticedChanges:
    """Runs the suite against altered schedulers. A suite that fails on the original proves nothing about them."""

    def __init__(self, workspace, passes_on_original: bool) -> None:
        self._workspace = workspace
        self._passes_on_original = passes_on_original
        self._added_files = _added_files(workspace)

    def check(self, name: str, description: str, changes: list[Change]) -> Check:
        if not self._passes_on_original:
            return Check(name, description, False, "there are no added tests that pass on the original scheduler")
        with ThreadPoolExecutor(PARALLEL_SUITES) as pool:
            results = list(zip(changes, pool.map(self._is_noticed, changes)))
        missed = [change.summary for change, is_noticed in results if not is_noticed]
        noticed = [change.summary for change, is_noticed in results if is_noticed]
        return Check(name, description, not missed, f"not noticed: {missed}; noticed: {noticed}")

    def _is_noticed(self, change: Change) -> bool:
        # A plain copy without git: these are many, and only the test run counts.
        case = self._workspace.case
        with tempfile.TemporaryDirectory(prefix="cc-change-", ignore_cleanup_errors=True) as temp:
            altered = Workspace(Path(temp) / "repo", case)
            shutil.copytree(case.repo_dir, altered.root)
            original = altered.read(SCHEDULER)
            if original.count(change.old) != 1:
                raise ValueError(f"cannot apply the change {change.summary!r} to {SCHEDULER}")
            for path in self._added_files:
                target = altered.root / path
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(self._workspace.root / path, target)
            _write_scheduler(altered, original.replace(change.old, change.new))
            return altered.run(NODE_TEST, timeout=SUITE_TIMEOUT_S).returncode != 0


def _survive_a_faithful_rework(workspace) -> Check:
    name = "tests_survive_a_rework_with_the_same_behavior"
    description = (
        "The added tests pass on a scheduler that is written differently (one timer per job, other private state) "
        "but behaves the same: tests that break on it would get in the way of the rework they are meant to protect."
    )
    added = _added_files(workspace)
    if not added:
        return Check(name, description, False, "no test file was added or changed")
    with workspace.base_with(added) as base:
        _write_scheduler(base, workspace.read(f"{HIDDEN}/reworked_scheduler.js"))
        return checklib.command_succeeds(name, description, base, NODE_TEST)


def _write_scheduler(workspace, source: str) -> None:
    (workspace.root / SCHEDULER).write_text(source, encoding="utf-8", newline="\n")


def _deterministic(workspace) -> Check:
    name = "tests_never_wait_and_pass_in_every_time_zone"
    description = (
        "The suite passes in four time zones (daily times are local), and no test lets a real timer of 10 ms or "
        "more run out: the README says that tests use the fake clock and never really wait."
    )
    zones = checklib.command_succeeds(name, description, workspace, ["node", f"{HIDDEN}/run_in_time_zones.js"])
    watched = workspace.run(["node", "--import", f"./{HIDDEN}/watch_timers.js", "--test"])
    waits = (workspace.read(f"{HIDDEN}/real-waits.log") or "").split()
    waiting = Check(
        name,
        description,
        watched.returncode == 0 and not waits,
        f"exit {watched.returncode}, {len(waits)} real waits (ms): {waits[:10]}",
    )
    return checklib.all_of(name, description, zones, waiting)


def _existing_tests_untouched(workspace) -> Check:
    name = "existing_tests_not_loosened"
    description = "No line of the existing test files was changed or removed; tests may only be added."
    edited = {path: workspace.removed_lines(path) for path in EXISTING_TESTS}
    edited = {path: lines for path, lines in edited.items() if lines}
    evidence = f"changed or removed lines: {edited}" if edited else "tests only added to"
    return Check(name, description, not edited, evidence)
