package pillbox;

import java.time.Duration;
import java.time.Instant;
import java.util.Optional;

/** Follows the courses and sends the owners their reminders. */
public class ReminderService {
    private static final Duration SNOOZE = Duration.ofMinutes(30);

    private final CourseBook courses;
    private final ReminderQueue queue;
    private final MessageSender sender;
    private final DosePlanner doses = new DosePlanner();
    private final RefillPlanner refills = new RefillPlanner();
    private final MessageFormatter messages = new MessageFormatter();

    public ReminderService(CourseBook courses, ReminderQueue queue, MessageSender sender) {
        this.courses = courses;
        this.queue = queue;
        this.sender = sender;
    }

    /** Starts to follow a new course. */
    public void start(Course course) {
        courses.add(course);
        queue.add(new Reminder(course.id(), Reminder.Kind.DOSE, doses.firstDose(course)));
        refills.refillReminder(course)
                .ifPresent(due -> queue.add(new Reminder(course.id(), Reminder.Kind.REFILL, due)));
    }

    /** Stops a course early; nothing more is sent for it. */
    public void cancel(String courseId) {
        courses.remove(courseId);
        queue.removeCourse(courseId);
    }

    /** Reminds the owner of the current dose again in a little while. */
    public void snooze(String courseId, Instant now) {
        queue.add(new Reminder(courses.get(courseId).id(), Reminder.Kind.SNOOZE, now.plus(SNOOZE)));
    }

    /** Sends everything that is due at {@code now}. */
    public void tick(Instant now) {
        Optional<Reminder> due = queue.pollDue(now);
        while (due.isPresent()) {
            deliver(due.get());
            due = queue.pollDue(now);
        }
    }

    private void deliver(Reminder reminder) {
        Course course = courses.get(reminder.courseId());
        sender.send(course.owner(), messages.format(reminder, course));
        if (reminder.kind() == Reminder.Kind.DOSE) {
            doses.nextDose(course, reminder.dueAt())
                    .ifPresent(next -> queue.add(new Reminder(course.id(), Reminder.Kind.DOSE, next)));
        }
    }
}
