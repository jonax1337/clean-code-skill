package timesheet;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertThrows;

import org.junit.jupiter.api.Test;

class EntryDialogEditTest extends ClosedProjectFixture {

    @Test
    void dialogAnswersAnEditWithConflict() {
        EntryController.Response response = timesheet.entryController().edit(inClosed.id(), form("done", 30));

        assertEquals(409, response.status());
        assertFalse(response.message().isBlank());
        assertNothingChanged();
    }

    @Test
    void everyFieldOfAnEntryIsFinal() {
        assertRefused(new EntryForm("done", "Ben", MONDAY, 90, "Layout"));
        assertRefused(new EntryForm("done", "Ada", MONDAY.plusDays(1), 90, "Layout"));
        assertRefused(new EntryForm("done", "Ada", MONDAY, 90, "Review"));
    }

    @Test
    void serviceRefusesAnEdit() {
        assertThrows(
                RuleViolationException.class,
                () -> timesheet.entryService().update(inClosed.id(), form("done", 30)));
        assertNothingChanged();
    }

    @Test
    void editCannotMoveAnEntryOutOfAClosedProject() {
        assertEquals(409, timesheet.entryController().edit(inClosed.id(), form("web", 90)).status());
        assertNothingChanged();
    }

    @Test
    void editCannotMoveAnEntryIntoAClosedProject() {
        assertEquals(409, timesheet.entryController().edit(inOpen.id(), form("done", 60)).status());
        assertNothingChanged();
    }

    private void assertRefused(EntryForm form) {
        assertEquals(409, timesheet.entryController().edit(inClosed.id(), form).status());
        assertNothingChanged();
    }
}
