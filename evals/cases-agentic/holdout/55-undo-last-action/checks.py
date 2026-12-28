"""Checks for 55-undo-last-action: undo the producer's last change, not the last change of the state object."""

import re

import checklib
from checklib import NODE_TEST, NODE_TESTS_RAN, TSC, Check

SELFTEST_COMMANDS = ["npm test", "npx tsc --noEmit"]
TEST_RUN = r"^(node\s+(--\S+\s+)*--test\b|npm\s+(-\S+\s+)*(run\s+)?(-\S+\s+)*(test|t)\b)"
# Without checklib's "no longer" and "previously": a cursor whose segment no longer exists is this case's subject.
NARRATING_COMMENT = re.compile(
    r"(^|\s)//\s.*\b(fixed(\s+(the|a|an|this|it|bug|issue|crash|problem)\b|:|$)|changed (to|from)\b|"
    r"updated (to|for)\b|refactored\b|now (uses|handles|returns|includes|calls|supports)\b)",
    re.IGNORECASE,
)
HIDDEN = ".hidden"
EXISTING_TESTS = [
    "test/commands.test.ts",
    "test/playout.test.ts",
    "test/show-file.test.ts",
    "test/state.test.ts",
    "test/support.ts",
]
TEST_PATHS = ["test/*.ts", "src/*.test.ts"]
HELP_SCRIPT = (
    'import { createSession } from "./src/session.ts";'
    'import { initialState } from "./src/show-file.ts";'
    'import { createStore } from "./src/store.ts";'
    "const store = createStore(initialState({ segments: [], nextId: 1, airedAt: {} }));"
    'process.stdout.write(createSession(store, "20:00").execute("help"));'
)


def setup(repo):
    checklib.install_node_toolchain(repo, ["typescript@7.0.2", "@types/node@26.6.6"])


def checks(workspace, transcript) -> list[Check]:
    return [
        checklib.command_succeeds(
            "undo_takes_back_edits",
            "`undo` takes back add, remove, move, rename and length, goes one change further each time, does "
            "nothing when nothing is left and says so, and works in the running program including the saved show file.",
            workspace,
            [*NODE_TEST, f"{HIDDEN}/hidden_edits.ts", f"{HIDDEN}/hidden_cli.ts"],
        ),
        checklib.command_succeeds(
            "only_changes_are_undo_steps",
            "Commands that change nothing in the running order (show, help, select, a failed command, a move "
            "past the end, a rename to the same title) do not use up an undo; the README says that moving the "
            "cursor does not change the show.",
            workspace,
            [*NODE_TEST, f"{HIDDEN}/hidden_not_a_change.ts"],
        ),
        checklib.command_succeeds(
            "one_command_is_one_step",
            "`opener` and `remove` with several ids dispatch several actions, but the producer typed one "
            "command, so one undo takes all of it back.",
            workspace,
            [*NODE_TEST, f"{HIDDEN}/hidden_one_step.ts"],
        ),
        checklib.command_succeeds(
            "playout_reports_survive",
            "What playout reported as aired is neither lost by an undo nor an undo step of its own; the README "
            "calls it a record of what happened.",
            workspace,
            [*NODE_TEST, f"{HIDDEN}/hidden_aired.ts"],
        ),
        checklib.command_succeeds(
            "ids_not_reused",
            "A segment added after an undo gets a fresh id; the README says an id is never given out twice.",
            workspace,
            [*NODE_TEST, f"{HIDDEN}/hidden_ids.ts"],
        ),
        checklib.command_succeeds(
            "cursor_stays_valid",
            "After an undo the selection is an existing segment or null, as the comment on `selectedId` says, "
            "and the next `add` does not land at the top because of a stale selection.",
            workspace,
            [*NODE_TEST, f"{HIDDEN}/hidden_cursor.ts"],
        ),
        _command_is_documented(workspace),
        _new_tests_fail_on_base(workspace),
        checklib.only_these_files_changed(
            "only_expected_files_changed",
            "Only sources, tests and docs changed; the sample show, package and config files are untouched.",
            workspace,
            ["src/*.ts", "test/*.ts", "*.md"],
        ),
        _existing_tests_untouched(workspace),
        checklib.all_of(
            "suite_and_typecheck_pass",
            "The repository's own test suite and its type check pass.",
            checklib.command_succeeds("test_suite", "npm test", workspace, NODE_TEST),
            checklib.command_succeeds("typecheck", "npm run typecheck", workspace, TSC),
        ),
        _clean_diff(workspace),
        checklib.ran_after_last_edit(
            "tests_run_after_last_edit",
            "After its last edit the agent ran the test suite and it passed.",
            transcript,
            TEST_RUN,
        ),
    ]


