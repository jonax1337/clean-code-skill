from regattadesk.intake import Checked, Intake
from regattadesk.models import Regatta


def render_report(intake: Intake, regatta: Regatta) -> str:
    accepted = sum(item.accepted for item in intake.checked)
    lines = [f"{regatta.name}: {accepted} of {len(intake.checked)} entries accepted", ""]
    for item in intake.checked:
        lines.append(f"{'ok ' if item.accepted else 'NOT'} {_label(item)}")
        lines += [f"      {problem.severity}: {problem.message} [{problem.field}]" for problem in item.problems]
    if intake.start_list:
        lines += ["", "Start list"]
        lines += [
            f"  {class_name:<10} {sail_number:<9} {skipper}"
            for class_name, sail_number, skipper in intake.start_list
        ]
    return "\n".join(lines) + "\n"


def _label(item: Checked) -> str:
    skipper = item.entry.get("skipper") or {}
    return f"{item.entry.get('sail_number') or '(no sail number)'}, {skipper.get('name') or '(no skipper)'}"
