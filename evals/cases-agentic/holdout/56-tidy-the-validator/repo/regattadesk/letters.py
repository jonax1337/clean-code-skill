from regattadesk.intake import Checked
from regattadesk.models import ERROR, Regatta


def render_letter(item: Checked, regatta: Regatta) -> str:
    """The answer to one skipper. It asks for one correction at a time, the first error."""
    skipper = item.entry.get("skipper") or {}
    greeting = f"Dear {skipper.get('name') or 'sailor'},"
    if item.accepted:
        body = (
            f"your boat {item.entry['sail_number']} is on the start list of {regatta.name}. "
            f"Racing starts on {regatta.start}."
        )
    else:
        first = next(problem for problem in item.problems if problem.severity == ERROR)
        body = f"we cannot accept your entry for {regatta.name} yet: {first.message}. Please correct the form."
    return f"{greeting}\n\n{body}\n\nThe race office\n"
