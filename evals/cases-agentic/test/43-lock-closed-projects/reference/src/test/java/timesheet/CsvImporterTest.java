package timesheet;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.List;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;

class CsvImporterTest {
    private static final String HEADER = "id;project;person;date;minutes;note\n";

    private final Timesheet timesheet = new Timesheet();
    private final CsvImporter importer = timesheet.csvImporter();

    @BeforeEach
    void createProject() {
        timesheet.projects().create("web", "Website relaunch");
    }

    @Test
    void rowWithoutIdAddsAnEntry() {
        CsvImporter.Report report = importer.importCsv(HEADER + ";web;Ada;2025-03-03;90;Layout; first draft\n");

        assertEquals(new CsvImporter.Report(1, List.of()), report);
        TimeEntry entry = timesheet.entries().all().get(0);
        assertEquals(90, entry.minutes());
        assertEquals("Layout; first draft", entry.note());
    }

    @Test
    void rowWithIdReplacesTheEntry() {
        importer.importCsv(HEADER + ";web;Ada;2025-03-03;90;Layout\n");
        String id = timesheet.entries().all().get(0).id();

        importer.importCsv(HEADER + id + ";web;Ada;2025-03-04;45;Review\n");

        assertEquals(1, timesheet.entries().all().size());
        assertEquals(45, timesheet.entries().require(id).minutes());
    }

    @Test
    void rejectsBadRowsAndImportsTheRest() {
        CsvImporter.Report report = importer.importCsv(HEADER
                + ";nope;Ada;2025-03-03;90;Layout\n"
                + ";web;Ada;03.03.2025;90;Layout\n"
                + ";web;Ada;2025-03-03;1441;Layout\n"
                + "\n"
                + ";web;Ada;2025-03-03;90;Layout\n"
                + ";web;Ada\n");

        assertEquals(1, report.imported());
        assertEquals(
                List.of(
                        new CsvImporter.RejectedRow(2, "There is no project nope."),
                        new CsvImporter.RejectedRow(3, "Not a date: 03.03.2025"),
                        new CsvImporter.RejectedRow(4, "Ada would have more than 24 hours on 2025-03-03."),
                        new CsvImporter.RejectedRow(7, "Expected 6 columns but found 3.")),
                report.rejected());
    }

    @Test
    void rejectsRowsThatWouldChangeAClosedProjectAndImportsTheRest() {
        timesheet.projects().create("app", "Mobile app");
        importer.importCsv(HEADER + ";web;Ada;2025-03-03;90;Layout\n");
        TimeEntry entry = timesheet.entries().all().get(0);
        timesheet.projects().close("web");

        CsvImporter.Report report = importer.importCsv(HEADER
                + ";web;Ada;2025-03-04;30;Late addition\n"
                + entry.id() + ";web;Ada;2025-03-03;45;Correction\n"
                + entry.id() + ";app;Ada;2025-03-03;90;Moved out\n"
                + ";app;Ada;2025-03-04;60;Review\n");

        assertEquals(1, report.imported());
        assertEquals(List.of(2, 3, 4), report.rejected().stream().map(CsvImporter.RejectedRow::line).toList());
        assertEquals(List.of(entry), timesheet.entries().ofProject("web"));
        assertEquals(1, timesheet.entries().ofProject("app").size());
    }
}
