package timesheet;

import java.time.LocalDate;
import java.util.Objects;

/** Time one person spent on a project on one day. The invoice number is null until the entry is invoiced. */
public record TimeEntry(
        String id, String projectId, String person, LocalDate date, int minutes, String note, String invoiceNumber) {

    public TimeEntry {
        Objects.requireNonNull(id, "id");
        Objects.requireNonNull(projectId, "projectId");
        Objects.requireNonNull(person, "person");
        Objects.requireNonNull(date, "date");
        Objects.requireNonNull(note, "note");
        if (minutes <= 0) {
            throw new IllegalArgumentException("Minutes must be positive: " + minutes);
        }
    }

    static TimeEntry of(String id, EntryForm form) {
        return new TimeEntry(id, form.projectId(), form.person(), form.date(), form.minutes(), form.note(), null);
    }

    TimeEntry with(EntryForm form) {
        return new TimeEntry(
                id, form.projectId(), form.person(), form.date(), form.minutes(), form.note(), invoiceNumber);
    }

    TimeEntry withProject(String projectId) {
        return new TimeEntry(id, projectId, person, date, minutes, note, invoiceNumber);
    }

    TimeEntry withInvoiceNumber(String invoiceNumber) {
        return new TimeEntry(id, projectId, person, date, minutes, note, invoiceNumber);
    }
}
