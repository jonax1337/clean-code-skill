package timesheet;

import java.time.DayOfWeek;
import java.time.LocalDate;
import java.util.ArrayList;
import java.util.List;
import java.util.Optional;

/** Books entries that repeat every week, such as a standing meeting. The scheduler runs it once per night. */
public class RecurringEntries {
    private final Projects projects;
    private final TimeEntryStore entries;
    private final DailyLimit dailyLimit;
    private final List<Template> templates = new ArrayList<>();

    public RecurringEntries(Projects projects, TimeEntryStore entries, DailyLimit dailyLimit) {
        this.projects = projects;
        this.entries = entries;
        this.dailyLimit = dailyLimit;
    }

    public record Template(DayOfWeek day, String projectId, String person, int minutes, String note) {
    }

    public record Skipped(Template template, String reason) {
    }

    public record Report(int booked, List<Skipped> skipped) {
    }

    public void addTemplate(Template template) {
        projects.require(template.projectId());
        templates.add(template);
    }

    public Report runFor(LocalDate date) {
        List<Skipped> skipped = new ArrayList<>();
        int booked = 0;
        for (Template template : templates) {
            if (template.day() != date.getDayOfWeek()) {
                continue;
            }
            TimeEntry entry = entryFor(template, date);
            Optional<String> obstacle = obstacleTo(entry);
            if (obstacle.isPresent()) {
                skipped.add(new Skipped(template, obstacle.get()));
            } else {
                entries.save(entry);
                booked++;
            }
        }
        return new Report(booked, List.copyOf(skipped));
    }

    private Optional<String> obstacleTo(TimeEntry entry) {
        Project project = projects.require(entry.projectId());
        if (project.closed()) {
            return Optional.of("The project " + project.name() + " is closed.");
        }
        if (!dailyLimit.allows(entry)) {
            return Optional.of("The day of " + entry.person() + " is already full.");
        }
        return Optional.empty();
    }

    private TimeEntry entryFor(Template template, LocalDate date) {
        EntryForm form = new EntryForm(
                template.projectId(), template.person(), date, template.minutes(), template.note());
        return TimeEntry.of(entries.nextId(), form);
    }
}
