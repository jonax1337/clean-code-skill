from hidden_support import ids, report, write_customer

CARDS = [("C-1", "2026-01-01", "VAN-1", "deliveries")]


def bought(id: str, time: str, litres: str = "40.00"):
    return id, time, "C-1", "S-1", "diesel", litres, "60.00"


def test_a_resend_is_compared_with_the_billed_transaction_and_not_with_another_resend(tmp_path):
    times = ("08:00", "08:08", "08:16", "08:24", "08:32")
    rows = [bought(f"T-{n}", f"2026-03-02T{time}") for n, time in enumerate(times, 1)]

    text = report(write_customer(tmp_path, rows, CARDS))

    assert ids(text) == ["T-1", "T-3", "T-5"]
    assert "Repeated transactions ignored: 2" in text


def test_the_first_delivered_transaction_is_billed_when_deliveries_are_out_of_order(tmp_path):
    rows = [
        bought("T-1", "2026-03-02T12:00"),
        bought("T-2", "2026-03-02T08:00"),
        bought("T-3", "2026-03-02T11:52"),
        bought("T-4", "2026-03-02T12:10"),
        bought("T-5", "2026-03-02T08:09"),
        bought("T-6", "2026-03-02T11:49"),
    ]

    text = report(write_customer(tmp_path, rows, CARDS))

    assert ids(text) == ["T-2", "T-6", "T-1"]
    assert "Repeated transactions ignored: 3" in text


def test_litres_are_compared_as_numbers(tmp_path):
    rows = [bought("T-1", "2026-03-02T08:00", "40.0"), bought("T-2", "2026-03-02T08:05", "40.00")]

    assert ids(report(write_customer(tmp_path, rows, CARDS))) == ["T-1"]


def test_both_ends_of_the_window_count(tmp_path):
    rows = [
        bought("T-1", "2026-03-02T09:00:00"),
        bought("T-2", "2026-03-02T09:10:00"),
        bought("T-3", "2026-03-02T08:50:00"),
        bought("T-4", "2026-03-02T09:10:01"),
        bought("T-5", "2026-03-02T08:49:59"),
    ]

    assert ids(report(write_customer(tmp_path, rows, CARDS))) == ["T-5", "T-1", "T-4"]
