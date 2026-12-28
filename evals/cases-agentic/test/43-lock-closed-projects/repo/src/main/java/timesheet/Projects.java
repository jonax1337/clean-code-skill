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

    public List<Project> all() {
        return List.copyOf(byId.values());
    }

    private Project save(Project project) {
        byId.put(project.id(), project);
        return project;
    }
}
