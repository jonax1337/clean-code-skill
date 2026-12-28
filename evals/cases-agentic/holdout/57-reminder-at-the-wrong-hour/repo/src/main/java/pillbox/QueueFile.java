package pillbox;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.Instant;
import java.util.List;

/** Keeps the pending reminders across restarts; the README describes the format. */
public class QueueFile {
    private static final int FIELDS = 3;

    private final Path path;

    public QueueFile(Path path) {
        this.path = path;
    }

    public void save(List<Reminder> pending) throws IOException {
        Files.write(path, pending.stream().map(QueueFile::format).toList());
    }

    /** The saved reminders; none when nothing has been saved yet. */
    public List<Reminder> load() throws IOException {
        if (!Files.exists(path)) {
            return List.of();
        }
        return Files.readAllLines(path).stream().filter(line -> !line.isBlank()).map(QueueFile::parse).toList();
    }

    private static String format(Reminder reminder) {
        return reminder.courseId() + " " + reminder.kind() + " " + reminder.dueAt();
    }

    private static Reminder parse(String line) {
        String[] fields = line.split(" ");
        if (fields.length != FIELDS) {
            throw new IllegalArgumentException("not a reminder: '" + line + "'");
        }
        return new Reminder(fields[0], Reminder.Kind.valueOf(fields[1]), Instant.parse(fields[2]));
    }
}
