package timesheet;

import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;

/** The projects people can book time on. */
public class Projects {
    private final Map<String, Project> byId = new LinkedHashMap<>();

    public Project create(String id, String name) {
        if (byId.containsKey(id)) {
            throw new RuleViolationException("There already is a project " + id + ".");
        }
        return save(new Project(id, name, false));
    }

    public Project close(String id) {
        return save(require(id).withClosed(true));
    }

    public Project reopen(String id) {
        return save(require(id).withClosed(false));
    }

    public Optional<Project> find(String id) {
        return Optional.ofNullable(byId.get(id));
    }

    public Project require(String id) {
        return find(id).orElseThrow(() -> new NotFoundException("There is no project " + id + "."));
    }

    /** The project, provided that its time entries may still change: those of a closed project are final. */
    public Project requireOpen(String id) {
        Project project = require(id);
        if (project.closed()) {
            throw new RuleViolationException(
                    "The project " + project.name() + " is closed, its time entries are final.");
        }
        return project;
    }

    public List<Project> all() {
        return List.copyOf(byId.values());
    }

    private Project save(Project project) {
        byId.put(project.id(), project);
        return project;
    }
}
