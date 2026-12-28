package pillbox;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.time.LocalTime;
import java.util.List;
import org.junit.jupiter.api.Test;

class HourlyDoseHiddenTest {

    @Test
    void eightHoursStayEightHoursWhenClocksGoForward() {
        assertEquals(
                List.of("2025-03-29T05:00:00Z", "2025-03-29T13:00:00Z", "2025-03-29T21:00:00Z",
                        "2025-03-30T05:00:00Z", "2025-03-30T13:00:00Z", "2025-03-30T21:00:00Z"),
                Simulation.doses(Simulation.course(
                        "Europe/Berlin", "2025-03-29", "2025-03-30", new Schedule.EveryHours(LocalTime.of(6, 0), 8))));
    }

    @Test
    void twentyFourHoursStayTwentyFourHoursWhenClocksGoBack() {
        assertEquals(
                List.of("2025-10-25T04:00:00Z", "2025-10-26T04:00:00Z", "2025-10-27T04:00:00Z"),
                Simulation.doses(Simulation.course(
                        "Europe/Berlin", "2025-10-25", "2025-10-27", new Schedule.EveryHours(LocalTime.of(6, 0), 24))));
    }
}
