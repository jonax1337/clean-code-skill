package timesheet;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.time.LocalDate;
import org.junit.jupiter.api.Test;

class InvoicingTest {
    private static final LocalDate MONDAY = LocalDate.of(2025, 3, 3);

    private final Timesheet timesheet = new Timesheet();

    @Test
    void invoicesAClosedProjectOnce() {
        timesheet.projects().create("web", "Website relaunch");
        String id = addEntry(90);
        addEntry(30);
        timesheet.projects().close("web");

        assertEquals(120, timesheet.invoicing().invoice("web", "2025-017"));
        assertEquals(0, timesheet.invoicing().invoice("web", "2025-018"));

        assertEquals("2025-017", timesheet.entries().require(id).invoiceNumber());
    }

    private String addEntry(int minutes) {
        return timesheet.entryService().add(new EntryForm("web", "Ada", MONDAY, minutes, "Layout")).id();
    }
}
