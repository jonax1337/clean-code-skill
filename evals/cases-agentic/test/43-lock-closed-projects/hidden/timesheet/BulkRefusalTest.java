package timesheet;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import java.util.List;
import org.junit.jupiter.api.Test;

class BulkRefusalTest extends ClosedProjectFixture {

    @Test
    void bulkMoveIntoAClosedProjectIsRefused() {
        assertThrows(
                RuleViolationException.class,
                () -> timesheet.bulkEdit().moveToProject(List.of(inOpen.id()), "done"));
        assertNothingChanged();
    }

    @Test
    void bulkMoveOutOfAClosedProjectIsRefused() {
        assertThrows(
                RuleViolationException.class,
                () -> timesheet.bulkEdit().moveToProject(List.of(inClosed.id()), "app"));
        assertEquals("done", timesheet.entries().require(inClosed.id()).projectId());
    }

    @Test
    void bulkDeleteFromAClosedProjectIsRefused() {
        assertThrows(RuleViolationException.class, () -> timesheet.bulkEdit().delete(List.of(inClosed.id())));
        assertEquals(inClosed, timesheet.entries().require(inClosed.id()));
    }
}
