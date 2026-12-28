package seedbank;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.time.LocalDate;
import java.util.List;
import org.junit.jupiter.api.Test;

class HiddenExplicitCsvTest {
    @Test
    void askingForCsvGivesTheDefaultExport() {
        List<Accession> accessions = List.of(new Accession(
                "SB-0102",
                "Papaver rhoeas",
                null,
                LocalDate.of(2023, 4, 7),
                "=gate",
                null,
                null,
                12,
                Status.AVAILABLE,
                "one\ntwo"));

        HiddenRun explicit = HiddenRun.of(accessions, "export", "--format", "csv");

        assertEquals(0, explicit.exitCode(), explicit.err());
        assertEquals(HiddenRun.of(accessions, "export").out(), explicit.out());
    }
}
