from pathlib import Path

import pytest

from fuelbook.cli import main

EXAMPLE = Path(__file__).parent.parent / "examples" / "harbour-couriers"


def test_prints_the_report_of_the_example_customer(capsys):
    assert main([str(EXAMPLE), "2026-03"]) == 0

    assert capsys.readouterr().out == """\
Fuel report 2026-03

CAR-7
  2026-03-03 17:40 T-1004   S-20     petrol      29.10      51.22    -0.77      50.45
  2026-03-11 18:22 T-1006   S-14     petrol      31.40      55.89    -0.84      55.05
  total 60.50 l, 105.50

VAN-1
  2026-03-02 06:58 T-1002   S-14     diesel      38.75      62.39    -2.81      59.58
  total 38.75 l, 59.58

VAN-2
  2026-03-09 12:15 T-1005   S-14     adblue      10.00       8.90    -0.89       8.01
  total 10.00 l, 8.01

VAN-3
  2026-03-17 08:05 T-1007   S-20     diesel      44.00      71.28    -1.07      70.21
  total 44.00 l, 70.21

Cost centres
  deliveries                 137.80
  sales                      105.50

Cards without a vehicle
  2026-03-24 09:47 T-1008   S-14     diesel      50.00      80.50  card C-09

Repeated transactions ignored: 1
"""


def test_rejects_a_malformed_month(capsys):
    with pytest.raises(SystemExit):
        main([str(EXAMPLE), "March"])

    assert "month" in capsys.readouterr().err
