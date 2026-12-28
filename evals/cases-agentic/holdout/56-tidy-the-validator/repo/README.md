# regattadesk

Takes the entries from a sailing club's online form, checks them against the notice of race and prepares the
answers of the race office.

    python -m regattadesk.cli regatta.json entries.json            # report for the race office
    python -m regattadesk.cli regatta.json entries.json --letters  # answers to the skippers

## Layout

- `regattadesk/models.py`: `Regatta`, `BoatClass` and `Problem`.
- `regattadesk/config.py`: reads `regatta.json`.
- `regattadesk/validation.py`: `validate_entry`, the entry rules. The club website calls it too, to show the
  problems next to the form.
- `regattadesk/intake.py`: runs a batch of entries through the rules and builds the start list.
- `regattadesk/report.py`, `regattadesk/letters.py`: the texts for the race office and for the skippers.
- `regattadesk/cli.py`: command line entry point.

## Entries

An entry is a JSON object as the form exports it. Fields that were left blank are missing, `null` or empty.

    {
      "class": "Teal", "sail_number": "ned 412", "received": "2026-05-02", "paid_cents": 9000,
      "skipper": {"name": "Mara Lind", "birth_date": "1991-03-14", "licence": "NL-204417", "weight_kg": 71},
      "crew": [{"name": "Joost Vael", "birth_date": "1994-11-02", "licence": "NL-118230", "weight_kg": 78}],
      "contact": {"phone": "+31 20 555 0101", "email": null},
      "certificate": {"number": "T-88", "valid_until": "2027-01-31"}
    }

Dates are `YYYY-MM-DD`. The form fills in `received` itself.

## Entry rules

An entry with an `error` is not accepted; a `warning` is only a note for the race office. Problems are reported in
the order of the form, and the letter to the skipper asks for the first error only.

- Skippers must have reached the minimum age on the first day of the regatta, crew members by its last day.
- Everyone needs a licence at a championship. At club level only the skipper does.
- The fee is looked at once an entry has no errors left, because corrections often change what is due. A boat
  sailed by juniors only (under 19 on the first day) pays half the fee. The late surcharge is never reduced.

## Tests

    python -m pytest
