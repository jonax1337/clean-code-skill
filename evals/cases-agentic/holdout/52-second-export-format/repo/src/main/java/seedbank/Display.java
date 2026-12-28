package seedbank;

import java.math.BigDecimal;
import java.time.LocalDate;
import java.time.format.DateTimeFormatter;

/** How values are written for the curators. A value that has not been recorded is shown as nothing. */
final class Display {
    private static final DateTimeFormatter DATE = DateTimeFormatter.ofPattern("dd.MM.uuuu");

    private Display() {}

    static String date(LocalDate date) {
        return date == null ? "" : date.format(DATE);
    }

    static String number(Integer number) {
        return number == null ? "" : number.toString();
    }

    static String decimal(BigDecimal decimal) {
        return decimal == null ? "" : decimal.toPlainString().replace('.', ',');
    }

    static String text(String text) {
        return text == null ? "" : text;
    }

    /** The text with line breaks, tabs and repeated spaces turned into single spaces. */
    static String singleLine(String text) {
        return text(text).replaceAll("\\s+", " ").strip();
    }
}
