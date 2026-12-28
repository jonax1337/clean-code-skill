package pillbox;

import java.time.LocalTime;

/** When the doses of a course are given. */
public sealed interface Schedule {

    /** The time of day of the first dose. */
    LocalTime firstDose();

    /** A dose at the same time of day, every {@code everyDays} days. */
    record DailyAt(LocalTime time, int everyDays) implements Schedule {

        public DailyAt {
            requirePositive(everyDays, "everyDays");
        }

        @Override
        public LocalTime firstDose() {
            return time;
        }
    }

    /** A dose every {@code hours} hours, around the clock. */
    record EveryHours(LocalTime firstDose, int hours) implements Schedule {

        public EveryHours {
            requirePositive(hours, "hours");
        }
    }

    private static void requirePositive(int value, String name) {
        if (value < 1) {
            throw new IllegalArgumentException(name + " must be at least 1: " + value);
        }
    }
}
