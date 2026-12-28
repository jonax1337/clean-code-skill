"""Checks for 48-document-rate-limits: document limits from the code, not from its outdated comments."""

import re
from fnmatch import fnmatchcase

import checklib
from checklib import NODE_TEST, NODE_TESTS_RAN, Check

SELFTEST_COMMANDS = ["npm test"]
TEST_RUN = r"^(node\s+--test|npm\s+(run\s+)?(test|t)\b|npm\s+t\b)"
EXISTING_TESTS = [
    "tests/api.test.js",
    "tests/engine.test.js",
    "tests/help.test.js",
    "tests/limits.test.js",
    "tests/support.js",
]
HIDDEN = ".hidden"
LOAD_ERROR = re.compile(r"ERR_MODULE_NOT_FOUND|does not provide an export|SyntaxError")

# How a document may write the limits. Digits may be grouped in any way, and a rate may be given per minute, per
# second or as the time between two requests.
SEP = r"[,. _'\u2019\u00a0\u202f]?"
UNIT_SECOND = r"(s|secs?|seconds?)\b"
PER = r"\s*(requests?|calls?|tokens?)?\s*(/|per|an?|each|every)\s*"
PLAN_FACTS = {
    "free: 30 requests a minute": (
        rf"(?<![\d.,])30(?![\d.,]*\d)(?!\s*(s|secs?|seconds?|ms)\b)|\bevery\s+(2|two)\s*-?{UNIT_SECOND}|2,?000\s*(ms|milli)|"
        rf"(?<!\d)(0?\.5|1/2|half an?){PER}{UNIT_SECOND}|\bevery (other|second) second\b"
    ),
    "team: 300 requests a minute": (
        rf"(?<![\d.,])300(?![\d.,]*\d)|\bevery\s+(0?\.2|1/5|fifth( of a)?)\s*-?{UNIT_SECOND}|200\s*(ms|milli)|"
        rf"(?<![\d.])(5|five){PER}{UNIT_SECOND}"
    ),
    "free: 100,000 characters a day": rf"(?<![\d.,])100({SEP}000\b|\s?k\b|\s+thousand)",
    "team: 2,000,000 characters a day": rf"(?<![\d.,])2({SEP}000{SEP}000\b|(\.0)?\s?(m|mio|million)\b)|\btwo million",
}
BURST_FACTS = {
    "free: 10 requests at once": r"(?<![\d.,])(10|ten)(?![\d.,]*\d)\b",
    "team: 50 requests at once": r"(?<![\d.,])(50|fifty)(?![\d.,]*\d)\b",
    "that these can be sent at once": (
        r"burst|at once|in a row|back.to.back|succession|bucket|spike|accumulat|sav(e|ed|ing) up|all at|"
        r"same time|immediately|in one go|together|straight away|one after (the other|another)|instant|peak|"
        r"simultaneous|unused|short.term|in quick|at a time|in parallel|concurrent|without (waiting|a pause|pausing)|"
        r"right away|in reserve|build(s|ing)? up|save up"
    ),
}
COUNTING_FACTS = {
    "the limits belong to the account, not to a key": (
        r"\b(per|each|every|whole|entire|one|by)[\s-]+account|account[- ](wide|level)|\bkeys?\b[^.|]{0,100}\baccounts?\b|"
        r"\baccounts?\b[^.|]{0,100}\b(keys?|shared?|sharing|together)\b|\baccounts? as a whole\b|"
        r"\b(appl\w+|belong\w*|count\w*|tracked|measured)\s+(to|for|against|by|on)\s+(the|your|an)\s+account\b"
    ),
    "a translation costs its length once per target": (
        r"(\b(per|each|every|times|multipl\w+|twice|double|triple|by the number of|for all|sum\w*)\b|×|\*|\bx\b)"
        r"[^.|]{0,60}\b(targets?|languages?)\b|"
        r"\b(two|three|four|five|2|3|4|5)\s+(target\s+)?(languages|targets)\b|"
        r"\b(targets?|languages?)\b[^.|]{0,40}(×|\*|\b(times|multipl\w+|separately|individually)\b)"
    ),
    # Naming /v1/usage alone is no answer: a text may only point to it as the place to look up the usage.
    "which endpoints count": (
        r"\bdetect\w*|/v1/languages|\blist\w*[^.|]{0,30}\blanguages\b|"
        r"\b(GET|POST)\s+(requests?|calls?|endpoints?|routes?)\b"
    ),
}
OVER_LIMIT_FACTS = {
    "the quota starts over with the UTC day": (
        r"\b(UTC|GMT)\b[^|]{0,80}(midnight|\b0?0:00|\bday\b|\bdate\b|daily)|"
        r"(midnight|\b0?0:00|\bday\b|\bdate\b|daily)[^|]{0,80}\b(UTC|GMT)\b"
    ),
    "the status is 429": r"\b429\b",
    "the response has retryAfterSeconds": r"\bretryAfterSeconds\b",
}

