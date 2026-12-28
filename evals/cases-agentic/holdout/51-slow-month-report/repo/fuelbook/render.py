from collections.abc import Iterator

from fuelbook.models import Transaction
from fuelbook.report import MonthReport, ReportLine, VehicleSection


def render(report: MonthReport) -> str:
    return "\n".join(_report_text(report)) + "\n"


def _report_text(report: MonthReport) -> Iterator[str]:
    yield f"Fuel report {report.month}"
    for section in report.sections:
        yield ""
        yield from _section_text(section)
    yield ""
    yield "Cost centres"
    for cost_centre, net in report.cost_centres.items():
        yield f"  {cost_centre:<20} {net:>12.2f}"
    if report.unassigned:
        yield ""
        yield "Cards without a vehicle"
        for transaction in report.unassigned:
            yield f"  {_transaction_text(transaction)} {transaction.amount:>10.2f}  card {transaction.card}"
    yield ""
    yield f"Repeated transactions ignored: {report.repeat_count}"


def _section_text(section: VehicleSection) -> Iterator[str]:
    yield section.vehicle
    for line in section.lines:
        yield _line_text(line)
    yield f"  total {section.litres:.2f} l, {section.net:.2f}"


def _line_text(line: ReportLine) -> str:
    amounts = f"{line.transaction.amount:>10.2f} {-line.discount:>8.2f} {line.net:>10.2f}"
    return f"  {_transaction_text(line.transaction)} {amounts}"


def _transaction_text(transaction: Transaction) -> str:
    return (
        f"{transaction.time:%Y-%m-%d %H:%M} {transaction.id:<8} {transaction.site:<8} "
        f"{transaction.product:<8} {transaction.litres:>8.2f}"
    )
