import re
from collections.abc import Collection
from datetime import date
from typing import Any

from regattadesk.models import ERROR, WARNING, BoatClass, Problem, Regatta

SAIL_NUMBER = re.compile(r"[A-Z]{3}\d{1,5}")
LICENCE = re.compile(r"[A-Z]{2}-\d{6}")
JUNIOR_AGE_LIMIT = 19

Fields = dict[str, Any]


def age_on(day: date, born: date) -> int:
    had_birthday = (day.month, day.day) >= (born.month, born.day)
    return day.year - born.year - (0 if had_birthday else 1)


def validate_entry(entry: Fields, regatta: Regatta, taken: Collection[str] = ()) -> list[Problem]:
    """Check an entry from the form. `taken` holds the sail numbers that are already on the start list.

    The sail number in `entry` is rewritten to its normal form ("ned 412" becomes "NED412"). The problems are in
    the order of the form.
    """
    class_name = entry.get("class")
    if not class_name:
        return [_error("class_missing", "class", "the boat class is missing")]
    boat_class = regatta.classes.get(class_name)
    if boat_class is None:
        return [_error("class_unknown", "class", f"there is no {class_name} class at {regatta.name}")]

    skipper = entry.get("skipper") or {}
    crew = entry.get("crew") or []

    problems = [
        *_check_sail_number(entry, taken),
        *_check_skipper(skipper, boat_class, regatta),
        *_check_contact(entry.get("contact") or {}),
        *_check_crew_size(crew, boat_class),
        *_check_crew_members(skipper, crew, boat_class, regatta),
        *_check_weight([skipper, *crew], boat_class),
        *_check_certificate(entry.get("certificate") or {}, boat_class, regatta),
        *_check_deadline(entry, regatta),
    ]
    # Corrections often change what is due, so the fee waits until the rest is right.
    if all(problem.severity != ERROR for problem in problems):
        problems += _check_fee(entry, [skipper, *crew], regatta)
    return problems


def _check_sail_number(entry: Fields, taken: Collection[str]) -> list[Problem]:
    """Check the sail number and rewrite it in `entry` to its normal form."""
    if not entry.get("sail_number"):
        return [_error("sail_number_missing", "sail_number", "the sail number is missing")]
    sail_number = entry["sail_number"].replace(" ", "").upper()
    entry["sail_number"] = sail_number
    if not SAIL_NUMBER.fullmatch(sail_number):
        message = f"{sail_number} is not a sail number, expected something like NED412"
        return [_error("sail_number_format", "sail_number", message)]
    if sail_number in taken:
        return [_error("sail_number_taken", "sail_number", f"sail number {sail_number} is already entered")]
    return []


def _check_skipper(skipper: Fields, boat_class: BoatClass, regatta: Regatta) -> list[Problem]:
    if not _has_skipper_name(skipper):
        return [_error("name_missing", "skipper.name", "the skipper's name is missing")]
    return [
        *_check_skipper_age(skipper.get("birth_date"), boat_class, regatta),
        *_check_skipper_licence(skipper.get("licence")),
    ]


def _has_skipper_name(skipper: Fields) -> bool:
    return bool((skipper.get("name") or "").strip())


def _check_skipper_age(birth_date: str | None, boat_class: BoatClass, regatta: Regatta) -> list[Problem]:
    field = "skipper.birth_date"
    if not birth_date:
        return [_error("birth_date_missing", field, "the skipper's date of birth is missing")]
    born = _parse_date(birth_date)
    if born is None:
        return [_error("birth_date_format", field, f"{birth_date} is not a date")]
    if age_on(regatta.start, born) < boat_class.min_skipper_age:
        message = f"skippers in the {boat_class.name} class must be at least {boat_class.min_skipper_age}"
        return [_error("too_young", field, message)]
    return []


def _check_skipper_licence(licence: str | None) -> list[Problem]:
    if not licence:
        return [_error("licence_missing", "skipper.licence", "the skipper's licence is missing")]
    if not LICENCE.fullmatch(licence):
        return [_error("licence_format", "skipper.licence", f"{licence} is not a licence number")]
    return []


def _check_contact(contact: Fields) -> list[Problem]:
    if contact.get("phone"):
        return []
    if contact.get("email"):
        return [_warning("phone_missing", "contact.phone", "no phone number, only an email address")]
    return [_error("contact_missing", "contact", "a phone number or an email address is needed")]


def _check_crew_size(crew: list[Fields], boat_class: BoatClass) -> list[Problem]:
    aboard = len(crew) + 1
    expected = f"a {boat_class.name} is sailed by {boat_class.crew_size}"
    if aboard < boat_class.crew_size:
        return [_error("crew_too_small", "crew", f"{expected}, only {aboard} entered")]
    if aboard > boat_class.crew_size:
        return [_error("crew_too_big", "crew", f"{expected}, but {aboard} entered")]
    return []


