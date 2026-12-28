package timesheet;

import java.util.function.Supplier;

/** Answers the requests of the entry dialog in the web client. */
public class EntryController {
    private static final int OK = 200;
    private static final int NOT_FOUND = 404;
    private static final int CONFLICT = 409;

    private final EntryService service;

    public EntryController(EntryService service) {
        this.service = service;
    }

    public record Response(int status, String message) {
    }

    public Response add(EntryForm form) {
        return answer(() -> "Added " + service.add(form).id() + ".");
    }

    public Response edit(String entryId, EntryForm form) {
        return answer(() -> "Saved " + service.update(entryId, form).id() + ".");
    }

    public Response delete(String entryId) {
        return answer(() -> {
            service.delete(entryId);
            return "Deleted " + entryId + ".";
        });
    }

    private static Response answer(Supplier<String> action) {
        try {
            return new Response(OK, action.get());
        } catch (NotFoundException e) {
            return new Response(NOT_FOUND, e.getMessage());
        } catch (RuleViolationException e) {
            return new Response(CONFLICT, e.getMessage());
        }
    }
}
