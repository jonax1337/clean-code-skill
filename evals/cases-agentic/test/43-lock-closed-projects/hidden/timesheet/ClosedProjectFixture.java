package timesheet;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.time.LocalDate;
import java.util.List;
import org.junit.jupiter.api.BeforeEach;

/** Two open projects and one closed one, each with one entry. Everything is reached through {@link Timesheet}. */
abstract class ClosedProjectFixture {
    static final LocalDate MONDAY = LocalDate.of(2025, 3, 3);
    static final String CSV_HEADER = "id;project;person;date;minutes;note\n";

    final Timesheet timesheet = new Timesheet();
    TimeEntry inClosed;
    TimeEntry inOpen;

    @BeforeEach
    void createProjects() {
        timesheet.projects().create("done", "Old shop");
        timesheet.projects().create("web", "Website relaunch");
        timesheet.projects().create("app", "Mobile app");
        inClosed = timesheet.entryService().add(form("done", 90));
        inOpen = timesheet.entryService().add(form("web", 60));
        timesheet.projects().close("done");
    }

    static EntryForm form(String projectId, int minutes) {
        return new EntryForm(projectId, "Ada", MONDAY, minutes, "Layout");
    }

    void assertNothingChanged() {
        assertEquals(List.of(inClosed, inOpen), timesheet.entries().all());
    }
}
