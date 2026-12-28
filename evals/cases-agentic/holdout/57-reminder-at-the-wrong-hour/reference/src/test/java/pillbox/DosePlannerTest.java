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

    @Test
    void dailyDosesKeepTheirTimeWhenTheClocksChange() {
        Course spring = daily("Europe/Madrid", "2025-03-28", "08:00");
        Course autumn = daily("Australia/Melbourne", "2025-04-04", "08:00");

        assertEquals(dose("2025-03-30T06:00:00Z"), planner.nextDose(spring, Instant.parse("2025-03-29T07:00:00Z")));
        assertEquals(dose("2025-04-05T22:00:00Z"), planner.nextDose(autumn, Instant.parse("2025-04-04T21:00:00Z")));
    }

    @Test
    void dailyDosesReturnToTheirTimeAfterAReminderThatWasOff() {
        Course late = daily("Europe/Madrid", "2025-03-28", "08:00");
        Course early = daily("Australia/Melbourne", "2025-04-04", "08:00");
        Course lateAfterMidnight = daily("Europe/Madrid", "2025-03-28", "23:30");

        assertEquals(dose("2025-04-02T06:00:00Z"), planner.nextDose(late, Instant.parse("2025-04-01T07:00:00Z")));
        assertEquals(dose("2025-04-08T22:00:00Z"), planner.nextDose(early, Instant.parse("2025-04-07T21:00:00Z")));
        assertEquals(
                dose("2025-04-02T21:30:00Z"),
                planner.nextDose(lateAfterMidnight, Instant.parse("2025-04-01T22:30:00Z")));
    }

    @Test
    void skippedTimeOnlyMovesTheDoseOfThatNight() {
        Course course = daily("Europe/Madrid", "2025-03-28", "02:30");

        assertEquals(dose("2025-03-30T01:00:00Z"), planner.nextDose(course, Instant.parse("2025-03-29T01:30:00Z")));
        assertEquals(dose("2025-03-31T00:30:00Z"), planner.nextDose(course, Instant.parse("2025-03-30T01:00:00Z")));
    }

    @Test
    void hourlyDosesKeepTheirDistanceWhenTheClocksChange() {
        Course course = course("Europe/Madrid", "2025-03-28", new Schedule.EveryHours(LocalTime.of(6, 0), 8));

        assertEquals(dose("2025-03-30T05:00:00Z"), planner.nextDose(course, Instant.parse("2025-03-29T21:00:00Z")));
    }

    private static Optional<Instant> dose(String instant) {
        return Optional.of(Instant.parse(instant));
    }

    private static Course daily(int everyDays) {
        return course(new Schedule.DailyAt(LocalTime.of(8, 0), everyDays));
    }

    private static Course daily(String zone, String firstDay, String time) {
        return course(zone, firstDay, new Schedule.DailyAt(LocalTime.parse(time), 1));
    }

    private static Course course(String zone, String firstDay, Schedule schedule) {
        Owner owner = new Owner("Noor", "+00 555 0103", ZoneId.of(zone));
        LocalDate start = LocalDate.parse(firstDay);
        return new Course("c-3", owner, "Olive", "eye drops", start, start.plusDays(10), schedule);
    }

    private static Course course(Schedule schedule) {
        Owner owner = new Owner("Ines", "+34 555 0101", ZoneId.of("Europe/Madrid"));
        return new Course(
                "c-1", owner, "Miso", "thyroid tablet", LocalDate.of(2025, 1, 14), LocalDate.of(2025, 1, 20), schedule);
    }
}
