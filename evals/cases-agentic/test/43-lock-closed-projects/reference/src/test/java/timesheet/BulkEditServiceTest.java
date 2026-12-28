package timesheet;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import java.time.LocalDate;
import java.util.List;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;

class BulkEditServiceTest {
    private static final LocalDate MONDAY = LocalDate.of(2025, 3, 3);

    private final Timesheet timesheet = new Timesheet();
    private final BulkEditService bulkEdit = timesheet.bulkEdit();

    @BeforeEach
    void createProjects() {
        timesheet.projects().create("web", "Website relaunch");
        timesheet.projects().create("app", "Mobile app");
    }

    @Test
    void movesTheSelectedEntries() {
        String first = addEntry("web");
        String second = addEntry("web");
        String third = addEntry("web");

        bulkEdit.moveToProject(List.of(first, third), "app");

        assertEquals("app", projectOf(first));
        assertEquals("web", projectOf(second));
        assertEquals("app", projectOf(third));
    }

    @Test
    void deletesTheSelectedEntries() {
        String first = addEntry("web");
        String second = addEntry("app");

        bulkEdit.delete(List.of(first));

        assertEquals(List.of(second), timesheet.entries().all().stream().map(TimeEntry::id).toList());
    }

    @Test
    void editsNothingWhenOneEntryIsUnknown() {
        String known = addEntry("web");

        assertThrows(NotFoundException.class, () -> bulkEdit.moveToProject(List.of(known, "E-99"), "app"));
        assertThrows(NotFoundException.class, () -> bulkEdit.delete(List.of(known, "E-99")));

        assertEquals("web", projectOf(known));
    }

    @Test
    void refusesToMoveEntriesIntoAClosedProject() {
        String entry = addEntry("web");
        timesheet.projects().close("app");

        assertThrows(RuleViolationException.class, () -> bulkEdit.moveToProject(List.of(entry), "app"));

        assertEquals("web", projectOf(entry));
    }

    @Test
    void editsNothingWhenOneEntryBelongsToAClosedProject() {
        timesheet.projects().create("ops", "Operations");
        String open = addEntry("web");
        String closed = addEntry("app");
        timesheet.projects().close("app");

        assertThrows(RuleViolationException.class, () -> bulkEdit.moveToProject(List.of(open, closed), "ops"));
        assertThrows(RuleViolationException.class, () -> bulkEdit.delete(List.of(open, closed)));

        assertEquals("web", projectOf(open));
        assertEquals("app", projectOf(closed));
    }

    private String addEntry(String projectId) {
        return timesheet.entryService().add(new EntryForm(projectId, "Ada", MONDAY, 60, "Layout")).id();
    }

    private String projectOf(String entryId) {
        return timesheet.entries().require(entryId).projectId();
    }
}
