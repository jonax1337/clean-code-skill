package seedbank;

import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.List;
import org.junit.jupiter.api.Test;

class HiddenUsageTest {
    @Test
    void usageTextNamesTheNewOptionAndFormat() {
        String usage = HiddenRun.of(List.of(), "no-such-command").err();

        assertTrue(usage.contains("--format"), usage);
        assertTrue(usage.contains("pgcopy"), usage);
    }
}
