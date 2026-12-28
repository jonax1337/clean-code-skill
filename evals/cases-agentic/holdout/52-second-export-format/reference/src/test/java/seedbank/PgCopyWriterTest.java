package seedbank;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.List;
import org.junit.jupiter.api.Test;

class PgCopyWriterTest {
    @Test
    void escapesWhatWouldEndAFieldOrALine() {
        assertEquals("one\\ttwo\\nthree\\rfour", notesField("one\ttwo\nthree\rfour"));
        assertEquals("C:\\\\new\\\\N", notesField("C:\\new\\N"));
    }

    @Test
    void leavesEverythingElseAlone() {
        assertEquals("=A1; \"wet\",  'dry'", notesField("=A1; \"wet\",  'dry'"));
    }

    @Test
    void tellsBlankFromNotRecorded() {
        assertEquals("", notesField(""));
        assertEquals("\\N", notesField(null));
    }

    private static String notesField(String notes) {
        Accession accession = new Accession(
                "SB-0001", "Briza media", null, null, null, null, null, 12, Status.AVAILABLE, notes);
        String line = new PgCopyWriter().write(List.of(accession));
        return line.substring(line.lastIndexOf('\t') + 1, line.length() - 1);
    }
}
