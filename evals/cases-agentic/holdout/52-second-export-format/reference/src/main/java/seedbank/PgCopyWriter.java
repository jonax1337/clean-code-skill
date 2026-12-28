package seedbank;

import java.util.List;
import java.util.stream.Collectors;
import java.util.stream.Stream;

/**
 * Writes accessions in the text format of PostgreSQL's {@code COPY ... FROM}, for the table in docs/warehouse.md.
 *
 * <p>Works on the accessions and not on an {@link AccessionTable}, whose cells are formatted for reading and no
 * longer tell a blank value from one that has not been recorded.
 */
public class PgCopyWriter {
    private static final String SEPARATOR = "\t";
    private static final String LINE_END = "\n";
    private static final String NULL = "\\N";

    public String write(List<Accession> accessions) {
        return accessions.stream().map(PgCopyWriter::line).collect(Collectors.joining());
    }

    private static String line(Accession accession) {
        return Stream.of(
                        accession.code(),
                        accession.species(),
                        accession.commonName(),
                        accession.collectedOn(),
                        accession.locality(),
                        accession.altitude(),
                        accession.germination(),
                        accession.seeds(),
                        accession.status().label(),
                        accession.notes())
                .map(PgCopyWriter::field)
                .collect(Collectors.joining(SEPARATOR, "", LINE_END));
    }

    /** Dates and numbers need no formatting: their {@code toString} is what PostgreSQL reads. */
    private static String field(Object value) {
        return value == null ? NULL : escape(value.toString());
    }

    private static String escape(String text) {
        return text.replace("\\", "\\\\").replace("\t", "\\t").replace("\n", "\\n").replace("\r", "\\r");
    }
}