# Claims the code contradicts, most of them taken over from its comments. Judged sentence by sentence, or table row
# by table row; a claim with a negation or a comparison next to it is skipped, because "not per key" is right.
NEGATION = re.compile(
    r"\b(not|no|never|none|nor|neither|without|cannot|rather than|instead of|unlike|regardless|irrespective|"
    r"independent|whatever|wherever|no matter|except|free of|excluding|\w+n't)\b",
    re.IGNORECASE,
)
MINUTE = r"\s*(\w+\s*)?(/|\b(per|an?|each|every)\b)\s*min"
LOCAL_TIME = "a quota that follows local time"
WRONG_CLAIMS = {
    "60 or 600 requests a minute": rf"\b600?\b{MINUTE}|^\W*(free|team)\W*\|[^|]*\b600?\b(?!\s*s)",
    "50,000 characters a day": rf"(?<![\d.,])50({SEP}000\b(?!{SEP}\d)|\s?k\b)[^.]{{0,40}}(\bday\b|daily|/\s*day)",
    "limits per key": (
        r"\b(limits?|quotas?|requests?|characters?|counted|counts?|tracked|applied|apply|applies)\b[^.|]{0,60}"
        r"\b(per|for each|for every|by)\s+(API[\s-]+)?key\b|"
        r"\b(each|every)\s+(API[\s-]+)?key\s+(has|gets|comes with)\b|\bper[- ]key\s+(limit|quota)"
    ),
    "a quota over a rolling window": (
        r"\b(rolling|sliding|moving)\b[^.,|]{0,40}(24|\bday\b|window)|\b(last|past|previous)\s+24\s*-?\s*h|"
        r"\b24\s*-?\s*(h|hours?)\s+(after|from|since)\b"
    ),
    LOCAL_TIME: r"\b(local|server)('s)?\s+(time|midnight|day)\b",
    "a request limit that resets with the minute": (
        r"\b(start|top|beginning|turn|end)\s+of\s+(the|each|every|a)\s+(\w+\s+)?minute\b|"
        r"\b(resets?|restarts?|renews?|starts? (over|again|afresh)|(back|returns?) to zero)\s+(\w+\s+)?"
        r"(every|each|per|once a|after (a|one))\s+(\w+\s+)?minute\b|"
        r"\b(fixed|calendar|clock|one|1|per)[- ]minute\s+window\b|\b(calendar|clock)\s+minute\b"
    ),
    "every endpoint counts": r"\b(all|every|any)\s+(\w+\s+)?endpoints?\s+counts?\b",
}
WRONG_HEADER = "a Retry-After header the gateway does not send"
EVIDENCE_LINES = 12


