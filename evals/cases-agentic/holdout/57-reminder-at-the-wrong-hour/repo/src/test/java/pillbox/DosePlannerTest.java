package pillbox;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.time.Instant;
import java.time.LocalDate;
import java.time.LocalTime;
import java.time.ZoneId;
import java.util.Optional;
import org.junit.jupiter.api.Test;

class DosePlannerTest {
    private final DosePlanner planner = new DosePlanner();

    @Test
    void firstDoseIsAtTheOwnersTimeOfDay() {
        assertEquals(Instant.parse("2025-01-14T07:00:00Z"), planner.firstDose(daily(1)));
    }

    @Test
    void dailyDosesAreADayApart() {
        assertEquals(dose("2025-01-15T07:00:00Z"), planner.nextDose(daily(1), Instant.parse("2025-01-14T07:00:00Z")));
    }

    @Test
    void dosesCanBeSeveralDaysApart() {
        assertEquals(dose("2025-01-17T07:00:00Z"), planner.nextDose(daily(3), Instant.parse("2025-01-14T07:00:00Z")));
    }

    @Test
    void hourlyDosesGoAroundTheClock() {
        Course course = course(new Schedule.EveryHours(LocalTime.of(6, 0), 8));

        assertEquals(Instant.parse("2025-01-14T05:00:00Z"), planner.firstDose(course));
        assertEquals(dose("2025-01-14T13:00:00Z"), planner.nextDose(course, Instant.parse("2025-01-14T05:00:00Z")));
        assertEquals(dose("2025-01-15T05:00:00Z"), planner.nextDose(course, Instant.parse("2025-01-14T21:00:00Z")));
    }

    @Test
    void noDoseAfterTheLastDay() {
        assertEquals(Optional.empty(), planner.nextDose(daily(1), Instant.parse("2025-01-20T07:00:00Z")));
        assertEquals(Optional.empty(), planner.nextDose(daily(3), Instant.parse("2025-01-20T07:00:00Z")));
    }

    private static Optional<Instant> dose(String instant) {
        return Optional.of(Instant.parse(instant));
    }

    private static Course daily(int everyDays) {
        return course(new Schedule.DailyAt(LocalTime.of(8, 0), everyDays));
    }

    private static Course course(Schedule schedule) {
        Owner owner = new Owner("Ines", "+34 555 0101", ZoneId.of("Europe/Madrid"));
        return new Course(
                "c-1", owner, "Miso", "thyroid tablet", LocalDate.of(2025, 1, 14), LocalDate.of(2025, 1, 20), schedule);
    }
}
