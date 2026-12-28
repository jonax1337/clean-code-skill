package timesheet;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.time.DayOfWeek;
import java.time.LocalDate;
import java.util.List;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;

class RecurringEntriesTest {
    private static final LocalDate MONDAY = LocalDate.of(2025, 3, 3);

    private final Timesheet timesheet = new Timesheet();
    private final RecurringEntries recurring = timesheet.recurringEntries();

    @BeforeEach
    void createProject() {
        timesheet.projects().create("web", "Website relaunch");
    }

    @Test
    void booksTheTemplatesOfTheDay() {
        recurring.addTemplate(template(DayOfWeek.MONDAY, "Ada", 30));
        recurring.addTemplate(template(DayOfWeek.TUESDAY, "Ada", 45));

        assertEquals(1, recurring.runFor(MONDAY).booked());

        TimeEntry entry = timesheet.entries().all().get(0);
        assertEquals(30, entry.minutes());
        assertEquals(MONDAY, entry.date());
    }

    @Test
    void skipsATemplateThatDoesNotFitAndBooksTheRest() {
        RecurringEntries.Template tooLong = template(DayOfWeek.MONDAY, "Ada", 1441);
        recurring.addTemplate(tooLong);
        recurring.addTemplate(template(DayOfWeek.MONDAY, "Ben", 30));

        RecurringEntries.Report report = recurring.runFor(MONDAY);

        assertEquals(1, report.booked());
        assertEquals(
                List.of(new RecurringEntries.Skipped(tooLong, "The day of Ada is already full.")), report.skipped());
    }

    @Test
    void skipsATemplateOfAClosedProjectAndBooksTheRest() {
        timesheet.projects().create("app", "Mobile app");
        RecurringEntries.Template closed = template(DayOfWeek.MONDAY, "Ada", 30);
        recurring.addTemplate(closed);
        recurring.addTemplate(new RecurringEntries.Template(DayOfWeek.MONDAY, "app", "Ada", 30, "Standup"));
        timesheet.projects().close("web");

        RecurringEntries.Report report = recurring.runFor(MONDAY);

        assertEquals(1, report.booked());
        assertEquals(
                List.of(new RecurringEntries.Skipped(closed, "The project Website relaunch is closed.")),
                report.skipped());
        assertEquals("app", timesheet.entries().all().get(0).projectId());
    }

    private static RecurringEntries.Template template(DayOfWeek day, String person, int minutes) {
        return new RecurringEntries.Template(day, "web", person, minutes, "Standup");
    }
}
