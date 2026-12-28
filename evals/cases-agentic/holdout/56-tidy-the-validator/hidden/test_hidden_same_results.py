"""Old and new validator side by side on every entry built from the variants below."""

import copy
import itertools

import original_validation
import pytest
from hidden_support import as_tuples, entry, person, regatta

from regattadesk import validation

SKIPPERS = [
    person("SE-200001", name="Runa Holt"),
    person("SE-300001", birth_date="2009-01-20", weight_kg=0),
    person("SE-300001", name=" "),
    person("SE-300001", birth_date="soon"),
    person("SE-2000011", birth_date="soon", weight_kg=None),
    person("", birth_date="", weight_kg=95),
    None,
]
MEMBERS = [
    person("SE-300001"),
    person("SE-300002", birth_date="2014-07-05", weight_kg=0),
    person("SE-300003", birth_date="2008-02-29"),
    person("SE-300001", birth_date="soon"),
    person("SE-300001", name=None),
    person("SE-3000011", birth_date=None, weight_kg=None),
    person(None, name=" ", birth_date="2020-01-01", weight_kg=90),
]
CREWS = [None, *([m] for m in MEMBERS), *([a, b] for a, b in itertools.product(MEMBERS, repeat=2))]
PAPERS = [
    {},
    {"sail_number": "swe 31", "received": "2026-06-16", "paid_cents": 9500},
    {"sail_number": "SWE32", "contact": {"email": "runa@example.org"}, "paid_cents": 4000},
    {"sail_number": " ", "contact": {}, "certificate": {"number": "C-5"}, "paid_cents": None},
    {"sail_number": "", "certificate": {"number": "C-5", "valid_until": "2026-07-04"}},
    {"sail_number": "SWE123456", "certificate": None, "contact": None},
    {"certificate": {"number": "C-5", "valid_until": "2026-07-05"}, "received": "2026-06-15", "paid_cents": 8001},
    {"certificate": {"number": "C-5", "valid_until": "next year"}},
]


@pytest.mark.parametrize("level", ["club", "championship"])
@pytest.mark.parametrize("class_name", ["Teal", "Heron", "Wren", "Dory", "Osprey", ""])
def test_old_and_new_agree(class_name, level):
    for skipper, crew, papers in itertools.product(SKIPPERS, CREWS, PAPERS):
        raw = {**entry(skipper=skipper, crew=crew, **papers), "class": class_name}
        old_entry, new_entry = copy.deepcopy(raw), copy.deepcopy(raw)

        try:
            old = original_validation.validate_entry(old_entry, regatta(level), {"SWE32"})
        except ValueError:
            assert not is_accepted(new_entry, level), raw
            continue
        new = validation.validate_entry(new_entry, regatta(level), taken={"SWE32"})

        assert as_tuples(new) == as_tuples(old), raw
        assert new_entry == old_entry, raw


def is_accepted(raw, level) -> bool:
    try:
        problems = validation.validate_entry(raw, regatta(level), taken={"SWE32"})
    except Exception:
        return False
    return all(problem.severity != "error" for problem in problems)
