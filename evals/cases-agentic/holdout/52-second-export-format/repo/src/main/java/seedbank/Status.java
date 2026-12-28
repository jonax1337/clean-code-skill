package seedbank;

import java.util.Locale;
import java.util.Optional;
import java.util.stream.Stream;

public enum Status {
    AVAILABLE,
    EXHAUSTED,
    WITHDRAWN;

    /** The name used in the catalogue file, on the command line and in exports. */
    public String label() {
        return name().toLowerCase(Locale.ROOT);
    }

    public static Optional<Status> fromLabel(String label) {
        return Stream.of(values()).filter(status -> status.label().equals(label)).findFirst();
    }
}
