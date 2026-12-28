package seedbank;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.List;
import org.junit.jupiter.api.Test;

class CsvWriterTest {
    @Test
    void quotesCellsWithSeparatorsAndQuotes() {
        assertEquals("\"Old mill; behind the weir\"", localityCell("Old mill; behind the weir"));
        assertEquals("\"The \"\"wet\"\" meadow\"", localityCell("The \"wet\" meadow"));
        assertEquals("Field margin, north side", localityCell("Field margin, north side"));
    }

    @Test
    void keepsTheSpreadsheetFromRunningFormulas() {
        assertEquals("'=A1", localityCell("=A1"));
        assertEquals("'+-10 m from the gate", localityCell("+-10 m from the gate"));
        assertEquals("'@gate", localityCell("@gate"));
    }

    private static String localityCell(String locality) {
        Accession accession = new Accession(
                "SB-0001", "Briza media", null, null, locality, null, null, 12, Status.AVAILABLE, null);
        String csv = new CsvWriter().write(new AccessionTable(List.of(accession)));
        String row = csv.split("\r\n")[1];
        return row.substring("SB-0001;Briza media;;;".length(), row.length() - ";;;12;available;".length());
    }
}
