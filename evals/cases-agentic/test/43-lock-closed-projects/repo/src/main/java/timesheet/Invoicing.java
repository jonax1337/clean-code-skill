package timesheet;

import java.util.List;

/** Puts the entries of a project on an invoice. */
public class Invoicing {
    private final Projects projects;
    private final TimeEntryStore entries;

    public Invoicing(Projects projects, TimeEntryStore entries) {
        this.projects = projects;
        this.entries = entries;
    }

    /** Stamps the invoice number on every entry that has none yet and returns the minutes to bill. */
    public int invoice(String projectId, String invoiceNumber) {
        Project project = projects.require(projectId);
        List<TimeEntry> open = entries.ofProject(project.id()).stream()
                .filter(entry -> entry.invoiceNumber() == null)
                .toList();
        open.forEach(entry -> entries.save(entry.withInvoiceNumber(invoiceNumber)));
        return open.stream().mapToInt(TimeEntry::minutes).sum();
    }
}
