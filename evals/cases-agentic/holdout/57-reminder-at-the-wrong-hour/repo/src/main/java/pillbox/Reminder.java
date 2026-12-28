package pillbox;

import java.time.Instant;
import java.util.Objects;

/** A message to an owner that is waiting to be sent. */
public record Reminder(String courseId, Kind kind, Instant dueAt) {

    public enum Kind {
        DOSE,
        SNOOZE,
        REFILL
    }

    public Reminder {
        Objects.requireNonNull(courseId, "courseId");
        Objects.requireNonNull(kind, "kind");
        Objects.requireNonNull(dueAt, "dueAt");
    }
}