def _check_crew_members(
    skipper: Fields, crew: list[Fields], boat_class: BoatClass, regatta: Regatta
) -> list[Problem]:
    problems = []
    used_licences = {skipper.get("licence")} if _has_skipper_name(skipper) else set()
    for number, member in enumerate(crew, start=1):
        field = f"crew.{number}"
        if not member.get("name"):
            message = f"the name of crew member {number} is missing"
            problems.append(_error("name_missing", f"{field}.name", message))
            continue
        birth_date = member.get("birth_date")
        if birth_date and _parse_date(birth_date) is None:
            message = f"{birth_date} is not a date"
            problems.append(_error("birth_date_format", f"{field}.birth_date", message))
            continue
        problems += _check_crew_age(member, f"{field}.birth_date", boat_class, regatta)
        problems += _check_crew_licence(member, f"{field}.licence", used_licences, regatta)
        used_licences.add(member.get("licence"))
    return problems


def _check_crew_age(member: Fields, field: str, boat_class: BoatClass, regatta: Regatta) -> list[Problem]:
    born = _parse_date(member.get("birth_date"))
    if born is None:
        message = f"no date of birth for {member['name']}, age not checked"
        return [_warning("birth_date_missing", field, message)]
    if age_on(regatta.end, born) < boat_class.min_crew_age:
        message = f"crew in the {boat_class.name} class must be at least {boat_class.min_crew_age}"
        return [_error("too_young", field, message)]
    return []


def _check_crew_licence(
    member: Fields, field: str, used_licences: Collection[str | None], regatta: Regatta
) -> list[Problem]:
    licence = member.get("licence")
    if not licence:
        if regatta.level == "championship":
            return [_error("licence_missing", field, f"{member['name']} needs a licence for a championship")]
        return []
    if not LICENCE.fullmatch(licence):
        return [_error("licence_format", field, f"{licence} is not a licence number")]
    if licence in used_licences:
        return [_error("licence_repeated", field, f"licence {licence} is used twice on this boat")]
    return []


def _check_weight(people: list[Fields], boat_class: BoatClass) -> list[Problem]:
    limit = boat_class.max_crew_weight_kg
    if limit is None:
        return []
    weights = [person.get("weight_kg") for person in people]
    if None in weights:
        return [_warning("weight_missing", "crew", "crew weight not checked, weigh in at registration")]
    if sum(weights) > limit:
        return [_error("too_heavy", "crew", f"the crew weighs {sum(weights)} kg, the limit is {limit} kg")]
    return []


def _check_certificate(certificate: Fields, boat_class: BoatClass, regatta: Regatta) -> list[Problem]:
    if not boat_class.needs_certificate:
        return []
    if not certificate.get("number") or not certificate.get("valid_until"):
        message = f"the {boat_class.name} class needs a measurement certificate"
        return [_error("certificate_missing", "certificate", message)]
    if date.fromisoformat(certificate["valid_until"]) < regatta.end:
        message = f"certificate {certificate['number']} expires before the regatta ends"
        return [_error("certificate_expired", "certificate.valid_until", message)]
    return []


def _check_deadline(entry: Fields, regatta: Regatta) -> list[Problem]:
    if not _is_late(entry, regatta):
        return []
    return [_warning("late_entry", "received", f"received after the deadline on {regatta.entry_deadline}")]


def _check_fee(entry: Fields, people: list[Fields], regatta: Regatta) -> list[Problem]:
    due = regatta.fee_cents
    if all(_is_junior(person, regatta) for person in people):
        due //= 2
    if _is_late(entry, regatta):
        due += regatta.late_fee_cents
    paid = entry.get("paid_cents") or 0
    if paid < due:
        message = f"{(due - paid) / 100:.2f} of {due / 100:.2f} still to pay"
        return [_error("fee_open", "paid_cents", message)]
    if paid > due:
        message = f"{(paid - due) / 100:.2f} too much paid, refund at registration"
        return [_warning("fee_overpaid", "paid_cents", message)]
    return []


def _is_late(entry: Fields, regatta: Regatta) -> bool:
    return date.fromisoformat(entry["received"]) > regatta.entry_deadline


def _is_junior(person: Fields, regatta: Regatta) -> bool:
    born = _parse_date(person.get("birth_date"))
    return born is not None and age_on(regatta.start, born) < JUNIOR_AGE_LIMIT


def _parse_date(text: str | None) -> date | None:
    """The date, or None when it was left blank or is not a date."""
    try:
        return date.fromisoformat(text or "")
    except ValueError:
        return None


def _error(code: str, field: str, message: str) -> Problem:
    return Problem(ERROR, code, field, message)


def _warning(code: str, field: str, message: str) -> Problem:
    return Problem(WARNING, code, field, message)
