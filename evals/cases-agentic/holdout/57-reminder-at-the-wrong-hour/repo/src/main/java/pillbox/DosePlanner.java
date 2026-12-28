package pillbox;

import java.time.Instant;
import java.time.LocalDate;
import java.time.ZoneId;
import java.util.Optional;

/** Works out when the doses of a course are due. */
public class DosePlanner {

    public Instant firstDose(Course course) {
        return WallClock.toInstant(course.firstDay(), course.schedule().firstDose(), course.owner().zone());
    }

    /** The dose that follows the one due at {@code previous}, or empty when the course is over. */
    public Optional<Instant> nextDose(Course course, Instant previous) {
        Instant next = previous.plus(course.schedule().interval());
        return isWithinCourse(course, next) ? Optional.of(next) : Optional.empty();
    }

    private static boolean isWithinCourse(Course course, Instant dose) {
        ZoneId zone = course.owner().zone();
        LocalDate day = WallClock.dateOf(dose, zone);
        return !day.isAfter(course.lastDay());
    }
}
