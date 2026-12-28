package pillbox;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.List;
import org.junit.jupiter.api.Test;

class ClockChangeNightHiddenTest {

    @Test
    void skippedTimeIsSentWhenTheClocksMoveAndReturnsToNormal() {
        assertEquals(
                List.of("2025-03-29T01:30:00Z", "2025-03-30T01:00:00Z", "2025-03-31T00:30:00Z", "2025-04-01T00:30:00Z"),
                Simulation.doses(Simulation.course("Europe/Berlin", "2025-03-29", "2025-04-01", Simulation.daily("02:30"))));
    }

    @Test
    void repeatedTimeIsSentOnceTheFirstTime() {
        assertEquals(
                List.of("2025-10-25T00:30:00Z", "2025-10-26T00:30:00Z", "2025-10-27T01:30:00Z"),
                Simulation.doses(Simulation.course("Europe/Berlin", "2025-10-25", "2025-10-27", Simulation.daily("02:30"))));
    }
}
