from collections import defaultdict
from collections.abc import Iterable
from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal

from fuelbook.loader import Customer
from fuelbook.models import Month, Transaction
from fuelbook.repeats import split_repeats

CENT = Decimal("0.01")


@dataclass(frozen=True)
class ReportLine:
    transaction: Transaction
    vehicle: str
    cost_centre: str
    discount: Decimal

    @property
    def net(self) -> Decimal:
        return self.transaction.amount - self.discount


@dataclass(frozen=True)
class VehicleSection:
    vehicle: str
    lines: list[ReportLine]
    litres: Decimal
    net: Decimal


@dataclass(frozen=True)
class MonthReport:
    month: Month
    sections: list[VehicleSection]
    cost_centres: dict[str, Decimal]
    unassigned: list[Transaction]
    repeat_count: int


def build_report(customer: Customer, month: Month) -> MonthReport:
    kept, repeats = split_repeats(customer.transactions)
    lines: list[ReportLine] = []
    unassigned: list[Transaction] = []
    for transaction in kept:
        if not month.contains(transaction.time):
            continue
        line = _report_line(customer, transaction)
        if line is None:
            unassigned.append(transaction)
        else:
            lines.append(line)
    return MonthReport(
        month=month,
        sections=_sections(lines),
        cost_centres=_cost_centre_totals(lines),
        unassigned=unassigned,
        repeat_count=sum(month.contains(repeat.time) for repeat in repeats),
    )


def _report_line(customer: Customer, transaction: Transaction) -> ReportLine | None:
    day = transaction.time.date()
    assignment = customer.cards.assignment_on(transaction.card, day)
    if assignment is None:
        return None
    percent = customer.discounts.percent_for(transaction.site, transaction.product, day)
    discount = (transaction.amount * percent / 100).quantize(CENT, ROUND_HALF_UP)
    return ReportLine(transaction, assignment.vehicle, assignment.cost_centre, discount)


def _sections(lines: Iterable[ReportLine]) -> list[VehicleSection]:
    by_vehicle: defaultdict[str, list[ReportLine]] = defaultdict(list)
    for line in lines:
        by_vehicle[line.vehicle].append(line)
    return [_section(vehicle, by_vehicle[vehicle]) for vehicle in sorted(by_vehicle)]


def _section(vehicle: str, lines: list[ReportLine]) -> VehicleSection:
    return VehicleSection(
        vehicle=vehicle,
        lines=sorted(lines, key=lambda line: line.transaction.time),
        litres=sum((line.transaction.litres for line in lines), Decimal(0)),
        net=sum((line.net for line in lines), Decimal(0)),
    )


def _cost_centre_totals(lines: Iterable[ReportLine]) -> dict[str, Decimal]:
    totals: dict[str, Decimal] = {}
    for line in lines:
        totals[line.cost_centre] = totals.get(line.cost_centre, Decimal(0)) + line.net
    return dict(sorted(totals.items()))
