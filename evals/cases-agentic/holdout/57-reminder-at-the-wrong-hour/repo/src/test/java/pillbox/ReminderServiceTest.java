package pillbox;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.time.Instant;
import java.time.LocalDate;
import java.time.LocalTime;
import java.time.ZoneId;
import java.util.ArrayList;
import java.util.List;
import org.junit.jupiter.api.Test;

class ReminderServiceTest {
    private final List<String> sent = new ArrayList<>();
    private final ReminderQueue queue = new ReminderQueue();
    private final ReminderService service =
            new ReminderService(new CourseBook(), queue, (owner, text) -> sent.add(owner.name() + " < " + text));

    @Test
    void sendsNothingBeforeTheDoseIsDue() {
        service.start(course("c-1", "2025-01-16"));

        service.tick(Instant.parse("2025-01-14T06:59:00Z"));

        assertEquals(List.of(), sent);
    }

    @Test
    void sendsEachDoseOnce() {
        service.start(course("c-1", "2025-01-16"));

        service.tick(Instant.parse("2025-01-14T07:00:00Z"));
        service.tick(Instant.parse("2025-01-14T07:01:00Z"));
        service.tick(Instant.parse("2025-01-15T07:00:00Z"));

        String text = "Ines < 08:00: time for Miso's thyroid tablet.";
        assertEquals(List.of(text, text), sent);
    }

    @Test
    void remindsOfTheRefill() {
        service.start(course("c-1", "2025-01-20"));

        service.tick(Instant.parse("2025-01-17T09:00:00Z"));

        assertEquals(
                "Ines < Miso's thyroid tablet runs out on 20 January. Ask your clinic if you need more.",
                sent.getLast());
    }

    @Test
    void snoozeRepeatsTheReminderWithoutMovingTheNextDose() {
        service.start(course("c-1", "2025-01-16"));
        service.tick(Instant.parse("2025-01-14T07:00:00Z"));

        service.snooze("c-1", Instant.parse("2025-01-14T07:05:00Z"));
        service.tick(Instant.parse("2025-01-14T07:35:00Z"));

        assertEquals("Ines < Once more: Miso still needs the thyroid tablet.", sent.getLast());
        assertEquals(
                List.of(new Reminder("c-1", Reminder.Kind.DOSE, Instant.parse("2025-01-15T07:00:00Z"))),
                queue.pending());
    }

    @Test
    void cancelledCourseIsSilent() {
        service.start(course("c-1", "2025-01-20"));

        service.cancel("c-1");
        service.tick(Instant.parse("2025-01-20T12:00:00Z"));

        assertEquals(List.of(), sent);
    }

    private static Course course(String id, String lastDay) {
        Owner owner = new Owner("Ines", "+34 555 0101", ZoneId.of("Europe/Madrid"));
        Schedule schedule = new Schedule.DailyAt(LocalTime.of(8, 0), 1);
        return new Course(
                id, owner, "Miso", "thyroid tablet", LocalDate.of(2025, 1, 14), LocalDate.parse(lastDay), schedule);
    }
}
