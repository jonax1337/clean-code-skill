package seedbank;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.List;
import org.junit.jupiter.api.Test;

class HiddenSpecialCharactersTest {
    @Test
    void lineBreaksAndTabsSurvive() {
        assertSurvives("Two packets.\nSecond one:\tdamp.\n\nDry it.");
    }

    @Test
    void backslashesSurvive() {
        assertSurvives("C:\\new\\table\\scans\\");
        assertSurvives("a literal \\n and \\t");
        assertSurvives("\\N");
        assertSurvives("\\.");
    }

    @Test
    void charactersThatOnlyMatterInCsvAreLeftAlone() {
        assertSurvives("Old mill; the \"wet\" meadow, 'north' side");
        assertSurvives("\"quoted\"");
    }

    @Test
    void textThatLooksLikeAFormulaIsLeftAlone() {
        assertSurvives("=A1");
        assertSurvives("+-10 m from the gate");
        assertSurvives("-");
        assertSurvives("@gate");
    }

    private static void assertSurvives(String text) {
        List<String> row = HiddenRun.loadOne(HiddenRun.withTexts(text, text, text));

        assertEquals(text, row.get(2), "common_name");
        assertEquals(text, row.get(4), "locality");
        assertEquals(text, row.get(9), "notes");
    }
}
