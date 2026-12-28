package seedbank;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.Test;

class AppTest {
    private static final String CATALOGUE =
            """
            [SB-0102]
            species = Papaver rhoeas
            collected = 2023-07-14
            seeds = 1400
            status = available

            [SB-0061]
            species = Bromus secalinus
            seeds = 300
            status = withdrawn
            """;

    @Test
    void listShowsAccessionsWithoutWithdrawnOnes() {
        CommandLine result = CommandLine.run(CATALOGUE, "list");

        assertEquals(App.OK, result.exitCode());
        assertEquals("SB-0102  Papaver rhoeas  1400\n", result.out());
    }

    @Test
    void labelSaysWhatHasNotBeenRecorded() {
        CommandLine result = CommandLine.run(CATALOGUE, "label", "SB-0102");

        assertEquals(
                """
                SB-0102  Papaver rhoeas
                Collected: 14.07.2023
                Locality:  not recorded
                Seeds:     1400
                """,
                result.out());
    }

    @Test
    void withdrawnAccessionHasNoLabel() {
        assertUsageError(CommandLine.run(CATALOGUE, "label", "SB-0061"), "Unknown accession: SB-0061");
    }

    @Test
    void wrongCommandLinesAreUsageErrors() {
        assertUsageError(CommandLine.run(CATALOGUE), "No command given");
        assertUsageError(CommandLine.run(CATALOGUE, "print"), "Unknown command: print");
        assertUsageError(CommandLine.run(CATALOGUE, "list", "--all"), "list takes no options");
    }

    private static void assertUsageError(CommandLine result, String message) {
        assertEquals(App.USAGE_ERROR, result.exitCode());
        assertEquals("", result.out());
        assertTrue(result.err().startsWith(message), result.err());
        assertTrue(result.err().contains("Usage: seedbank"), result.err());
    }
}
