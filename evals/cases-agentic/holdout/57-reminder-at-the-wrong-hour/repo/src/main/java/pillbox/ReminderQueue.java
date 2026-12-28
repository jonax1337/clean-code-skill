package pillbox;

import java.time.Instant;
import java.util.Collection;
import java.util.Comparator;
import java.util.List;
import java.util.Optional;
import java.util.PriorityQueue;

/** Pending reminders, earliest first. */
public class ReminderQueue {
    private static final Comparator<Reminder> SENDING_ORDER =
            Comparator.comparing(Reminder::dueAt).thenComparing(Reminder::courseId).thenComparing(Reminder::kind);

    private final PriorityQueue<Reminder> reminders = new PriorityQueue<>(SENDING_ORDER);

    public void add(Reminder reminder) {
        reminders.add(reminder);
    }

    public void addAll(Collection<Reminder> pending) {
        reminders.addAll(pending);
    }

    /** Removes and returns the earliest reminder that is due at {@code now}. */
    public Optional<Reminder> pollDue(Instant now) {
        Reminder earliest = reminders.peek();
        if (earliest == null || earliest.dueAt().isAfter(now)) {
            return Optional.empty();
        }
        return Optional.of(reminders.remove());
    }

    public void removeCourse(String courseId) {
        reminders.removeIf(reminder -> reminder.courseId().equals(courseId));
    }

    public List<Reminder> pending() {
        return reminders.stream().sorted(SENDING_ORDER).toList();
    }
}
