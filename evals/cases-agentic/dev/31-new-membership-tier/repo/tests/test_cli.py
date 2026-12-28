from kilnhouse.cli import main

SHEET = """Name,Membership,Joined,Status
Zoë Marsh,Resident,2024-09-01,ok
Ana Reis,,2026-02-20,ok
"""


def test_import_then_ledger(tmp_path, capsys):
    sheet, members = tmp_path / "sheet.csv", tmp_path / "members.json"
    sheet.write_text(SHEET, encoding="utf-8")

    assert main(["import", str(sheet), str(members)]) == 0
    assert main(["ledger", str(members), "2026-03"]) == 0

    assert capsys.readouterr().out.splitlines() == [
        "imported 2 members",
        "date,account,text,amount",
        "2026-03-01,4030,Zoë Marsh: resident,95.00",
        "2026-03-01,4010,Ana Reis: casual,15.00",
    ]


def test_report_prints_a_total(tmp_path, capsys):
    members = tmp_path / "members.json"
    members.write_text("[]", encoding="utf-8")

    main(["report", str(members)])

    assert capsys.readouterr().out.splitlines()[-1].split() == ["total", "0", "0.00"]
