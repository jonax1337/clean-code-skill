package timesheet;

/** An operation that would break a business rule. The message is shown to the user. */
public class RuleViolationException extends RuntimeException {
    private static final long serialVersionUID = 1L;

    public RuleViolationException(String message) {
        super(message);
    }
}
