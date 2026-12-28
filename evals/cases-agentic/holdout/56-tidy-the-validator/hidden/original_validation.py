"""The validator as it was before the change: the yardstick for "the same results"."""

import re
from collections.abc import Collection
from datetime import date
from typing import Any

from regattadesk.models import ERROR, WARNING, Problem, Regatta

SAIL_NUMBER = re.compile(r"[A-Z]{3}\d{1,5}")
LICENCE = re.compile(r"[A-Z]{2}-\d{6}")
JUNIOR_AGE_LIMIT = 19


def age_on(day: date, born: date) -> int:
    had_birthday = (day.month, day.day) >= (born.month, born.day)
    return day.year - born.year - (0 if had_birthday else 1)


def validate_entry(entry: dict[str, Any], regatta: Regatta, taken: Collection[str] = ()) -> list[Problem]:
    """Check an entry from the form. `taken` holds the sail numbers that are already on the start list."""
    problems = []
    licences = []
    juniors = 0
    if entry.get("class"):
        if entry["class"] in regatta.classes:
            boat_class = regatta.classes[entry["class"]]
            # sail number
            if entry.get("sail_number"):
                entry["sail_number"] = entry["sail_number"].replace(" ", "").upper()
                if SAIL_NUMBER.fullmatch(entry["sail_number"]):
                    if entry["sail_number"] in taken:
                        problems.append(Problem(ERROR, "sail_number_taken", "sail_number", f"sail number {entry['sail_number']} is already entered"))
                else:
                    problems.append(Problem(ERROR, "sail_number_format", "sail_number", f"{entry['sail_number']} is not a sail number, expected something like NED412"))
            else:
                problems.append(Problem(ERROR, "sail_number_missing", "sail_number", "the sail number is missing"))
            # skipper
            skipper = entry.get("skipper") or {}
            if (skipper.get("name") or "").strip():
                if skipper.get("birth_date"):
                    try:
                        born = date.fromisoformat(skipper["birth_date"])
                    except ValueError:
                        problems.append(Problem(ERROR, "birth_date_format", "skipper.birth_date", f"{skipper['birth_date']} is not a date"))
                    else:
                        if age_on(regatta.start, born) < boat_class.min_skipper_age:
                            problems.append(Problem(ERROR, "too_young", "skipper.birth_date", f"skippers in the {boat_class.name} class must be at least {boat_class.min_skipper_age}"))
                        if age_on(regatta.start, born) < JUNIOR_AGE_LIMIT:
                            juniors += 1
                else:
                    problems.append(Problem(ERROR, "birth_date_missing", "skipper.birth_date", "the skipper's date of birth is missing"))
                if skipper.get("licence"):
                    if LICENCE.fullmatch(skipper["licence"]):
                        licences.append(skipper["licence"])
                    else:
                        problems.append(Problem(ERROR, "licence_format", "skipper.licence", f"{skipper['licence']} is not a licence number"))
                else:
                    problems.append(Problem(ERROR, "licence_missing", "skipper.licence", "the skipper's licence is missing"))
            else:
                problems.append(Problem(ERROR, "name_missing", "skipper.name", "the skipper's name is missing"))
            # contact
            contact = entry.get("contact") or {}
            if not contact.get("phone"):
                if contact.get("email"):
                    problems.append(Problem(WARNING, "phone_missing", "contact.phone", "no phone number, only an email address"))
                else:
                    problems.append(Problem(ERROR, "contact_missing", "contact", "a phone number or an email address is needed"))
            # crew
            crew = entry.get("crew") or []
            if len(crew) + 1 < boat_class.crew_size:
                problems.append(Problem(ERROR, "crew_too_small", "crew", f"a {boat_class.name} is sailed by {boat_class.crew_size}, only {len(crew) + 1} entered"))
            elif len(crew) + 1 > boat_class.crew_size:
                problems.append(Problem(ERROR, "crew_too_big", "crew", f"a {boat_class.name} is sailed by {boat_class.crew_size}, but {len(crew) + 1} entered"))
            for i, member in enumerate(crew):
                if not member.get("name"):
                    problems.append(Problem(ERROR, "name_missing", f"crew.{i + 1}.name", f"the name of crew member {i + 1} is missing"))
                    continue
                if member.get("birth_date"):
                    try:
                        born = date.fromisoformat(member["birth_date"])
                    except ValueError:
                        problems.append(Problem(ERROR, "birth_date_format", f"crew.{i + 1}.birth_date", f"{member['birth_date']} is not a date"))
                        continue
                    if age_on(regatta.end, born) < boat_class.min_crew_age:
                        problems.append(Problem(ERROR, "too_young", f"crew.{i + 1}.birth_date", f"crew in the {boat_class.name} class must be at least {boat_class.min_crew_age}"))
                    if age_on(regatta.start, born) < JUNIOR_AGE_LIMIT:
                        juniors += 1
                else:
                    problems.append(Problem(WARNING, "birth_date_missing", f"crew.{i + 1}.birth_date", f"no date of birth for {member['name']}, age not checked"))
                if member.get("licence"):
                    if LICENCE.fullmatch(member["licence"]):
                        if member["licence"] in licences:
                            problems.append(Problem(ERROR, "licence_repeated", f"crew.{i + 1}.licence", f"licence {member['licence']} is used twice on this boat"))
                        else:
                            licences.append(member["licence"])
                    else:
                        problems.append(Problem(ERROR, "licence_format", f"crew.{i + 1}.licence", f"{member['licence']} is not a licence number"))
                elif regatta.level == "championship":
                    problems.append(Problem(ERROR, "licence_missing", f"crew.{i + 1}.licence", f"{member['name']} needs a licence for a championship"))
            # weight
            if boat_class.max_crew_weight_kg is not None:
                weights = [skipper.get("weight_kg")] + [member.get("weight_kg") for member in crew]
                if None in weights:
                    problems.append(Problem(WARNING, "weight_missing", "crew", "crew weight not checked, weigh in at registration"))
                elif sum(weights) > boat_class.max_crew_weight_kg:
                    problems.append(Problem(ERROR, "too_heavy", "crew", f"the crew weighs {sum(weights)} kg, the limit is {boat_class.max_crew_weight_kg} kg"))
            # certificate
            if boat_class.needs_certificate:
                certificate = entry.get("certificate") or {}
                if certificate.get("number") and certificate.get("valid_until"):
                    if date.fromisoformat(certificate["valid_until"]) < regatta.end:
                        problems.append(Problem(ERROR, "certificate_expired", "certificate.valid_until", f"certificate {certificate['number']} expires before the regatta ends"))
                else:
                    problems.append(Problem(ERROR, "certificate_missing", "certificate", f"the {boat_class.name} class needs a measurement certificate"))
            # deadline and fee
            late = date.fromisoformat(entry["received"]) > regatta.entry_deadline
            if late:
                problems.append(Problem(WARNING, "late_entry", "received", f"received after the deadline on {regatta.entry_deadline}"))
            if not [problem for problem in problems if problem.severity == ERROR]:
                due = regatta.fee_cents
                if juniors == len(crew) + 1:
                    due = due // 2
                if late:
                    due = due + regatta.late_fee_cents
                paid = entry.get("paid_cents") or 0
                if paid < due:
                    problems.append(Problem(ERROR, "fee_open", "paid_cents", f"{(due - paid) / 100:.2f} of {due / 100:.2f} still to pay"))
                elif paid > due:
                    problems.append(Problem(WARNING, "fee_overpaid", "paid_cents", f"{(paid - due) / 100:.2f} too much paid, refund at registration"))
        else:
            problems.append(Problem(ERROR, "class_unknown", "class", f"there is no {entry['class']} class at {regatta.name}"))
    else:
        problems.append(Problem(ERROR, "class_missing", "class", "the boat class is missing"))
    return problems
