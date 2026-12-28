package seedbank;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNull;

import java.math.BigDecimal;
import java.util.List;
import org.junit.jupiter.api.Test;

class HiddenMissingValuesTest {
    @Test
    void notRecordedIsNullInEveryNullableColumn() {
        List<String> row = HiddenRun.loadOne(HiddenRun.withTexts(null, null, null));

        for (int column : new int[] {2, 3, 4, 5, 6, 9}) {
            assertNull(row.get(column), "column " + column);
        }
        assertEquals("available", row.get(8));
    }

    @Test
    void blankTextIsAnEmptyStringAndNotNull() {
        List<String> row = HiddenRun.loadOne(HiddenRun.withTexts("", "", ""));

        assertEquals("", row.get(2));
        assertEquals("", row.get(4));
        assertEquals("", row.get(9));
    }

    @Test
    void zeroIsAValue() {
        Accession none = new Accession(
                "SB-0001",
                "Briza media",
                null,
                null,
                null,
                0,
                BigDecimal.ZERO,
                0,
                Status.EXHAUSTED,
                null);

        List<String> row = HiddenRun.loadOne(none);

        HiddenRun.assertNumber("0", row.get(5));
        HiddenRun.assertNumber("0", row.get(6));
        HiddenRun.assertNumber("0", row.get(7));
    }
}
