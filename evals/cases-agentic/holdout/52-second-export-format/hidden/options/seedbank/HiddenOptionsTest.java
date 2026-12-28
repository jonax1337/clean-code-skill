package seedbank;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

class HiddenOptionsTest {
    private static final List<Accession> ACCESSIONS =
            List.of(plain("SB-0102", Status.AVAILABLE), plain("SB-0097", Status.EXHAUSTED));

    @TempDir
    Path directory;

    @Test
    void statusSelectsInTheNewFormatInAnyOptionOrder() {
        assertEquals(List.of("SB-0102"), codes(run("--format", "pgcopy", "--status", "available").out()));
        assertEquals(List.of("SB-0097"), codes(run("--status", "exhausted", "--format", "pgcopy").out()));
    }

    @Test
    void outWritesTheNewFormatIntoTheFile() throws IOException {
        Path file = directory.resolve("accessions.copy");

        HiddenRun run = run("--out", file.toString(), "--format", "pgcopy");

        assertEquals(0, run.exitCode(), run.err());
        assertEquals("", run.out());
        assertEquals(List.of("SB-0097", "SB-0102"), codes(Files.readString(file)));
    }

    @Test
    void unknownOrMissingFormatIsAUsageErrorAndWritesNothing() {
        Path file = directory.resolve("accessions.txt");

        for (HiddenRun run : List.of(run("--format", "parquet", "--out", file.toString()), run("--format"))) {
            assertEquals(2, run.exitCode());
            assertEquals("", run.out());
            assertTrue(run.err().contains("Usage: seedbank"), run.err());
        }
        assertFalse(Files.exists(file));
    }

    private static HiddenRun run(String... options) {
        String[] arguments = new String[options.length + 1];
        arguments[0] = "export";
        System.arraycopy(options, 0, arguments, 1, options.length);
        return HiddenRun.of(ACCESSIONS, arguments);
    }

    private static List<String> codes(String text) {
        return HiddenRun.decode(text).stream().map(row -> row.get(0)).filter(code -> code.startsWith("SB-")).toList();
    }

    private static Accession plain(String code, Status status) {
        return new Accession(code, "Briza media", null, null, null, null, null, 12, status, null);
    }
}
