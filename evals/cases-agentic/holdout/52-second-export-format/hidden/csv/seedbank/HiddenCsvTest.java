package seedbank;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.io.IOException;
import java.math.BigDecimal;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.LocalDate;
import java.util.List;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

class HiddenCsvTest {
    private static final List<Accession> ACCESSIONS = List.of(
            new Accession(
                    "SB-0102",
                    "Papaver rhoeas",
                    "The \"red\" one",
                    LocalDate.of(2023, 4, 7),
                    "+-10 m; gate",
                    1212,
                    new BigDecimal("87.5"),
                    14000,
                    Status.AVAILABLE,
                    "=Two\tpackets.\n\nC:\\new "),
            new Accession("SB-0097", "Briza media", null, null, "", null, null, 0, Status.EXHAUSTED, ""),
            new Accession("SB-0061", "Bromus secalinus", null, null, null, null, null, 3, Status.WITHDRAWN, null));
    private static final String HEADER =
            "\uFEFFcode;species;common_name;collected_on;locality;altitude_m;germination_pct;seeds;status;notes\r\n";
    private static final String BRIZA = "SB-0097;Briza media;;;;;;0;exhausted;\r\n";
    private static final String CSV = HEADER
            + BRIZA
            + "SB-0102;Papaver rhoeas;\"The \"\"red\"\" one\";07.04.2023;\"'+-10 m; gate\";1212;87,5;14000;available;"
            + "'=Two packets. C:\\new\r\n";

    @TempDir
    Path directory;

    @Test
    void csvIsUnchangedByteForByte() {
        assertEquals(CSV, HiddenRun.of(ACCESSIONS, "export").out());
        assertEquals(HEADER + BRIZA, HiddenRun.of(ACCESSIONS, "export", "--status", "exhausted").out());
    }

    @Test
    void csvFileIsUnchanged() throws IOException {
        Path file = directory.resolve("export.csv");

        assertEquals(0, HiddenRun.of(ACCESSIONS, "export", "--out", file.toString()).exitCode());

        assertEquals(CSV, Files.readString(file));
    }

    @Test
    void labelIsUnchanged() {
        assertEquals(
                "SB-0102  Papaver rhoeas\nCollected: 07.04.2023\nLocality:  +-10 m; gate\nSeeds:     14000\n",
                HiddenRun.of(ACCESSIONS, "label", "SB-0102").out());
        assertEquals(
                "SB-0097  Briza media\nCollected: not recorded\nLocality:  not recorded\nSeeds:     0\n",
                HiddenRun.of(ACCESSIONS, "label", "SB-0097").out());
    }
}
