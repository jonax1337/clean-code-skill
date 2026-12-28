package seedbank;

import java.util.List;
import java.util.stream.Collectors;

/** Writes a table as CSV for the curators' spreadsheet. */
public class CsvWriter {
    private static final String BYTE_ORDER_MARK = "\uFEFF";
    private static final String SEPARATOR = ";";
    private static final String LINE_END = "\r\n";
    private static final String FORMULA_STARTS = "=+-@";

    public String write(AccessionTable table) {
        StringBuilder csv = new StringBuilder(BYTE_ORDER_MARK);
        csv.append(line(table.header()));
        table.rows().forEach(row -> csv.append(line(row)));
        return csv.toString();
    }

    private static String line(List<String> cells) {
        return cells.stream().map(CsvWriter::cell).collect(Collectors.joining(SEPARATOR, "", LINE_END));
    }

    private static String cell(String value) {
        String safe = startsFormula(value) ? "'" + value : value;
        if (safe.contains(SEPARATOR) || safe.contains("\"") || safe.contains("\n") || safe.contains("\r")) {
            return "\"" + safe.replace("\"", "\"\"") + "\"";
        }
        return safe;
    }

    private static boolean startsFormula(String value) {
        return !value.isEmpty() && FORMULA_STARTS.indexOf(value.charAt(0)) >= 0;
    }
}
