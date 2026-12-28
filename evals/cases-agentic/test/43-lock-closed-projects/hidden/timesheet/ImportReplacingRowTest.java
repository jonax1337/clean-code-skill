package timesheet;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.List;
import org.junit.jupiter.api.Test;

class ImportReplacingRowTest extends ClosedProjectFixture {

    @Test
    void importCannotReplaceAnEntryInAClosedProject() {
        assertRejected(inClosed.id() + ";done;Ada;2025-03-03;30;Correction\n");
    }

    @Test
    void importCannotMoveAnEntryOutOfAClosedProject() {
        assertRejected(inClosed.id() + ";web;Ada;2025-03-03;90;Layout\n");
    }

    @Test
    void importCannotMoveAnEntryIntoAClosedProject() {
        assertRejected(inOpen.id() + ";done;Ada;2025-03-03;60;Layout\n");
    }

    private void assertRejected(String row) {
        CsvImporter.Report report = timesheet.csvImporter().importCsv(CSV_HEADER + row);

        assertEquals(0, report.imported());
        assertEquals(List.of(2), report.rejected().stream().map(CsvImporter.RejectedRow::line).toList());
        assertNothingChanged();
    }
}
