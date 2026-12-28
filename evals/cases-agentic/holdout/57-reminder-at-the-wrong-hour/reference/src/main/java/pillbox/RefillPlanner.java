package pillbox;

import java.time.Instant;
import java.time.LocalDate;
import java.time.LocalTime;
import java.util.Optional;

/** Works out when to tell an owner that a medicine is about to run out. */
public class RefillPlanner {
    private static final LocalTime TIME_OF_DAY = LocalTime.of(10, 0);
    private static final int LEAD_DAYS = 3;

    /** When the refill reminder is due, or empty when the course is too short to need one. */
    public Optional<Instant> refillReminder(Course course) {
        LocalDate day = course.lastDay().minusDays(LEAD_DAYS);
        if (day.isBefore(course.firstDay())) {
            return Optional.empty();
        }
        return Optional.of(WallClock.toInstant(day, TIME_OF_DAY, course.owner().zone()));
    }
}
