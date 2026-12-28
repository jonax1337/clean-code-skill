package pillbox;

import java.time.LocalDate;
import java.util.Objects;

/** A prescription: which animal gets which medicine, when, and for how long. */
public record Course(
        String id, Owner owner, String pet, String medicine, LocalDate firstDay, LocalDate lastDay, Schedule schedule) {

    public Course {
        Objects.requireNonNull(owner, "owner");
        Objects.requireNonNull(pet, "pet");
        Objects.requireNonNull(medicine, "medicine");
        Objects.requireNonNull(schedule, "schedule");
        if (id.isBlank() || id.contains(" ")) {
            throw new IllegalArgumentException("course id must be a single word: '" + id + "'");
        }
        if (lastDay.isBefore(firstDay)) {
            throw new IllegalArgumentException("course " + id + " ends before it starts");
        }
    }
}
