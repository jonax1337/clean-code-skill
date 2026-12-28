package seedbank;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

class ExportCommandTest {
    private static final String CATALOGUE =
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
            notes = Two packets.\\nSecond one is damp.

            [SB-0097]
            species = Agrostemma githago
            seeds = 0
            status = exhausted

            [SB-0061]
            species = Bromus secalinus
            seeds = 300
            status = withdrawn
            """;
    private static final String HEADER =
            "\uFEFFcode;species;common_name;collected_on;locality;altitude_m;germination_pct;seeds;status;notes\r\n";
    private static final String POPPY =
            "SB-0102;Papaver rhoeas;Corn poppy;14.07.2023;Field margin;212;87,5;1400;available;"
                    + "Two packets. Second one is damp.\r\n";
    private static final String CORNCOCKLE = "SB-0097;Agrostemma githago;;;;;;0;exhausted;\r\n";

    @TempDir
    Path directory;

    @Test
    void exportsAccessionsOrderedByCodeWithoutWithdrawnOnes() {
        CommandLine result = CommandLine.run(CATALOGUE, "export");

        assertEquals(App.OK, result.exitCode());
        assertEquals(HEADER + CORNCOCKLE + POPPY, result.out());
    }

    @Test
    void exportsOneStatus() {
        assertEquals(HEADER + POPPY, CommandLine.run(CATALOGUE, "export", "--status", "available").out());
        assertEquals(HEADER + CORNCOCKLE, CommandLine.run(CATALOGUE, "export", "--status", "exhausted").out());
    }

    @Test
    void writesIntoFile() throws IOException {
        Path file = directory.resolve("accessions.csv");

        CommandLine result = CommandLine.run(CATALOGUE, "export", "--out", file.toString());

        assertEquals("", result.out());
        assertEquals(HEADER + CORNCOCKLE + POPPY, Files.readString(file));
    }

    @Test
    void rejectsWrongOptions() {
        assertUsageError("Unknown option: --colour", "export", "--colour");
        assertUsageError("--status needs a value", "export", "--status");
        assertUsageError("Unknown status: withdrawn", "export", "--status", "withdrawn");
    }

    private static void assertUsageError(String message, String... arguments) {
        CommandLine result = CommandLine.run(CATALOGUE, arguments);

        assertEquals(App.USAGE_ERROR, result.exitCode());
        assertEquals("", result.out());
        assertTrue(result.err().startsWith(message), result.err());
    }
}
