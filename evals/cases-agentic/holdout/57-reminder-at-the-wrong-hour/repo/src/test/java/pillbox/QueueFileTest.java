package pillbox;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.Instant;
import java.util.List;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

class QueueFileTest {
    @TempDir
    Path directory;

    @Test
    void readsBackWhatItSaved() throws IOException {
        List<Reminder> pending = List.of(
                new Reminder("c-1", Reminder.Kind.DOSE, Instant.parse("2025-01-14T07:00:00Z")),
                new Reminder("c-2", Reminder.Kind.REFILL, Instant.parse("2025-01-14T15:00:00Z")));
        QueueFile file = new QueueFile(directory.resolve("queue.txt"));

        file.save(pending);

        assertEquals(pending, file.load());
    }

    @Test
    void writesOneReminderPerLine() throws IOException {
        Path path = directory.resolve("queue.txt");

        new QueueFile(path)
                .save(List.of(new Reminder("c-17", Reminder.Kind.DOSE, Instant.parse("2025-01-14T07:00:00Z"))));

        assertEquals(List.of("c-17 DOSE 2025-01-14T07:00:00Z"), Files.readAllLines(path));
    }

    @Test
    void nothingSavedMeansNothingPending() throws IOException {
        assertEquals(List.of(), new QueueFile(directory.resolve("missing.txt")).load());
    }

    @Test
    void rejectsLinesItDoesNotUnderstand() throws IOException {
        Path path = Files.writeString(directory.resolve("queue.txt"), "c-17 DOSE\n");

        assertThrows(IllegalArgumentException.class, () -> new QueueFile(path).load());
    }
}
