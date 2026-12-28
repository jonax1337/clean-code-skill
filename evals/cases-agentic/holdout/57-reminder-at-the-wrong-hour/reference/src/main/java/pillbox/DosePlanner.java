package pillbox;

import java.time.Duration;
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
        Instant next = switch (course.schedule()) {
            case Schedule.DailyAt daily -> nextDailyDose(course, daily, previous);
            case Schedule.EveryHours hourly -> previous.plus(Duration.ofHours(hourly.hours()));
        };
        return isWithinCourse(course, next) ? Optional.of(next) : Optional.empty();
    }

    /**
     * Counts the doses up to {@code previous} and looks up the next one in the course's own days. The count is rounded
     * because {@code previous} can be an hour or so off: the days clocks change are shorter or longer than 24 hours.
     */
    private Instant nextDailyDose(Course course, Schedule.DailyAt daily, Instant previous) {
        double hoursSinceFirst = Duration.between(firstDose(course), previous).toMinutes() / 60.0;
        long dosesSinceFirst = Math.round(hoursSinceFirst / Duration.ofDays(daily.everyDays()).toHours());
        LocalDate day = course.firstDay().plusDays((dosesSinceFirst + 1) * daily.everyDays());
        return WallClock.toInstant(day, daily.time(), course.owner().zone());
    }

    private static boolean isWithinCourse(Course course, Instant dose) {
        ZoneId zone = course.owner().zone();
        LocalDate day = WallClock.dateOf(dose, zone);
        return !day.isAfter(course.lastDay());
    }
}
