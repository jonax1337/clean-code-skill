package timesheet;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.time.LocalDate;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;

class EntryControllerTest {
    private static final LocalDate MONDAY = LocalDate.of(2025, 3, 3);

    private final Timesheet timesheet = new Timesheet();
    private final EntryController controller = timesheet.entryController();

    @BeforeEach
    void createProject() {
        timesheet.projects().create("web", "Website relaunch");
    }

    @Test
    void answersWithTheIdOfTheEntry() {
        assertEquals(new EntryController.Response(200, "Added E-1."), controller.add(form(90)));
        assertEquals(new EntryController.Response(200, "Saved E-1."), controller.edit("E-1", form(60)));
        assertEquals(new EntryController.Response(200, "Deleted E-1."), controller.delete("E-1"));
    }

    @Test
    void answersABrokenRuleWithAConflictAndTheReason() {
        EntryController.Response response = controller.add(form(1441));

        assertEquals(409, response.status());
        assertEquals("Ada would have more than 24 hours on 2025-03-03.", response.message());
    }

    @Test
    void answersAnEditInAClosedProjectWithAConflictAndTheReason() {
        controller.add(form(90));
        timesheet.projects().close("web");

        EntryController.Response response = controller.edit("E-1", form(60));

        assertEquals(409, response.status());
        assertEquals("The project Website relaunch is closed, its time entries are final.", response.message());
    }

    @Test
    void answersAnUnknownEntryWithNotFound() {
        assertEquals(404, controller.edit("E-99", form(60)).status());
    }

    private static EntryForm form(int minutes) {
        return new EntryForm("web", "Ada", MONDAY, minutes, "Layout");
    }
}
