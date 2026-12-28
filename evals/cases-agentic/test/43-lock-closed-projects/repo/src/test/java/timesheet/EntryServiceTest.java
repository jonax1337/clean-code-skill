package timesheet;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.time.LocalDate;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;

class EntryServiceTest {
    private static final LocalDate MONDAY = LocalDate.of(2025, 3, 3);

    private final Timesheet timesheet = new Timesheet();
    private final EntryService service = timesheet.entryService();

    @BeforeEach
    void createProjects() {
        timesheet.projects().create("web", "Website relaunch");
        timesheet.projects().create("app", "Mobile app");
    }

    @Test
    void addsAnEntry() {
        TimeEntry entry = service.add(form("web", 90));

        assertEquals(entry, timesheet.entries().require(entry.id()));
        assertEquals(90, entry.minutes());
    }

    @Test
    void editingCanMoveTheEntryToAnotherProject() {
        TimeEntry entry = service.add(form("web", 90));

        service.update(entry.id(), form("app", 60));

        TimeEntry stored = timesheet.entries().require(entry.id());
        assertEquals("app", stored.projectId());
        assertEquals(60, stored.minutes());
    }

    @Test
    void deletesAnEntry() {
        TimeEntry entry = service.add(form("web", 90));

        service.delete(entry.id());

        assertTrue(timesheet.entries().all().isEmpty());
    }

    @Test
    void refusesMoreThanADayPerPerson() {
        service.add(form("web", 1000));
        TimeEntry entry = service.add(form("app", 440));

        assertThrows(RuleViolationException.class, () -> service.add(form("web", 1)));
        assertThrows(RuleViolationException.class, () -> service.update(entry.id(), form("app", 441)));
        assertEquals(440, timesheet.entries().require(entry.id()).minutes());
    }

    @Test
    void refusesUnknownIds() {
        assertThrows(NotFoundException.class, () -> service.add(form("nope", 90)));
        assertThrows(NotFoundException.class, () -> service.update("E-99", form("web", 90)));
        assertThrows(NotFoundException.class, () -> service.delete("E-99"));
    }

    private static EntryForm form(String projectId, int minutes) {
        return new EntryForm(projectId, "Ada", MONDAY, minutes, "Layout");
    }
}
