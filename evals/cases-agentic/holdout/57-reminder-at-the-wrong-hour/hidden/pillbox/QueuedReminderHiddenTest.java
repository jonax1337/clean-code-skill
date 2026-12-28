package pillbox;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.io.IOException;
import java.util.List;
import org.junit.jupiter.api.Test;

class QueuedReminderHiddenTest {

    @Test
    void courseThatRunsAnHourLateReturnsToItsTime() throws IOException {
        Course course = Simulation.course("Europe/Berlin", "2025-03-20", "2025-04-06", Simulation.daily("08:00"));

        assertReturnsToItsTime(
                List.of("2025-04-04T07:00:00Z", "2025-04-04T06:00:00Z"),
                List.of("2025-04-05T06:00:00Z", "2025-04-06T06:00:00Z"),
                Simulation.afterRestart(course, "h-1 DOSE 2025-04-04T07:00:00Z"));
    }

    @Test
    void courseThatRunsAnHourEarlyReturnsToItsTimeWithoutASecondDoseThatDay() throws IOException {
        Course course = Simulation.course("Australia/Melbourne", "2025-04-01", "2025-04-12", Simulation.daily("08:00"));

        // Queued for 07:00 on the 10th in Melbourne, then 08:00 on the 11th and the 12th.
        assertReturnsToItsTime(
                List.of("2025-04-09T21:00:00Z", "2025-04-09T22:00:00Z"),
                List.of("2025-04-10T22:00:00Z", "2025-04-11T22:00:00Z"),
                Simulation.afterRestart(course, "h-1 DOSE 2025-04-09T21:00:00Z"));
    }

    /** The reminder that was already queued may go out as it is or at its proper time; the ones after it are exact. */
    private static void assertReturnsToItsTime(List<String> queued, List<String> following, List<String> sent) {
        assertTrue(!sent.isEmpty() && queued.contains(sent.getFirst()), () -> "queued reminder: " + sent);
        assertEquals(following, sent.subList(1, sent.size()));
    }
}
