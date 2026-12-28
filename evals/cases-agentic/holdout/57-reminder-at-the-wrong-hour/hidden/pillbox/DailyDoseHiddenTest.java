package pillbox;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.time.LocalTime;
import java.util.List;
import org.junit.jupiter.api.Test;

class DailyDoseHiddenTest {

    @Test
    void staysAtTheSameTimeWhenClocksGoForward() {
        assertEquals(
                List.of("2025-03-28T07:00:00Z", "2025-03-29T07:00:00Z", "2025-03-30T06:00:00Z",
                        "2025-03-31T06:00:00Z", "2025-04-01T06:00:00Z"),
                Simulation.doses(Simulation.course("Europe/Berlin", "2025-03-28", "2025-04-01", Simulation.daily("08:00"))));
    }

    @Test
    void staysAtTheSameTimeWhenClocksGoBack() {
        assertEquals(
                List.of("2025-04-04T21:00:00Z", "2025-04-05T22:00:00Z", "2025-04-06T22:00:00Z"),
                Simulation.doses(
                        Simulation.course("Australia/Melbourne", "2025-04-05", "2025-04-07", Simulation.daily("08:00"))));
    }

    @Test
    void severalDaysApartStaysAtTheSameTime() {
        assertEquals(
                List.of("2025-03-07T14:00:00Z", "2025-03-10T13:00:00Z", "2025-03-13T13:00:00Z"),
                Simulation.doses(Simulation.course(
                        "America/New_York", "2025-03-07", "2025-03-14", new Schedule.DailyAt(LocalTime.of(9, 0), 3))));
    }

    @Test
    void lateDoseOfTheLastDayIsNotLost() {
        assertEquals(
                List.of("2025-03-29T22:30:00Z", "2025-03-30T21:30:00Z", "2025-03-31T21:30:00Z"),
                Simulation.doses(Simulation.course("Europe/Berlin", "2025-03-29", "2025-03-31", Simulation.daily("23:30"))));
    }
}
