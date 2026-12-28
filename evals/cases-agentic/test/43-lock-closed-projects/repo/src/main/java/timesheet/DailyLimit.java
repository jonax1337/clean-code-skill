package timesheet;

/** Nobody books more than 24 hours on one day, over all projects together. */
public class DailyLimit {
    private static final int MINUTES_PER_DAY = 24 * 60;

    private final TimeEntryStore entries;

    public DailyLimit(TimeEntryStore entries) {
        this.entries = entries;
    }

    /** Whether saving this entry, as a new one or in place of its stored version, keeps the day within the limit. */
    public boolean allows(TimeEntry candidate) {
        int others = entries.all().stream()
                .filter(entry -> !entry.id().equals(candidate.id()))
                .filter(entry -> entry.person().equals(candidate.person()))
                .filter(entry -> entry.date().equals(candidate.date()))
                .mapToInt(TimeEntry::minutes)
                .sum();
        return others + candidate.minutes() <= MINUTES_PER_DAY;
    }

    public void check(TimeEntry candidate) {
        if (!allows(candidate)) {
            throw new RuleViolationException(
                    candidate.person() + " would have more than 24 hours on " + candidate.date() + ".");
        }
    }
}
