package pillbox;

import java.time.Duration;
import java.time.LocalTime;

/** When the doses of a course are given. */
public sealed interface Schedule {

    /** The time of day of the first dose. */
    LocalTime firstDose();

    /** The time from one dose to the next. */
    Duration interval();

    /** A dose at the same time of day, every {@code everyDays} days. */
    record DailyAt(LocalTime time, int everyDays) implements Schedule {

        public DailyAt {
            requirePositive(everyDays, "everyDays");
        }

        @Override
        public LocalTime firstDose() {
            return time;
        }

        @Override
        public Duration interval() {
            return Duration.ofDays(everyDays);
        }
    }

    /** A dose every {@code hours} hours, around the clock. */
    record EveryHours(LocalTime firstDose, int hours) implements Schedule {

        public EveryHours {
            requirePositive(hours, "hours");
        }

        @Override
        public Duration interval() {
            return Duration.ofHours(hours);
        }
    }

    private static void requirePositive(int value, String name) {
        if (value < 1) {
            throw new IllegalArgumentException(name + " must be at least 1: " + value);
        }
    }
}
