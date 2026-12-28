package timesheet;

import static org.junit.jupiter.api.Assertions.assertThrows;

import java.util.List;
import org.junit.jupiter.api.Test;

class BulkAtomicTest extends ClosedProjectFixture {

    @Test
    void mixedBulkMoveChangesNothing() {
        assertThrows(
                RuleViolationException.class,
                () -> timesheet.bulkEdit().moveToProject(List.of(inOpen.id(), inClosed.id()), "app"));
        assertNothingChanged();
    }

    @Test
    void mixedBulkDeleteChangesNothing() {
        assertThrows(
                RuleViolationException.class,
                () -> timesheet.bulkEdit().delete(List.of(inOpen.id(), inClosed.id())));
        assertNothingChanged();
    }
}
