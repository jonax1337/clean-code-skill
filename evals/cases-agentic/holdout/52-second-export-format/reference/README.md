# seedbank

Command line tool for the catalogue of a regional seed bank. Every batch of seeds that comes in is an *accession*
with its own code. The curators edit the catalogue file by hand; this tool lists it, prints packet labels and exports
it.

## Commands

    java -cp build/classes seedbank.Main <command>

| Command                                                   | What it does                                            |
|-----------------------------------------------------------|---------------------------------------------------------|
| `list`                                                    | One line per accession: code, species, number of seeds  |
| `label CODE`                                              | The label for the packet of one accession               |
| `export [--status STATUS] [--format FORMAT] [--out FILE]` | The accessions, on standard output or into `FILE`       |

`STATUS` is `available` or `exhausted`; without it both are exported. `FORMAT` is `csv` (the default) or
`pgcopy`. Withdrawn accessions are kept in the catalogue
file for the record but never leave it: no command shows them.

A wrong command, option or option value ends with exit code 2, a message and the usage text on standard error, and
nothing on standard output. This table and the usage text in `App` list every option.

## The catalogue file

`data/catalogue.txt`, or the file named by the environment variable `SEEDBANK_CATALOGUE`. One block per accession:

    [SB-0102]
    species = Papaver rhoeas
    common name = Corn poppy
    collected = 2023-07-14
    locality = Field margin, north side
    altitude = 212
    germination = 87.5
    seeds = 1400
    status = available
    notes = Two packets.\nSecond one is slightly damp.

Only `species`, `seeds` and `status` are required. A field that is left out has not been recorded yet. A text field
with nothing after the `=` has been looked at and is blank on purpose. In text, `\n` is a line break, `\t` a tab and
`\\` a backslash.

## The CSV export

The curators open the CSV in their spreadsheet, so it is made for reading there: semicolons, decimal commas, dates as
`14.07.2023`, a byte order mark, and notes on a single line. A cell that the spreadsheet would run as a formula gets
a leading apostrophe.

## The warehouse

The reporting database has a table for the accessions, see [docs/warehouse.md](docs/warehouse.md).
`export --format pgcopy` writes the same accessions for it, in the text format of PostgreSQL's `COPY`: no header, tabs
between the columns, `\N` for a value that has not been recorded, and text exactly as the curators wrote it.

## Running the tests

The project has no build tool. Put the JUnit 5 console launcher at `lib/junit-platform-console-standalone.jar`,
then run

    java tools/RunTests.java

It compiles everything under `src/` into `build/` and runs every test.
