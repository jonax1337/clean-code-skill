package pillbox;

import java.time.Instant;
import java.time.LocalDate;
import java.time.LocalDateTime;
import java.time.LocalTime;
import java.time.ZoneId;
import java.time.zone.ZoneOffsetTransition;

/** Converts between an owner's wall clock and points in time. */
public final class WallClock {

    private WallClock() {}

    /**
     * The moment a clock in {@code zone} shows this date and time. A time that is skipped when the clocks change is the
     * moment they move forward; of a time that happens twice, it is the first.
     */
    public static Instant toInstant(LocalDate date, LocalTime time, ZoneId zone) {
        LocalDateTime local = date.atTime(time);
        ZoneOffsetTransition transition = zone.getRules().getTransition(local);
        if (transition != null && transition.isGap()) {
            return transition.getInstant();
        }
        return local.atZone(zone).toInstant();
    }

    public static LocalDate dateOf(Instant instant, ZoneId zone) {
        return instant.atZone(zone).toLocalDate();
    }

    public static LocalTime timeOf(Instant instant, ZoneId zone) {
        return instant.atZone(zone).toLocalTime();
    }
}
