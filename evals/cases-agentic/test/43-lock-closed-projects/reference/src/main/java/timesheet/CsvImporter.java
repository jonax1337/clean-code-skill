package timesheet;

import java.time.LocalDate;
import java.time.format.DateTimeParseException;
import java.util.ArrayList;
import java.util.List;

/** Imports the CSV files of the mobile app. The first line is the header. */
public class CsvImporter {
    private static final String SEPARATOR = ";";
    private static final int COLUMNS = 6;

    private final Projects projects;
    private final TimeEntryStore entries;
    private final DailyLimit dailyLimit;

    public CsvImporter(Projects projects, TimeEntryStore entries, DailyLimit dailyLimit) {
        this.projects = projects;
        this.entries = entries;
        this.dailyLimit = dailyLimit;
    }

    public record RejectedRow(int line, String reason) {
    }

    public record Report(int imported, List<RejectedRow> rejected) {
    }

    public Report importCsv(String csv) {
        List<String> lines = csv.lines().toList();
        List<RejectedRow> rejected = new ArrayList<>();
        int imported = 0;
        for (int line = 2; line <= lines.size(); line++) {
            String row = lines.get(line - 1);
            if (row.isBlank()) {
                continue;
            }
            try {
                importRow(row);
                imported++;
            } catch (NotFoundException | RuleViolationException | IllegalArgumentException e) {
                rejected.add(new RejectedRow(line, e.getMessage()));
            }
        }
        return new Report(imported, List.copyOf(rejected));
    }

    private void importRow(String row) {
        String[] columns = row.split(SEPARATOR, COLUMNS);
        if (columns.length < COLUMNS) {
            throw new IllegalArgumentException("Expected " + COLUMNS + " columns but found " + columns.length + ".");
        }
        String id = columns[0].strip();
        EntryForm form = parseForm(columns);
        projects.requireOpen(form.projectId());
        TimeEntry entry = id.isEmpty() ? TimeEntry.of(entries.nextId(), form) : replacement(id, form);
        dailyLimit.check(entry);
        entries.save(entry);
    }

    private TimeEntry replacement(String id, EntryForm form) {
        TimeEntry current = entries.require(id);
        projects.requireOpen(current.projectId());
        return current.with(form);
    }

    private static EntryForm parseForm(String[] columns) {
        return new EntryForm(
                columns[1].strip(),
                columns[2].strip(),
                parseDate(columns[3].strip()),
                parseMinutes(columns[4].strip()),
                columns[5].strip());
    }

    private static LocalDate parseDate(String text) {
        try {
            return LocalDate.parse(text);
        } catch (DateTimeParseException e) {
            throw new IllegalArgumentException("Not a date: " + text, e);
        }
    }

    private static int parseMinutes(String text) {
        try {
            return Integer.parseInt(text);
        } catch (NumberFormatException e) {
            throw new IllegalArgumentException("Not a number of minutes: " + text, e);
        }
    }
}