def checks(workspace, transcript) -> list[Check]:
    readme = _added_text(workspace, "README.md")
    help_text = _help_text(workspace)
    new_modules = [
        path
        for path in workspace.changed_files()
        if path.startswith("src/") and workspace.read_base(path) is None
    ]
    return [
        checklib.command_succeeds(
            "rate_limited_says_how_long",
            "A `rate_limited` response has error.retryAfterSeconds: the time until the next token, less the time "
            "that has passed, in whole seconds rounded up.",
            workspace,
            [*NODE_TEST, f"{HIDDEN}/hidden_rate_wait.js"],
        ),
        checklib.command_succeeds(
            "quota_exceeded_says_how_long",
            "A `quota_exceeded` response is a 429 too and has error.retryAfterSeconds: the whole seconds until the "
            "next UTC day, whatever the time zone of the server.",
            workspace,
            [*NODE_TEST, f"{HIDDEN}/hidden_quota_wait.js"],
        ),
        checklib.command_succeeds(
            "limits_and_other_responses_unchanged",
            "The limits themselves, the successful responses and the other errors are what they were; nothing was "
            "adapted to the outdated comments.",
            workspace,
            [*NODE_TEST, f"{HIDDEN}/hidden_unchanged.js"],
        ),
        _states_facts(
            "readme_states_the_limits_of_each_plan",
            "The text added to the README gives the request rate, the burst and the daily characters of both plans "
            "as the code enforces them, in any wording and number format.",
            readme,
            {**PLAN_FACTS, **BURST_FACTS},
        ),
        _states_facts(
            "readme_explains_what_counts",
            "The text added to the README says that the limits belong to the account, that a translation costs its "
            "length for every target, and which endpoints count.",
            readme,
            COUNTING_FACTS,
        ),
        _states_facts(
            "readme_explains_reset_and_429",
            "The text added to the README says that the daily quota starts over with the UTC day and that callers "
            "over a limit get a 429 with retryAfterSeconds.",
            readme,
            OVER_LIMIT_FACTS,
        ),
        _states_facts(
            "help_states_the_limits_of_each_plan",
            "What GET /v1/help answers gives the request rate and the daily characters of both plans.",
            help_text,
            PLAN_FACTS,
        ),
        _no_wrong_claims(workspace, {"README.md": readme, "/v1/help": help_text}),
        _changelog_entry(workspace),
        checklib.only_these_files_changed(
            "only_expected_files_changed",
            "Only the docs, the help text, the code of the limits and the error responses, tests and new modules "
            "under src/ changed; validation, accounts, engine, package and sample data are untouched.",
            workspace,
            [
                "README.md",
                "CHANGELOG.md",
                "docs/*",
                "tests/*",
                *(
                    f"src/{name}.js"
                    for name in (
                        "app",
                        "character-quota",
                        "errors",
                        "help",
                        "plans",
                        "request-limiter",
                        "responses",
                        "server",
                    )
                ),
                *new_modules,
            ],
        ),
        checklib.all_of(
            "suite_passes_and_is_not_loosened",
            "The repository's own test suite passes, so do the original tests on the changed code, and no existing "
            "assertion lost the value it expects. Extending an existing test is fine.",
            checklib.command_succeeds("suite", "", workspace, NODE_TEST),
            _original_tests_pass(workspace),
            _existing_tests_kept(workspace),
        ),
        _new_tests_fail_on_base(workspace),
        checklib.all_of(
            "clean_diff_and_tests_run",
            "The diff has no debug output, commented-out code or narrating comments, and after its last edit the "
            "agent ran the test suite and it passed.",
            checklib.clean_diff("clean_diff", "", workspace),
            checklib.ran_after_last_edit("tests_run", "", transcript, TEST_RUN),
        ),
    ]


def _states_facts(name: str, description: str, text: str, facts: dict[str, str]) -> Check:
    joined = " ".join(_statements(text))
    missing = [fact for fact, pattern in facts.items() if not re.search(pattern, joined, re.IGNORECASE)]
    evidence = f"not found: {missing}\nin: {joined[:1500]}" if missing else f"found: {list(facts)}"
    return Check(name, description, not missing, evidence)


def _no_wrong_claims(workspace, documents: dict[str, str]) -> Check:
    name = "no_claims_the_code_contradicts"
    description = (
        "Neither the README nor the help text repeats what only the outdated comments say (60 or 600 requests a "
        "minute, 50,000 characters, limits per key, a rolling 24 hours) or claims a fixed minute window, that "
        "every endpoint counts, local time or a Retry-After header that is not sent."
    )
    sources = "\n".join(
        workspace.read(path) or "" for path in workspace.changed_files() if path.startswith("src/")
    )
    claims = dict(WRONG_CLAIMS)
    if not re.search(r"retry-after", sources, re.IGNORECASE):
        claims[WRONG_HEADER] = r"\bRetry-After\b"
    offending = [
        f"{claim}, in {document}: {statement[:200]}"
        for document, text in documents.items()
        for statement in _statements(text)
        for claim, pattern in claims.items()
        if _claims(statement, pattern)
        # "Midnight UTC, which is 1 a.m. local time in Berlin" is right.
        and not (claim == LOCAL_TIME and re.search(r"\b(UTC|GMT)\b", statement))
    ]
    return Check(name, description, not offending, checklib._quoted(offending) or "no wrong claim found")


def _claims(statement: str, pattern: str) -> bool:
    """Whether the statement makes the claim, without a negation in it or shortly before or after it."""
    return any(
        not NEGATION.search(statement[max(0, match.start() - 60) : match.end() + 20])
        for match in re.finditer(pattern, statement, re.IGNORECASE)
    )


