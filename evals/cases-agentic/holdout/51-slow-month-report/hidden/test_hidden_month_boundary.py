from hidden_support import ids, report, write_customer

CARDS = [("C-1", "2026-01-01", "VAN-1", "deliveries")]


def bought(id: str, time: str):
    return id, time, "C-1", "S-1", "diesel", "40.00", "60.00"


def test_a_resend_after_midnight_repeats_a_transaction_of_the_previous_month(tmp_path):
    rows = [bought("T-1", "2026-02-28T23:55"), bought("T-2", "2026-03-01T00:03")]

    text = report(write_customer(tmp_path, rows, CARDS))

    assert ids(text) == []
    assert "Repeated transactions ignored: 1" in text


def test_a_late_delivery_repeats_a_transaction_of_the_next_month(tmp_path):
    rows = [bought("T-1", "2026-04-01T00:02"), bought("T-2", "2026-03-31T23:54")]

    text = report(write_customer(tmp_path, rows, CARDS))

    assert ids(text) == []
    assert "Repeated transactions ignored: 1" in text
