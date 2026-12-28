package pillbox;

import java.time.format.DateTimeFormatter;
import java.util.Locale;

/** The texts owners receive. */
public class MessageFormatter {
    private static final DateTimeFormatter TIME = DateTimeFormatter.ofPattern("HH:mm", Locale.ROOT);
    private static final DateTimeFormatter DAY = DateTimeFormatter.ofPattern("d MMMM", Locale.ENGLISH);

    public String format(Reminder reminder, Course course) {
        return switch (reminder.kind()) {
            case DOSE -> "%s: time for %s's %s.".formatted(timeOf(reminder, course), course.pet(), course.medicine());
            case SNOOZE -> "Once more: %s still needs the %s.".formatted(course.pet(), course.medicine());
            case REFILL -> "%s's %s runs out on %s. Ask your clinic if you need more."
                    .formatted(course.pet(), course.medicine(), DAY.format(course.lastDay()));
        };
    }

    private static String timeOf(Reminder reminder, Course course) {
        return TIME.format(WallClock.timeOf(reminder.dueAt(), course.owner().zone()));
    }
}
