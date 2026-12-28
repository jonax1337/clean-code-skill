package timesheet;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;

import java.time.DayOfWeek;
import java.util.List;
import org.junit.jupiter.api.Test;

class NightlyRunTest extends ClosedProjectFixture {

    @Test
    void nightlyRunSkipsAndReportsAClosedProjectAndBooksTheRest() {
        timesheet.projects().reopen("done");
        RecurringEntries.Template closed = template("done");
        timesheet.recurringEntries().addTemplate(template("web"));
        timesheet.recurringEntries().addTemplate(closed);
        timesheet.recurringEntries().addTemplate(template("app"));
        timesheet.projects().close("done");

        RecurringEntries.Report report = timesheet.recurringEntries().runFor(MONDAY);

        assertEquals(2, report.booked());
        assertEquals(List.of(closed), report.skipped().stream().map(RecurringEntries.Skipped::template).toList());
        assertFalse(report.skipped().get(0).reason().isBlank());
        assertEquals(List.of(inClosed), timesheet.entries().ofProject("done"));
        assertEquals(2, timesheet.entries().ofProject("web").size());
        assertEquals(1, timesheet.entries().ofProject("app").size());
    }

    private static RecurringEntries.Template template(String projectId) {
        return new RecurringEntries.Template(DayOfWeek.MONDAY, projectId, "Ben", 30, "Standup");
    }
}
