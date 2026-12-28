package pillbox;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.Duration;
import java.time.Instant;
import java.time.LocalDate;
import java.time.LocalTime;
import java.time.ZoneId;
import java.util.ArrayList;
import java.util.List;

/** Runs the reminder service over a stretch of time and records when each message was sent. */
class Simulation {
    private static final Duration STEP = Duration.ofMinutes(5);

    private final List<String> sent = new ArrayList<>();
    private final CourseBook courses = new CourseBook();
    private final ReminderQueue queue = new ReminderQueue();
    private Instant now;
    private final ReminderService service =
            new ReminderService(courses, queue, (owner, text) -> sent.add(now + (text.contains("runs out") ? " refill" : "")));

    static Course course(String zone, String firstDay, String lastDay, Schedule schedule) {
        Owner owner = new Owner("Kim", "+00 555 0199", ZoneId.of(zone));
        return new Course("h-1", owner, "Pixel", "drops", LocalDate.parse(firstDay), LocalDate.parse(lastDay), schedule);
    }

    static Schedule daily(String time) {
        return new Schedule.DailyAt(LocalTime.parse(time), 1);
    }

    /** When the doses of a new course are sent, in UTC. */
    static List<String> doses(Course course) {
        return everything(course).stream().filter(line -> !line.endsWith("refill")).toList();
    }

    static List<String> refills(Course course) {
        return everything(course).stream().filter(line -> line.endsWith("refill")).toList();
    }

    /** When reminders are sent after a restart with this queue file, in UTC. */
    static List<String> afterRestart(Course course, String queueLine) throws IOException {
        Simulation simulation = new Simulation();
        simulation.courses.add(course);
        Path file = Files.createTempFile("queue", ".txt");
        try {
            Files.writeString(file, queueLine + "\n");
            simulation.queue.addAll(new QueueFile(file).load());
        } finally {
            Files.delete(file);
        }
        return simulation.run(course);
    }

    private static List<String> everything(Course course) {
        Simulation simulation = new Simulation();
        simulation.service.start(course);
        return simulation.run(course);
    }

    private List<String> run(Course course) {
        Instant end = course.lastDay().plusDays(3).atStartOfDay(ZoneId.of("UTC")).toInstant();
        now = course.firstDay().minusDays(1).atStartOfDay(ZoneId.of("UTC")).toInstant();
        while (now.isBefore(end)) {
            service.tick(now);
            now = now.plus(STEP);
        }
        return sent;
    }
}
