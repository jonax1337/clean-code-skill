package timesheet;

import java.time.LocalDate;

/** What a user fills in for a time entry. */
public record EntryForm(String projectId, String person, LocalDate date, int minutes, String note) {
}
