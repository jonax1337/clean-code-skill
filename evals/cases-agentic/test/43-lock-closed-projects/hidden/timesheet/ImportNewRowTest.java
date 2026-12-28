package timesheet;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;

import java.util.List;
import org.junit.jupiter.api.Test;

class ImportNewRowTest extends ClosedProjectFixture {

    @Test
    void importRejectsNewRowsOfAClosedProjectAndKeepsGoing() {
        CsvImporter.Report report = timesheet.csvImporter().importCsv(CSV_HEADER
                + ";app;Ben;2025-03-04;20;Review\n"
                + ";done;Ben;2025-03-04;30;Late addition\n"
                + ";app;Ben;2025-03-04;40;Review\n");

        assertEquals(2, report.imported());
        assertEquals(List.of(3), report.rejected().stream().map(CsvImporter.RejectedRow::line).toList());
        assertFalse(report.rejected().get(0).reason().isBlank());
        assertEquals(List.of(inClosed), timesheet.entries().ofProject("done"));
        assertEquals(2, timesheet.entries().ofProject("app").size());
    }
}
