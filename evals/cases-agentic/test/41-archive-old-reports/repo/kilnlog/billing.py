from kilnlog.reports import energy_kwh, parse_samples
from kilnlog.store import ReportStore


def monthly_energy(store: ReportStore, kiln: str, month: str) -> dict[str, float]:
    """Energy in kWh per report of the month, by report name."""
    return {
        report.name: energy_kwh(parse_samples(store.read(kiln, report)))
        for report in store.reports_of_month(kiln, month)
    }
