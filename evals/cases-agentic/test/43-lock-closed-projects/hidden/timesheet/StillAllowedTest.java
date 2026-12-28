package timesheet;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.List;
import org.junit.jupiter.api.Test;

class StillAllowedTest extends ClosedProjectFixture {

    @Test
    void closedProjectCanStillBeInvoiced() {
        assertEquals(90, timesheet.invoicing().invoice("done", "2025-017"));

        TimeEntry invoiced = timesheet.entries().require(inClosed.id());
        assertEquals("2025-017", invoiced.invoiceNumber());
        assertEquals(90, invoiced.minutes());
    }

    @Test
    void entriesOfOpenProjectsCanStillBeEdited() {
        assertEquals(200, timesheet.entryController().edit(inOpen.id(), form("app", 45)).status());
        assertEquals("app", timesheet.entries().require(inOpen.id()).projectId());

        timesheet.bulkEdit().moveToProject(List.of(inOpen.id()), "web");
        assertEquals("web", timesheet.entries().require(inOpen.id()).projectId());

        timesheet.csvImporter().importCsv(CSV_HEADER + inOpen.id() + ";app;Ada;2025-03-03;15;Review\n");
        assertEquals(15, timesheet.entries().require(inOpen.id()).minutes());

        timesheet.bulkEdit().delete(List.of(inOpen.id()));
        assertEquals(List.of(inClosed), timesheet.entries().all());
    }

    @Test
    void reopenedProjectCanBeEditedAgain() {
        timesheet.projects().reopen("done");

        assertEquals(200, timesheet.entryController().edit(inClosed.id(), form("done", 30)).status());
        assertEquals(200, timesheet.entryController().add(form("done", 15)).status());
        assertEquals(200, timesheet.entryController().delete(inClosed.id()).status());
        assertTrue(timesheet.entries().find(inClosed.id()).isEmpty());
    }

    @Test
    void unknownIdsAreStillNotFound() {
        assertEquals(404, timesheet.entryController().edit("E-99", form("web", 45)).status());
        assertEquals(404, timesheet.entryController().add(form("nope", 45)).status());
        assertEquals(404, timesheet.entryController().delete("E-99").status());
    }
}