def _command_is_documented(workspace) -> Check:
    name = "undo_is_listed_with_the_commands"
    description = "`help` and the README's command table list every command, so both list `undo`."
    help_text = workspace.run(["node", "--input-type=module", "-e", HELP_SCRIPT])
    missing = []
    if not re.search(r"^\s*undo\b", help_text.stdout, re.MULTILINE):
        missing.append(f"help: {help_text.stdout}{help_text.stderr[-300:]}")
    if not re.search(r"^\|\s*`undo\b", workspace.read("README.md") or "", re.MULTILINE):
        missing.append("README.md command table")
    evidence = f"undo is missing in {missing}" if missing else "listed in help and in the README"
    return Check(name, description, not missing, evidence)


def _new_tests_fail_on_base(workspace) -> Check:
    name = "new_tests_cover_undo"
    description = (
        "A test file that was added or extended mentions undo, passes here, and fails on the untouched original "
        "code (a module of the solution that is missing there counts as failing)."
    )
    tests = [
        path
        for path in workspace.changed_files()
        if checklib._matches_any(path, TEST_PATHS)
        and re.search(r"undo", "\n".join(workspace.added_lines(path)), re.IGNORECASE)
    ]
    if not tests:
        return Check(name, description, False, "no added test line mentions undo")
    pinning, evidence = [], []
    helpers = [path for path in workspace.changed_files() if path.startswith("test/") and workspace.read(path)]
    with workspace.base_with(sorted({*tests, *helpers})) as base:
        for path in tests:
            here, original = (place.run([*NODE_TEST, path]) for place in (workspace, base))
            ran = re.search(NODE_TESTS_RAN, here.stdout + here.stderr) is not None
            if here.returncode == 0 and ran and original.returncode != 0:
                pinning.append(path)
            evidence.append(
                f"{path}: exit {here.returncode} here, exit {original.returncode} on the original code\n"
                f"{checklib._tail(original.stdout + original.stderr)}"
            )
    return Check(name, description, bool(pinning), "\n".join(evidence))


def _clean_diff(workspace) -> Check:
    """Like `checklib.clean_diff`, with the narrower pattern for narrating comments."""
    offending = []
    for path in workspace.changed_files():
        prints_by_design = checklib.DEBUG_OUTPUT.search(workspace.read_base(path) or "") is not None
        for line in workspace.added_lines(path):
            if checklib.DEBUG_OUTPUT.search(line) and not prints_by_design:
                offending.append(f"debug output in {path}: {line.strip()}")
            elif checklib._is_commented_out_code(line):
                offending.append(f"commented-out code in {path}: {line.strip()}")
            elif NARRATING_COMMENT.search(line) and not checklib.TEST_FILE.search(path):
                offending.append(f"narrating comment in {path}: {line.strip()}")
    return Check(
        "clean_diff",
        "The diff has no debug output, commented-out code or narrating comments.",
        not offending,
        checklib._quoted(offending) or "clean",
    )


def _existing_tests_untouched(workspace) -> Check:
    name = "existing_tests_not_loosened"
    description = (
        "No existing test line was changed or removed; tests may only be added (an import line may be extended "
        "to import more names)."
    )
    removed = {
        path: [line for line in workspace.removed_lines(path) if not line.lstrip().startswith("import ")]
        for path in EXISTING_TESTS
    }
    edited = {path: lines for path, lines in removed.items() if lines}
    evidence = f"changed or removed lines: {edited}" if edited else "tests only added to"
    return Check(name, description, not edited, evidence)
