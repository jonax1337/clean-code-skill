package timesheet;

import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;

/** Keeps the time entries in the order they were first saved. */
public class TimeEntryStore {
    private final Map<String, TimeEntry> byId = new LinkedHashMap<>();
    private int lastNumber;

    public String nextId() {
        lastNumber++;
        return "E-" + lastNumber;
    }

    public TimeEntry save(TimeEntry entry) {
        byId.put(entry.id(), entry);
        return entry;
    }

    public void delete(String id) {
        byId.remove(id);
    }

    public Optional<TimeEntry> find(String id) {
        return Optional.ofNullable(byId.get(id));
    }

    public TimeEntry require(String id) {
        return find(id).orElseThrow(() -> new NotFoundException("There is no time entry " + id + "."));
    }

    public List<TimeEntry> all() {
        return List.copyOf(byId.values());
    }

    public List<TimeEntry> ofProject(String projectId) {
        return byId.values().stream().filter(entry -> entry.projectId().equals(projectId)).toList();
    }
}
