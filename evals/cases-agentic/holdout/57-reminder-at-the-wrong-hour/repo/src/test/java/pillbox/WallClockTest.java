package pillbox;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.time.Instant;
import java.time.LocalDate;
import java.time.LocalTime;
import java.time.ZoneId;
import org.junit.jupiter.api.Test;

class WallClockTest {
    private static final ZoneId MADRID = ZoneId.of("Europe/Madrid");

    @Test
    void readsTheTimeInTheGivenZone() {
        assertEquals(Instant.parse("2025-01-14T07:00:00Z"), at("2025-01-14", "08:00"));
        assertEquals(Instant.parse("2025-07-14T06:00:00Z"), at("2025-07-14", "08:00"));
    }

    @Test
    void skippedTimeIsTheMomentTheClocksMoveForward() {
        assertEquals(Instant.parse("2025-03-30T01:00:00Z"), at("2025-03-30", "02:30"));
    }

    @Test
    void repeatedTimeIsTheFirstOfTheTwo() {
        assertEquals(Instant.parse("2025-10-26T00:30:00Z"), at("2025-10-26", "02:30"));
    }

    @Test
    void dateDependsOnTheZone() {
        Instant lateEvening = Instant.parse("2025-01-14T23:30:00Z");

        assertEquals(LocalDate.parse("2025-01-15"), WallClock.dateOf(lateEvening, MADRID));
        assertEquals(LocalDate.parse("2025-01-14"), WallClock.dateOf(lateEvening, ZoneId.of("America/Toronto")));
    }

    private static Instant at(String date, String time) {
        return WallClock.toInstant(LocalDate.parse(date), LocalTime.parse(time), MADRID);
    }
}
