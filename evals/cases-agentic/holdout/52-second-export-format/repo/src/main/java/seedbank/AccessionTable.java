package seedbank;

import java.util.List;

/** The accessions as a table: one header, then one row of cells per accession. */
public class AccessionTable {
    private static final List<String> HEADER = List.of(
            "code",
            "species",
            "common_name",
            "collected_on",
            "locality",
            "altitude_m",
            "germination_pct",
            "seeds",
            "status",
            "notes");

    private final List<Accession> accessions;

    public AccessionTable(List<Accession> accessions) {
        this.accessions = accessions;
    }

    public List<String> header() {
        return HEADER;
    }

    public List<List<String>> rows() {
        return accessions.stream().map(AccessionTable::row).toList();
    }

    private static List<String> row(Accession accession) {
        return List.of(
                accession.code(),
                accession.species(),
                Display.text(accession.commonName()),
                Display.date(accession.collectedOn()),
                Display.text(accession.locality()),
                Display.number(accession.altitude()),
                Display.decimal(accession.germination()),
                Display.number(accession.seeds()),
                accession.status().label(),
                Display.singleLine(accession.notes()));
    }
}
