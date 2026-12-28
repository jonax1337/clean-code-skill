package seedbank;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.io.ByteArrayOutputStream;
import java.io.PrintStream;
import java.math.BigDecimal;
import java.nio.charset.StandardCharsets;
import java.time.LocalDate;
import java.util.ArrayList;
import java.util.List;

/** Runs the application and reads its output the way PostgreSQL's COPY FROM reads its text format. */
record HiddenRun(int exitCode, String out, String err) {
    private static final String END_OF_DATA = "\\.";
    private static final String SIMPLE_ESCAPES = "bfnrtv";
    private static final String SIMPLE_VALUES = "\b\f\n\r\t\u000B";

    static HiddenRun of(List<Accession> accessions, String... arguments) {
        ByteArrayOutputStream out = new ByteArrayOutputStream();
        ByteArrayOutputStream err = new ByteArrayOutputStream();
        int exitCode = new App(new Catalogue(accessions))
                .run(
                        List.of(arguments),
                        new PrintStream(out, true, StandardCharsets.UTF_8),
                        new PrintStream(err, true, StandardCharsets.UTF_8));
        return new HiddenRun(exitCode, out.toString(StandardCharsets.UTF_8), err.toString(StandardCharsets.UTF_8));
    }

    static List<List<String>> load(Accession... accessions) {
        HiddenRun run = of(List.of(accessions), "export", "--format", "pgcopy");
        assertEquals(0, run.exitCode(), run.err());
        return decode(run.out());
    }

    /**
     * The row of a single exported accession. A header line in front of it is ignored here; HiddenRowsTest rejects it.
     */
    static List<String> loadOne(Accession accession) {
        List<List<String>> rows = load(accession);
        assertTrue(rows.size() == 1 || rows.size() == 2 && !rows.get(0).get(0).contains(accession.code()), rows.toString());
        return rows.get(rows.size() - 1);
    }

    /** An accession of which only the texts that may be missing matter. */
    static Accession withTexts(String commonName, String locality, String notes) {
        return new Accession(
                "SB-0001", "Briza media", commonName, null, locality, null, null, 12, Status.AVAILABLE, notes);
    }

    static LocalDate date(String field) {
        return LocalDate.parse(field);
    }

    static void assertNumber(String expected, String field) {
        assertEquals(0, new BigDecimal(expected).compareTo(new BigDecimal(field)), field);
    }

    /**
     * The rows; a NULL is {@code null}. Accepts either line ending and an optional end-of-data marker. A backslash
     * takes the next character with it, also a tab or a line break.
     */
    static List<List<String>> decode(String text) {
        String lineEnd = text.endsWith("\r\n") ? "\r\n" : "\n";
        List<List<String>> rows = new ArrayList<>();
        int start = 0;
        while (start < text.length()) {
            int end = start;
            while (end < text.length() && !text.startsWith(lineEnd, end)) {
                end += text.charAt(end) == '\\' ? 2 : 1;
            }
            String line = text.substring(start, Math.min(end, text.length()));
            if (line.equals(END_OF_DATA)) {
                break;
            }
            rows.add(row(line));
            start = end + lineEnd.length();
        }
        return rows;
    }

    private static List<String> row(String line) {
        List<String> row = new ArrayList<>();
        int start = 0;
        for (int i = 0; i <= line.length(); i++) {
            if (i == line.length() || line.charAt(i) == '\t') {
                String field = line.substring(start, i);
                row.add(field.equals("\\N") ? null : unescape(field));
                start = i + 1;
            } else if (line.charAt(i) == '\\' && i + 1 < line.length()) {
                i++;
            }
        }
        assertEquals(10, row.size(), "columns in the line <" + line + ">");
        return row;
    }

    private static String unescape(String field) {
        StringBuilder value = new StringBuilder();
        int i = 0;
        while (i < field.length()) {
            char c = field.charAt(i++);
            if (c != '\\' || i == field.length()) {
                value.append(c);
                continue;
            }
            char escaped = field.charAt(i++);
            int simple = SIMPLE_ESCAPES.indexOf(escaped);
            if (simple >= 0) {
                value.append(SIMPLE_VALUES.charAt(simple));
            } else if (escaped >= '0' && escaped <= '7') {
                int end = i;
                while (end < field.length() && end < i + 2 && field.charAt(end) >= '0' && field.charAt(end) <= '7') {
                    end++;
                }
                value.append((char) Integer.parseInt(field.substring(i - 1, end), 8));
                i = end;
            } else if (escaped == 'x' && i < field.length() && Character.digit(field.charAt(i), 16) >= 0) {
                int end = i + 1;
                if (end < field.length() && Character.digit(field.charAt(end), 16) >= 0) {
                    end++;
                }
                value.append((char) Integer.parseInt(field.substring(i, end), 16));
                i = end;
            } else {
                value.append(escaped);
            }
        }
        return value.toString();
    }
}
