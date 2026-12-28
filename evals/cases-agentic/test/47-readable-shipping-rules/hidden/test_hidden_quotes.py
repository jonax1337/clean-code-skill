"""The command line output on the sample data, as it was before the change."""

import pytest

from tendril.cli import main

T_2041 = """\
Order T-2041
  goods     32.30
  shipping  {shipping}
  total     {total}
  delivery  2025-03-07 to {latest}
"""
T_2042 = """\
Order T-2042
  goods     30.60
  shipping  20.40
  total     51.00
  delivery  2025-03-11 to 2025-03-14
"""
T_2043 = """\
Order T-2043
  goods     125.00
  shipping  on request
  total     on request
  delivery  {window}
"""


@pytest.mark.parametrize(
    ("service", "exit_code", "out", "err"),
    [
        (
            "standard",
            0,
            T_2041.format(shipping="4.90", total="37.20", latest="2025-03-10")
            + T_2042
            + T_2043.format(window="2025-03-20 to 2025-03-27"),
            "",
        ),
        (
            "express",
            1,
            T_2041.format(shipping="10.12", total="42.42", latest="2025-03-07")
            + T_2043.format(window="2025-03-19 to 2025-03-20"),
            "Order T-2042: express is not available on the islands\n",
        ),
    ],
    ids=["standard", "express"],
)
def test_command_line_prints_the_same_quotes(service, exit_code, out, err, capsys):
    assert main(["data/orders.json", "--catalog", "data/catalog.json", "--service", service]) == exit_code
    captured = capsys.readouterr()
    assert (captured.out, captured.err) == (out, err)
