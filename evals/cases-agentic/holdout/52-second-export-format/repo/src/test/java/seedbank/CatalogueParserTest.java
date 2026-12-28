package seedbank;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertThrows;

import java.math.BigDecimal;
import java.time.LocalDate;
import org.junit.jupiter.api.Test;

class CatalogueParserTest {
    private final CatalogueParser parser = new CatalogueParser();

    @Test
    void readsEveryField() {
        Accession accession = only(
                """
                [SB-0102]
                species = Papaver rhoeas
                common name = Corn poppy
                collected = 2023-07-14
                locality = Field margin
                altitude = 212
                germination = 87.5
                seeds = 1400
                status = available
                notes = Two packets.\\nOne\\tis damp, see C:\\\\scans
                """);

        assertEquals(
                new Accession(
                        "SB-0102",
                        "Papaver rhoeas",
                        "Corn poppy",
                        LocalDate.of(2023, 7, 14),
                        "Field margin",
                        212,
                        new BigDecimal("87.5"),
                        1400,
                        Status.AVAILABLE,
                        "Two packets.\nOne\tis damp, see C:\\scans"),
                accession);
    }

    @Test
    void tellsBlankFromNotRecorded() {
        Accession accession = only(
                """
                [SB-0110]
                species = Gentiana cruciata
                seeds = 85
                status = available
                notes =
                """);

        assertEquals("", accession.notes());
        assertNull(accession.locality());
        assertNull(accession.collectedOn());
    }

    @Test
    void rejectsBrokenBlocks() {
        assertBroken("SB-0110 has no seeds", "[SB-0110]\nspecies = Gentiana cruciata\nstatus = available\n");
        assertBroken(
                "SB-0110 has an invalid value for seeds: many",
                "[SB-0110]\nspecies = Gentiana cruciata\nseeds = many\nstatus = available\n");
        assertBroken("Unexpected line in the catalogue: colour = blue", "[SB-0110]\ncolour = blue\n");
    }

    private Accession only(String text) {
        return parser.parse(text).all().get(0);
    }

    private void assertBroken(String message, String text) {
        assertEquals(message, assertThrows(CatalogueException.class, () -> parser.parse(text)).getMessage());
    }
}
