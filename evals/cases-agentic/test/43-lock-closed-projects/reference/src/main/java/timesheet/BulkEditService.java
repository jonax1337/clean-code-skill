package timesheet;

import java.util.List;

/** Edits all entries that are ticked in the entry list. Either every one of them is edited or none. */
public class BulkEditService {
    private final Projects projects;
    private final TimeEntryStore entries;

    public BulkEditService(Projects projects, TimeEntryStore entries) {
        this.projects = projects;
        this.entries = entries;
    }

    public void moveToProject(List<String> entryIds, String projectId) {
        Project target = projects.requireOpen(projectId);
        List<TimeEntry> selected = select(entryIds);
        selected.forEach(entry -> entries.save(entry.withProject(target.id())));
    }

    public void delete(List<String> entryIds) {
        List<TimeEntry> selected = select(entryIds);
        selected.forEach(entry -> entries.delete(entry.id()));
    }

    private List<TimeEntry> select(List<String> entryIds) {
        List<TimeEntry> selected = entryIds.stream().map(entries::require).toList();
        selected.forEach(entry -> projects.requireOpen(entry.projectId()));
        return selected;
    }
}
