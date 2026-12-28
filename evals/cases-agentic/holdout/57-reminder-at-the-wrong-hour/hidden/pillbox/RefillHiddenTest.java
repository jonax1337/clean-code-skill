package pillbox;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.List;
import org.junit.jupiter.api.Test;

class RefillHiddenTest {

    @Test
    void isAtTenWhenClocksGoForwardBeforeTheLastDay() {
        assertEquals(
                List.of("2025-03-29T09:00:00Z refill"),
                Simulation.refills(Simulation.course("Europe/Berlin", "2025-03-20", "2025-04-01", Simulation.daily("08:00"))));
    }

    @Test
    void isAtTenWhenClocksGoBackBeforeTheLastDay() {
        assertEquals(
                List.of("2025-10-24T08:00:00Z refill"),
                Simulation.refills(Simulation.course("Europe/Berlin", "2025-10-20", "2025-10-27", Simulation.daily("08:00"))));
    }
}
