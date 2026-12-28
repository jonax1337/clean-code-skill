package timesheet;

/** Adds, edits and deletes single time entries. */
public class EntryService {
    private final Projects projects;
    private final TimeEntryStore entries;
    private final DailyLimit dailyLimit;

    public EntryService(Projects projects, TimeEntryStore entries, DailyLimit dailyLimit) {
        this.projects = projects;
        this.entries = entries;
        this.dailyLimit = dailyLimit;
    }

    public TimeEntry add(EntryForm form) {
        projects.requireOpen(form.projectId());
        TimeEntry entry = TimeEntry.of(entries.nextId(), form);
        dailyLimit.check(entry);
        return entries.save(entry);
    }

    public TimeEntry update(String id, EntryForm form) {
        TimeEntry current = entries.require(id);
        projects.requireOpen(current.projectId());
        projects.requireOpen(form.projectId());
        TimeEntry updated = current.with(form);
        dailyLimit.check(updated);
        return entries.save(updated);
    }

    public void delete(String id) {
        TimeEntry entry = entries.require(id);
        projects.requireOpen(entry.projectId());
        entries.delete(id);
    }
}
