package pillbox;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.Instant;
import java.time.LocalTime;
import java.util.ArrayList;
import java.util.List;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

class UnchangedHiddenTest {
    @TempDir
    Path directory;

    @Test
    void zoneWithoutClockChangesKeepsItsTimes() {
        assertEquals(
                List.of("2025-03-29T02:30:00Z", "2025-03-31T02:30:00Z", "2025-04-02T02:30:00Z"),
                Simulation.doses(Simulation.course(
                        "Asia/Kolkata", "2025-03-29", "2025-04-03", new Schedule.DailyAt(LocalTime.of(8, 0), 2))));
    }

    @Test
    void shortCourseHasNoRefillReminder() {
        assertEquals(
                List.of(),
                Simulation.refills(Simulation.course("Europe/Berlin", "2025-01-14", "2025-01-16", Simulation.daily("08:00"))));
    }

    @Test
    void messagesSnoozeAndQueueFileStayTheSame() throws IOException {
        List<String> sent = new ArrayList<>();
        ReminderQueue queue = new ReminderQueue();
        ReminderService service = new ReminderService(new CourseBook(), queue, (owner, text) -> sent.add(text));
        service.start(Simulation.course("Europe/Berlin", "2025-01-14", "2025-01-16", Simulation.daily("08:00")));

        service.tick(Instant.parse("2025-01-14T07:00:00Z"));
        service.snooze("h-1", Instant.parse("2025-01-14T07:10:00Z"));
        Path file = directory.resolve("queue.txt");
        new QueueFile(file).save(queue.pending());
        service.tick(Instant.parse("2025-01-14T07:40:00Z"));

        assertEquals(List.of("08:00: time for Pixel's drops.", "Once more: Pixel still needs the drops."), sent);
        assertEquals(
                List.of("h-1 SNOOZE 2025-01-14T07:40:00Z", "h-1 DOSE 2025-01-15T07:00:00Z"), Files.readAllLines(file));
    }
}
