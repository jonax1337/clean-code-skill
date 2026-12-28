package seedbank;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.math.BigDecimal;
import java.time.LocalDate;
import java.util.List;
import org.junit.jupiter.api.Test;

class HiddenRowsTest {
    private static final Accession POPPY = new Accession(
            "SB-0102",
            "Papaver rhoeas",
            "Corn poppy",
            LocalDate.of(2023, 4, 7),
            "Feldrain, Nähe Mühle",
            1212,
            new BigDecimal("87.5"),
            14000,
            Status.AVAILABLE,
            "Two packets.");

    @Test
    void everyColumnArrivesInTheOrderAndTypeOfTheTable() {
        List<List<String>> rows = HiddenRun.load(POPPY);

        assertEquals(1, rows.size());
        List<String> row = rows.get(0);
        assertEquals("SB-0102", row.get(0));
        assertEquals("Papaver rhoeas", row.get(1));
        assertEquals("Corn poppy", row.get(2));
        assertEquals(LocalDate.of(2023, 4, 7), HiddenRun.date(row.get(3)));
        assertEquals("Feldrain, Nähe Mühle", row.get(4));
        HiddenRun.assertNumber("1212", row.get(5));
        HiddenRun.assertNumber("87.5", row.get(6));
        HiddenRun.assertNumber("14000", row.get(7));
        assertEquals("available", row.get(8));
        assertEquals("Two packets.", row.get(9));
    }

    @Test
    void sameAccessionsInTheSameOrderAsTheCsv() {
        List<List<String>> rows = HiddenRun.load(
                POPPY, plain("SB-0061", Status.WITHDRAWN), plain("SB-0110", Status.AVAILABLE), plain("SB-0097", Status.EXHAUSTED));

        assertEquals(List.of("SB-0097", "SB-0102", "SB-0110"), rows.stream().map(row -> row.get(0)).toList());
        assertEquals("exhausted", rows.get(0).get(8));
    }

    private static Accession plain(String code, Status status) {
        return new Accession(code, "Briza media", null, null, null, null, null, 12, status, null);
    }
}
