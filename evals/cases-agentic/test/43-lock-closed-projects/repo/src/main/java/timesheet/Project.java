package timesheet;

import java.util.Objects;

public record Project(String id, String name, boolean closed) {

    public Project {
        Objects.requireNonNull(id, "id");
        Objects.requireNonNull(name, "name");
    }

    Project withClosed(boolean closed) {
        return new Project(id, name, closed);
    }
}
