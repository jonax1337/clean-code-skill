package pillbox;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.time.Instant;
import java.time.LocalDate;
import java.time.LocalTime;
import java.time.ZoneId;
import java.util.Optional;
import org.junit.jupiter.api.Test;

class RefillPlannerTest {
    private final RefillPlanner planner = new RefillPlanner();

    @Test
    void isDueThreeDaysBeforeTheLastDay() {
        Optional<Instant> due = planner.refillReminder(course("2025-01-14", "2025-01-24"));

        assertEquals(Optional.of(Instant.parse("2025-01-21T15:00:00Z")), due);
    }

    @Test
    void shortCoursesHaveNone() {
        assertEquals(Optional.empty(), planner.refillReminder(course("2025-01-14", "2025-01-16")));
    }

    @Test
    void canFallOnTheFirstDay() {
        Optional<Instant> due = planner.refillReminder(course("2025-01-14", "2025-01-17"));

        assertEquals(Optional.of(Instant.parse("2025-01-14T15:00:00Z")), due);
    }

    @Test
    void isAtTheSameTimeWhenTheClocksChangeBeforeTheLastDay() {
        Optional<Instant> due = planner.refillReminder(course("2025-03-01", "2025-03-10"));

        assertEquals(Optional.of(Instant.parse("2025-03-07T15:00:00Z")), due);
    }

    private static Course course(String firstDay, String lastDay) {
        Owner owner = new Owner("Sam", "+1 555 0102", ZoneId.of("America/Toronto"));
        Schedule schedule = new Schedule.DailyAt(LocalTime.of(8, 0), 1);
        return new Course(
                "c-2", owner, "Rufus", "heart tablet", LocalDate.parse(firstDay), LocalDate.parse(lastDay), schedule);
    }
}
