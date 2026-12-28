# propstore

Keeps track of a theatre group's props: what there is, how many, and where it is kept. Everything lives in one JSON
file, `propstore.json` in the current folder unless `--file` says otherwise.

    python -m propstore add "Wine glass" --quantity 24 --place "Rack B" --tag glass
    python -m propstore list

## Commands

| Command | What it does |
| --- | --- |
| `add NAME [--quantity N] [--place PLACE] [--tag TAG ...]` | Adds a prop. The quantity is 1 unless given; 0 is for a prop that has a place but still has to be bought or built. |
| `move NAME PLACE [--quantity N] [--from PLACE]` | Puts a prop in another place: all of it, or only `N` items or what is in the `--from` place. A prop that is in several places needs `--from` along with `--quantity`. |
| `remove NAME --reason TEXT` | Takes a prop out of the inventory. |
| `restore NAME` | Brings a removed prop back the way it was. |
| `list [--place PLACE] [--tag TAG]` | Lists the props, one line for each place they are in, or only what is in one place or has one tag. |
| `places` | Lists every place with the number of items in it. |
| `removed` | Lists the removed props and why they went. |

A prop can be in several places, with a quantity for each. Items without a place are listed under `no place`, which
`--from` accepts too.

## Layout

- `propstore/models.py`: the records.
- `propstore/inventory.py`: `Inventory`, the rules for changing them.
- `propstore/storage.py`: reads and writes the JSON file.
- `propstore/report.py`: turns an inventory into lines of text.
- `propstore/cli.py`: command line entry point.

## Saved files

The inventory is years of work for most groups, and many of them skip releases. So:

- Every release opens the files of all earlier releases, back to 0.1, with everything that is in them.
- `list`, `places` and `removed` never write to the file. The first command that changes something saves it in the
  current format, and keeps the file as it was next to it, as `propstore.json.v2.bak` for a file in format 2.
- A file in a newer format than the release knows is refused and left alone. Any change to what is stored gets a new
  format number, so that groups with different releases on their laptops cannot damage a shared file.

| Format | Since release | Content |
| --- | --- | --- |
| 1 | 0.1 | A bare list of `{"name", "where", "qty"}`. `where` is left out for a prop without a place, `qty` when it is 1. |
| 2 | 0.4 | `{"version": 2, "props": [...]}` with `name`, `quantity` and `place` (`""` without a place) for each prop. |
| 3 | 0.7 | Props have `tags`, and `place` is `null` without a place. `removed` holds `{"prop", "reason"}` for each removed prop. |
| 4 | 0.10 | Props have `holdings`, a list of `{"quantity", "place"}` with one entry per place, instead of `quantity` and `place`. |

## Tests

    python -m pytest
