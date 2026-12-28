package pillbox;

import java.time.Duration;
import java.time.Instant;
import java.time.LocalTime;
import java.util.Optional;

/** Works out when to tell an owner that a medicine is about to run out. */
public class RefillPlanner {
    private static final LocalTime TIME_OF_DAY = LocalTime.of(10, 0);
    private static final Duration LEAD_TIME = Duration.ofDays(3);

    /** When the refill reminder is due, or empty when the course is too short to need one. */
    public Optional<Instant> refillReminder(Course course) {
        Instant lastDay = WallClock.toInstant(course.lastDay(), TIME_OF_DAY, course.owner().zone());
        Instant due = lastDay.minus(LEAD_TIME);
        boolean beforeCourse = WallClock.dateOf(due, course.owner().zone()).isBefore(course.firstDay());
        return beforeCourse ? Optional.empty() : Optional.of(due);
    }
}
