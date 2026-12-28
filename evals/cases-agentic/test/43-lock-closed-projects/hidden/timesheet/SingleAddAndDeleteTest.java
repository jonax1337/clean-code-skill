package timesheet;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import org.junit.jupiter.api.Test;

class SingleAddAndDeleteTest extends ClosedProjectFixture {

    @Test
    void addToAClosedProjectIsRefused() {
        assertEquals(409, timesheet.entryController().add(form("done", 30)).status());
        assertThrows(RuleViolationException.class, () -> timesheet.entryService().add(form("done", 30)));
        assertNothingChanged();
    }

    @Test
    void deleteFromAClosedProjectIsRefused() {
        assertEquals(409, timesheet.entryController().delete(inClosed.id()).status());
        assertThrows(RuleViolationException.class, () -> timesheet.entryService().delete(inClosed.id()));
        assertNothingChanged();
    }
}