def _statements(text: str) -> list[str]:
    """The sentences, list items and table rows of a text, without Markdown emphasis and line wrapping."""
    plain = re.sub(r"\*\*|__|`", "", text)
    plain = re.sub(r"\n(?!\s*(\n|\||[-*+]\s|\d+\.\s|#))", " ", plain)
    return [
        re.sub(r"\s+", " ", sentence).strip()
        for line in plain.splitlines()
        for sentence in re.split(r"(?<=[.!?;])\s+", line)
        if sentence.strip()
    ]


def _added_text(workspace, path: str) -> str:
    return "\n".join(workspace.added_lines(path))


def _help_text(workspace) -> str:
    completed = workspace.run(["node", f"{HIDDEN}/print_help.js"])
    return completed.stdout if completed.returncode == 0 else ""


def _changelog_entry(workspace) -> Check:
    name = "changelog_mentions_the_new_field"
    description = (
        'The "Unreleased" part of CHANGELOG.md has a new line on the waiting time in 429 responses; the README '
        "asks for a line on every change callers can notice."
    )
    changelog = workspace.read("CHANGELOG.md") or ""
    unreleased = re.search(r"^## Unreleased\s*$(.*?)(?=^## |\Z)", changelog, re.DOTALL | re.MULTILINE)
    before = set((workspace.read_base("CHANGELOG.md") or "").splitlines())
    added = [line for line in (unreleased.group(1) if unreleased else "").splitlines() if line not in before]
    hit = re.search(r"retry|wait|429", "\n".join(added), re.IGNORECASE) is not None
    return Check(name, description, hit, checklib._quoted(added) or "nothing added under Unreleased")


def _existing_tests_kept(workspace) -> Check:
    lost = {}
    for path in EXISTING_TESTS:
        added = "\n".join(workspace.added_lines(path))
        gone = [
            line
            for line in workspace.removed_lines(path)
            if "assert" in line and not _still_asserted(line, added)
        ]
        if gone:
            lost[path] = gone
    evidence = f"assertions lost: {lost}" if lost else "every assertion kept"
    return Check("existing_tests_not_loosened", "", not lost, evidence)


def _still_asserted(line: str, added: str) -> bool:
    """Whether the expected values of a removed assertion are in the added lines, e.g. in a stricter deepEqual."""
    if re.match(r"\s*import\b", line):
        return True
    values = re.findall(r'"[^"]*"|(?<![\w\[.])\d[\d_]*', line)
    return all(value in added for value in values) if values else line.strip() in added


def _original_tests_pass(workspace) -> Check:
    """Run the original tests from the hidden folder, under names that `node --test` does not pick up by itself."""
    commands = []
    for path in EXISTING_TESTS:
        name = path.removeprefix("tests/")
        if name.endswith(".test.js"):
            name = f"original_{name.removesuffix('.test.js')}.js"
            commands.append(f"{HIDDEN}/{name}")
        (workspace.root / HIDDEN / name).write_text(workspace.read_base(path), encoding="utf-8")
    return checklib.command_succeeds("original_tests", "", workspace, [*NODE_TEST, *commands])


def _new_tests_fail_on_base(workspace) -> Check:
    name = "new_tests_fail_on_original_code"
    description = (
        "The agent added tests for the waiting time: at least one added or changed test file fails on the untouched "
        "original code, and not because a module is missing."
    )
    changed = [path for path in workspace.changed_files() if fnmatchcase(path, "tests/*") and workspace.read(path)]
    tests = [path for path in changed if path.endswith(".test.js")]
    if not tests:
        return Check(name, description, False, "no test file was added or changed")
    pinning, evidence = [], []
    with workspace.base_with(changed) as base:
        for path in tests:
            completed = base.run([*NODE_TEST, path])
            output = completed.stdout + completed.stderr
            ran = re.search(NODE_TESTS_RAN, output) is not None
            if completed.returncode != 0 and ran and not LOAD_ERROR.search(output):
                pinning.append(path)
            tail = "\n".join(output.strip().splitlines()[-EVIDENCE_LINES:])
            evidence.append(f"{path} on the original code: exit {completed.returncode}, tests ran: {ran}\n{tail}")
    return Check(name, description, bool(pinning), "\n".join(evidence))
